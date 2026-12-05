package com.customhitsounds.gui;

import net.minecraft.network.chat.Component;

/** A screen that reacts to the mouse wheel. 1.20.1 has its own copy (older mouseScrolled method). */
public abstract class ScrollScreenBase extends ScreenBase {
	protected ScrollScreenBase(Component title) {
		super(title);
	}

	/** @param amount positive = wheel up */
	protected abstract void onScroll(double amount);

	@Override
	public boolean mouseScrolled(double mouseX, double mouseY, double horizontal, double vertical) {
		onScroll(vertical);
		return true;
	}
}
