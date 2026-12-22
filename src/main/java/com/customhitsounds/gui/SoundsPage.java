package com.customhitsounds.gui;

import com.customhitsounds.config.CategorySettings;
import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.render.Painter;
import com.customhitsounds.sound.SoundLibrary;
import com.customhitsounds.sound.SoundRouter;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.function.IntConsumer;
import java.util.function.IntFunction;
import java.util.function.IntSupplier;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.network.chat.Component;

/** The sound of one hit: what it is now, how it is played, and the list to choose from. */
final class SoundsPage {
	private static final int HEADER = 34;
	private static SoundLibrary.Group filter; // null = all
	private static String query = "";
	private static double scroll;
	private static boolean choosingGroup;
	private static boolean revealSelected = true;
	private static boolean focusSearch;

	private SoundsPage() {}

	/** Next time the page opens, scroll to the sound in use. */
	static void showSelected() {
		revealSelected = true;
		choosingGroup = false;
	}

	static void build(ChsConfigScreen s, int x, int y, int w, int h) {
		CategorySettings c = ChsConfigScreen.settings();

		// the sound in use
		s.add(new FlatButton(x, y, 24, HEADER, Icon.PLAY, "", ChsConfigScreen::play).quiet().on(() -> playing(null)).tip("Listen"));
		s.add(new WaveView(s, x + 26, y, w - 26 - 18, HEADER));
		s.add(FlatButton.icon(x + w - 16, y, 16, Icon.BOTH, "Also play the normal Minecraft sound", () -> {
			c.keepVanillaSound = !c.keepVanillaSound;
			ChsConfig.save();
			s.say(c.keepVanillaSound ? "Both sounds together" : "Only the custom sound");
		}).on(() -> c.keepVanillaSound).enabled(c.enabled));
		s.add(FlatButton.icon(x + w - 16, y + HEADER - 16, 16, Icon.RESET, "Back to the default sound and volume", () -> {
			ChsConfig.get().categories.put(ChsConfigScreen.category().id, ChsConfig.defaultFor(ChsConfigScreen.category()));
			ChsConfig.save();
			showSelected();
			s.refresh();
		}));

		int cy = y + HEADER + 4;
		slider(s, x, cy, w, "Volume", 0, 100, () -> Math.round(c.volume * 100), v -> v + "%", v -> c.volume = v / 100f, null);
		slider(s, x, cy + 13, w, "Pitch", 50, 200, () -> Math.round(c.pitch * 100), v -> v + "%", v -> c.pitch = v / 100f, null);
		slider(s, x, cy + 26, w, "Vary", 0, 50, () -> Math.round(c.pitchVariation * 100), v -> v == 0 ? "off" : "±" + v + "%", v -> c.pitchVariation = v / 100f,
			"Makes every hit a little higher or lower, so it gets less boring.");

		// search and groups
		cy += 42;
		int gw = w >= 220 ? 92 : 74, sw = w - gw - 2;
		int count = SoundLibrary.all().size();
		EditBox search = s.field(x, cy, sw, 11, "Search", query);
		search.setHint(Component.literal(sw > 110 ? "Search " + count + " sounds" : count + " sounds").withStyle(st -> st.withColor(Theme.FAINT & 0xFFFFFF)));
		s.add(new SearchIcon(x + 1, cy + 1, () -> search.setValue("")));
		s.add(new GroupButton(x + w - gw, cy, gw, () -> {
			choosingGroup = !choosingGroup;
			s.refresh();
		}));

		int top = cy + 17, bottom = y + h;
		SoundList list = null;
		if (choosingGroup) groups(s, x, top, w, bottom - top);
		else {
			list = s.add(new SoundList(s, x, top, w, bottom - top));
			list.restoreScroll(scroll);
			if (revealSelected) list.revealSelected();
			revealSelected = false;
		}
		SoundList shown = list;
		search.setResponder(text -> {
			if (text.equals(query)) return;
			query = text;
			scroll = 0;
			if (shown != null) {
				shown.fill();
				shown.restoreScroll(0);
			} else {
				choosingGroup = false;
				focusSearch = true;
				s.refresh();
			}
		});
		if (focusSearch) {
			focusSearch = false;
			s.focus(search);
		}
	}

	private static void slider(ChsConfigScreen s, int x, int y, int w, String label, int min, int max, IntSupplier value, IntFunction<String> format, IntConsumer setter, String tip) {
		SliderRow row = new SliderRow(x, y, w, label, 40, 32, min, max, value, format, v -> {
			setter.accept(v);
			s.previewSoon();
		});
		if (tip != null) row.tip(tip);
		row.active = ChsConfigScreen.settings().enabled;
		s.add(row);
	}

	/** The buttons of all groups, in place of the list. */
	private static void groups(ChsConfigScreen s, int x, int y, int w, int h) {
		Map<SoundLibrary.Group, Integer> counts = new EnumMap<>(SoundLibrary.Group.class);
		for (SoundLibrary.Entry e : SoundLibrary.all()) counts.merge(e.group(), 1, Integer::sum);
		counts.put(SoundLibrary.Group.GAME, SoundLibrary.gameSounds().size());
		int all = counts.values().stream().mapToInt(Integer::intValue).sum() - counts.get(SoundLibrary.Group.GAME);
		SoundLibrary.Group[] groups = SoundLibrary.Group.values();
		int cells = groups.length + 1, columns = 2, rows = (cells + columns - 1) / columns;
		int rh = Math.min(20, h / rows);
		for (int i = 0; i < cells; i++) {
			SoundLibrary.Group g = i == 0 ? null : groups[i - 1];
			// fill the columns from top to bottom, like a list
			int cx = x + i / rows * (w + 2) / columns, cy = y + i % rows * rh;
			s.add(new GroupTile(s, cx, cy, (w + 2) / columns - 2, rh - 1, g, g == null ? all : counts.getOrDefault(g, 0)));
		}
	}

	// ------------------------------------------------------------------ waveforms

	/** Is this sound (null = any) being played as a preview? */
	private static boolean playing(String spec) {
		SoundRouter.Preview p = SoundRouter.lastPreview();
		if (p.spec().isEmpty() || spec != null && !spec.equalsIgnoreCase(p.spec())) return false;
		return p.millis() < length(SoundLibrary.find(p.spec()));
	}

	private static int length(SoundLibrary.Entry e) {
		return e.millis() > 0 ? e.millis() : e.spec().equals(SoundLibrary.NONE) ? 0 : 500;
	}

	/**
	 * The loudness of a sound as bars around a center line. Bars that have been played light up.
	 * Sounds without a known shape get a dotted line.
	 */
	private static void wave(Painter p, SoundLibrary.Entry e, int x, int y, int w, int h, int color, int playedColor) {
		boolean playing = playing(e.spec());
		double done = playing ? SoundRouter.lastPreview().millis() / length(e) : 0;
		int step = Math.max(1, w / 32), bar = step > 2 ? step - 1 : step, mid = y + h / 2;
		if (step == 1 && w >= 48) {
			// between one and two pixels per bar: skip some instead of squeezing them
			step = 2;
			bar = 1;
		}
		int bars = Math.min(32, w / step);
		for (int i = 0; i < bars; i++) {
			int bx = x + i * step;
			int c = playing && i < done * bars ? playedColor : color;
			if (e.wave().isEmpty()) {
				if (i % 2 == 0) p.fill(bx, mid, bx + bar, mid + 1, c);
				continue;
			}
			int v = e.wave().charAt(i * e.wave().length() / bars) - '0';
			int half = Math.round(v * (h - 1) / 18f);
			p.fill(bx, mid - half, bx + bar, mid + half + 1, c);
		}
	}

	/** Name and waveform of the sound in use. */
	private static final class WaveView extends CanvasButton {
		private final ChsConfigScreen screen;

		WaveView(ChsConfigScreen screen, int x, int y, int w, int h) {
			super(x, y, w, h, Component.literal("Current sound"));
			this.screen = screen;
		}

		@Override
		protected boolean silent() {
			return true;
		}

		@Override
		protected void activate() {
			ChsConfigScreen.play();
		}

		@Override
		protected void paint(Painter p, int mouseX, int mouseY) {
			CategorySettings c = ChsConfigScreen.settings();
			int x = getX(), y = getY(), w = getWidth(), h = getHeight();
			Theme.well(p, x, y, w, h);
			List<String> parts = SoundLibrary.split(c.enabled ? c.sound : ChsConfigScreen.vanillaSound());
			String last = SoundRouter.lastPreview().spec();
			SoundLibrary.Entry e = SoundLibrary.find(parts.stream().anyMatch(last::equalsIgnoreCase) ? last : parts.get(0));
			String name = !c.enabled ? "Normal Minecraft sound" : parts.size() > 1 ? "Mix of " + parts.size() + " sounds" : e.name();
			p.text(Theme.fit(p, name, w - 10), x + 5, y + 4, c.enabled ? 0xFFFFFFFF : Theme.MUTED);
			int step = (w - 10) / 32;
			wave(p, e, x + 5 + (w - 10 - step * 32) / 2, y + 14, step * 32, h - 17, c.enabled ? Theme.AMETHYST : Theme.FAINT, Theme.BLUSH);
			if (isHovered()) {
				String text = parts.size() > 1 ? SoundLibrary.describe(c.sound) : e.millis() > 0 ? e.name() + ", " + String.format(Locale.ROOT, "%.2f seconds", e.millis() / 1000.0) : e.name();
				screen.hint(text);
			}
			Theme.focus(p, this);
		}
	}

	// ------------------------------------------------------------------ search row

	/** A magnifying glass, or a cross that empties the search field. */
	private static final class SearchIcon extends CanvasButton {
		private final Runnable clear;

		SearchIcon(int x, int y, Runnable clear) {
			super(x, y, 13, 12, Component.literal("Clear search"));
			this.clear = clear;
		}

		@Override
		protected boolean silent() {
			return query.isEmpty();
		}

		@Override
		protected void activate() {
			clear.run();
		}

		@Override
		protected void paint(Painter p, int mouseX, int mouseY) {
			(query.isEmpty() ? Icon.SEARCH : Icon.CLOSE).center(p, getX(), getY(), 14, 12, isHovered() && !query.isEmpty() ? 0xFFFFFFFF : Theme.MUTED);
			Theme.focus(p, this);
		}
	}

	private static final class GroupButton extends CanvasButton {
		private final Runnable action;

		GroupButton(int x, int y, int w, Runnable action) {
			super(x, y, w, 14, Component.literal("Group"));
			this.action = action;
		}

		@Override
		protected void activate() {
			action.run();
		}

		@Override
		protected void paint(Painter p, int mouseX, int mouseY) {
			int x = getX(), y = getY(), w = getWidth();
			Theme.button(p, x, y, w, 14, choosingGroup ? Theme.Look.ON : isHovered() ? Theme.Look.HOVER : Theme.Look.NORMAL);
			p.text(Theme.fit(p, filter == null ? "All sounds" : filter.label, w - 18), x + 5, y + 3, Theme.TEXT);
			Icon.DOWN.draw(p, x + w - 10, y + 5, choosingGroup ? 0xFFFFFFFF : Theme.AMETHYST_HI);
			Theme.focus(p, this);
		}
	}

	private static final class GroupTile extends CanvasButton {
		private final ChsConfigScreen screen;
		private final SoundLibrary.Group group;
		private final int count;

		GroupTile(ChsConfigScreen screen, int x, int y, int w, int h, SoundLibrary.Group group, int count) {
			super(x, y, w, h, Component.literal(group == null ? "All sounds" : group.label));
			this.screen = screen;
			this.group = group;
			this.count = count;
		}

		@Override
		protected void activate() {
			filter = group;
			scroll = 0;
			choosingGroup = false;
			revealSelected = group == null;
			screen.refresh();
		}

		@Override
		protected void paint(Painter p, int mouseX, int mouseY) {
			int x = getX(), y = getY(), w = getWidth(), h = getHeight();
			boolean on = filter == group, hot = isHovered();
			p.fill(x, y, x + w, y + h, on ? Theme.AMETHYST_LO : hot ? Theme.RAISED : Theme.TILE);
			p.fill(x, y, x + 2, y + h, on ? Theme.AMETHYST_HI : hot ? Theme.AMETHYST : Theme.BODY_HI);
			int ty = y + (h - 7) / 2;
			String n = String.valueOf(count), name = group == null ? "All sounds" : group.label;
			int nw = p.textWidth(n);
			if (p.textWidth(name) + nw + 12 <= w) p.text(n, x + w - nw - 3, ty, on ? Theme.BLUSH : Theme.FAINT, false);
			p.text(Theme.fit(p, name, w - 8), x + 7, ty, on || hot ? 0xFFFFFFFF : Theme.TEXT);
			Theme.focus(p, this);
		}
	}

	// ------------------------------------------------------------------ the list

	private static final class SoundList extends ScrollPane {
		private static final int ROW = 16, HEADING = 15, SIDE = 17;

		/** A heading (entry == null) or a sound. */
		private record Line(String heading, SoundLibrary.Entry entry, int top) {
			int height() {
				return entry == null ? HEADING : ROW;
			}
		}

		private final ChsConfigScreen screen;
		private final List<Line> lines = new ArrayList<>();
		private int contentHeight;

		SoundList(ChsConfigScreen screen, int x, int y, int w, int h) {
			super(x, y, w, h, "Sounds");
			this.screen = screen;
			fill();
		}

		/** Collects the sounds for the group and the search text. */
		void fill() {
			String q = query.trim().toLowerCase(Locale.ROOT);
			lines.clear();
			contentHeight = 0;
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
					if (filter == null) add(group.label, null);
				}
				add(null, e);
			}
			if (q.contains(":") && !exact && SoundRouter.resolve(q) != null) {
				add("Use this sound id", null);
				add(null, SoundLibrary.find(q));
			}
		}

		private static boolean matches(SoundLibrary.Entry e, String q) {
			String name = e.name().toLowerCase(Locale.ROOT), spec = e.spec().toLowerCase(Locale.ROOT);
			for (String word : q.split(" ")) {
				if (!name.contains(word) && !spec.contains(word) && !e.group().label.toLowerCase(Locale.ROOT).startsWith(word)) return false;
			}
			return true;
		}

		private void add(String heading, SoundLibrary.Entry entry) {
			Line l = new Line(heading, entry, contentHeight);
			lines.add(l);
			contentHeight += l.height();
		}

		@Override
		protected int contentHeight() {
			return contentHeight + 1;
		}

		@Override
		protected boolean silent() {
			return true; // it plays the sounds themselves
		}

		@Override
		protected int wheelStep() {
			return ROW * 2;
		}

		private Line at(double y) {
			for (Line l : lines) if (y >= l.top() && y < l.top() + l.height()) return l;
			return null;
		}

		private static boolean chosen(List<String> parts, SoundLibrary.Entry e) {
			return parts.stream().anyMatch(e.spec()::equalsIgnoreCase);
		}

		void revealSelected() {
			List<String> parts = SoundLibrary.split(ChsConfigScreen.settings().sound);
			for (Line l : lines) {
				if (l.entry() != null && chosen(parts, l.entry())) {
					reveal(Math.max(0, l.top() - HEADING), l.top() + ROW * 3);
					break;
				}
			}
			scroll = scrollPosition();
		}

		@Override
		protected void clickContent(double x, double y) {
			Line l = at(y);
			if (l == null || l.entry() == null) return;
			if (x < SIDE) listen(l.entry());
			else if (x >= innerWidth() - SIDE) mix(l.entry());
			else pick(l.entry());
		}

		@Override
		protected boolean nudge(int direction) {
			List<SoundLibrary.Entry> entries = lines.stream().map(Line::entry).filter(e -> e != null).toList();
			if (entries.isEmpty()) return true;
			List<String> parts = SoundLibrary.split(ChsConfigScreen.settings().sound);
			int i = 0;
			while (i < entries.size() && !chosen(parts, entries.get(i))) i++;
			pick(entries.get(i == entries.size() ? 0 : Math.max(0, Math.min(entries.size() - 1, i + direction))));
			revealSelected();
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
				screen.say("Took out " + e.name());
			} else {
				parts.remove(SoundLibrary.NONE);
				parts.add(e.spec());
				screen.say(parts.size() == 1 ? e.name() : parts.size() + " sounds, picked at random");
				listen(e);
			}
			set(String.join(",", parts));
		}

		private void set(String sound) {
			CategorySettings c = ChsConfigScreen.settings();
			boolean wasOff = !c.enabled;
			c.sound = sound;
			c.enabled = true;
			ChsConfig.save();
			scroll = scrollPosition();
			if (wasOff) screen.refresh(); // the sliders work again
		}

		@Override
		protected void paintContent(Painter p, int x, int y, int w, int mouseX, int mouseY) {
			scroll = scrollPosition();
			if (lines.isEmpty()) {
				String text = !query.isBlank() ? "Nothing found for \"" + query.trim() + "\"."
					: "No sounds here yet. Drop .ogg files in the folder (button at the bottom left) and they show up here.";
				int ty = y + 10;
				for (String line : Theme.wrap(p, text, w - 16)) {
					p.text(line, x + 8, ty, Theme.MUTED, false);
					ty += 11;
				}
				return;
			}
			CategorySettings c = ChsConfigScreen.settings();
			List<String> parts = c.enabled ? SoundLibrary.split(c.sound) : List.of();
			int ww = w >= 220 ? 63 : 47;
			for (Line l : lines) {
				int ty = y + l.top();
				if (ty > getY() + getHeight()) break;
				if (ty + l.height() < getY()) continue;
				if (l.entry() == null) {
					Theme.heading(p, l.heading(), x + 5, ty + 5, w - 9);
					continue;
				}
				SoundLibrary.Entry e = l.entry();
				boolean on = chosen(parts, e), hot = mouseX >= x && mouseX < x + w && mouseY >= ty && mouseY < ty + ROW;
				boolean onPlay = hot && mouseX < x + SIDE, onAdd = hot && mouseX >= x + w - SIDE;
				p.fill(x, ty, x + w, ty + ROW - 1, on ? Theme.AMETHYST_LO : hot ? Theme.RAISED : Theme.TILE);
				if (on) p.fill(x, ty, x + 2, ty + ROW - 1, Theme.AMETHYST_HI);
				boolean playing = playing(e.spec());
				(playing ? Icon.STOP : Icon.PLAY).center(p, x + 3, ty, 13, ROW - 1, playing || onPlay ? 0xFFFFFFFF : on ? Theme.BLUSH : Theme.AMETHYST);
				boolean silence = e.spec().equals(SoundLibrary.NONE);
				boolean raw = e.group() == SoundLibrary.Group.GAME; // these have no waveform: use the room for the long names
				int right = x + w - SIDE - (raw || silence ? 0 : ww + 4);
				p.text(Theme.fit(p, e.name(), right - x - SIDE - 2), x + SIDE + 1, ty + 4, on || hot ? 0xFFFFFFFF : Theme.TEXT);
				if (!raw && !silence) wave(p, e, x + w - SIDE - ww, ty + 2, ww, ROW - 5, on ? Theme.AMETHYST_HI : hot ? Theme.HOVER_HI : Theme.BODY_HI, 0xFFFFFFFF);
				if (on) Icon.CHECK.center(p, x + w - SIDE, ty, SIDE, ROW - 1, onAdd && parts.size() > 1 ? 0xFFFFFFFF : Theme.BLUSH);
				else if (hot && !silence) Icon.PLUS.center(p, x + w - SIDE, ty, SIDE, ROW - 1, onAdd ? 0xFFFFFFFF : Theme.MUTED);
				if (onPlay) screen.hint("Listen");
				else if (onAdd && on && parts.size() > 1) screen.hint("Take out of the mix");
				else if (onAdd && !on && !silence) screen.hint("Add to the mix: one is picked at random");
			}
		}
	}
}
