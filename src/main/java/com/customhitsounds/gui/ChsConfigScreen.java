package com.customhitsounds.gui;

import com.customhitsounds.compat.Compat;
import com.customhitsounds.config.CategorySettings;
import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.render.Painter;
import com.customhitsounds.sound.HitCategory;
import com.customhitsounds.sound.SoundLibrary;
import com.customhitsounds.sound.SoundRouter;
import com.customhitsounds.sound.UserSounds;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/**
 * The settings screen: the hits and falls on the left, everything about the selected one on the
 * right ({@link SoundsPage}), or the settings for the whole mod ({@link OptionsPage}).
 */
public class ChsConfigScreen extends ScreenBase {
	/** Height of the title strip. */
	private static final int TITLE = 17;
	private static final int PAD = 6;
	private static final long MESSAGE_MS = 3000;

	// remembered while the game runs
	private static HitCategory selected = HitCategory.CRIT;
	private static boolean options;

	private final Screen parent;
	private String message = "";
	private long messageTime;
	/** What the thing under the mouse does; shown in the title strip for one frame. */
	private String hint;
	private int previewIn = -1;
	private int ticks;

	public ChsConfigScreen(Screen parent) {
		super(Component.literal("Custom Hit Sounds"));
		this.parent = parent;
	}

	/** Opens the screen on one of the hits, or on the options (null). */
	public static ChsConfigScreen on(Screen parent, HitCategory category) {
		options = category == null;
		if (category != null) selected = category;
		SoundsPage.showSelected();
		return new ChsConfigScreen(parent);
	}

	static HitCategory category() {
		return selected;
	}

	static CategorySettings settings() {
		return ChsConfig.get().category(selected);
	}

	@Override
	protected void init() {
		int w = Math.min(this.width - 8, 440), h = Math.min(this.height - 8, 280);
		int x = (this.width - w) / 2, y = (this.height - h) / 2;
		add(new Picture(x, y, w, h, p -> paintWindow(p, x, y, w, h)));

		int bx = x + w - 5 - 13;
		add(FlatButton.icon(bx, y + 3, 13, Icon.CLOSE, "Save and close", this::onClose));
		add(new PowerSwitch(bx - 24, y + 4));

		int left = w >= 400 ? 138 : 112;
		int cx = x + PAD + 1, cy = y + TITLE + PAD, ch = h - TITLE - PAD * 2 - 1;
		HitCategory[] all = HitCategory.values();
		int row = Math.min(26, (ch - 20) / all.length);
		for (HitCategory c : all) add(new EventRow(cx, cy + c.ordinal() * row, left, row, c));
		int by = cy + ch - 16;
		add(FlatButton.icon(cx, by, 16, Icon.GEAR, "Options for the whole mod", () -> {
			options = !options;
			refresh();
		}).on(() -> options));
		add(FlatButton.icon(cx + 18, by, 16, Icon.FOLDER, "Open the folder for your own .ogg files", () -> Compat.openFolder(UserSounds.folder())));
		add(FlatButton.text(cx + 36, by, left - 36, 16, "Done", this::onClose).on(() -> true));

		int rx = cx + left + 7, rw = x + w - PAD - 1 - rx;
		if (options) OptionsPage.build(this, rx, cy, rw, ch);
		else SoundsPage.build(this, rx, cy, rw, ch);
	}

	private void paintWindow(Painter p, int x, int y, int w, int h) {
		Theme.window(p, x, y, w, h);
		Theme.strip(p, x + 2, y + 2, w - 50, TITLE - 2, Theme.AMETHYST_LO);
		p.fill(x + 2, y + TITLE, x + w - 2, y + TITLE + 1, Theme.INK);
		boolean showMessage = System.currentTimeMillis() - messageTime < MESSAGE_MS;
		String text = hint != null ? hint : showMessage ? message : "Custom Hit Sounds";
		p.text(Theme.fit(p, text, w - 56), x + 8, y + 6, hint != null || showMessage ? Theme.BLUSH : 0xFFFFFFFF);
		hint = null;
	}

	// ------------------------------------------------------------------ used by the pages

	<T extends AbstractWidget> T add(T widget) {
		return addRenderableWidget(widget);
	}

	/** A text field in the style of the window, with room for an icon at the left. */
	EditBox field(int x, int y, int w, int icon, String name, String value) {
		add(new Picture(x, y, w, 14, p -> Theme.well(p, x, y, w, 14)));
		EditBox box = new EditBox(this.font, x + 4 + icon, y + 3, w - 8 - icon, 10, Component.literal(name));
		box.setBordered(false);
		box.setMaxLength(256);
		box.setTextColor(Theme.TEXT);
		box.setValue(value);
		return add(box);
	}

	void refresh() {
		rebuildWidgets();
	}

	void focus(GuiEventListener widget) {
		setFocused(widget);
	}

	/** Shows a short text in the title strip for a moment. */
	void say(String text) {
		message = text;
		messageTime = System.currentTimeMillis();
	}

	/** Shows a text in the title strip as long as this is called every frame. */
	void hint(String text) {
		hint = text;
	}

	/** Plays the selected sound as soon as the sliders stop moving. */
	void previewSoon() {
		previewIn = 5;
	}

	/** Plays what this hit sounds like now: the custom sound, or the one of Minecraft. */
	static void play() {
		CategorySettings s = settings();
		SoundRouter.preview(s.enabled ? s : new CategorySettings(true, vanillaSound(), 1, 1, 0));
	}

	static String vanillaSound() {
		return "minecraft:" + selected.playerSounds.get(0);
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
			say(n == 1 ? "1 sound in your folder" : n + " sounds in your folder");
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

	private static Icon icon(HitCategory c) {
		return switch (c) {
			case CRIT -> Icon.CRIT;
			case STRONG -> Icon.STRONG;
			case KNOCKBACK -> Icon.SPRINT;
			case SWEEP -> Icon.SWEEP;
			case WEAK -> Icon.WEAK;
			case NO_DAMAGE -> Icon.NO_DAMAGE;
			case PLAYER_HURT -> Icon.HURT;
			case SMALL_FALL -> Icon.SMALL_FALL;
			case BIG_FALL -> Icon.BIG_FALL;
		};
	}

	/** One hit or fall: icon, name, its sound, and a switch. */
	private final class EventRow extends CanvasButton {
		private final HitCategory target;
		private float knob;

		EventRow(int x, int y, int w, int h, HitCategory target) {
			super(x, y, w, h, Component.literal(target.shortName));
			this.target = target;
			this.knob = ChsConfig.get().category(target).enabled ? 1 : 0;
		}

		private int switchX() {
			return getX() + getWidth() - SwitchRow.SWITCH_W - 4;
		}

		@Override
		protected void mouseDown(double mouseX, double mouseY) {
			if (mouseX < switchX() - 2) {
				activate();
				return;
			}
			CategorySettings s = ChsConfig.get().category(target);
			s.enabled = !s.enabled;
			ChsConfig.save();
			say(target.shortName + (s.enabled ? ": " + SoundLibrary.describe(s.sound) : ": normal Minecraft sound"));
			if (target == selected && !options) refresh();
		}

		@Override
		protected void activate() {
			if (selected == target && !options) return;
			options = false;
			selected = target;
			SoundsPage.showSelected();
			refresh();
		}

		@Override
		protected void paint(Painter p, int mouseX, int mouseY) {
			CategorySettings s = ChsConfig.get().category(target);
			boolean open = selected == target && !options, hot = isHovered(), works = s.enabled && ChsConfig.get().enabled;
			int x = getX(), y = getY(), w = getWidth(), h = getHeight() - 1;
			p.fill(x, y, x + w, y + h, open ? Theme.AMETHYST_LO : hot ? Theme.RAISED : Theme.TILE);
			if (open) {
				p.fill(x, y, x + w, y + 1, Theme.AMETHYST);
				p.fill(x, y, x + 2, y + h, Theme.AMETHYST_HI);
				// points at the page
				for (int i = 0; i < 4; i++) p.fill(x + w + i, y + h / 2 - 3 + i, x + w + i + 1, y + h / 2 + 4 - i, Theme.AMETHYST_LO);
			}
			p.fill(x, y + h - 1, x + w, y + h, open ? Theme.INK : Theme.WELL);
			icon(target).center(p, x + 3, y, 13, h, works ? Theme.AMETHYST_HI : Theme.FAINT);
			int room = switchX() - 3 - (x + 19), ty = y + (h - 17) / 2;
			p.text(Theme.fit(p, target.shortName, room), x + 19, ty, open || hot ? 0xFFFFFFFF : works ? Theme.TEXT : Theme.MUTED);
			p.text(Theme.fit(p, s.enabled ? SoundLibrary.describe(s.sound) : "Normal", room), x + 19, ty + 9, works && open ? Theme.BLUSH : works || open ? Theme.MUTED : Theme.FAINT, false);
			knob += ((s.enabled ? 1 : 0) - knob) * 0.35f;
			boolean onSwitch = hot && mouseX >= switchX() - 2;
			SwitchRow.paintSwitch(p, switchX(), y + (h - SwitchRow.SWITCH_H) / 2, s.enabled, knob, onSwitch);
			if (hot) hint(onSwitch ? s.enabled ? "Back to the normal sound" : "Use a custom sound" : target.when);
			Theme.focus(p, this);
		}
	}

	/** Mod on / off. */
	private final class PowerSwitch extends CanvasButton {
		private float knob = ChsConfig.get().enabled ? 1 : 0;

		PowerSwitch(int x, int y) {
			super(x, y, SwitchRow.SWITCH_W, SwitchRow.SWITCH_H, Component.literal("Custom sounds"));
			setTooltip(Tooltip.create(Component.literal("Turns the whole mod on or off.")));
		}

		@Override
		protected void activate() {
			ChsConfig c = ChsConfig.get();
			c.enabled = !c.enabled;
			ChsConfig.save();
			say(c.enabled ? "Custom sounds are on" : "Custom sounds are off");
		}

		@Override
		protected void paint(Painter p, int mouseX, int mouseY) {
			boolean on = ChsConfig.get().enabled;
			knob += ((on ? 1 : 0) - knob) * 0.35f;
			SwitchRow.paintSwitch(p, getX(), getY(), on, knob, isHovered());
			Theme.focus(p, this);
		}
	}
}
