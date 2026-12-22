package com.customhitsounds.gui;

import com.customhitsounds.config.CategorySettings;
import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.glass.Canvas;
import com.customhitsounds.glass.GlassScreen;
import com.customhitsounds.glass.Scroll;
import com.customhitsounds.glass.Style;
import com.customhitsounds.sound.SoundLibrary;
import com.customhitsounds.sound.SoundRouter;
import java.util.List;

/** The sounds that one hit picks from at random, with buttons to listen and to take them out. */
final class MixGrid extends Scroll {
	private static final float GAP = 10, BUTTON = 24, TOP = 6;
	private final ChsConfigScreen owner;
	private final List<SoundLibrary.Entry> sounds;
	private final int columns;
	private final float cw, ch;

	MixGrid(ChsConfigScreen screen, float x, float y, float w, float h) {
		super(screen, x, y, w, h, "Mix");
		this.owner = screen;
		CategorySettings s = ChsConfigScreen.settings();
		sounds = s.enabled ? SoundLibrary.split(s.sound).stream().map(SoundLibrary::find).toList() : List.of(SoundLibrary.find(ChsConfigScreen.vanillaSound()));
		columns = Math.max(3, (int) ((room() + GAP) / (150 + GAP)));
		cw = (room() - GAP * (columns - 1)) / columns;
		ch = cw * 9 / 16;
	}

	@Override
	protected boolean silent() {
		return true;
	}

	@Override
	protected float contentHeight() {
		return TOP * 2 + (sounds.size() + columns - 1) / columns * (ch + GAP);
	}

	private float cardX(int i) {
		return x + i % columns * (cw + GAP);
	}

	/** Without scrolling. */
	private float cardY(int i) {
		return y + TOP + i / columns * (ch + GAP);
	}

	private int at(float px, float py) {
		for (int i = 0; i < sounds.size(); i++) if (py >= 0 && px >= cardX(i) && px < cardX(i) + cw && py >= cardY(i) && py < cardY(i) + ch) return i;
		return -1;
	}

	private boolean onRemove(int i, float px, float py) {
		return sounds.size() > 1 && px >= cardX(i) + cw - BUTTON - 8 && py < cardY(i) + BUTTON + 8;
	}

	@Override
	protected void click(float px, float py) {
		int i = at(px, py);
		if (i < 0) return;
		CategorySettings s = ChsConfigScreen.settings();
		if (!onRemove(i, px, py)) {
			SoundRouter.preview(new CategorySettings(true, sounds.get(i).spec(), s.volume, s.pitch, 0));
			return;
		}
		List<String> parts = SoundLibrary.split(s.sound);
		parts.remove(i);
		s.sound = String.join(",", parts);
		ChsConfig.save();
		owner.toast("Took out " + sounds.get(i).name());
		owner.refresh();
	}

	@Override
	protected void content(Canvas c) {
		float py = contentMouse();
		int under = at(mx(), py);
		for (int i = 0; i < sounds.size(); i++) {
			SoundLibrary.Entry e = sounds.get(i);
			float cx = cardX(i), cy = cardY(i) - offset();
			String picture = ChsConfigScreen.settings().enabled ? Pictures.of(e) : Pictures.MINECRAFT;
			if (!c.card(owner.gallery(), picture, cx, cy, cw, ch, 13, true)) c.round(Style.TILE, cx, cy, cw, ch, 13);
			if (ChsConfigScreen.playing(e.spec())) c.round(Style.FRAME, cx, cy, cw, ch, 13);
			else if (i == under) c.round(Style.FRAME_HOT, cx, cy, cw, ch, 13);
			c.text(Canvas.fit(e.name(), 12, true, cw - 22), cx + 11, cy + ch - 14, 12, true, GlassScreen.WHITE, true);
			if (sounds.size() < 2) continue;
			boolean over = i == under && onRemove(i, mx(), py);
			float bx = cx + cw - BUTTON - 7;
			c.round(over ? Style.INK_HOT : Style.INK, bx, cy + 7, BUTTON, BUTTON, BUTTON / 2);
			c.icon("x", bx + BUTTON / 2, cy + 7 + BUTTON / 2, 13, GlassScreen.WHITE);
			if (over) screen.tip("Take out of the mix", bx + BUTTON / 2, cy + 7, cy + 7 + BUTTON);
		}
	}
}
