package com.customhitsounds.mixin;

import com.customhitsounds.sound.SoundRouter;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.client.sounds.SoundEngine;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Every sound the client plays goes through SoundEngine#play: this is where hit/fall sounds are swapped. (play() returns void before 1.21.6) */
@Mixin(SoundEngine.class)
public abstract class SoundEngineMixin {
	@Inject(method = "play", at = @At("HEAD"), cancellable = true)
	private void customhitsounds$onPlay(SoundInstance instance, CallbackInfo ci) {
		if (SoundRouter.onPlay(instance)) {
			ci.cancel();
		}
	}
}
