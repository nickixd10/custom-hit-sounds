package com.customhitsounds.gui;

import com.customhitsounds.compat.Compat;
import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.sound.UserSounds;
import java.util.function.Consumer;

/** Settings for the whole mod. */
final class OptionsPage {
	private OptionsPage() {}

	static void build(ChsConfigScreen s, int x, int y, int w, int h) {
		ChsConfig c = ChsConfig.get();
		s.add(new Picture(x, y, w, 10, p -> Theme.heading(p, "Which sounds change", x, y, w)));
		int row = Math.min(32, (h - 12 - 48) / 5), cy = y + 12;
		cy = row(s, x, cy, w, row, "Leave mace hits alone", "A mace smash keeps its sound", c.ignoreMaceHits, v -> c.ignoreMaceHits = v,
			"Keep the normal sounds when someone lands a mace smash attack.");
		cy = row(s, x, cy, w, row, "Only my hits", "Other players sound normal", c.onlyMyHits, v -> c.onlyMyHits = v,
			"Only change hit sounds for attacks YOU make.");
		cy = row(s, x, cy, w, row, "Only my falls", "Others land with a normal sound", c.onlyMyFalls, v -> c.onlyMyFalls = v,
			"Only change fall sounds when YOU fall.");
		cy = row(s, x, cy, w, row, "Mobs that fall", "Not only players", c.replaceMobFalls, v -> c.replaceMobFalls = v,
			"Also change the fall sounds of mobs, not only of players.");
		cy = row(s, x, cy, w, row, "Always loud", "Far away hits sound close", c.playAtMyPosition, v -> c.playAtMyPosition = v,
			"Play custom sounds right at you at full volume, instead of where the hit happened.");

		int fy = y + h - 43;
		int files = UserSounds.names().size();
		s.add(new Picture(x, fy, w, 28, p -> {
			Theme.heading(p, "Your own sounds", x, fy, w);
			p.text(Theme.fit(p, files == 0 ? "Drop .ogg files in the folder" : files == 1 ? "1 file in the folder" : files + " files in the folder", w), x, fy + 14, Theme.MUTED, false);
		}));
		s.add(new FlatButton(x, y + h - 16, w, 16, Icon.FOLDER, "Open folder", () -> Compat.openFolder(UserSounds.folder())));
	}

	private static int row(ChsConfigScreen s, int x, int y, int w, int h, String label, String note, boolean value, Consumer<Boolean> setter, String tip) {
		boolean[] state = {value};
		s.add(new SwitchRow(x, y, w, h, label, note, () -> state[0], v -> {
			state[0] = v;
			setter.accept(v);
			ChsConfig.save();
		}).tip(tip));
		return y + h;
	}
}
