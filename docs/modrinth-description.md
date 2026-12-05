# Custom Hit Sounds

Change your **hit, crit and fall sounds** to anything you want. Like a hit-sound resource pack, but configurable in-game and no pack to make.

## Features
- **Hit 1, Hit 2, Hit 3** and the **1.8 hit sound** (from Minecraft itself), at the top of the list
- **25 more built-in sounds**: ding, double ding, bell, click, tick, pop, bubble, punch, thwack, slap, snare, heavy smash, metal clank, glass, coin, laser, retro 8-bit, bass kick, oof, bonk, thud, splat, boing, crunch, soft landing
- **Any game sound**: for example the mace smash sound as your crit sound
- **Your own sounds**: drop `.ogg` files in `config/customhitsounds/sounds/`, no resource pack needed
- Volume, pitch and random pitch per sound. Pick several sounds and one plays at random each hit.
- **Mace smash attacks are never changed**
- Only player hit/crit sounds and fall sounds are affected, nothing else
- Only my hits / only my falls / play at my ears options
- Client-side: works on every server

## What can be replaced
Critical hit · Strong hit · Sprint (knockback) hit · Sweep · Weak hit · No-damage hit · Small fall · Big fall · Player hurt (optional)

## How to use
Type **`/chs`** to open the settings, or use the Configure button in Mod Menu. Click the sound name to open the sound list: search it, listen with ▶ and click to pick.

Commands: `/chs set crit customhitsounds:bell`, `/chs set crit minecraft:item.mace.smash_ground`, `/chs set crit file:mysound`, `/chs volume crit 0.8`, `/chs folder`, `/chs reload`, `/chs help`.

## Requirements
Fabric Loader + Fabric API. Mod Menu is optional.

## Open source
Code is MIT, built-in sounds are CC0. Source and issue tracker on GitHub.
