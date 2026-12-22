package com.customhitsounds;

import com.customhitsounds.command.ChsCommands;
import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.sound.SoundRouter;
import com.customhitsounds.sound.UserSounds;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandRegistrationCallback;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public final class CustomHitSounds implements ClientModInitializer {
	public static final String MOD_ID = "customhitsounds";
	public static final Logger LOGGER = LoggerFactory.getLogger("Custom Hit Sounds");

	private static Screen screenToOpen;

	@Override
	public void onInitializeClient() {
		ChsConfig.load();
		UserSounds.reload();

		boolean selfTest = SelfTest.enabled();
		ClientTickEvents.END_CLIENT_TICK.register(client -> {
			SoundRouter.flush();
			com.customhitsounds.glass.Trash.tick();
			if (selfTest) SelfTest.tick(client);
			if (screenToOpen != null) {
				com.customhitsounds.compat.Compat.setScreen(screenToOpen);
				screenToOpen = null;
			}
		});
		ClientPlayConnectionEvents.DISCONNECT.register((handler, client) -> SoundRouter.reset());
		ClientCommandRegistrationCallback.EVENT.register((dispatcher, registryAccess) -> ChsCommands.register(dispatcher));
	}

	/** Opens a screen on the next tick (needed when called from a chat command, which closes the chat afterwards). */
	public static void openLater(Screen screen) {
		screenToOpen = screen;
	}

	public static void reloadAll() {
		ChsConfig.load();
		UserSounds.reload();
		Minecraft.getInstance().getSoundManager().reload();
	}
}
