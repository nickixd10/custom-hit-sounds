package com.customhitsounds.sound;

import java.util.List;

/**
 * The vanilla sounds this mod is allowed to replace.
 * <p>
 * Only player attack ("hit"/"crit") sounds and fall sounds are listed here on purpose.
 * Everything else, including the mace smash sounds, is never touched.
 */
public enum HitCategory {
	CRIT("crit", "Critical Hit", Kind.HIT, List.of("entity.player.attack.crit"), List.of()),
	STRONG("strong", "Strong Hit", Kind.HIT, List.of("entity.player.attack.strong"), List.of()),
	KNOCKBACK("knockback", "Sprint / Knockback Hit", Kind.HIT, List.of("entity.player.attack.knockback"), List.of()),
	SWEEP("sweep", "Sweep Attack", Kind.HIT, List.of("entity.player.attack.sweep"), List.of()),
	WEAK("weak", "Weak Hit (spam click)", Kind.HIT, List.of("entity.player.attack.weak"), List.of()),
	NO_DAMAGE("nodamage", "No-Damage Hit", Kind.HIT, List.of("entity.player.attack.nodamage"), List.of()),
	PLAYER_HURT("hurt", "Player Hurt (optional)", Kind.HURT, List.of("entity.player.hurt"), List.of()),
	SMALL_FALL("small_fall", "Small Fall", Kind.FALL,
			List.of("entity.player.small_fall"),
			List.of("entity.generic.small_fall", "entity.hostile.small_fall")),
	BIG_FALL("big_fall", "Big Fall", Kind.FALL,
			List.of("entity.player.big_fall"),
			List.of("entity.generic.big_fall", "entity.hostile.big_fall"));

	public enum Kind { HIT, HURT, FALL }

	public final String id;
	public final String displayName;
	public final Kind kind;
	/** Vanilla sound event paths (namespace minecraft) played for players. */
	public final List<String> playerSounds;
	/** Vanilla sound event paths played for non-player mobs (only used for falls). */
	public final List<String> mobSounds;

	HitCategory(String id, String displayName, Kind kind, List<String> playerSounds, List<String> mobSounds) {
		this.id = id;
		this.displayName = displayName;
		this.kind = kind;
		this.playerSounds = playerSounds;
		this.mobSounds = mobSounds;
	}

	public static HitCategory byId(String id) {
		for (HitCategory c : values()) {
			if (c.id.equalsIgnoreCase(id)) return c;
		}
		return null;
	}
}
