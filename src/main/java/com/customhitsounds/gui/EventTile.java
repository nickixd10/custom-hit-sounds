package com.customhitsounds.gui;

import com.customhitsounds.config.CategorySettings;
import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.glass.Canvas;
import com.customhitsounds.glass.Glass;
import com.customhitsounds.glass.GlassScreen;
import com.customhitsounds.glass.Style;
import com.customhitsounds.glass.Toggle;
import com.customhitsounds.sound.HitCategory;
import com.customhitsounds.sound.SoundLibrary;

/** One hit or fall: its name, its sound, and a switch between the custom and the normal sound. */
final class EventTile extends Glass {
	static final float H = 64;
	private static final float SW = 28, SH = 17;
	private final ChsConfigScreen owner;
	private final HitCategory target;
	private float knob, lit;

	EventTile(ChsConfigScreen screen, float x, float y, float w, HitCategory target) {
		super(screen, x, y, w, H, target.shortName);
		this.owner = screen;
		this.target = target;
		this.knob = settings().enabled ? 1 : 0;
		this.lit = ChsConfigScreen.category() == target ? 1 : 0;
	}

	private CategorySettings settings() {
		return ChsConfig.get().category(target);
	}

	static String icon(HitCategory c) {
		return switch (c) {
			case CRIT -> "sparkles";
			case STRONG -> "sword";
			case KNOCKBACK -> "chevrons-right";
			case SWEEP -> "wind";
			case WEAK -> "mouse-pointer-click";
			case NO_DAMAGE -> "shield";
			case PLAYER_HURT -> "heart-crack";
			case SMALL_FALL -> "footprints";
			case BIG_FALL -> "chevrons-down";
		};
	}

	private boolean onSwitch(float px, float py) {
		return px >= x + w - SW - 14 && py < y + SH + 15;
	}

	@Override
	protected void press(float px, float py) {
		if (!onSwitch(px, py)) {
			activate();
			return;
		}
		CategorySettings s = settings();
		s.enabled = !s.enabled;
		ChsConfig.save();
		owner.toast(target.shortName + (s.enabled ? ": " + SoundLibrary.describe(s.sound) : ": normal Minecraft sound"));
		owner.changed();
	}

	@Override
	protected void activate() {
		if (ChsConfigScreen.category() != target) owner.open(target);
	}

	@Override
	protected void draw(Canvas c) {
		CategorySettings s = settings();
		boolean works = s.enabled && ChsConfig.get().enabled;
		lit = screen.approach(lit, ChsConfigScreen.category() == target ? 1 : 0, 16);
		knob = screen.approach(knob, s.enabled ? 1 : 0, 18);
		c.round(Style.TILE, Style.SOFT_HOT, Math.max(hot, keyboard() ? 1 : 0) * 0.7f, x, y, w, h, 15);
		c.alpha(lit);
		c.round(Style.TILE_ON, x, y, w, h, 15);
		c.alpha(1);
		c.icon(icon(target), x + 21, y + 19, 17, works ? Canvas.mix(GlassScreen.LILAC, GlassScreen.WHITE, lit) : GlassScreen.FAINT);
		boolean over = hover() && onSwitch(mx(), my());
		Toggle.paint(c, x + w - SW - 9, y + 10.5f, SW, SH, knob, over ? 1 : 0, ChsConfig.get().enabled ? 1 : 0.5f);
		c.text(Canvas.fit(target.shortName, 12, true, w - 20), x + 12, y + 37, 12, true, works || lit > 0.5f ? GlassScreen.WHITE : GlassScreen.MUTED);
		c.text(Canvas.fit(s.enabled ? SoundLibrary.describe(s.sound) : "Normal", 10.5f, false, w - 20), x + 12, y + 51.5f, 10.5f, false, works ? GlassScreen.MUTED : GlassScreen.FAINT);
		if (over) screen.tip(s.enabled ? "Back to the normal sound" : "Use a custom sound", x + w - SW / 2 - 9, y, y + H);
		else if (hover()) screen.tip(target.when, x + w / 2, y, y + H);
	}
}
