package com.customhitsounds.test;

import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.compat.Compat;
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
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.server.MinecraftServer;

/**
 * Automated in-game test: starts the real client, makes a world and checks what the mod does
 * with hit, crit, mace and fall sounds.  Run with:  ./gradlew :26.3:runClientGameTest
 */
public class ChsClientGameTest implements FabricClientGameTest {
	private final List<String> events = new CopyOnWriteArrayList<>();

	@Override
	public void runTest(ClientGameTestContext ctx) {
		SoundRouter.debugListener = events::add;
		ctx.runOnClient(mc -> {
			ChsConfig.get().enabled = true;
			ChsConfig.get().ignoreMaceHits = true;
			ChsConfig.get().category(HitCategory.CRIT).enabled = true;
			ChsConfig.get().category(HitCategory.CRIT).sound = "customhitsounds:ding";
			ChsConfig.get().category(HitCategory.BIG_FALL).enabled = false;
		});

		try (TestSingleplayerContext sp = ctx.worldBuilder().create()) {
			var server = sp.getServer();
			server.runCommand("gamerule spawn_mobs false");
			server.runCommand("time set day");
			server.runCommand("fill -6 199 -6 6 199 6 minecraft:stone");
			server.runCommand("tp @a 0.5 200 0.5 0 0");
			server.runCommand("gamemode survival @a");
			ctx.waitTicks(40);

			// 1) crit sound coming from the server -> replaced
			events.clear();
			runSameTick(server, "execute at @a run playsound minecraft:entity.player.attack.crit player @a ~ ~ ~");
			ctx.waitTicks(5);
			expect("crit replaced", "replaced minecraft:entity.player.attack.crit -> customhitsounds:ding");

			// 2) crit + mace smash in the same tick at the same spot -> left alone
			events.clear();
			runSameTick(server,
				"execute at @a run playsound minecraft:entity.player.attack.crit player @a ~ ~ ~",
				"execute at @a run playsound minecraft:item.mace.smash_ground player @a ~ ~ ~");
			ctx.waitTicks(5);
			expect("mace smash ignored", "mace-kept crit");
			expectNot("mace smash ignored", "replaced minecraft:entity.player.attack.crit");

			// 3) mace sound first, crit after (other packet order) -> also left alone
			events.clear();
			runSameTick(server,
				"execute at @a run playsound minecraft:item.mace.smash_air player @a ~ ~ ~",
				"execute at @a run playsound minecraft:entity.player.attack.crit player @a ~ ~ ~");
			ctx.waitTicks(5);
			expect("mace smash ignored (reverse order)", "mace-kept crit");

			// 4) mace smash somewhere else does not block a normal crit here
			ctx.waitTicks(15); // let the previous mace smash expire
			events.clear();
			runSameTick(server,
				"execute at @a run playsound minecraft:item.mace.smash_ground player @a ~4 ~ ~4",
				"execute at @a run playsound minecraft:entity.player.attack.crit player @a ~ ~ ~");
			ctx.waitTicks(5);
			expect("far mace smash does not block", "replaced minecraft:entity.player.attack.crit");

			// 5) fall sounds: disabled -> untouched, enabled -> replaced
			events.clear();
			runSameTick(server, "execute at @a run playsound minecraft:entity.player.big_fall player @a ~ ~ ~");
			ctx.waitTicks(5);
			expectNot("big fall disabled", "replaced");
			ctx.runOnClient(mc -> {
				ChsConfig.get().category(HitCategory.BIG_FALL).enabled = true;
				ChsConfig.get().category(HitCategory.BIG_FALL).sound = "customhitsounds:thud";
			});
			runSameTick(server, "execute at @a run playsound minecraft:entity.player.big_fall player @a ~ ~ ~");
			ctx.waitTicks(5);
			expect("big fall enabled", "replaced minecraft:entity.player.big_fall -> customhitsounds:thud");

			// 6) a sound we must never touch
			events.clear();
			runSameTick(server, "execute at @a run playsound minecraft:block.anvil.land player @a ~ ~ ~");
			ctx.waitTicks(5);
			expectNot("unrelated sound untouched", "replaced");

			// 7) a real jump-crit on a cow
			events.clear();
			server.runCommand("summon minecraft:cow 0.5 200 2.5 {NoAI:1b,Silent:1b}");
			ctx.waitTicks(30);
			ctx.getInput().holdKeyFor(o -> o.keyJump, 2);
			ctx.waitFor(mc -> mc.player != null && !mc.player.onGround() && mc.player.getDeltaMovement().y < -0.2);
			ctx.runOnClient(mc -> mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES,
				new net.minecraft.world.phys.Vec3(0.5, 200.6, 2.5)));
			ctx.getInput().pressKey(o -> o.keyAttack);
			ctx.waitTicks(10);
			expect("real jump crit", "replaced minecraft:entity.player.attack.crit");

			// 8) user .ogg file from config/customhitsounds/sounds
			events.clear();
			ctx.runOnClient(mc -> {
				try (InputStream in = ChsClientGameTest.class.getResourceAsStream("/assets/customhitsounds/sounds/pop.ogg")) {
					Files.createDirectories(UserSounds.folder());
					Files.copy(in, UserSounds.folder().resolve("My Test Hit.ogg"), StandardCopyOption.REPLACE_EXISTING);
				} catch (java.io.IOException e) {
					throw new java.io.UncheckedIOException(e);
				}
				UserSounds.reload();
				ChsConfig.get().category(HitCategory.CRIT).sound = "file:my_test_hit";
				var id = SoundRouter.resolve("file:my_test_hit");
				if (mc.getSoundManager().getSoundEvent(id) == null) throw new AssertionError("user sound not resolvable: " + id);
			});
			runSameTick(server, "execute at @a run playsound minecraft:entity.player.attack.crit player @a ~ ~ ~");
			ctx.waitTicks(5);
			expect("user file", "replaced minecraft:entity.player.attack.crit -> customhitsounds:file/my_test_hit");

			// 9) "none" mutes
			events.clear();
			ctx.runOnClient(mc -> ChsConfig.get().category(HitCategory.CRIT).sound = "none");
			runSameTick(server, "execute at @a run playsound minecraft:entity.player.attack.crit player @a ~ ~ ~");
			ctx.waitTicks(5);
			expect("none mutes", "replaced minecraft:entity.player.attack.crit -> null");

			// Screenshot of the config screen (for checking the layout)
			ctx.runOnClient(mc -> ChsConfig.load());
			ctx.setScreen(() -> new ChsConfigScreen(null));
			ctx.waitTicks(5);
			ctx.takeScreenshot("customhitsounds-config");

			// 10) new sounds exist, and the sound picker list opens
			ctx.runOnClient(mc -> {
				for (String id : new String[]{"hit", "hit1", "hit2", "hit3", "classic_hit", "classic_hit1", "classic_hit2", "classic_hit3"}) {
					if (mc.getSoundManager().getSoundEvent(Compat.id("customhitsounds", id)) == null) throw new AssertionError("sound event missing: " + id);
				}
				for (var file : java.util.List.of(Compat.id("customhitsounds", "sounds/hit1.ogg"), Compat.mcId("sounds/damage/hit1.ogg"), Compat.mcId("sounds/damage/hit3.ogg"))) {
					if (mc.getResourceManager().getResource(file).isEmpty()) throw new AssertionError("sound file missing: " + file);
				}
				System.out.println("[CHS-TEST] PASS new sounds and 1.8 sound files found");
			});
			ctx.setScreen(() -> new SoundPickerScreen(new ChsConfigScreen(null), HitCategory.CRIT));
			ctx.waitTicks(5);
			ctx.runOnClient(mc -> {
				if (!(Compat.currentScreen() instanceof SoundPickerScreen)) throw new AssertionError("sound picker did not open");
				System.out.println("[CHS-TEST] PASS sound picker opens");
			});
			ctx.takeScreenshot("customhitsounds-picker");
			ctx.setScreen(() -> null);
		}
		SoundRouter.debugListener = null;
		System.out.println("[CHS-TEST] ALL CHECKS PASSED");
	}

	/** Runs commands inside one server tick, so their sound packets arrive together, like a real attack. */
	private static void runSameTick(net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext server, String... commands) {
		server.runOnServer((MinecraftServer s) -> {
			for (String c : commands) s.getCommands().performPrefixedCommand(s.createCommandSourceStack(), c);
		});
	}

	private void expect(String name, String fragment) {
		boolean ok = events.stream().anyMatch(e -> e.contains(fragment));
		System.out.println("[CHS-TEST] " + (ok ? "PASS " : "FAIL ") + name + "  events=" + events);
		if (!ok) throw new AssertionError(name + ": expected '" + fragment + "' in " + events);
	}

	private void expectNot(String name, String fragment) {
		boolean ok = events.stream().noneMatch(e -> e.contains(fragment));
		System.out.println("[CHS-TEST] " + (ok ? "PASS " : "FAIL ") + name + "  events=" + events);
		if (!ok) throw new AssertionError(name + ": did not expect '" + fragment + "' in " + events);
	}
}
