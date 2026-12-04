package com.customhitsounds.mixin;

import com.customhitsounds.sound.SoundRouter;
import com.customhitsounds.sound.UserSounds;
import net.minecraft.client.sounds.SoundManager;
import net.minecraft.client.sounds.WeighedSoundEvents;
import net.minecraft.resources.Identifier;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(SoundManager.class)
public abstract class SoundManagerMixin {
	/** Lets sounds from config/customhitsounds/sounds be found without a sounds.json entry. */
	@Inject(method = "getSoundEvent", at = @At("HEAD"), cancellable = true)
	private void customhitsounds$userSounds(Identifier location, CallbackInfoReturnable<WeighedSoundEvents> cir) {
		WeighedSoundEvents event = UserSounds.eventFor(location);
		if (event != null) cir.setReturnValue(event);
	}

	/** Runs every rendered frame, after network packets were handled. */
	@Inject(method = "updateSource", at = @At("TAIL"))
	private void customhitsounds$frame(CallbackInfo ci) {
		SoundRouter.flush();
	}
}
