package com.customhitsounds.gui;

import com.customhitsounds.compat.Compat;
import com.customhitsounds.config.CategorySettings;
import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.glass.Canvas;
import com.customhitsounds.glass.Drawing;
import com.customhitsounds.glass.Field;
import com.customhitsounds.glass.Gallery;
import com.customhitsounds.glass.Glass;
import com.customhitsounds.glass.GlassScreen;
import com.customhitsounds.glass.Pill;
import com.customhitsounds.glass.Segments;
import com.customhitsounds.glass.Slider;
import com.customhitsounds.glass.Style;
import com.customhitsounds.glass.Toggle;
import com.customhitsounds.sound.HitCategory;
import com.customhitsounds.sound.SoundLibrary;
import com.customhitsounds.sound.SoundRouter;
import com.customhitsounds.sound.UserSounds;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.function.Consumer;
import java.util.function.IntConsumer;
import java.util.function.IntFunction;
import java.util.function.IntSupplier;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/**
 * The settings screen. At the top the sound of the selected hit with its picture, below on a sheet
 * of glass the hits and falls with the sounds to choose from, the fine tuning, or the options.
 */
public class ChsConfigScreen extends GlassScreen {
	private static final int SOUNDS = 0, ADJUST = 1, OPTIONS = 2;
	private static final List<String> TABS = List.of("Sounds", "Adjust", "Options");
	private static final float SIDE = 20, INSET = 24;

	// remembered while the game runs
	private static HitCategory selected = HitCategory.CRIT;
	private static int tab;
	private static SoundLibrary.Group filter; // null = all
	private static String query = "";
	private static float scroll;
	private static boolean reveal = true;
	private static final float[] TAB_PILL = new float[2], GROUP_PILL = new float[2];

	private final Screen parent;
	private SoundGrid grid;
	private int previewIn = -1;
	private int ticks;

	public ChsConfigScreen(Screen parent) {
		super(Component.literal("Custom Hit Sounds"));
		this.parent = parent;
	}

	/** Opens the screen on one of the hits, or on the options (null). */
	public static ChsConfigScreen on(Screen parent, HitCategory category) {
		if (category != null) selected = category;
		tab = category == null ? OPTIONS : SOUNDS;
		reveal = true;
		return new ChsConfigScreen(parent);
	}

	static HitCategory category() {
		return selected;
	}

	static CategorySettings settings() {
		return ChsConfig.get().category(selected);
	}

	Gallery gallery() {
		return gallery;
	}

	// ------------------------------------------------------------------ the sound at the top

	/** The sound that is shown: the selected one, or the one of a mix that was played last. */
	private static SoundLibrary.Entry current() {
		CategorySettings c = settings();
		List<String> parts = SoundLibrary.split(c.enabled ? c.sound : vanillaSound());
		String last = SoundRouter.lastPreview().spec();
		return SoundLibrary.find(parts.stream().anyMatch(last::equalsIgnoreCase) ? last : parts.get(0));
	}

	@Override
	protected String photo() {
		return tab == OPTIONS ? "file3" : settings().enabled ? Pictures.of(current()) : Pictures.MINECRAFT;
	}

	@Override
	protected float heroHeight() {
		return Math.max(224, Math.min(350, high * 0.4f));
	}

	private void hero(Canvas c) {
		CategorySettings s = settings();
		float x = SIDE + INSET, mid = heroMiddle();
		String label, title, note;
		if (tab == OPTIONS) {
			label = "Custom Hit Sounds";
			title = "Options";
			note = "For all hits and falls together";
		} else {
			SoundLibrary.Entry e = current();
			int parts = SoundLibrary.split(s.sound).size();
			label = selected.displayName.replace(" (optional)", "").replace(" (spam click)", "");
			title = s.enabled ? e.name() : "Normal sound";
			note = !s.enabled ? "The one of Minecraft. Choose a card to change it." : parts > 1 ? "One of " + parts + " sounds, picked at random every time"
				: e.spec().equals(SoundLibrary.NONE) ? "This hit makes no sound at all" : length(e) > 0 && e.millis() > 0 ? e.group().label + "  •  " + String.format(Locale.ROOT, "%.2f seconds", e.millis() / 1000.0) : e.group().label;
		}
		c.round(Style.LIT, x + 1, mid - 66, 8, 8, 4);
		c.text(label, x + 17, mid - 62, 13, true, TEXT, true);
		float room = wide * 0.52f, size = Math.min(46, 46 * room / Math.max(1, Canvas.width(title, 46, true)));
		if (size < 24) title = Canvas.fit(title, size = 24, true, room);
		c.text(title, x - 1, mid - 27, size, true, WHITE, true);
		c.text(Canvas.fit(note, 13.5f, false, room), x, mid + 9, 13.5f, false, TEXT, true);
	}

	private float heroMiddle() {
		return 58 + (heroHeight() - 58) / 2 - 7;
	}

	// ------------------------------------------------------------------ building

	@Override
	protected void build() {
		grid = null;
		top();
		float px = SIDE, py = heroHeight(), pw = wide - SIDE * 2, ph = high - py - 18;
		plate(px, py, pw, ph, 26, TINT, 17);
		hero();
		float x = px + INSET, y = py + 18, w = pw - INSET * 2, bottom = py + ph;
		if (tab == OPTIONS) {
			options(x, y, w, bottom - 18);
			return;
		}
		HitCategory[] all = HitCategory.values();
		float gap = 8, tw = (w - gap * (all.length - 1)) / all.length;
		for (HitCategory c : all) add(new EventTile(this, x + c.ordinal() * (tw + gap), y, tw, c));
		y += EventTile.H + 14;
		if (tab == SOUNDS) sounds(x, y, w, bottom);
		else adjust(x, y + 2, w, bottom - 18);
	}

	private void top() {
		float y = 16, h = 40, right = wide - SIDE;
		add(new Drawing(this, SIDE, y, 220, h, c -> {
			c.card(gallery, "@icon", SIDE, y + 1, 38, 38, 12, false);
			c.text("Custom Hit Sounds", SIDE + 49, y + h / 2, 17, true, WHITE, true);
		}));
		float tw = Segments.widthOf(TABS, 13.5f, 24), tx = (wide - tw) / 2;
		plate(tx, y, tw, h, h / 2, TINT_LIGHT, 9);
		add(new Segments(this, tx, y, tw, h, "Pages", TABS, 13.5f, 24, TAB_PILL, () -> tab, i -> {
			tab = i;
			refresh();
		}));
		plate(right - h, y, h, h, h / 2, TINT_LIGHT, 9);
		add(Pill.icon(this, right - h, y, h, Pill.Kind.PLATE, "x", "Save and close", this::onClose));
		plate(right - h * 2 - 8, y, h, h, h / 2, TINT_LIGHT, 9);
		add(Pill.icon(this, right - h * 2 - 8, y, h, Pill.Kind.PLATE, "folder-open", "Open the folder for your own .ogg files", () -> Compat.openFolder(UserSounds.folder())));
		float pw = 136, px = right - h * 2 - 16 - pw;
		plate(px, y, pw, h, h / 2, TINT_LIGHT, 9);
		add(new PowerSwitch(px, y, pw, h));
	}

	private void hero() {
		add(new Drawing(this, 0, 58, wide * 0.6f, heroHeight() - 58, this::hero));
		float x = SIDE + INSET, y = heroMiddle() + 30, h = 40;
		if (tab == OPTIONS) {
			add(Pill.text(this, x, y, 190, h, Pill.Kind.PRIMARY, "folder-open", "Open sounds folder", () -> Compat.openFolder(UserSounds.folder())));
			return;
		}
		add(new Pill(this, x, y, 112, h, Pill.Kind.PRIMARY, "Play", () -> playing(null) ? "volume-2" : "play", () -> "Play", ChsConfigScreen::play).quiet());
		plate(x + 122, y, 236, h, h / 2, TINT_LIGHT, 9);
		add(new Wave(x + 122, y, 236, h));
	}

	private void sounds(float x, float y, float w, float bottom) {
		float h = 34, sw = 214, gw = w - sw - 12;
		SoundLibrary.Group[] groups = SoundLibrary.Group.values();
		List<String> labels = new ArrayList<>();
		labels.add("All");
		for (SoundLibrary.Group g : groups) labels.add(g == SoundLibrary.Group.GAME ? "Game" : g.label);
		float need = Segments.widthOf(labels, 12, 12);
		float use = Math.min(gw, need);
		add(new Drawing(this, x, y, use, h, c -> c.round(Style.SOFT, x, y, use, h, h / 2)));
		add(new Segments(this, x, y, use, h, "Groups", labels, 12, 12, GROUP_PILL, () -> filter == null ? 0 : filter.ordinal() + 1, i -> {
			filter = i == 0 ? null : groups[i - 1];
			scroll = 0;
			reveal = i == 0;
			refresh();
		}));
		SoundGrid g = new SoundGrid(this, x, y + h + 5, w, bottom - y - h - 6, filter, query);
		add(new Field(this, x + w - sw, y, sw, h, "search", "Search", "Search " + SoundLibrary.all().size() + " sounds", query, text -> {
			if (text.equals(query)) return;
			query = text;
			g.fill(text);
			g.scrollTo(0, true);
		}));
		grid = add(g);
		if (reveal) g.revealSelected();
		else g.scrollTo(scroll, true);
		reveal = false;
	}

	private void adjust(float x, float y, float w, float bottom) {
		CategorySettings c = settings();
		float gap = 34, cw = (w - gap) / 2, h = 37, room = bottom - y;
		float step = Math.min(56, (room - 54 - h) / 2 > 0 ? (room - 54 - h - 10) / 2 : 40);
		slider(x, y, cw, h, "Volume", 0, 100, () -> Math.round(c.volume * 100), v -> v + "%", v -> c.volume = v / 100f);
		slider(x, y + step, cw, h, "Pitch", 50, 200, () -> Math.round(c.pitch * 100), v -> v + "%", v -> c.pitch = v / 100f);
		slider(x, y + step * 2, cw, h, "Vary the pitch", 0, 50, () -> Math.round(c.pitchVariation * 100), v -> v == 0 ? "Off" : "±" + v + "%", v -> c.pitchVariation = v / 100f)
			.tip("Makes every hit a little higher or lower, so it gets less boring.");
		add(new Toggle(this, x, Math.min(bottom - 54, y + step * 2 + h + 16), cw, 54, "layers", "Also play Minecraft's own sound", "Both sounds together", () -> c.keepVanillaSound, v -> {
			c.keepVanillaSound = v;
			ChsConfig.save();
			toast(v ? "Both sounds together" : "Only the custom sound");
		}).works(() -> c.enabled));

		float rx = x + cw + gap;
		int parts = SoundLibrary.split(c.sound).size();
		add(new Drawing(this, rx, y, cw, 30, d -> {
			d.text(!settings().enabled ? "Minecraft's own sound plays now" : parts > 1 ? parts + " sounds, one is picked at random" : "One sound", rx, y + 15, 14, true, TEXT);
		}));
		add(Pill.text(this, rx + cw - 88, y, 88, 30, Pill.Kind.SOFT, "rotate-ccw", "Reset", () -> {
			ChsConfig.get().categories.put(selected.id, ChsConfig.defaultFor(selected));
			ChsConfig.save();
			refresh();
		}).tip("Back to the default sound and volume"));
		add(new MixGrid(this, rx, y + 36, cw, bottom + 17 - y - 36));
	}

	private Slider slider(float x, float y, float w, float h, String label, int min, int max, IntSupplier value, IntFunction<String> format, IntConsumer setter) {
		return add(new Slider(this, x, y, w, h, label, min, max, value, format, v -> {
			setter.accept(v);
			previewIn = 5;
		}).works(() -> settings().enabled));
	}

	private void options(float x, float y, float w, float bottom) {
		ChsConfig c = ChsConfig.get();
		float gap = 10, cw = (w - gap) / 2, h = Math.min(84, (bottom - y - gap * 2) / 3);
		option(x, y, cw, h, "gavel", "Leave mace hits alone", "A mace smash keeps its own sound", c.ignoreMaceHits, v -> c.ignoreMaceHits = v);
		option(x + cw + gap, y, cw, h, "user", "Only my hits", "Hits of other players sound normal", c.onlyMyHits, v -> c.onlyMyHits = v);
		option(x, y + h + gap, cw, h, "footprints", "Only my falls", "Others land with a normal sound", c.onlyMyFalls, v -> c.onlyMyFalls = v);
		option(x + cw + gap, y + h + gap, cw, h, "ghost", "Mobs that fall", "Change their fall sounds too, not only those of players", c.replaceMobFalls, v -> c.replaceMobFalls = v);
		option(x, y + (h + gap) * 2, cw, h, "volume-2", "Always loud", "Hits far away sound as if they were right next to you", c.playAtMyPosition, v -> c.playAtMyPosition = v);
		int files = UserSounds.names().size();
		float ox = x + cw + gap, oy = y + (h + gap) * 2;
		add(new Drawing(this, ox, oy, cw, h, d -> {
			d.round(Style.TILE, ox, oy, cw, h, 16);
			d.icon("music", ox + 28, oy + h / 2, 19, LILAC);
			d.text("Your own sounds", ox + 52, oy + h / 2 - 8.5f, 13.5f, true, TEXT);
			d.text(Canvas.fit(files == 0 ? "Drop .ogg files in the folder" : files == 1 ? "1 file in the folder" : files + " files in the folder", 11.5f, false, cw - 190), ox + 52, oy + h / 2 + 9, 11.5f, false, MUTED);
		}));
		add(Pill.text(this, ox + cw - 128, oy + h / 2 - 16, 112, 32, Pill.Kind.SOFT, "folder-open", "Open folder", () -> Compat.openFolder(UserSounds.folder())));
	}

	private void option(float x, float y, float w, float h, String icon, String label, String note, boolean value, Consumer<Boolean> setter) {
		boolean[] state = {value};
		add(new Toggle(this, x, y, w, h, icon, label, note, () -> state[0], v -> {
			state[0] = v;
			setter.accept(v);
			ChsConfig.save();
		}));
	}

	// ------------------------------------------------------------------ used by the widgets

	void open(HitCategory category) {
		selected = category;
		reveal = true;
		refresh();
	}

	/** The sound or the switch of the selected hit changed. */
	void changed() {
		if (tab == ADJUST) refresh();
	}

	/** Plays what this hit sounds like now: the custom sound, or the one of Minecraft. */
	static void play() {
		CategorySettings s = settings();
		SoundRouter.preview(s.enabled ? s : new CategorySettings(true, vanillaSound(), 1, 1, 0));
	}

	static String vanillaSound() {
		return "minecraft:" + selected.playerSounds.get(0);
	}

	/** Is this sound (null = any) being played as a preview? */
	static boolean playing(String spec) {
		SoundRouter.Preview p = SoundRouter.lastPreview();
		if (p.spec().isEmpty() || spec != null && !spec.equalsIgnoreCase(p.spec())) return false;
		return p.millis() < length(SoundLibrary.find(p.spec()));
	}

	static int length(SoundLibrary.Entry e) {
		return e.millis() > 0 ? e.millis() : e.spec().equals(SoundLibrary.NONE) ? 0 : 500;
	}

	SoundGrid grid() {
		return grid;
	}

	@Override
	protected void frame() {
		if (grid != null) scroll = grid.offset();
	}

	@Override
	public void tick() {
		super.tick();
		if (previewIn >= 0 && previewIn-- == 0) {
			ChsConfig.save();
			play();
		}
		// new files in the folder show up by themselves
		if (++ticks % 20 == 0 && UserSounds.reloadIfChanged()) {
			int n = UserSounds.names().size();
			toast(n == 1 ? "1 sound in your folder" : n + " sounds in your folder");
			refresh();
		}
	}

	@Override
	public void removed() {
		ChsConfig.save();
		super.removed();
	}

	@Override
	public void onClose() {
		Compat.setScreen(parent);
	}

	// ------------------------------------------------------------------ widgets of the frame

	/** Mod on / off. */
	private final class PowerSwitch extends Glass {
		private float knob = ChsConfig.get().enabled ? 1 : 0;

		PowerSwitch(float x, float y, float w, float h) {
			super(ChsConfigScreen.this, x, y, w, h, "Custom sounds");
			tip("Turns the whole mod on or off");
		}

		@Override
		protected void activate() {
			ChsConfig c = ChsConfig.get();
			c.enabled = !c.enabled;
			ChsConfig.save();
			toast(c.enabled ? "Custom sounds are on" : "Custom sounds are off");
		}

		@Override
		protected void draw(Canvas c) {
			boolean on = ChsConfig.get().enabled;
			knob = approach(knob, on ? 1 : 0, 18);
			c.alpha(Math.max(hot, keyboard() ? 1 : 0));
			c.round(Style.HOVER, x, y, w, h, h / 2);
			c.alpha(1);
			c.text(on ? "Mod is on" : "Mod is off", x + 18, y + h / 2, 13, true, on ? WHITE : MUTED);
			Toggle.paint(c, x + w - 11 - Toggle.W, y + h / 2 - Toggle.H / 2, Toggle.W, Toggle.H, knob, 0, 1);
		}
	}

	/** The loudness of the current sound; the bars that have been played light up. */
	private final class Wave extends Glass {
		private static final int BARS = 32;
		private final float[] shown = new float[BARS];

		Wave(float x, float y, float w, float h) {
			super(ChsConfigScreen.this, x, y, w, h, "Current sound");
		}

		@Override
		protected boolean silent() {
			return true;
		}

		@Override
		protected void activate() {
			play();
		}

		@Override
		protected void draw(Canvas c) {
			SoundLibrary.Entry e = current();
			boolean known = !e.wave().isEmpty(), playing = playing(e.spec());
			double done = playing ? SoundRouter.lastPreview().millis() / length(e) : 0;
			c.alpha(hot * 0.7f);
			c.round(Style.HOVER, x, y, w, h, h / 2);
			float step = (w - 36) / BARS, bar = 3.4f;
			for (int i = 0; i < BARS; i++) {
				shown[i] = approach(shown[i], known ? (e.wave().charAt(i * e.wave().length() / BARS) - '0') / 9f : 0, 14);
				float bh = bar + Math.round(shown[i] * 11) * 2f;
				boolean lit = playing && i < done * BARS;
				c.alpha(lit ? 1 : settings().enabled ? 0.5f : 0.3f);
				c.round(Style.flat(WHITE), x + 18 + i * step, y + h / 2 - bh / 2, bar, bh, bar / 2);
			}
			c.alpha(1);
		}
	}
}
