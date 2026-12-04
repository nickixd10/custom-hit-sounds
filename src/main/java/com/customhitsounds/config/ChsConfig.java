package com.customhitsounds.config;

import com.customhitsounds.CustomHitSounds;
import com.customhitsounds.sound.HitCategory;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonParseException;
import java.io.IOException;
import java.io.Reader;
import java.io.Writer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.Map;
import net.fabricmc.loader.api.FabricLoader;

/** config/customhitsounds/config.json */
public final class ChsConfig {
	private static final Gson GSON = new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create();
	private static ChsConfig instance = defaults();

	public int configVersion = 1;
	/** Master switch. */
	public boolean enabled = true;
	/** Leave hit sounds alone when they come from a mace smash attack (the mace has its own sound). */
	public boolean ignoreMaceHits = true;
	/** Only replace hit sounds for attacks made by you. */
	public boolean onlyMyHits = false;
	/** Only replace fall sounds when you fall. */
	public boolean onlyMyFalls = false;
	/** Also replace fall sounds of mobs (zombies, skeletons, ...), not only players. */
	public boolean replaceMobFalls = true;
	/** Play custom sounds right at your ears (always full volume) instead of where they happened. */
	public boolean playAtMyPosition = false;
	public Map<String, CategorySettings> categories = new LinkedHashMap<>();

	public static ChsConfig get() {
		return instance;
	}

	public CategorySettings category(HitCategory category) {
		return categories.computeIfAbsent(category.id, k -> defaultFor(category));
	}

	public static ChsConfig defaults() {
		ChsConfig c = new ChsConfig();
		for (HitCategory cat : HitCategory.values()) {
			c.categories.put(cat.id, defaultFor(cat));
		}
		return c;
	}

	public static CategorySettings defaultFor(HitCategory category) {
		return switch (category) {
			case CRIT -> new CategorySettings(true, "customhitsounds:ding", 1.0f, 1.0f, 0.05f);
			case STRONG -> new CategorySettings(true, "customhitsounds:punch", 0.9f, 1.0f, 0.05f);
			case KNOCKBACK -> new CategorySettings(true, "customhitsounds:thwack", 0.9f, 1.0f, 0.05f);
			case SWEEP -> new CategorySettings(false, "customhitsounds:snare", 0.8f, 1.0f, 0.05f);
			case WEAK -> new CategorySettings(false, "customhitsounds:tick", 0.7f, 1.0f, 0.05f);
			case NO_DAMAGE -> new CategorySettings(false, "customhitsounds:click", 0.7f, 1.0f, 0.0f);
			case PLAYER_HURT -> new CategorySettings(false, "customhitsounds:oof", 1.0f, 1.0f, 0.0f);
			case SMALL_FALL -> new CategorySettings(false, "customhitsounds:soft_land", 0.8f, 1.0f, 0.05f);
			case BIG_FALL -> new CategorySettings(false, "customhitsounds:thud", 1.0f, 1.0f, 0.05f);
		};
	}

	public static Path dir() {
		return FabricLoader.getInstance().getConfigDir().resolve(CustomHitSounds.MOD_ID);
	}

	private static Path file() {
		return dir().resolve("config.json");
	}

	public static void load() {
		Path file = file();
		ChsConfig loaded = null;
		if (Files.exists(file)) {
			try (Reader r = Files.newBufferedReader(file, StandardCharsets.UTF_8)) {
				loaded = GSON.fromJson(r, ChsConfig.class);
			} catch (IOException | JsonParseException e) {
				CustomHitSounds.LOGGER.error("Could not read {}, using defaults (your file was kept as config.json.broken)", file, e);
				try {
					Files.copy(file, file.resolveSibling("config.json.broken"), java.nio.file.StandardCopyOption.REPLACE_EXISTING);
				} catch (IOException ignored) {
				}
			}
		}
		if (loaded == null) loaded = defaults();
		if (loaded.categories == null) loaded.categories = new LinkedHashMap<>();
		for (HitCategory cat : HitCategory.values()) {
			CategorySettings s = loaded.categories.get(cat.id);
			if (s == null) loaded.categories.put(cat.id, defaultFor(cat));
			else s.clamp();
		}
		instance = loaded;
		save();
	}

	public static void save() {
		try {
			Files.createDirectories(dir());
			try (Writer w = Files.newBufferedWriter(file(), StandardCharsets.UTF_8)) {
				GSON.toJson(instance, w);
			}
		} catch (IOException e) {
			CustomHitSounds.LOGGER.error("Could not save config", e);
		}
	}
}
