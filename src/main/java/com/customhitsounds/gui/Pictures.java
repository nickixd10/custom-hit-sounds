package com.customhitsounds.gui;

import com.customhitsounds.glass.Gallery;
import com.customhitsounds.sound.SoundLibrary;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Which picture belongs to a sound. */
public final class Pictures {
	/** For hits that keep Minecraft's own sound. */
	static final String MINECRAFT = "game_block";
	private static final int OWN = 6;
	private static final List<String> KINDS = List.of("block", "entity", "item", "ambient", "music", "ui", "weather");
	private static final Map<String, String> KNOWN = new HashMap<>();

	private Pictures() {}

	/** The name of the picture for {@link Gallery}. */
	public static String of(SoundLibrary.Entry e) {
		return KNOWN.computeIfAbsent(e.spec(), Pictures::find);
	}

	private static String find(String spec) {
		int colon = spec.indexOf(':');
		String from = colon < 0 ? "" : spec.substring(0, colon), path = spec.substring(colon + 1);
		String own = from.equals("minecraft") ? "mc_" + path : path;
		if (!from.equals("file") && own.matches("[a-z0-9_.]+") && Gallery.exists(own)) return own;
		if (from.equals("file")) return "file" + Math.floorMod(path.hashCode(), OWN);
		// thousands of other sounds: a picture of the kind, in a color for the block or mob
		String[] parts = path.split("\\.");
		String kind = KINDS.contains(parts[0]) ? parts[0] : parts[0].startsWith("music") ? "music" : from.equals("minecraft") ? "item" : "mod";
		int turn = Math.floorMod((from + (parts.length > 1 ? parts[1] : path)).hashCode() * 31, 12) * 30;
		return "game_" + kind + (turn == 0 ? "" : "#" + turn);
	}
}
