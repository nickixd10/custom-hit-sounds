package com.customhitsounds.sound;

import com.customhitsounds.CustomHitSounds;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.Identifier;

/**
 * Catalogue of the sounds offered in the menus.
 * <p>
 * Built-in sounds ({@code customhitsounds:*}) are original sounds made for this mod and are free to use (CC0).
 * They are listed in library.txt, which tools/generate_sounds.py writes together with the sounds.
 * The Minecraft entries only point at sounds that already exist in the game, nothing is copied.
 * Players can also drop their own .ogg files into {@code config/customhitsounds/sounds/}.
 */
public final class SoundLibrary {
	/** The headings in the sound list, in this order. */
	public enum Group {
		FEATURED("Classics"), CLICKS("Clicks"), BELLS("Bells"), PUNCHES("Punches"), METAL("Metal"), ARCADE("Arcade"),
		FUNNY("Funny"), BASS("Bass"), MAGIC("Magic"), FALLS("Falls"), FILES("My files"), MINECRAFT("Minecraft"),
		/** Every other sound event of the game, resource packs and other mods. */
		GAME("All game sounds");

		public final String label;

		Group(String label) {
			this.label = label;
		}
	}

	/**
	 * @param millis length, or 0 if it is not known
	 * @param wave   32 digits (0-9) with the loudness over time, or empty if it is not known
	 */
	public record Entry(String spec, String name, Group group, int millis, String wave) {
		public Entry(String spec, String name, Group group) {
			this(spec, name, group, 0, "");
		}
	}

	public static final String NONE = "none";
	private static final String FILE = "/assets/customhitsounds/library.txt";
	private static final List<Entry> BUILT_IN = new ArrayList<>();
	private static final List<Entry> VANILLA = new ArrayList<>();
	/** Entries that never change, by spec. */
	private static final Map<String, Entry> FIXED = new LinkedHashMap<>();

	static {
		read();
		vanilla("item.mace.smash_ground", "Mace Smash");
		vanilla("item.mace.smash_ground_heavy", "Mace Heavy Smash");
		vanilla("item.mace.smash_air", "Mace Air Smash");
		vanilla("entity.experience_orb.pickup", "XP Orb");
		vanilla("entity.player.levelup", "Level Up");
		vanilla("entity.arrow.hit_player", "Arrow Ding");
		vanilla("block.note_block.bell", "Note Block Bell");
		vanilla("block.note_block.pling", "Note Block Pling");
		vanilla("block.note_block.hat", "Note Block Hat");
		vanilla("block.note_block.snare", "Note Block Snare");
		vanilla("block.note_block.basedrum", "Note Block Bass Drum");
		vanilla("block.amethyst_block.hit", "Amethyst");
		vanilla("block.anvil.land", "Anvil");
		vanilla("item.trident.hit", "Trident");
		vanilla("item.shield.block", "Shield Block");
		vanilla("item.totem.use", "Totem");
		vanilla("entity.item.break", "Item Break");
		vanilla("entity.zombie.attack_iron_door", "Metal Bang");
		vanilla("entity.lightning_bolt.impact", "Lightning");
		vanilla("entity.firework_rocket.blast", "Firework");
		vanilla("entity.slime.squish", "Slime Squish");
		vanilla("block.honey_block.fall", "Honey Splat");
		vanilla("entity.villager.no", "Villager No");
		vanilla("entity.goat.screaming.ambient", "Screaming Goat");
		BUILT_IN.forEach(e -> FIXED.put(e.spec(), e));
		VANILLA.forEach(e -> FIXED.put(e.spec(), e));
	}

	private SoundLibrary() {}

	private static void vanilla(String path, String name) {
		VANILLA.add(new Entry("minecraft:" + path, name, Group.MINECRAFT));
	}

	private static void read() {
		// First in the list: the hit sound set and the hit sound of 1.8.
		Map<String, Entry> featured = new LinkedHashMap<>();
		featured.put("hit", new Entry("customhitsounds:hit", "Hit (random 1-3)", Group.FEATURED));
		for (String id : new String[]{"hit1", "hit2", "hit3"}) featured.put(id, null);
		// These play Minecraft's own damage/hit1-3 files (in 1.8 a critical hit made the same sound).
		featured.put("classic_hit", new Entry("customhitsounds:classic_hit", "1.8 Hit (random)", Group.FEATURED));
		for (int i = 1; i <= 3; i++) {
			featured.put("classic_hit" + i, new Entry("customhitsounds:classic_hit" + i, "1.8 Hit " + i, Group.FEATURED));
		}
		List<Entry> rest = new ArrayList<>();
		try (InputStream in = SoundLibrary.class.getResourceAsStream(FILE)) {
			if (in == null) throw new IOException("missing " + FILE);
			BufferedReader r = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8));
			for (String line = r.readLine(); line != null; line = r.readLine()) {
				if (line.isBlank() || line.startsWith(";")) continue;
				String[] p = line.split("\\|");
				String id = p[0].strip();
				Entry e = new Entry("customhitsounds:" + id, p[1].strip(), Group.valueOf(p[2].strip().toUpperCase(Locale.ROOT)),
					Integer.parseInt(p[3].strip()), p[4].strip());
				if (featured.containsKey(id)) featured.put(id, e);
				else rest.add(e);
			}
		} catch (IOException | RuntimeException e) {
			CustomHitSounds.LOGGER.error("Could not read the sound library", e);
		}
		featured.values().stream().filter(e -> e != null).forEach(BUILT_IN::add);
		BUILT_IN.add(new Entry(NONE, "Silence", Group.FEATURED));
		rest.sort(Comparator.comparing(Entry::group)); // stable: keeps the order of the file inside a group
		BUILT_IN.addAll(rest);
	}

	/** Every sound of the mod itself (and "none"). */
	public static List<Entry> builtIn() {
		return BUILT_IN;
	}

	/** The selectable sounds in menu order, without {@link Group#GAME}. */
	public static List<Entry> all() {
		List<Entry> list = new ArrayList<>(BUILT_IN);
		for (String file : UserSounds.names()) list.add(file(file));
		for (Entry e : VANILLA) {
			// some of them do not exist yet in older versions
			if (exists(e.spec())) list.add(e);
		}
		return list;
	}

	/** Every sound event of the game that is not in {@link #all()}, sorted by name. */
	public static List<Entry> gameSounds() {
		Set<String> known = new HashSet<>(FIXED.keySet());
		List<Entry> list = new ArrayList<>();
		for (Identifier id : Minecraft.getInstance().getSoundManager().getAvailableSounds()) {
			String spec = id.toString();
			if (id.getNamespace().equals(CustomHitSounds.MOD_ID) || known.contains(spec)) continue;
			list.add(new Entry(spec, spec.startsWith("minecraft:") ? id.getPath() : spec, Group.GAME));
		}
		list.sort(Comparator.comparing(Entry::name));
		return list;
	}

	private static Entry file(String name) {
		return new Entry("file:" + name, name.replace('_', ' '), Group.FILES);
	}

	private static boolean exists(String spec) {
		Identifier id = SoundRouter.resolve(spec);
		return id != null && Minecraft.getInstance().getSoundManager().getSoundEvent(id) != null;
	}

	/** The entry of one sound. Sounds that are not in the lists get one without a length. */
	public static Entry find(String spec) {
		String s = spec == null || spec.isBlank() ? NONE : spec.trim();
		Entry e = FIXED.get(s.toLowerCase(Locale.ROOT));
		if (e != null) return e;
		if (s.equalsIgnoreCase("mute")) return FIXED.get(NONE);
		if (s.regionMatches(true, 0, "file:", 0, 5)) return file(s.substring(5).trim());
		return new Entry(s, s.startsWith("minecraft:") ? s.substring(10) : s, Group.GAME);
	}

	/** The sounds of a setting: one, or several when one of them is picked at random every time. */
	public static List<String> split(String setting) {
		List<String> list = new ArrayList<>();
		if (setting != null) for (String s : setting.split(",")) if (!s.isBlank()) list.add(s.trim());
		if (list.isEmpty()) list.add(NONE);
		return list;
	}

	/** Human readable name for a setting, e.g. "customhitsounds:ding" -> "Ding". */
	public static String describe(String setting) {
		List<String> parts = split(setting);
		if (parts.size() == 1) return find(parts.get(0)).name();
		StringBuilder b = new StringBuilder();
		for (String s : parts) b.append(b.isEmpty() ? "" : " / ").append(find(s).name());
		return b.toString();
	}
}
