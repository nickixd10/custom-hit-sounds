package com.customhitsounds.mixin;

import com.customhitsounds.sound.UserSounds;
import net.minecraft.client.sounds.SoundBufferLibrary;
import net.minecraft.server.packs.resources.ResourceProvider;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Lets the sound engine load .ogg data for user sounds straight from the config folder. */
@Mixin(SoundBufferLibrary.class)
public abstract class SoundBufferLibraryMixin {
	@Shadow
	@Final
	@Mutable
	private ResourceProvider resourceManager;

	@Inject(method = "<init>", at = @At("RETURN"))
	private void customhitsounds$wrapProvider(CallbackInfo ci) {
		this.resourceManager = UserSounds.wrap(this.resourceManager);
	}
}
