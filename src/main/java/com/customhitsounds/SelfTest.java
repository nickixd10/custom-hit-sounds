package com.customhitsounds;

import com.customhitsounds.compat.Compat;
import com.customhitsounds.config.CategorySettings;
import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.gui.ChsConfigScreen;
import com.customhitsounds.gui.GuiProbe;
import com.customhitsounds.gui.Pictures;
import com.customhitsounds.sound.HitCategory;
import com.customhitsounds.sound.SoundLibrary;
import com.customhitsounds.sound.SoundRouter;
import com.customhitsounds.sound.UserSounds;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.BooleanSupplier;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;

/**
 * Developer self-test, only active when the environment variable CHS_SELFTEST=1 is set
 * (never during normal play). On the title screen it plays Minecraft's hit and fall sounds through
 * the real sound engine and checks what the mod did with them, plays every built-in sound, and
 * uses the settings screen. A test script takes the screenshots and moves the mouse (see REQUESTS).
 * Closes the game at the end.
 */
public final class SelfTest {
	private static final String TAG = "[CHS-SELFTEST " + System.getenv("CHS_VERSION") + "] ";
	/** Requests for the test script (one per line); it answers with a line in selftest-done.txt. */
	private static final String REQUESTS = "selftest-requests.txt", DONE = "selftest-done.txt";
	private static final List<String> EVENTS = new CopyOnWriteArrayList<>();
	private static final List<Runnable> steps = new ArrayList<>();
	private static boolean planned;
	private static int titleTicks;
	private static int wait;
	private static BooleanSupplier until;
	private static int patience;
	private static int requests;
	private static int failures;

	private SelfTest() {}

	public static boolean enabled() {
		return "1".equals(System.getenv("CHS_SELFTEST"));
	}

	/** Called every client tick while enabled. */
	public static void tick(Minecraft mc) {
		if (!planned) {
			// wait for the title screen and for the sounds to be loaded
			if (Compat.currentScreen() == null || mc.getSoundManager().getAvailableSounds().isEmpty()) return;
			if (++titleTicks < 60) return;
			planned = true;
			plan(mc);
		}
		if (wait > 0) {
			wait--;
			return;
		}
		if (until != null) {
			if (!until.getAsBoolean() && patience-- > 0) return;
			until = null;
		}
		if (!steps.isEmpty()) steps.remove(0).run();
	}

	private static void plan(Minecraft mc) {
		sounds(mc);
		library(mc);
		screen(mc);
		step(1, () -> {
			Compat.setScreen(null);
			SoundRouter.debugListener = null;
			System.out.println(failures == 0 ? TAG + "ALL CHECKS PASSED" : TAG + failures + " CHECK(S) FAILED");
		});
		step(20, mc::stop);
	}

	// ------------------------------------------------------------------ replacing sounds

	private static void sounds(Minecraft mc) {
		step(1, () -> {
			SoundRouter.debugListener = EVENTS::add;
			ChsConfig c = ChsConfig.get();
			c.enabled = true;
			c.ignoreMaceHits = true;
			c.category(HitCategory.CRIT).enabled = true;
			c.category(HitCategory.CRIT).sound = "customhitsounds:ding";
			c.category(HitCategory.BIG_FALL).enabled = false;
			play(mc, "entity.player.attack.crit", 0);
		});
		step(5, () -> {
			check("crit replaced", "replaced minecraft:entity.player.attack.crit -> customhitsounds:ding", true);
			play(mc, "entity.player.attack.crit", 0);
			play(mc, "item.mace.smash_ground", 0);
			try {
				// a lag spike must not make a difference
				Thread.sleep(300);
			} catch (InterruptedException e) {
				Thread.currentThread().interrupt();
			}
		});
		step(5, () -> {
			report("mace smash ignored events=" + EVENTS, saw("mace-kept crit") && !saw("replaced"));
			EVENTS.clear();
		});
		step(10, () -> {
			play(mc, "item.mace.smash_ground", 40);
			play(mc, "entity.player.attack.crit", 0);
		});
		step(5, () -> {
			check("far mace smash does not block", "replaced minecraft:entity.player.attack.crit", true);
			play(mc, "entity.player.big_fall", 0);
			play(mc, "block.anvil.land", 0);
		});
		step(5, () -> {
			check("disabled + unrelated sounds untouched", "replaced", false);
			ChsConfig.get().category(HitCategory.BIG_FALL).enabled = true;
			ChsConfig.get().category(HitCategory.BIG_FALL).sound = "customhitsounds:crater,customhitsounds:tumble";
			for (int i = 0; i < 30; i++) play(mc, "entity.player.big_fall", 0);
		});
		step(5, () -> {
			report("a mix picks different sounds", saw("replaced minecraft:entity.player.big_fall -> customhitsounds:crater") && saw("-> customhitsounds:tumble"));
			EVENTS.clear();
			ownFile();
			UserSounds.reload();
			ChsConfig.get().category(HitCategory.CRIT).sound = "file:my_test_hit";
			report("user file resolvable", mc.getSoundManager().getSoundEvent(SoundRouter.resolve("file:my_test_hit")) != null);
			play(mc, "entity.player.attack.crit", 0);
		});
		step(5, () -> {
			check("user file", "replaced minecraft:entity.player.attack.crit -> customhitsounds:file/my_test_hit", true);
			try {
				Files.deleteIfExists(UserSounds.folder().resolve(TEST_FILE));
			} catch (IOException e) {
				report("delete the test file: " + e, false);
			}
			UserSounds.reload();
		});
	}

	private static final String TEST_FILE = "My Test Hit.ogg";

	private static void ownFile() {
		try (InputStream in = SelfTest.class.getResourceAsStream("/assets/customhitsounds/sounds/pop.ogg")) {
			Files.createDirectories(UserSounds.folder());
			Files.copy(in, UserSounds.folder().resolve(TEST_FILE), StandardCopyOption.REPLACE_EXISTING);
		} catch (IOException e) {
			report("write the test file: " + e, false);
		}
	}

	private static void library(Minecraft mc) {
		step(1, () -> {
			java.util.Set<String> specs = new java.util.HashSet<>();
			for (SoundLibrary.Entry e : SoundLibrary.builtIn()) {
				if (!specs.add(e.spec())) report(e.spec() + " is in the list twice", false);
				if (e.spec().equals(SoundLibrary.NONE)) continue;
				String id = e.spec().substring(e.spec().indexOf(':') + 1);
				if (mc.getSoundManager().getSoundEvent(Compat.id("customhitsounds", id)) == null) report("sound event " + id, false);
				boolean file = e.wave().isEmpty() || mc.getResourceManager().getResource(Compat.id("customhitsounds", "sounds/" + id + ".ogg")).isPresent();
				if (!file) report("sound file " + id, false);
				if (!Pictures.of(e).equals(id)) report("picture of " + id, false);
			}
			report("library has " + specs.size() + " sounds", specs.size() > 130);
			report("1.8 hit sound file", mc.getResourceManager().getResource(Compat.mcId("sounds/damage/hit1.ogg")).isPresent());
			report("game sounds listed (" + SoundLibrary.gameSounds().size() + ")", SoundLibrary.gameSounds().size() > 1000);
		});
		// decoding problems end up in the log, where the test script looks for them
		for (SoundLibrary.Entry e : SoundLibrary.builtIn()) {
			step(1, () -> SoundRouter.preview(new CategorySettings(true, e.spec(), 1, 1, 0)));
		}
		step(5, () -> {
			report("every sound played", EVENTS.stream().filter(s -> s.startsWith("preview customhitsounds:")).distinct().count() >= 130);
			EVENTS.clear();
		});
	}

	// ------------------------------------------------------------------ the settings screen, with a real mouse

	private static void screen(Minecraft mc) {
		ChsConfig fresh = ChsConfig.defaults();
		step(1, () -> {
			ChsConfig c = ChsConfig.get();
			c.categories = fresh.categories;
			c.category(HitCategory.CRIT).sound = "customhitsounds:sword_clash";
			c.category(HitCategory.SMALL_FALL).enabled = true;
			Compat.setScreen(ChsConfigScreen.on(null, HitCategory.CRIT));
			request("MOUSE park");
		});
		step(10, () -> report("settings screen", Compat.currentScreen() instanceof ChsConfigScreen));
		double[] before = {0};
		String[] sound = {""};
		// the pictures are drawn on other threads
		step(60, () -> {
		});
		shot("main");
		step(1, () -> before[0] = GuiProbe.scroll(Compat.currentScreen(), "Sounds"));
		mouse("Sounds", "wheel", 0.4, 0.5, 5, 0);
		step(20, () -> report("mouse wheel scrolls the cards", GuiProbe.scroll(Compat.currentScreen(), "Sounds") > before[0] + 100));
		mouse("Sounds", "drag", 0.996, 0.6, 0.996, 0.01);
		step(20, () -> report("scroll bar can be dragged", GuiProbe.scroll(Compat.currentScreen(), "Sounds") < 200));

		mouse("Big fall", "click", 0.3, 0.7, 0, 0);
		mouse("Sounds", "wheel", 0.4, 0.5, 4, 0); // away from the sound that is selected already
		still();
		step(1, () -> {
			EVENTS.clear();
			sound[0] = GuiProbe.sound(Compat.currentScreen(), 1);
		});
		mouse("Sounds/1", "click", 0.4, 0.5, 0, 0);
		step(8, () -> {
			CategorySettings s = ChsConfig.get().category(HitCategory.BIG_FALL);
			report("clicking a card picks it for the selected hit (" + s.sound + ")", s.enabled && s.sound.equals(sound[0]) && saw("preview " + s.sound));
			EVENTS.clear();
		});
		mouse("Sounds/2", "click", 0.92, 0.88, 0, 0);
		step(8, () -> {
			CategorySettings s = ChsConfig.get().category(HitCategory.BIG_FALL);
			report("the speaker only plays (" + EVENTS + ")", saw("preview ") && !saw("preview " + s.sound) && s.sound.equals(sound[0]));
		});
		shot("listen");
		mouse("Sounds/3", "click", 0.92, 0.14, 0, 0);
		step(8, () -> report("+ adds to the mix (" + ChsConfig.get().category(HitCategory.BIG_FALL).sound + ")", ChsConfig.get().category(HitCategory.BIG_FALL).sound.startsWith(sound[0] + ",")));
		shot("mix");

		mouse("Pages/Adjust", "click", 0.5, 0.5, 0, 0);
		shot("adjust");
		step(1, EVENTS::clear);
		mouse("Volume", "drag", 0.95, 0.75, 0.5, 0.75);
		step(12, () -> {
			float v = ChsConfig.get().category(HitCategory.BIG_FALL).volume;
			report("slider can be dragged (volume " + v + ")", v > 0.2f && v < 0.8f);
			report("the sound plays after a slider moved", saw("preview "));
		});
		mouse("Reset", "click", 0.5, 0.5, 0, 0);
		step(6, () -> {
			CategorySettings s = ChsConfig.get().category(HitCategory.BIG_FALL);
			report("reset", s.volume == 1 && !s.enabled && s.sound.equals("customhitsounds:thud"));
		});
		shot("vanilla_sound");
		mouse("Sweep", "click", 0.82, 0.3, 0, 0);
		step(6, () -> report("switch on a tile", ChsConfig.get().category(HitCategory.SWEEP).enabled));

		mouse("Critical hit", "click", 0.3, 0.7, 0, 0);
		mouse("Pages/Sounds", "click", 0.5, 0.5, 0, 0);
		mouse("Groups/Arcade", "click", 0.5, 0.5, 0, 0);
		still();
		step(10, () -> report("groups (" + GuiProbe.sound(Compat.currentScreen(), 0) + ")", SoundLibrary.find(GuiProbe.sound(Compat.currentScreen(), 0)).group() == SoundLibrary.Group.ARCADE));
		shot("group_arcade");
		mouse("Groups/All", "click", 0.5, 0.5, 0, 0);
		mouse("Search", "click", 0.5, 0.5, 0, 0);
		step(1, () -> {
			patience = 100;
			until = () -> GuiProbe.typing(Compat.currentScreen(), "Search");
		});
		step(4, () -> request("KEYS anvil"));
		step(8, () -> report("typing in the search field (" + GuiProbe.text(Compat.currentScreen(), "Search") + ")", "anvil".equals(GuiProbe.text(Compat.currentScreen(), "Search"))));
		step(20, () -> {
		});
		shot("search");
		mouse("Search", "click", 0.92, 0.5, 0, 0);
		step(4, () -> {
			report("search can be emptied", "".equals(GuiProbe.text(Compat.currentScreen(), "Search")));
			ownFile();
		});
		step(30, () -> report("a new file in the folder shows up by itself", SoundLibrary.all().stream().anyMatch(e -> e.spec().equals("file:my_test_hit"))));

		mouse("Pages/Options", "click", 0.5, 0.5, 0, 0);
		mouse("Only my hits", "click", 0.9, 0.5, 0, 0);
		step(6, () -> report("switch on the options page", ChsConfig.get().onlyMyHits));
		shot("options");
		mouse("Custom sounds", "click", 0.8, 0.5, 0, 0);
		step(6, () -> report("mod switch", !ChsConfig.get().enabled));
		step(1, () -> {
			ChsConfig.get().enabled = true;
			ChsConfig.get().onlyMyHits = false;
			ChsConfig.save();
		});
		mouse("Save and close", "click", 0.5, 0.5, 0, 0);
		step(6, () -> report("the cross closes the screen", !(Compat.currentScreen() instanceof ChsConfigScreen)));
	}

	/** Waits until the cards do not move any more. */
	private static void still() {
		step(12, () -> {
			patience = 100;
			until = () -> !GuiProbe.moving(Compat.currentScreen(), "Sounds");
		});
	}

	private static void mouse(String widget, String action, double x1, double y1, double x2, double y2) {
		step(8, () -> {
			double[] box = GuiProbe.find(Compat.currentScreen(), widget);
			if (box == null) {
				report("found " + widget, false);
				return;
			}
			double scale = Minecraft.getInstance().getWindow().getGuiScale();
			String from = Math.round((box[0] + box[2] * x1) * scale) + " " + Math.round((box[1] + box[3] * y1) * scale);
			String to = action.equals("wheel") ? String.valueOf((int) x2) : Math.round((box[0] + box[2] * x2) * scale) + " " + Math.round((box[1] + box[3] * y2) * scale);
			request("MOUSE " + action + " " + from + (action.equals("click") ? "" : " " + to));
		});
	}

	// ------------------------------------------------------------------ tools

	private static void play(Minecraft mc, String sound, double x) {
		SoundInstance s = new SimpleSoundInstance(Compat.mcId(sound), SoundSource.PLAYERS, 1.0f, 1.0f,
			RandomSource.create(), false, 0, SoundInstance.Attenuation.LINEAR, x, 64.0, 0.0, false);
		mc.getSoundManager().play(s);
	}

	private static boolean saw(String fragment) {
		return EVENTS.stream().anyMatch(e -> e.contains(fragment));
	}

	private static void check(String name, String fragment, boolean expected) {
		report(name + " events=" + EVENTS, saw(fragment) == expected);
		EVENTS.clear();
	}

	private static void step(int waitBefore, Runnable r) {
		steps.add(() -> wait = waitBefore);
		steps.add(r);
	}

	/** Asks the test script to do something and waits (at most 15 seconds) for its answer. */
	private static void request(String text) {
		try {
			Path dir = Minecraft.getInstance().gameDirectory.toPath();
			Files.writeString(dir.resolve(REQUESTS), text + "\n", StandardOpenOption.CREATE, StandardOpenOption.APPEND);
			int number = ++requests;
			Path done = dir.resolve(DONE);
			patience = 300;
			until = () -> {
				try {
					return Files.exists(done) && Files.readAllLines(done).size() >= number;
				} catch (IOException e) {
					return false;
				}
			};
		} catch (IOException e) {
			report("request " + text + ": " + e, false);
		}
	}

	private static void shot(String name) {
		step(12, () -> request("SHOT " + name));
	}

	private static void report(String name, boolean ok) {
		if (!ok) failures++;
		System.out.println(TAG + (ok ? "PASS " : "FAIL ") + name);
	}
}
