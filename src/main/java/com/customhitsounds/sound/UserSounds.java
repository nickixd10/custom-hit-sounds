package com.customhitsounds.sound;

import com.customhitsounds.CustomHitSounds;
import com.customhitsounds.compat.Compat;
import com.customhitsounds.config.ChsConfig;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;
import java.util.stream.Stream;
import net.minecraft.client.sounds.WeighedSoundEvents;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceProvider;

/**
 * Plays .ogg files straight from {@code config/customhitsounds/sounds/} without needing a resource pack.
 * <p>
 * A file {@code My Hit.ogg} becomes the sound id {@code customhitsounds:file/my_hit} and can be chosen
 * in the config as {@code file:my_hit}.
 */
public final class UserSounds {
	public static final String FILE_PREFIX = "file/";
	private static final String SOUNDS_PATH_PREFIX = "sounds/" + FILE_PREFIX;
	private static volatile Map<String, Path> files = Collections.emptyMap();
	/** The .ogg files that were in the folder the last time. */
	private static java.util.Set<Path> seen = java.util.Set.of();
	private static final Map<String, WeighedSoundEvents> EVENTS = new java.util.concurrent.ConcurrentHashMap<>();

	private UserSounds() {}

	public static Path folder() {
		return ChsConfig.dir().resolve("sounds");
	}

	/** Re-scans the sounds folder. */
	public static void reload() {
		Path dir = folder();
		Map<String, Path> found = new TreeMap<>();
		java.util.Set<Path> all = new java.util.HashSet<>();
		try {
			Files.createDirectories(dir);
			try (Stream<Path> s = Files.list(dir)) {
				s.filter(p -> Files.isRegularFile(p) && p.getFileName().toString().toLowerCase(Locale.ROOT).endsWith(".ogg"))
					.forEach(p -> {
						String raw = p.getFileName().toString();
						all.add(p);
						found.putIfAbsent(sanitize(raw.substring(0, raw.length() - 4)), p);
					});
			}
			writeReadme(dir);
		} catch (IOException e) {
			CustomHitSounds.LOGGER.error("Could not read sounds folder {}", dir, e);
		}
		files = found;
		seen = all;
		EVENTS.clear();
		CustomHitSounds.LOGGER.info("Found {} custom sound file(s) in {}", found.size(), dir);
	}

	/** Reads the folder again if files were added or removed. Returns true if so. */
	public static boolean reloadIfChanged() {
		java.util.Set<Path> now = new java.util.HashSet<>();
		try (Stream<Path> s = Files.list(folder())) {
			s.filter(p -> Files.isRegularFile(p) && p.getFileName().toString().toLowerCase(Locale.ROOT).endsWith(".ogg")).forEach(now::add);
		} catch (IOException | java.io.UncheckedIOException e) {
			return false;
		}
		if (now.equals(seen)) return false;
		reload();
		return true;
	}

	public static List<String> names() {
		return new ArrayList<>(files.keySet());
	}

	public static boolean exists(String name) {
		return files.containsKey(sanitize(stripExtension(name)));
	}

	/** "My Hit!.ogg" -> "my_hit_" (valid resource path characters only). */
	public static String sanitize(String name) {
		StringBuilder b = new StringBuilder();
		for (char ch : stripExtension(name).toLowerCase(Locale.ROOT).toCharArray()) {
			boolean ok = (ch >= 'a' && ch <= 'z') || (ch >= '0' && ch <= '9') || ch == '_' || ch == '-' || ch == '.';
			b.append(ok ? ch : '_');
		}
		return b.isEmpty() ? "_" : b.toString();
	}

	private static String stripExtension(String name) {
		return name.toLowerCase(Locale.ROOT).endsWith(".ogg") ? name.substring(0, name.length() - 4) : name;
	}

	/** Sound event id for a user file name. */
	public static Identifier idFor(String fileName) {
		return Compat.id(CustomHitSounds.MOD_ID, FILE_PREFIX + sanitize(fileName));
	}

	/** Called from SoundManager#getSoundEvent: makes file sounds resolvable without a sounds.json entry. */
	public static WeighedSoundEvents eventFor(Identifier location) {
		if (!CustomHitSounds.MOD_ID.equals(location.getNamespace()) || !location.getPath().startsWith(FILE_PREFIX)) {
			return null;
		}
		String name = location.getPath().substring(FILE_PREFIX.length());
		if (!files.containsKey(name)) return null;
		return EVENTS.computeIfAbsent(name, n -> {
			WeighedSoundEvents event = Compat.soundEvent(location);
			event.addSound(Compat.fileSound(location));
			return event;
		});
	}

	/** Wraps the resource provider the sound engine reads .ogg data from, so it can also read our folder. */
	public static ResourceProvider wrap(ResourceProvider original) {
		return location -> {
			if (CustomHitSounds.MOD_ID.equals(location.getNamespace()) && location.getPath().startsWith(SOUNDS_PATH_PREFIX)) {
				String path = location.getPath();
				String name = path.substring(SOUNDS_PATH_PREFIX.length(), path.length() - (path.endsWith(".ogg") ? 4 : 0));
				Path file = files.get(name);
				if (file != null && Files.isRegularFile(file)) {
					return Optional.of(new Resource(null, () -> Files.newInputStream(file)));
				}
			}
			return original.getResource(location);
		};
	}

	private static void writeReadme(Path dir) throws IOException {
		Path readme = dir.resolve("README.txt");
		if (Files.exists(readme)) return;
		Files.writeString(readme, """
			Custom Hit Sounds - your own sound files
			========================================

			Put .ogg (Ogg Vorbis) files in this folder. While the settings screen is open they
			show up by themselves under "My files"; otherwise run /customhitsounds reload.

			A file called "my hit.ogg" is called "my hit" in the menu
			and can be typed in the config as:  file:my_hit

			Tips:
			 - Use MONO files, so the sound fades with distance like normal Minecraft sounds.
			 - Only .ogg works. Convert mp3/wav with e.g. Audacity (File > Export > Ogg) or:
			     ffmpeg -i input.mp3 -ac 1 -c:a libvorbis -q:a 5 output.ogg
			 - Keep hit sounds short (under 1 second).
			 - Changed a file but it still sounds old? Press F3+T to reload resources.
			""");
	}
}
