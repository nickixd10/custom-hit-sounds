package com.customhitsounds.compat;

import com.mojang.brigadier.arguments.ArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.builder.RequiredArgumentBuilder;
import java.nio.file.Path;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandManager;
import net.fabricmc.fabric.api.client.command.v2.FabricClientCommandSource;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.Sound;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.client.sounds.WeighedSoundEvents;
import net.minecraft.resources.ResourceLocation;

import net.minecraft.util.valueproviders.ConstantFloat;
/** The few Minecraft / Fabric API calls that differ between versions. One copy per versions/<mc> folder. */
public final class Compat {
	private Compat() {}

	public static ResourceLocation soundId(SoundInstance sound) {
		return sound.getLocation();
	}

	public static void openFolder(Path path) {
		Util.getPlatform().openPath(path);
	}

	public static void setScreen(Screen screen) {
		Minecraft.getInstance().setScreen(screen);
	}

	public static Screen currentScreen() {
		return Minecraft.getInstance().screen;
	}

	public static LiteralArgumentBuilder<FabricClientCommandSource> literal(String name) {
		return ClientCommandManager.literal(name);
	}

	public static <T> RequiredArgumentBuilder<FabricClientCommandSource, T> argument(String name, ArgumentType<T> type) {
		return ClientCommandManager.argument(name, type);
	}

	/** namespace:path id. */
	public static ResourceLocation id(String namespace, String path) {
		return ResourceLocation.fromNamespaceAndPath(namespace, path);
	}

	/** minecraft:path id. */
	public static ResourceLocation mcId(String path) {
		return ResourceLocation.withDefaultNamespace(path);
	}

	/** A plain sound file (sounds/<path>.ogg) for a user sound. */
	public static Sound fileSound(ResourceLocation location) {
		return new Sound(location, ConstantFloat.of(1.0f), ConstantFloat.of(1.0f), 1, Sound.Type.FILE, false, false, 16);
	}

	/** An empty sound event without subtitles, to put user sounds in. */
	public static WeighedSoundEvents soundEvent(ResourceLocation location) {
		return new WeighedSoundEvents(location, null);
	}

	/** The mouse in GUI coordinates, more exact than the whole numbers that screens get. */
	public static double mouseX() {
		Minecraft mc = Minecraft.getInstance();
		return mc.mouseHandler.xpos() * mc.getWindow().getGuiScaledWidth() / Math.max(1, mc.getWindow().getScreenWidth());
	}

	public static double mouseY() {
		Minecraft mc = Minecraft.getInstance();
		return mc.mouseHandler.ypos() * mc.getWindow().getGuiScaledHeight() / Math.max(1, mc.getWindow().getScreenHeight());
	}
}
