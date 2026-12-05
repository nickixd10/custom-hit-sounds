package com.customhitsounds.gui;

import com.customhitsounds.CustomHitSounds;
import com.customhitsounds.compat.Compat;
import com.customhitsounds.config.CategorySettings;
import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.sound.HitCategory;
import com.customhitsounds.sound.SoundLibrary;
import com.customhitsounds.sound.SoundRouter;
import com.customhitsounds.sound.UserSounds;
import java.util.List;
import java.util.Locale;
import java.util.function.Consumer;
import java.util.function.DoubleFunction;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.components.AbstractSliderButton;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.components.StringWidget;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/**
 * Settings screen. Built only from vanilla widgets (no custom rendering), so it works the same on every
 * supported Minecraft version.
 */
public class ChsConfigScreen extends ScreenBase {
	private static final int ROW = 22;
	private static int selectedCategory = 0;

	private final Screen parent;
	private EditBox soundBox;

	public ChsConfigScreen(Screen parent) {
		super(Component.literal("Custom Hit Sounds"));
		this.parent = parent;
	}

	private HitCategory category() {
		HitCategory[] all = HitCategory.values();
		selectedCategory = Math.floorMod(selectedCategory, all.length);
		return all[selectedCategory];
	}

	private CategorySettings settings() {
		return ChsConfig.get().category(category());
	}

	@Override
	protected void init() {
		ChsConfig config = ChsConfig.get();
		HitCategory cat = category();
		CategorySettings s = settings();

		int w = 310;
		int left = this.width / 2 - w / 2;
		int half = (w - 10) / 2;
		int total = 12 + 24 + 5 * ROW + 4 + 3 * ROW + 4 + 20;
		int y = Math.max(0, (this.height - total) / 2);

		Component title = Component.literal("Custom Hit Sounds").withStyle(ChatFormatting.BOLD);
		int titleWidth = this.font.width(title);
		addRenderableWidget(new StringWidget(this.width / 2 - titleWidth / 2, y + 1, titleWidth, 10, title, this.font));
		y += 12;

		// --- category selector -------------------------------------------------------------
		addRenderableWidget(Button.builder(Component.literal("<"), b -> { selectedCategory--; rebuildWidgets(); })
			.bounds(left, y, 20, 20).build());
		addRenderableWidget(Button.builder(Component.literal("Sound: ").append(Component.literal(cat.displayName).withStyle(ChatFormatting.YELLOW))
				.append(Component.literal("  (" + (selectedCategory + 1) + "/" + HitCategory.values().length + ")").withStyle(ChatFormatting.GRAY)),
				b -> { selectedCategory++; rebuildWidgets(); })
			.bounds(left + 24, y, w - 48, 20)
			.tooltip(Tooltip.create(Component.literal(tooltipFor(cat))))
			.build());
		addRenderableWidget(Button.builder(Component.literal(">"), b -> { selectedCategory++; rebuildWidgets(); })
			.bounds(left + w - 20, y, 20, 20).build());
		y += ROW + 2;

		// --- per category settings ---------------------------------------------------------
		addRenderableWidget(toggle(left, y, half, "Replace", s.enabled,
			"Turn off to hear the normal Minecraft sound for this category.", v -> s.enabled = v));
		addRenderableWidget(toggle(left + half + 10, y, half, "Keep vanilla sound", s.keepVanillaSound,
			"Play the normal Minecraft sound as well as the custom one.", v -> s.keepVanillaSound = v));
		y += ROW;

		addRenderableWidget(Button.builder(Component.literal("<"), b -> cycleSound(-1)).bounds(left, y, 20, 20).build());
		addRenderableWidget(Button.builder(Component.literal(SoundLibrary.describe(s.sound)).withStyle(ChatFormatting.AQUA)
				.append(Component.literal("  ▼").withStyle(ChatFormatting.GRAY)), b -> Compat.setScreen(new SoundPickerScreen(this, category())))
			.bounds(left + 24, y, w - 24 - 24 - 64, 20)
			.tooltip(Tooltip.create(Component.literal("Click to see all sounds in a list (with search).\n< > steps through them one by one.\nOr type any sound id in the box below.")))
			.build());
		addRenderableWidget(Button.builder(Component.literal(">"), b -> cycleSound(1)).bounds(left + w - 20 - 64 - 4, y, 20, 20).build());
		addRenderableWidget(Button.builder(Component.literal("▶ Test"), b -> SoundRouter.preview(settings()))
			.bounds(left + w - 64, y, 64, 20).build());
		y += ROW;

		soundBox = new EditBox(this.font, left + 1, y + 1, w - 64 - 6, 18, Component.literal("Sound id"));
		soundBox.setMaxLength(512);
		soundBox.setValue(s.sound);
		soundBox.setTooltip(Tooltip.create(Component.literal(
			"Examples:\n customhitsounds:ding\n minecraft:item.mace.smash_ground\n file:myhit  (config/customhitsounds/sounds/myhit.ogg)\n ding,pop,bell  (random)\n none  (mute)")));
		addRenderableWidget(soundBox);
		addRenderableWidget(Button.builder(Component.literal("Apply"), b -> applySoundBox())
			.bounds(left + w - 64, y, 64, 20).build());
		y += ROW;

		addRenderableWidget(new Slider(left, y, half, "Volume", s.volume, 0f, 1f, v -> String.format(Locale.ROOT, "%d%%", Math.round(v * 100)), v -> s.volume = v));
		addRenderableWidget(new Slider(left + half + 10, y, half, "Pitch", s.pitch, 0.5f, 2f, v -> String.format(Locale.ROOT, "%.2f", v), v -> s.pitch = v));
		y += ROW;
		addRenderableWidget(new Slider(left, y, half, "Pitch variation", s.pitchVariation, 0f, 0.5f, v -> String.format(Locale.ROOT, "±%.2f", v), v -> s.pitchVariation = v));
		addRenderableWidget(Button.builder(Component.literal("Reset this sound"), b -> {
				config.categories.put(cat.id, ChsConfig.defaultFor(cat));
				ChsConfig.save();
				rebuildWidgets();
			}).bounds(left + half + 10, y, half, 20).build());
		y += ROW + 4;

		// --- global settings ---------------------------------------------------------------
		addRenderableWidget(toggle(left, y, half, "Whole mod", config.enabled, "Master switch for the whole mod (all categories).", v -> config.enabled = v));
		addRenderableWidget(toggle(left + half + 10, y, half, "Ignore mace hits", config.ignoreMaceHits,
			"Keep the normal sounds when someone lands a mace smash attack.", v -> config.ignoreMaceHits = v));
		y += ROW;
		addRenderableWidget(toggle(left, y, half, "Only my hits", config.onlyMyHits,
			"Only change hit sounds for attacks YOU make.", v -> config.onlyMyHits = v));
		addRenderableWidget(toggle(left + half + 10, y, half, "Only my falls", config.onlyMyFalls,
			"Only change fall sounds when YOU fall.", v -> config.onlyMyFalls = v));
		y += ROW;
		addRenderableWidget(toggle(left, y, half, "Mob falls", config.replaceMobFalls,
			"Also change fall sounds of mobs, not only players.", v -> config.replaceMobFalls = v));
		addRenderableWidget(toggle(left + half + 10, y, half, "Play at my ears", config.playAtMyPosition,
			"Play custom sounds right at you at full volume, instead of where the hit happened.", v -> config.playAtMyPosition = v));
		y += ROW + 4;

		int third = (w - 8) / 3;
		addRenderableWidget(Button.builder(Component.literal("Sounds folder"), b -> Compat.openFolder(UserSounds.folder()))
			.bounds(left, y, third, 20)
			.tooltip(Tooltip.create(Component.literal("Put your own .ogg files here, then press Reload.")))
			.build());
		addRenderableWidget(Button.builder(Component.literal("Reload"), b -> {
				ChsConfig.save();
				UserSounds.reload();
				rebuildWidgets();
			}).bounds(left + third + 4, y, third, 20)
			.tooltip(Tooltip.create(Component.literal("Re-scan the sounds folder (" + UserSounds.names().size() + " file(s) found).")))
			.build());
		addRenderableWidget(Button.builder(Component.literal("Done"), b -> onClose())
			.bounds(left + 2 * (third + 4), y, w - 2 * (third + 4), 20).build());
	}

	private static String tooltipFor(HitCategory cat) {
		String sounds = String.join(", ", cat.playerSounds);
		if (!cat.mobSounds.isEmpty()) sounds += ", " + String.join(", ", cat.mobSounds);
		return "Click to switch category.\nReplaces: " + sounds;
	}

	private void cycleSound(int dir) {
		List<SoundLibrary.Entry> all = SoundLibrary.all();
		CategorySettings s = settings();
		int index = -1;
		for (int i = 0; i < all.size(); i++) {
			if (all.get(i).spec().equalsIgnoreCase(s.sound.trim())) index = i;
		}
		index = index < 0 ? 0 : Math.floorMod(index + dir, all.size());
		s.sound = all.get(index).spec();
		s.enabled = true;
		ChsConfig.save();
		rebuildWidgets();
		SoundRouter.preview(s);
	}

	private void applySoundBox() {
		CategorySettings s = settings();
		s.sound = soundBox.getValue().trim().isEmpty() ? "none" : soundBox.getValue().trim();
		s.enabled = true;
		ChsConfig.save();
		rebuildWidgets();
		SoundRouter.preview(s);
	}

	private Button toggle(int x, int y, int width, String label, boolean initial, String tooltip, Consumer<Boolean> setter) {
		boolean[] state = {initial};
		return Button.builder(toggleText(label, initial), b -> {
				state[0] = !state[0];
				setter.accept(state[0]);
				b.setMessage(toggleText(label, state[0]));
				ChsConfig.save();
			}).bounds(x, y, width, 20)
			.tooltip(Tooltip.create(Component.literal(tooltip)))
			.build();
	}

	private static Component toggleText(String label, boolean on) {
		return Component.literal(label + ": ").append(on
			? Component.literal("ON").withStyle(ChatFormatting.GREEN)
			: Component.literal("OFF").withStyle(ChatFormatting.RED));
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

	/** Slider from min to max that writes its value straight into the config. */
	private static final class Slider extends AbstractSliderButton {
		private final String label;
		private final float min;
		private final float max;
		private final DoubleFunction<String> format;
		private final Consumer<Float> setter;

		Slider(int x, int y, int width, String label, float value, float min, float max, DoubleFunction<String> format, Consumer<Float> setter) {
			super(x, y, width, 20, Component.empty(), (value - min) / (max - min));
			this.label = label;
			this.min = min;
			this.max = max;
			this.format = format;
			this.setter = setter;
			updateMessage();
		}

		private float current() {
			return (float) (min + (max - min) * this.value);
		}

		@Override
		protected void updateMessage() {
			setMessage(Component.literal(label + ": " + format.apply(current())));
		}

		@Override
		protected void applyValue() {
			setter.accept(current());
		}
	}
}
