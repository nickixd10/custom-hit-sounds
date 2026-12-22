package com.customhitsounds.sound;

import com.customhitsounds.compat.Compat;
import com.customhitsounds.config.CategorySettings;
import com.customhitsounds.config.ChsConfig;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;

/**
 * Decides, for every sound Minecraft is about to play, whether it is one of ours to replace.
 */
public final class SoundRouter {
	private record Target(HitCategory category, boolean mobVariant) {}

	private record Pending(SoundInstance original, HitCategory category, boolean originalCancelled, long time) {}

	private record MaceHit(double x, double y, double z, long time) {}

	private static final Map<Identifier, Target> TARGETS = new HashMap<>();
	private static final Set<Identifier> MACE_SOUNDS = Set.of(
		Compat.mcId("item.mace.smash_air"),
		Compat.mcId("item.mace.smash_ground"),
		Compat.mcId("item.mace.smash_ground_heavy")
	);
	/** How long a mace smash "covers" hit sounds played at the same spot. */
	private static final long MACE_WINDOW_NANOS = 200_000_000L;
	private static final double SAME_SPOT_SQ = 1.5 * 1.5;
	private static final double MY_POSITION_SQ = 2.5 * 2.5;

	private static final RandomSource RANDOM = RandomSource.create();
	private static final List<Pending> PENDING = new ArrayList<>();
	private static final Deque<MaceHit> MACE_HITS = new ArrayDeque<>();
	/** True while we play sounds ourselves, so they are not intercepted again. */
	private static boolean bypass = false;
	/** Optional observer of every decision (used by the automated in-game tests). */
	public static java.util.function.Consumer<String> debugListener = null;
	private static final boolean DEBUG_LOG = Boolean.getBoolean("customhitsounds.debug");

	static {
		for (HitCategory c : HitCategory.values()) {
			c.playerSounds.forEach(p -> TARGETS.put(Compat.mcId(p), new Target(c, false)));
			c.mobSounds.forEach(p -> TARGETS.put(Compat.mcId(p), new Target(c, true)));
		}
	}

	private SoundRouter() {}

	/**
	 * Called at the start of SoundEngine#play.
	 *
	 * @return true if the original sound must NOT be played
	 */
	public static boolean onPlay(SoundInstance sound) {
		if (bypass) return false;
		Identifier id = Compat.soundId(sound);
		if (id == null) return false;

		if (MACE_SOUNDS.contains(id)) {
			rememberMaceHit(sound);
			return false;
		}

		Target target = TARGETS.get(id);
		if (target == null) return false;

		ChsConfig config = ChsConfig.get();
		if (!config.enabled) return false;
		CategorySettings settings = config.category(target.category());
		if (!settings.enabled) return false;
		if (!passesFilters(config, target, sound)) return false;

		if (target.category().kind == HitCategory.Kind.HIT && config.ignoreMaceHits) {
			long now = System.nanoTime();
			if (isMaceHit(sound, now)) {
				debug("mace-kept " + target.category().id);
				return false;
			}
			// The mace sound can arrive right after the hit sound (same server tick), so wait
			// until the end of this frame before deciding. That is at most a few milliseconds.
			PENDING.add(new Pending(sound, target.category(), !settings.keepVanillaSound, now));
			return !settings.keepVanillaSound;
		}

		playReplacement(sound, settings);
		return !settings.keepVanillaSound;
	}

	/** Called once per frame (and once per tick as a fallback): resolves sounds waiting on the mace check. */
	public static void flush() {
		if (PENDING.isEmpty()) return;
		List<Pending> list = new ArrayList<>(PENDING);
		PENDING.clear();
		for (Pending p : list) {
			if (isMaceHit(p.original(), p.time())) {
				debug("mace-kept " + p.category().id);
				if (p.originalCancelled()) playUnchanged(p.original());
			} else {
				playReplacement(p.original(), ChsConfig.get().category(p.category()));
			}
		}
	}

	private static boolean passesFilters(ChsConfig config, Target target, SoundInstance sound) {
		HitCategory.Kind kind = target.category().kind;
		if (kind == HitCategory.Kind.FALL) {
			if (target.mobVariant() && !config.replaceMobFalls) return false;
			if (config.onlyMyFalls && (target.mobVariant() || !nearMe(sound))) return false;
		}
		if (kind == HitCategory.Kind.HIT && config.onlyMyHits && !nearMe(sound)) {
			// Attack sounds are played at the attacker's position.
			return false;
		}
		return true;
	}

	private static boolean nearMe(SoundInstance sound) {
		if (sound.isRelative()) return true;
		LocalPlayer player = Minecraft.getInstance().player;
		if (player == null) return false;
		return player.distanceToSqr(sound.getX(), sound.getY(), sound.getZ()) <= MY_POSITION_SQ;
	}

	private static void rememberMaceHit(SoundInstance sound) {
		long now = System.nanoTime();
		MACE_HITS.addLast(new MaceHit(sound.getX(), sound.getY(), sound.getZ(), now));
		while (MACE_HITS.size() > 32) MACE_HITS.removeFirst();
	}

	/** Was there a mace smash at the same spot around that time? How long ago it is now does not matter (lag). */
	private static boolean isMaceHit(SoundInstance sound, long time) {
		for (MaceHit m : MACE_HITS) {
			if (Math.abs(time - m.time()) > MACE_WINDOW_NANOS) continue;
			double dx = m.x() - sound.getX(), dy = m.y() - sound.getY(), dz = m.z() - sound.getZ();
			if (dx * dx + dy * dy + dz * dz <= SAME_SPOT_SQ) return true;
		}
		return false;
	}

	private static void playUnchanged(SoundInstance sound) {
		bypass = true;
		try {
			Minecraft.getInstance().getSoundManager().play(sound);
		} finally {
			bypass = false;
		}
	}

	/** Plays the configured replacement at the position of the original sound. */
	public static void playReplacement(SoundInstance original, CategorySettings settings) {
		Identifier id = resolve(pick(settings.sound));
		debug("replaced " + Compat.soundId(original) + " -> " + id);
		if (id == null) return; // "none" = mute
		float pitch = pitch(settings);
		ChsConfig config = ChsConfig.get();
		SoundInstance replacement;
		if (config.playAtMyPosition || original.isRelative()) {
			replacement = new SimpleSoundInstance(id, original.getSource(), settings.volume, pitch, RANDOM,
				false, 0, SoundInstance.Attenuation.NONE, 0.0, 0.0, 0.0, true);
		} else {
			replacement = new SimpleSoundInstance(id, original.getSource(), settings.volume, pitch, RANDOM,
				false, 0, SoundInstance.Attenuation.LINEAR, original.getX(), original.getY(), original.getZ(), false);
		}
		playUnchanged(replacement);
	}

	/** The sound that was last played as a preview: the menus show how far it is. */
	public record Preview(String spec, long startNanos, float pitch) {
		/** Milliseconds of the sound that have been played. */
		public double millis() {
			return (System.nanoTime() - startNanos) / 1e6 * pitch;
		}
	}

	private static Preview lastPreview = new Preview("", 0, 1);
	private static SoundInstance previewSound;

	public static Preview lastPreview() {
		return lastPreview;
	}

	/** Plays a category's sound at the listener, for the menus and /customhitsounds preview. */
	public static void preview(CategorySettings settings) {
		String spec = pick(settings.sound);
		Identifier id = resolve(spec);
		if (previewSound != null) Minecraft.getInstance().getSoundManager().stop(previewSound);
		previewSound = null;
		float pitch = pitch(settings);
		lastPreview = new Preview(spec, System.nanoTime(), pitch);
		debug("preview " + id);
		if (id == null) return;
		previewSound = new SimpleSoundInstance(id, SoundSource.MASTER, settings.volume, pitch, RANDOM,
			false, 0, SoundInstance.Attenuation.NONE, 0.0, 0.0, 0.0, true);
		playUnchanged(previewSound);
	}

	private static float pitch(CategorySettings s) {
		float p = s.pitch + (RANDOM.nextFloat() * 2f - 1f) * s.pitchVariation;
		return Math.max(0.5f, Math.min(2.0f, p));
	}

	private static String pick(String spec) {
		List<String> parts = SoundLibrary.split(spec);
		return parts.get(RANDOM.nextInt(parts.size()));
	}

	/**
	 * Turns a sound spec into a sound event id.
	 * {@code customhitsounds:ding}, {@code minecraft:block.anvil.land}, {@code file:myhit}, {@code none}.
	 */
	public static Identifier resolve(String spec) {
		if (spec == null) return null;
		String s = spec.trim();
		if (s.isEmpty() || s.equalsIgnoreCase("none") || s.equalsIgnoreCase("mute")) return null;
		if (s.regionMatches(true, 0, "file:", 0, 5)) {
			return UserSounds.idFor(s.substring(5).trim());
		}
		return Identifier.tryParse(s.toLowerCase(java.util.Locale.ROOT));
	}

	private static void debug(String message) {
		if (DEBUG_LOG) com.customhitsounds.CustomHitSounds.LOGGER.info("[debug] {}", message);
		if (debugListener != null) debugListener.accept(message);
	}

	/** Clears waiting sounds, e.g. when leaving a world. */
	public static void reset() {
		PENDING.clear();
		MACE_HITS.clear();
	}
}
