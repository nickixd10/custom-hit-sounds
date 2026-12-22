package com.customhitsounds.gui;

import com.customhitsounds.config.CategorySettings;
import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.glass.Canvas;
import com.customhitsounds.glass.GlassScreen;
import com.customhitsounds.glass.Scroll;
import com.customhitsounds.glass.Style;
import com.customhitsounds.sound.SoundLibrary;
import com.customhitsounds.sound.SoundRouter;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** The sounds as cards with a picture. */
final class SoundGrid extends Scroll {
	private static final float GAP = 11, HEADING = 30, CORNER = 14, BUTTON = 26, TOP = 8;

	/** A heading (entry == null) or a sound. */
	private static final class Cell {
		final String heading;
		final SoundLibrary.Entry entry;
		final float x, y;
		float hot;

		Cell(String heading, SoundLibrary.Entry entry, float x, float y) {
			this.heading = heading;
			this.entry = entry;
			this.x = x;
			this.y = y;
		}
	}

	private final ChsConfigScreen owner;
	private final SoundLibrary.Group filter;
	private String query;
	private final int columns;
	private final float cw, ch;
	private final List<Cell> cells = new ArrayList<>();
	private float height;
	private int column;

	SoundGrid(ChsConfigScreen screen, float x, float y, float w, float h, SoundLibrary.Group filter, String query) {
		super(screen, x, y, w, h, "Sounds");
		this.owner = screen;
		this.filter = filter;
		columns = Math.max(4, (int) ((room() + GAP) / (164 + GAP)));
		cw = (room() - GAP * (columns - 1)) / columns;
		ch = cw * 9 / 16;
		fill(query);
	}

	/** Collects the sounds for the group and the search text. */
	void fill(String text) {
		query = text;
		String q = text.trim().toLowerCase(Locale.ROOT);
		cells.clear();
		column = 0;
		height = TOP;
		List<SoundLibrary.Entry> from = new ArrayList<>();
		if (filter != SoundLibrary.Group.GAME) from.addAll(SoundLibrary.all());
		// game sounds are only mixed in when searching: there are more than a thousand
		if (filter == SoundLibrary.Group.GAME || filter == null && !q.isEmpty()) from.addAll(SoundLibrary.gameSounds());
		SoundLibrary.Group group = null;
		boolean exact = false;
		for (SoundLibrary.Entry e : from) {
			if (filter != null && e.group() != filter) continue;
			if (!q.isEmpty() && !matches(e, q)) continue;
			exact |= e.spec().equalsIgnoreCase(q);
			if (e.group() != group) {
				group = e.group();
				if (filter == null) heading(group.label);
			}
			add(e);
		}
		if (q.contains(":") && !exact && SoundRouter.resolve(q) != null) {
			heading("Use this sound id");
			add(SoundLibrary.find(q));
		}
		if (column > 0) height += ch + GAP;
		column = 0;
	}

	private static boolean matches(SoundLibrary.Entry e, String q) {
		String name = e.name().toLowerCase(Locale.ROOT), spec = e.spec().toLowerCase(Locale.ROOT);
		for (String word : q.split(" ")) {
			if (!name.contains(word) && !spec.contains(word) && !e.group().label.toLowerCase(Locale.ROOT).startsWith(word)) return false;
		}
		return true;
	}

	private void heading(String text) {
		if (column > 0) height += ch + GAP;
		column = 0;
		cells.add(new Cell(text, null, 0, height));
		height += HEADING;
	}

	private void add(SoundLibrary.Entry e) {
		cells.add(new Cell(null, e, column * (cw + GAP), height));
		if (++column == columns) {
			column = 0;
			height += ch + GAP;
		}
	}

	@Override
	protected float contentHeight() {
		return height + 8;
	}

	@Override
	protected boolean silent() {
		return true; // it plays the sounds themselves
	}

	private Cell at(float px, float py) {
		if (py < 0) return null;
		for (Cell c : cells) if (c.entry != null && px >= x + c.x && px < x + c.x + cw && py >= y + c.y && py < y + c.y + ch) return c;
		return null;
	}

	private static boolean chosen(List<String> parts, SoundLibrary.Entry e) {
		return parts.stream().anyMatch(e.spec()::equalsIgnoreCase);
	}

	private boolean onPlay(Cell c, float px, float py) {
		return px >= x + c.x + cw - BUTTON - 8 && py >= y + c.y + ch - BUTTON - 8;
	}

	private boolean onMix(Cell c, float px, float py) {
		return px >= x + c.x + cw - BUTTON - 8 && py < y + c.y + BUTTON + 8;
	}

	void revealSelected() {
		List<String> parts = SoundLibrary.split(ChsConfigScreen.settings().sound);
		for (Cell c : cells) {
			if (c.entry == null || !chosen(parts, c.entry)) continue;
			reveal(c.y - HEADING, c.y + ch, true);
			break;
		}
	}

	/** Where the n-th sound is (for the self test): x, y, w, h. */
	float[] box(int n) {
		int i = 0;
		for (Cell c : cells) if (c.entry != null && i++ == n) return new float[]{x + c.x, y + c.y - offset(), cw, ch};
		return null;
	}

	/** The number of the first sound that is completely visible. */
	int firstVisible() {
		int i = 0;
		for (Cell c : cells) {
			if (c.entry == null) continue;
			if (c.y >= offset() && c.x == 0) return i;
			i++;
		}
		return 0;
	}

	String spec(int n) {
		return cells.stream().filter(c -> c.entry != null).skip(n).findFirst().map(c -> c.entry.spec()).orElse(null);
	}

	@Override
	protected void click(float px, float py) {
		Cell c = at(px, py);
		if (c == null) return;
		if (onPlay(c, px, py)) listen(c.entry);
		else if (onMix(c, px, py)) mix(c.entry);
		else pick(c.entry);
	}

	@Override
	protected boolean nudge(int direction) {
		List<Cell> sounds = cells.stream().filter(c -> c.entry != null).toList();
		if (sounds.isEmpty()) return true;
		List<String> parts = SoundLibrary.split(ChsConfigScreen.settings().sound);
		int i = 0;
		while (i < sounds.size() && !chosen(parts, sounds.get(i).entry)) i++;
		Cell next = sounds.get(i == sounds.size() ? 0 : Math.max(0, Math.min(sounds.size() - 1, i + direction)));
		pick(next.entry);
		reveal(next.y, next.y + ch, false);
		return true;
	}

	private static void listen(SoundLibrary.Entry e) {
		CategorySettings c = ChsConfigScreen.settings();
		SoundRouter.preview(new CategorySettings(true, e.spec(), c.volume, c.pitch, 0));
	}

	private void pick(SoundLibrary.Entry e) {
		set(e.spec());
		listen(e);
	}

	/** Adds the sound to the ones that are picked at random, or takes it out. */
	private void mix(SoundLibrary.Entry e) {
		CategorySettings c = ChsConfigScreen.settings();
		if (!c.enabled || e.spec().equals(SoundLibrary.NONE)) {
			pick(e);
			return;
		}
		List<String> parts = SoundLibrary.split(c.sound);
		if (chosen(parts, e)) {
			if (parts.size() == 1) return;
			parts.removeIf(e.spec()::equalsIgnoreCase);
			owner.toast("Took out " + e.name());
		} else {
			parts.remove(SoundLibrary.NONE);
			parts.add(e.spec());
			owner.toast(parts.size() == 1 ? e.name() : parts.size() + " sounds, one is picked at random");
			listen(e);
		}
		set(String.join(",", parts));
	}

	private void set(String sound) {
		CategorySettings c = ChsConfigScreen.settings();
		c.sound = sound;
		c.enabled = true;
		ChsConfig.save();
		owner.changed();
	}

	@Override
	protected void content(Canvas c) {
		if (cells.isEmpty()) {
			String text = !query.isBlank() ? "Nothing found for “" + query.trim() + "”" : "No sounds here yet";
			c.icon(query.isBlank() ? "folder-open" : "search", x + w / 2, y + h / 2 - 26, 30, GlassScreen.FAINT);
			c.center(Canvas.fit(text, 15, true, w - 40), x + w / 2, y + h / 2 + 8, 15, true, GlassScreen.TEXT);
			if (query.isBlank()) c.center("Drop .ogg files in the folder (button at the top) and they show up here.", x + w / 2, y + h / 2 + 30, 12, false, GlassScreen.MUTED);
			return;
		}
		CategorySettings now = ChsConfigScreen.settings();
		List<String> parts = now.enabled ? SoundLibrary.split(now.sound) : List.of();
		float py = contentMouse();
		Cell under = at(mx(), py);
		// the last pass of this loop draws the card under the mouse, on top of the others
		for (Cell cell : cells) {
			float top = y + cell.y - offset();
			if (top > y + h || top + ch + 4 < y) continue;
			if (cell.entry == null) {
				c.text(cell.heading, x + 3, top + 14, 13.5f, true, GlassScreen.TEXT);
				continue;
			}
			cell.hot = screen.approach(cell.hot, cell == under ? 1 : 0, 16);
			card(c, cell, x + cell.x, top - cell.hot * 2, chosen(parts, cell.entry), parts.size(), cell == under ? py : -1);
		}
	}

	private void card(Canvas c, Cell cell, float cx, float cy, boolean on, int mixSize, float py) {
		SoundLibrary.Entry e = cell.entry;
		c.alpha(1);
		if (!c.card(owner.gallery(), Pictures.of(e), cx, cy, cw, ch, CORNER, true)) c.round(Style.TILE, cx, cy, cw, ch, CORNER);
		if (on) c.round(Style.FRAME, cx, cy, cw, ch, CORNER);
		if (cell.hot > 0.01f) {
			c.alpha(cell.hot);
			if (!on) c.round(Style.FRAME_HOT, cx, cy, cw, ch, CORNER);
			c.alpha(1);
		}
		boolean silence = e.spec().equals(SoundLibrary.NONE);
		float room = cw - 24 - (silence ? 0 : cell.hot * BUTTON);
		String name = Canvas.fit(e.name(), 12.5f, true, cw - 24);
		if (room < cw - 24) name = Canvas.fit(e.name(), 12.5f, true, Math.max(room, cw - 24 - BUTTON));
		c.text(name, cx + 12, cy + ch - 15, 12.5f, true, GlassScreen.WHITE, true);
		float bx = cx + cw - BUTTON - 7;
		boolean playing = ChsConfigScreen.playing(e.spec());
		if (playing) {
			float t = (float) Math.min(1, SoundRouter.lastPreview().millis() / ChsConfigScreen.length(e));
			c.round(Style.SCROLL, cx + 12, cy + ch - 6.5f, cw - 24, 3, 1.5f);
			c.round(Style.flat(GlassScreen.WHITE), cx + 12, cy + ch - 6.5f, Math.max(3, (cw - 24) * t), 3, 1.5f);
		}
		boolean overPlay = py >= 0 && onPlay(cell, mx(), py), overMix = py >= 0 && onMix(cell, mx(), py);
		if (!silence && cell.hot > 0.01f) {
			c.alpha(cell.hot);
			c.round(overPlay ? Style.INK_HOT : Style.INK, bx, cy + ch - BUTTON - 7, BUTTON, BUTTON, BUTTON / 2);
			c.icon("volume-2", bx + BUTTON / 2, cy + ch - BUTTON / 2 - 7, 14, GlassScreen.WHITE);
		}
		boolean canRemove = on && mixSize > 1;
		if (on) {
			c.alpha(1);
			boolean minus = overMix && canRemove;
			c.round(minus ? Style.INK_HOT : Style.ON, bx + 1, cy + 8, BUTTON - 2, BUTTON - 2, BUTTON / 2);
			c.icon(minus ? "minus" : "check", bx + BUTTON / 2, cy + 7 + BUTTON / 2, 14, minus ? GlassScreen.WHITE : GlassScreen.DARK);
		} else if (!silence && cell.hot > 0.01f) {
			c.alpha(cell.hot);
			c.round(overMix ? Style.INK_HOT : Style.INK, bx, cy + 7, BUTTON, BUTTON, BUTTON / 2);
			c.icon("plus", bx + BUTTON / 2, cy + 7 + BUTTON / 2, 15, GlassScreen.WHITE);
		}
		c.alpha(1);
		if (overPlay && !silence) screen.tip("Only listen", bx + BUTTON / 2, cy + ch - BUTTON - 7, cy + ch);
		else if (overMix && canRemove) screen.tip("Take out of the mix", bx + BUTTON / 2, cy + 7, cy + 7 + BUTTON);
		else if (overMix && !on && !silence) screen.tip("Add to the mix: one is picked at random", bx + BUTTON / 2, cy + 7, cy + 7 + BUTTON);
	}
}
