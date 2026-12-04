package com.customhitsounds.config;

/** Settings for one replaceable sound category. Field names are the JSON keys. */
public final class CategorySettings {
	/** Replace this vanilla sound at all. */
	public boolean enabled = false;
	/**
	 * What to play instead. Accepted values:
	 * <ul>
	 *   <li>{@code customhitsounds:ding} - a sound shipped with this mod</li>
	 *   <li>{@code minecraft:item.mace.smash_ground} - any sound event id (vanilla, resource packs, other mods)</li>
	 *   <li>{@code file:myhit} - {@code config/customhitsounds/sounds/myhit.ogg}</li>
	 *   <li>{@code none} - silence</li>
	 *   <li>several of the above separated by commas - one is picked at random each time</li>
	 * </ul>
	 */
	public String sound = "customhitsounds:ding";
	/** 0.0 - 1.0 */
	public float volume = 1.0f;
	/** 0.5 - 2.0 */
	public float pitch = 1.0f;
	/** Random +/- added to pitch every time, 0.0 - 0.5. */
	public float pitchVariation = 0.0f;
	/** Also play the normal Minecraft sound underneath the custom one. */
	public boolean keepVanillaSound = false;

	public CategorySettings() {}

	public CategorySettings(boolean enabled, String sound, float volume, float pitch, float pitchVariation) {
		this.enabled = enabled;
		this.sound = sound;
		this.volume = volume;
		this.pitch = pitch;
		this.pitchVariation = pitchVariation;
	}

	public void clamp() {
		if (sound == null) sound = "none";
		volume = clamp(volume, 0f, 1f);
		pitch = clamp(pitch, 0.5f, 2f);
		pitchVariation = clamp(pitchVariation, 0f, 0.5f);
	}

	private static float clamp(float v, float min, float max) {
		if (Float.isNaN(v)) return min;
		return Math.max(min, Math.min(max, v));
	}

	public CategorySettings copy() {
		CategorySettings c = new CategorySettings(enabled, sound, volume, pitch, pitchVariation);
		c.keepVanillaSound = keepVanillaSound;
		return c;
	}
}
