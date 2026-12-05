package com.customhitsounds;

import com.customhitsounds.compat.Compat;
import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.gui.ChsConfigScreen;
import com.customhitsounds.gui.SoundPickerScreen;
import com.customhitsounds.sound.HitCategory;
import com.customhitsounds.sound.SoundRouter;
import com.customhitsounds.sound.UserSounds;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;

/**
 * Developer self-test, only active when the environment variable CHS_SELFTEST=1 is set
 * (never during normal play). It plays sounds through the real sound engine on the title screen,
 * checks what the mod did, opens the settings screen, prints the results and closes the game.
 * Used for Minecraft versions without Fabric's client game test API.
 */
public final class SelfTest {
	private static final List<String> EVENTS = new CopyOnWriteArrayList<>();
	private static int ticks = 0;
	private static int failures = 0;

	private SelfTest() {}

	public static boolean enabled() {
		return "1".equals(System.getenv("CHS_SELFTEST"));
	}

	/** Called every client tick while enabled. */
	public static void tick(Minecraft mc) {
		if (Compat.currentScreen() == null && ticks == 0) return; // wait for the title screen
		ticks++;
		switch (ticks) {
			case 60 -> {
				SoundRouter.debugListener = EVENTS::add;
				ChsConfig c = ChsConfig.get();
				c.enabled = true;
				c.ignoreMaceHits = true;
				c.category(HitCategory.CRIT).enabled = true;
				c.category(HitCategory.CRIT).sound = "customhitsounds:ding";
				c.category(HitCategory.BIG_FALL).enabled = false;
				play(mc, "entity.player.attack.crit", 0);
			}
			case 65 -> {
				check("crit replaced", "replaced minecraft:entity.player.attack.crit -> customhitsounds:ding", true);
				play(mc, "entity.player.attack.crit", 0);
				play(mc, "item.mace.smash_ground", 0);
			}
			case 70 -> {
				check("mace smash ignored", "mace-kept crit", true);
				check("mace smash ignored", "replaced", false);
			}
			case 80 -> {
				play(mc, "item.mace.smash_ground", 40);
				play(mc, "entity.player.attack.crit", 0);
			}
			case 85 -> {
				check("far mace smash does not block", "replaced minecraft:entity.player.attack.crit", true);
				play(mc, "entity.player.big_fall", 0);
				play(mc, "block.anvil.land", 0);
			}
			case 90 -> {
				check("disabled + unrelated sounds untouched", "replaced", false);
				ChsConfig.get().category(HitCategory.BIG_FALL).enabled = true;
				ChsConfig.get().category(HitCategory.BIG_FALL).sound = "customhitsounds:thud";
				play(mc, "entity.player.big_fall", 0);
			}
			case 95 -> {
				check("big fall enabled", "replaced minecraft:entity.player.big_fall -> customhitsounds:thud", true);
				try (InputStream in = SelfTest.class.getResourceAsStream("/assets/customhitsounds/sounds/pop.ogg")) {
					Files.createDirectories(UserSounds.folder());
					Files.copy(in, UserSounds.folder().resolve("My Test Hit.ogg"), StandardCopyOption.REPLACE_EXISTING);
				} catch (Exception e) {
					throw new RuntimeException(e);
				}
				UserSounds.reload();
				ChsConfig.get().category(HitCategory.CRIT).sound = "file:my_test_hit";
				boolean resolvable = mc.getSoundManager().getSoundEvent(SoundRouter.resolve("file:my_test_hit")) != null;
				report("user file resolvable", resolvable);
				play(mc, "entity.player.attack.crit", 0);
			}
			case 100 -> {
				check("user file", "replaced minecraft:entity.player.attack.crit -> customhitsounds:file/my_test_hit", true);
				ChsConfig.load();
				Compat.setScreen(new ChsConfigScreen(Compat.currentScreen()));
			}
			case 130 -> {
				// The settings screen has been drawn for 1.5 seconds without crashing.
				report("settings screen", Compat.currentScreen() instanceof ChsConfigScreen);
				boolean events = true;
				for (String id : new String[]{"hit", "hit1", "hit2", "hit3", "classic_hit", "classic_hit1", "classic_hit2", "classic_hit3"}) {
					events &= mc.getSoundManager().getSoundEvent(Compat.id("customhitsounds", id)) != null;
				}
				report("new sound events", events);
				report("new sound files", mc.getResourceManager().getResource(Compat.id("customhitsounds", "sounds/hit1.ogg")).isPresent()
					&& mc.getResourceManager().getResource(Compat.mcId("sounds/damage/hit1.ogg")).isPresent());
				Compat.setScreen(new SoundPickerScreen(Compat.currentScreen(), HitCategory.CRIT));
			}
			case 160 -> {
				report("sound picker", Compat.currentScreen() instanceof SoundPickerScreen);
				SoundRouter.debugListener = null;
				System.out.println(failures == 0 ? "[CHS-SELFTEST] ALL CHECKS PASSED" : "[CHS-SELFTEST] " + failures + " CHECK(S) FAILED");
			}
			case 200 -> mc.stop();
			default -> {
			}
		}
	}

	private static void play(Minecraft mc, String sound, double x) {
		SoundInstance s = new SimpleSoundInstance(Compat.mcId(sound), SoundSource.PLAYERS, 1.0f, 1.0f,
			RandomSource.create(), false, 0, SoundInstance.Attenuation.LINEAR, x, 64.0, 0.0, false);
		mc.getSoundManager().play(s);
	}

	private static void check(String name, String fragment, boolean expected) {
		boolean found = EVENTS.stream().anyMatch(e -> e.contains(fragment));
		report(name + " events=" + EVENTS, found == expected);
		EVENTS.clear();
	}

	private static void report(String name, boolean ok) {
		if (!ok) failures++;
		System.out.println("[CHS-SELFTEST] " + (ok ? "PASS " : "FAIL ") + name);
	}
}
