package com.customhitsounds.gui;

import net.minecraft.network.chat.Component;

/** 1.20.1: mouseScrolled has no horizontal amount yet. */
public abstract class ScrollScreenBase extends ScreenBase {
	protected ScrollScreenBase(Component title) {
		super(title);
	}

	/** @param amount positive = wheel up */
	protected abstract void onScroll(double amount);

	@Override
	public boolean mouseScrolled(double mouseX, double mouseY, double amount) {
		onScroll(amount);
		return true;
	}
}
