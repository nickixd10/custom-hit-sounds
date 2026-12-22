package com.customhitsounds.sound;

import java.util.List;

/**
 * The vanilla sounds this mod is allowed to replace.
 * <p>
 * Only player attack ("hit"/"crit") sounds and fall sounds are listed here on purpose.
 * Everything else, including the mace smash sounds, is never touched.
 */
public enum HitCategory {
	CRIT("crit", "Critical Hit", "Critical hit", "You hit something while you are falling.", Kind.HIT, List.of("entity.player.attack.crit"), List.of()),
	STRONG("strong", "Strong Hit", "Strong hit", "A normal hit with a full attack bar.", Kind.HIT, List.of("entity.player.attack.strong"), List.of()),
	KNOCKBACK("knockback", "Sprint / Knockback Hit", "Sprint hit", "You hit something while you are sprinting.", Kind.HIT, List.of("entity.player.attack.knockback"), List.of()),
	SWEEP("sweep", "Sweep Attack", "Sweep", "A sword hit that also reaches the mobs around.", Kind.HIT, List.of("entity.player.attack.sweep"), List.of()),
	WEAK("weak", "Weak Hit (spam click)", "Weak hit", "A hit before the attack bar is full (spam clicking).", Kind.HIT, List.of("entity.player.attack.weak"), List.of()),
	NO_DAMAGE("nodamage", "No-Damage Hit", "No damage", "A hit that does nothing.", Kind.HIT, List.of("entity.player.attack.nodamage"), List.of()),
	PLAYER_HURT("hurt", "Player Hurt (optional)", "Player hurt", "A player takes damage.", Kind.HURT, List.of("entity.player.hurt"), List.of()),
	SMALL_FALL("small_fall", "Small Fall", "Small fall", "Landing after a short fall.", Kind.FALL,
			List.of("entity.player.small_fall"),
			List.of("entity.generic.small_fall", "entity.hostile.small_fall")),
	BIG_FALL("big_fall", "Big Fall", "Big fall", "Landing after a deep fall.", Kind.FALL,
			List.of("entity.player.big_fall"),
			List.of("entity.generic.big_fall", "entity.hostile.big_fall"));

	public enum Kind { HIT, HURT, FALL }

	public final String id;
	public final String displayName;
	/** Name in the settings screen, where there is less room. */
	public final String shortName;
	/** When the sound is heard. */
	public final String when;
	public final Kind kind;
	/** Vanilla sound event paths (namespace minecraft) played for players. */
	public final List<String> playerSounds;
	/** Vanilla sound event paths played for non-player mobs (only used for falls). */
	public final List<String> mobSounds;

	HitCategory(String id, String displayName, String shortName, String when, Kind kind, List<String> playerSounds, List<String> mobSounds) {
		this.id = id;
		this.displayName = displayName;
		this.shortName = shortName;
		this.when = when;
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
