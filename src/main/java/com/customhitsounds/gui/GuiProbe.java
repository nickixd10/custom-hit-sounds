package com.customhitsounds.gui;

import com.customhitsounds.glass.Field;
import com.customhitsounds.glass.Scroll;
import com.customhitsounds.glass.Segments;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.Screen;

/** Lets the self test find things on a screen. */
public final class GuiProbe {
	private GuiProbe() {}

	/**
	 * {x, y, width, height} of a widget in GUI coordinates, or null.
	 * "Pages/Adjust" is a choice in a row of choices, "Sounds/3" the third sound that is visible.
	 */
	public static double[] find(Screen screen, String name) {
		int slash = name.indexOf('/');
		AbstractWidget w = widget(screen, slash < 0 ? name : name.substring(0, slash));
		if (w == null) return null;
		if (slash < 0) return new double[]{w.getX(), w.getY(), w.getWidth(), w.getHeight()};
		String part = name.substring(slash + 1);
		float[] box = w instanceof Segments s ? s.box(part) : w instanceof SoundGrid g ? g.box(g.firstVisible() + Integer.parseInt(part)) : null;
		if (box == null) return null;
		double k = ((ChsConfigScreen) screen).guiPerUnit();
		return new double[]{box[0] * k, box[1] * k, box[2] * k, box[3] * k};
	}

	/** The sound on the n-th visible card. */
	public static String sound(Screen screen, int n) {
		return widget(screen, "Sounds") instanceof SoundGrid g ? g.spec(g.firstVisible() + n) : null;
	}

	public static double scroll(Screen screen, String name) {
		return widget(screen, name) instanceof Scroll s ? s.offset() : -1;
	}

	public static boolean moving(Screen screen, String name) {
		return widget(screen, name) instanceof Scroll s && s.moving();
	}

	/** What is typed in a text field. */
	public static String text(Screen screen, String name) {
		return widget(screen, name) instanceof Field f ? f.value() : null;
	}

	/** Do the keys go to this input field? */
	public static boolean typing(Screen screen, String name) {
		return widget(screen, name) instanceof Field f && f.typing();
	}

	private static AbstractWidget widget(Screen screen, String name) {
		if (screen == null) return null;
		for (GuiEventListener child : screen.children()) {
			if (child instanceof AbstractWidget w && w.getMessage().getString().equals(name)) return w;
		}
		return null;
	}
}
