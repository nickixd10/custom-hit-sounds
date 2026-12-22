package com.customhitsounds.command;

import static com.customhitsounds.compat.Compat.argument;
import static com.customhitsounds.compat.Compat.literal;

import com.customhitsounds.CustomHitSounds;
import com.customhitsounds.compat.Compat;
import com.customhitsounds.config.CategorySettings;
import com.customhitsounds.config.ChsConfig;
import com.customhitsounds.gui.ChsConfigScreen;
import com.customhitsounds.sound.HitCategory;
import com.customhitsounds.sound.SoundLibrary;
import com.customhitsounds.sound.SoundRouter;
import com.customhitsounds.sound.UserSounds;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.FloatArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.exceptions.SimpleCommandExceptionType;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import java.util.Locale;
import net.fabricmc.fabric.api.client.command.v2.FabricClientCommandSource;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;

/**
 * /customhitsounds (alias /chs)
 */
public final class ChsCommands {
	private static final SimpleCommandExceptionType UNKNOWN_CATEGORY =
		new SimpleCommandExceptionType(Component.literal("Unknown category. Try: crit, strong, knockback, sweep, weak, nodamage, hurt, small_fall, big_fall"));

	private static final SuggestionProvider<FabricClientCommandSource> CATEGORIES = (ctx, builder) -> {
		for (HitCategory c : HitCategory.values()) builder.suggest(c.id);
		return builder.buildFuture();
	};

	private static final SuggestionProvider<FabricClientCommandSource> SOUNDS = (ctx, builder) -> {
		String remaining = builder.getRemaining().toLowerCase(Locale.ROOT);
		for (SoundLibrary.Entry e : SoundLibrary.all()) {
			if (e.spec().toLowerCase(Locale.ROOT).startsWith(remaining)) builder.suggest(e.spec());
		}
		return builder.buildFuture();
	};

	private ChsCommands() {}

	public static void register(CommandDispatcher<FabricClientCommandSource> dispatcher) {
		for (String name : new String[]{"customhitsounds", "chs"}) {
			dispatcher.register(literal(name)
				.executes(ctx -> {
					CustomHitSounds.openLater(new ChsConfigScreen(null));
					return 1;
				})
				.then(literal("help").executes(ChsCommands::help))
				.then(literal("reload").executes(ctx -> {
					CustomHitSounds.reloadAll();
					ok(ctx, "Reloaded config and " + UserSounds.names().size() + " sound file(s).");
					return 1;
				}))
				.then(literal("folder").executes(ctx -> {
					Compat.openFolder(UserSounds.folder());
					ok(ctx, "Opened " + UserSounds.folder());
					return 1;
				}))
				.then(literal("list").executes(ChsCommands::list))
				.then(literal("sounds").executes(ChsCommands::sounds))
				.then(literal("toggle").executes(ctx -> {
					ChsConfig c = ChsConfig.get();
					c.enabled = !c.enabled;
					ChsConfig.save();
					ok(ctx, "Custom Hit Sounds " + (c.enabled ? "enabled" : "disabled") + ".");
					return 1;
				}))
				.then(literal("set").then(argument("category", StringArgumentType.word()).suggests(CATEGORIES)
					.then(argument("sound", StringArgumentType.greedyString()).suggests(SOUNDS).executes(ctx -> {
						HitCategory cat = category(ctx);
						CategorySettings s = ChsConfig.get().category(cat);
						String spec = StringArgumentType.getString(ctx, "sound").trim();
						s.sound = spec;
						s.enabled = true;
						ChsConfig.save();
						ok(ctx, cat.displayName + " -> " + SoundLibrary.describe(spec));
						warnIfMissing(ctx, spec);
						return 1;
					}))))
				.then(literal("enable").then(argument("category", StringArgumentType.word()).suggests(CATEGORIES).executes(ctx -> setEnabled(ctx, true))))
				.then(literal("disable").then(argument("category", StringArgumentType.word()).suggests(CATEGORIES).executes(ctx -> setEnabled(ctx, false))))
				.then(literal("volume").then(argument("category", StringArgumentType.word()).suggests(CATEGORIES)
					.then(argument("value", FloatArgumentType.floatArg(0f, 1f)).executes(ctx -> {
						HitCategory cat = category(ctx);
						ChsConfig.get().category(cat).volume = FloatArgumentType.getFloat(ctx, "value");
						ChsConfig.save();
						ok(ctx, cat.displayName + " volume set to " + FloatArgumentType.getFloat(ctx, "value"));
						return 1;
					}))))
				.then(literal("pitch").then(argument("category", StringArgumentType.word()).suggests(CATEGORIES)
					.then(argument("value", FloatArgumentType.floatArg(0.5f, 2f)).executes(ctx -> {
						HitCategory cat = category(ctx);
						ChsConfig.get().category(cat).pitch = FloatArgumentType.getFloat(ctx, "value");
						ChsConfig.save();
						ok(ctx, cat.displayName + " pitch set to " + FloatArgumentType.getFloat(ctx, "value"));
						return 1;
					}))))
				.then(literal("preview").then(argument("category", StringArgumentType.word()).suggests(CATEGORIES).executes(ctx -> {
					SoundRouter.preview(ChsConfig.get().category(category(ctx)));
					return 1;
				})))
				.then(literal("test").then(argument("sound", StringArgumentType.greedyString()).suggests(SOUNDS).executes(ctx -> {
					CategorySettings s = new CategorySettings(true, StringArgumentType.getString(ctx, "sound"), 1f, 1f, 0f);
					warnIfMissing(ctx, s.sound);
					SoundRouter.preview(s);
					return 1;
				})))
			);
		}
	}

	private static HitCategory category(CommandContext<FabricClientCommandSource> ctx) throws CommandSyntaxException {
		HitCategory c = HitCategory.byId(StringArgumentType.getString(ctx, "category"));
		if (c == null) throw UNKNOWN_CATEGORY.create();
		return c;
	}

	private static int setEnabled(CommandContext<FabricClientCommandSource> ctx, boolean enabled) throws CommandSyntaxException {
		HitCategory cat = category(ctx);
		ChsConfig.get().category(cat).enabled = enabled;
		ChsConfig.save();
		ok(ctx, cat.displayName + (enabled ? " enabled." : " disabled (vanilla sound)."));
		return 1;
	}

	private static int list(CommandContext<FabricClientCommandSource> ctx) {
		ChsConfig c = ChsConfig.get();
		ctx.getSource().sendFeedback(Component.literal("Custom Hit Sounds: " + (c.enabled ? "ON" : "OFF")).withStyle(ChatFormatting.LIGHT_PURPLE));
		for (HitCategory cat : HitCategory.values()) {
			CategorySettings s = c.category(cat);
			ctx.getSource().sendFeedback(Component.literal(" " + cat.id + ": ").withStyle(ChatFormatting.GRAY)
				.append(Component.literal(s.enabled ? SoundLibrary.describe(s.sound) : "vanilla")
					.withStyle(s.enabled ? ChatFormatting.LIGHT_PURPLE : ChatFormatting.DARK_GRAY))
				.append(Component.literal(s.enabled ? String.format(Locale.ROOT, "  (vol %.2f, pitch %.2f)", s.volume, s.pitch) : "")
					.withStyle(ChatFormatting.DARK_GRAY)));
		}
		return 1;
	}

	private static int sounds(CommandContext<FabricClientCommandSource> ctx) {
		ctx.getSource().sendFeedback(Component.literal("Available sounds (or type any sound id):").withStyle(ChatFormatting.LIGHT_PURPLE));
		for (SoundLibrary.Entry e : SoundLibrary.all()) {
			ctx.getSource().sendFeedback(Component.literal(" " + e.spec()).withStyle(ChatFormatting.LIGHT_PURPLE)
				.append(Component.literal("  " + e.name()).withStyle(ChatFormatting.GRAY)));
		}
		return 1;
	}

	private static int help(CommandContext<FabricClientCommandSource> ctx) {
		String[] lines = {
			"/chs - open the settings screen",
			"/chs set <category> <sound> - choose a sound (comma separate several for random)",
			"/chs enable|disable <category>",
			"/chs volume|pitch <category> <value>",
			"/chs preview <category>  /chs test <sound>",
			"/chs list  /chs sounds  /chs toggle",
			"/chs folder - open the folder for your own .ogg files",
			"/chs reload - reload config and sound files"
		};
		for (String l : lines) ctx.getSource().sendFeedback(Component.literal(l).withStyle(ChatFormatting.GRAY));
		return 1;
	}

	private static void warnIfMissing(CommandContext<FabricClientCommandSource> ctx, String spec) {
		for (String part : spec.split(",")) {
			String p = part.trim();
			if (p.regionMatches(true, 0, "file:", 0, 5)) {
				if (!UserSounds.exists(p.substring(5).trim())) {
					warn(ctx, "No file '" + p.substring(5).trim() + ".ogg' in the sounds folder (use /chs folder, then /chs reload).");
				}
			} else if (!p.equalsIgnoreCase("none") && !p.isEmpty()) {
				var id = SoundRouter.resolve(p);
				if (id == null) {
					warn(ctx, "'" + p + "' is not a valid sound id.");
				} else if (Minecraft.getInstance().getSoundManager().getSoundEvent(id) == null) {
					warn(ctx, "Sound '" + id + "' does not exist (missing resource pack?).");
				}
			}
		}
	}

	private static void ok(CommandContext<FabricClientCommandSource> ctx, String msg) {
		ctx.getSource().sendFeedback(Component.literal("[Custom Hit Sounds] ").withStyle(ChatFormatting.LIGHT_PURPLE)
			.append(Component.literal(msg).withStyle(ChatFormatting.WHITE)));
	}

	private static void warn(CommandContext<FabricClientCommandSource> ctx, String msg) {
		ctx.getSource().sendFeedback(Component.literal("[Custom Hit Sounds] ").withStyle(ChatFormatting.LIGHT_PURPLE)
			.append(Component.literal(msg).withStyle(ChatFormatting.RED)));
	}
}
