package com.customhitsounds.sound;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Catalogue of the sounds offered in the menus.
 * <p>
 * Built-in sounds ({@code customhitsounds:*}) are original sounds made for this mod and are free to use (CC0).
 * The "vanilla" entries only point at sounds that already exist in Minecraft, nothing is copied.
 * Players can also drop their own .ogg files into {@code config/customhitsounds/sounds/}.
 */
public final class SoundLibrary {
	/** group: the heading the sound is listed under in the sound picker. */
	public record Entry(String spec, String name, String group) {
		public Entry(String spec, String name) {
			this(spec, name, "");
		}
	}

	public static final String GROUP_FEATURED = "Featured";
	public static final String GROUP_BUILT_IN = "Built-in sounds";
	public static final String GROUP_VANILLA = "Minecraft sounds";
	public static final String GROUP_FILES = "Your .ogg files";
	public static final String GROUP_OTHER = "Other";

	/** Shown first: the hit sound set and the 1.8 hit sound. Keep in sync with sounds.json. */
	public static final Map<String, String> FEATURED = new LinkedHashMap<>();

	/** Original sounds shipped in assets/customhitsounds/sounds. Keep in sync with sounds.json. */
	public static final Map<String, String> BUILT_IN = new LinkedHashMap<>();
	/** Sounds that already exist in Minecraft and make good hit/fall sounds. */
	public static final Map<String, String> VANILLA = new LinkedHashMap<>();

	static {
		FEATURED.put("hit", "Hit (random 1-3)");
		FEATURED.put("hit1", "Hit 1");
		FEATURED.put("hit2", "Hit 2");
		FEATURED.put("hit3", "Hit 3");
		// These play Minecraft's own damage/hit1-3 files: the hit sound of 1.8 (in 1.8 a crit made the same sound).
		FEATURED.put("classic_hit", "1.8 Hit (random, like in 1.8)");
		FEATURED.put("classic_hit1", "1.8 Hit 1");
		FEATURED.put("classic_hit2", "1.8 Hit 2");
		FEATURED.put("classic_hit3", "1.8 Hit 3");

		BUILT_IN.put("ding", "Ding");
		BUILT_IN.put("double_ding", "Double Ding");
		BUILT_IN.put("bell", "Bell");
		BUILT_IN.put("click", "Click");
		BUILT_IN.put("tick", "Tick");
		BUILT_IN.put("pop", "Pop");
		BUILT_IN.put("bubble", "Bubble");
		BUILT_IN.put("punch", "Punch");
		BUILT_IN.put("thwack", "Thwack");
		BUILT_IN.put("slap", "Slap");
		BUILT_IN.put("snare", "Snare");
		BUILT_IN.put("smash", "Heavy Smash");
		BUILT_IN.put("clank", "Metal Clank");
		BUILT_IN.put("glass", "Glass Tink");
		BUILT_IN.put("coin", "Coin");
		BUILT_IN.put("laser", "Laser");
		BUILT_IN.put("retro", "Retro Hit (8-bit)");
		BUILT_IN.put("bass", "Bass Kick");
		BUILT_IN.put("oof", "Oof (synth)");
		BUILT_IN.put("bonk", "Bonk");
		BUILT_IN.put("thud", "Thud");
		BUILT_IN.put("splat", "Splat");
		BUILT_IN.put("boing", "Boing");
		BUILT_IN.put("crunch", "Crunch");
		BUILT_IN.put("soft_land", "Soft Landing");

		VANILLA.put("minecraft:item.mace.smash_ground", "Mace Smash (vanilla)");
		VANILLA.put("minecraft:item.mace.smash_ground_heavy", "Mace Heavy Smash (vanilla)");
		VANILLA.put("minecraft:item.mace.smash_air", "Mace Air Smash (vanilla)");
		VANILLA.put("minecraft:entity.experience_orb.pickup", "XP Orb (vanilla)");
		VANILLA.put("minecraft:entity.arrow.hit_player", "Arrow Ding (vanilla)");
		VANILLA.put("minecraft:block.note_block.bell", "Note Block Bell (vanilla)");
		VANILLA.put("minecraft:block.note_block.pling", "Note Block Pling (vanilla)");
		VANILLA.put("minecraft:block.note_block.hat", "Note Block Hat (vanilla)");
		VANILLA.put("minecraft:block.note_block.basedrum", "Note Block Bass Drum (vanilla)");
		VANILLA.put("minecraft:block.amethyst_block.hit", "Amethyst (vanilla)");
		VANILLA.put("minecraft:block.anvil.land", "Anvil (vanilla)");
		VANILLA.put("minecraft:entity.item.break", "Item Break (vanilla)");
		VANILLA.put("minecraft:entity.zombie.attack_iron_door", "Metal Bang (vanilla)");
		VANILLA.put("minecraft:entity.slime.squish", "Slime Squish (vanilla)");
		VANILLA.put("minecraft:block.honey_block.fall", "Honey Splat (vanilla)");
	}

	private SoundLibrary() {}

	/** Every selectable sound, in menu order: featured, built-in, vanilla, user files, then "none" (mute). */
	public static List<Entry> all() {
		List<Entry> list = new ArrayList<>();
		FEATURED.forEach((id, name) -> list.add(new Entry("customhitsounds:" + id, name, GROUP_FEATURED)));
		BUILT_IN.forEach((id, name) -> list.add(new Entry("customhitsounds:" + id, name, GROUP_BUILT_IN)));
		VANILLA.forEach((id, name) -> list.add(new Entry(id, name, GROUP_VANILLA)));
		for (String file : UserSounds.names()) {
			list.add(new Entry("file:" + file, "File: " + file, GROUP_FILES));
		}
		list.add(new Entry("none", "None (mute)", GROUP_OTHER));
		return list;
	}

	/** Human readable name for a sound spec, e.g. "customhitsounds:ding" -> "Ding". */
	public static String describe(String spec) {
		if (spec == null || spec.isBlank()) return "None (mute)";
		String s = spec.trim();
		if (s.contains(",")) return "Random: " + s;
		for (Entry e : all()) {
			if (e.spec().equalsIgnoreCase(s)) return e.name();
		}
		return s;
	}
}
