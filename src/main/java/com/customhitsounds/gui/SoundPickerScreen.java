package com.customhitsounds.gui;

import com.customhitsounds.compat.Compat;
import com.customhitsounds.config.CategorySettings;
import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.sound.HitCategory;
import com.customhitsounds.sound.SoundLibrary;
import com.customhitsounds.sound.SoundRouter;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.components.StringWidget;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/**
 * Drop-down style list of every sound, grouped under headings, with a search box.
 * Click a name to pick it, click ▶ to listen first. Mouse wheel or ▲ ▼ to scroll.
 */
public class SoundPickerScreen extends ScrollScreenBase {
	private static final int ROW = 22;
	private static final int WIDTH = 310;

	private final Screen parent;
	private final HitCategory category;
	private EditBox search;
	private String query = "";
	private int scroll;
	private int maxScroll;

	/** One line of the list: a heading (entry == null) or a sound. */
	private record Line(String heading, SoundLibrary.Entry entry) {}

	public SoundPickerScreen(Screen parent, HitCategory category) {
		super(Component.literal("Choose a sound"));
		this.parent = parent;
		this.category = category;
	}

	private CategorySettings settings() {
		return ChsConfig.get().category(category);
	}

	private List<Line> lines() {
		String q = query.trim().toLowerCase(Locale.ROOT);
		List<Line> out = new ArrayList<>();
		String group = null;
		for (SoundLibrary.Entry e : SoundLibrary.all()) {
			if (!q.isEmpty() && !e.name().toLowerCase(Locale.ROOT).contains(q) && !e.spec().toLowerCase(Locale.ROOT).contains(q)) continue;
			if (!e.group().equals(group)) {
				group = e.group();
				out.add(new Line(group, null));
			}
			out.add(new Line(null, e));
		}
		return out;
	}

	@Override
	protected void init() {
		int left = this.width / 2 - WIDTH / 2;
		int y = 4;
		Component title = Component.literal("Sound for: ").append(Component.literal(category.displayName).withStyle(ChatFormatting.YELLOW));
		int titleWidth = this.font.width(title);
		addRenderableWidget(new StringWidget(this.width / 2 - titleWidth / 2, y + 1, titleWidth, 10, title, this.font));
		y += 13;

		if (search == null) {
			search = new EditBox(this.font, left + 1, y + 1, WIDTH - 2, 18, Component.literal("Search"));
			search.setMaxLength(64);
			search.setHint(Component.literal("Search sounds...").withStyle(ChatFormatting.DARK_GRAY));
			search.setResponder(text -> {
				if (text.equals(query)) return;
				query = text;
				scroll = 0;
				rebuildWidgets();
			});
		} else {
			search.setX(left + 1);
			search.setY(y + 1);
		}
		addRenderableWidget(search);
		setFocused(search);
		y += ROW + 2;

		int bottom = this.height - 24;
		int rows = Math.max(3, (bottom - 4 - y) / ROW);
		List<Line> lines = lines();
		maxScroll = Math.max(0, lines.size() - rows);
		scroll = Math.max(0, Math.min(scroll, maxScroll));
		String current = settings().sound.trim();

		if (lines.isEmpty()) {
			Component none = Component.literal("No sound matches \"" + query + "\"").withStyle(ChatFormatting.GRAY);
			int nw = this.font.width(none);
			addRenderableWidget(new StringWidget(this.width / 2 - nw / 2, y + 6, nw, 10, none, this.font));
		}
		for (int i = scroll; i < Math.min(lines.size(), scroll + rows); i++) {
			Line line = lines.get(i);
			if (line.entry() == null) {
				Component h = Component.literal(line.heading()).withStyle(ChatFormatting.GOLD, ChatFormatting.BOLD);
				int hw = this.font.width(h);
				addRenderableWidget(new StringWidget(left + 2, y + 6, hw, 10, h, this.font));
			} else {
				SoundLibrary.Entry e = line.entry();
				boolean selected = e.spec().equalsIgnoreCase(current);
				Component label = selected
					? Component.literal("✔ " + e.name()).withStyle(ChatFormatting.GREEN)
					: Component.literal(e.name());
				addRenderableWidget(Button.builder(label, b -> pick(e))
					.bounds(left, y, WIDTH - 26, 20)
					.tooltip(Tooltip.create(Component.literal(e.spec())))
					.build());
				addRenderableWidget(Button.builder(Component.literal("▶"), b -> listen(e))
					.bounds(left + WIDTH - 24, y, 24, 20)
					.tooltip(Tooltip.create(Component.literal("Listen")))
					.build());
			}
			y += ROW;
		}

		Button up = Button.builder(Component.literal("▲"), b -> onScroll(rows - 1)).bounds(left, bottom, 40, 20).build();
		up.active = scroll > 0;
		addRenderableWidget(up);
		addRenderableWidget(Button.builder(Component.literal("Cancel"), b -> onClose())
			.bounds(this.width / 2 - 60, bottom, 120, 20).build());
		Button down = Button.builder(Component.literal("▼"), b -> onScroll(-(rows - 1))).bounds(left + WIDTH - 40, bottom, 40, 20).build();
		down.active = scroll < maxScroll;
		addRenderableWidget(down);
	}

	@Override
	protected void onScroll(double amount) {
		int before = scroll;
		scroll = Math.max(0, Math.min(maxScroll, scroll - (int) Math.signum(amount) * Math.max(1, (int) Math.abs(amount))));
		if (scroll != before) rebuildWidgets();
	}

	private void listen(SoundLibrary.Entry e) {
		CategorySettings s = settings();
		SoundRouter.preview(new CategorySettings(true, e.spec(), s.volume, s.pitch, 0f));
	}

	private void pick(SoundLibrary.Entry e) {
		CategorySettings s = settings();
		s.sound = e.spec();
		s.enabled = true;
		ChsConfig.save();
		SoundRouter.preview(s);
		Compat.setScreen(parent);
	}

	@Override
	public void onClose() {
		Compat.setScreen(parent);
	}
}
