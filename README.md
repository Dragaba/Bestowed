# Bestowed — combat test place

First milestone: a baseplate test place with the core melee kit (M1 combos, class criticals,
block/posture/guard break, parry with stagger and parry-back, dodge roll), three weapon classes
(Light, Medium, Heavy) plus Fists as an unarmed Light weapon, all driven by data, training NPCs and weapon givers.

## Run

```powershell
cd "C:\Users\emili\OneDrive\Documents\Bestowed"
rojo serve
```

Open `BestowedCombatTest.rbxlx` in Studio (or any empty place), click **Connect** in the Rojo
plugin, then press **Play**. To rebuild the place file from scratch: `rojo build -o BestowedCombatTest.rbxlx`.

For the 2-player test: **Test → Clients and Servers**, 2 players, **Start**.

## Controls

| Input | Action |
|---|---|
| Left click (hold to chain) | M1 combo |
| R | Critical attack of your class |
| F tap | Parry (0.2 s window; 0.1 s while staggered) |
| F hold | Block |
| Q | Dodge roll toward your movement (backstep if standing still) |
| LeftShift (hold) or double-tap W (hold) | Sprint (server sets 24 studs/s; pauses during any action) |
| 1–9 / hotbar | Equip / unequip weapon (native Roblox backpack) |
| E at a giver | Take that loadout (resets your character) |

## Layout

```
default.project.json
src/shared  -> ReplicatedStorage.Shared
  CombatConfig    class numbers (combo, timings, knockback, radius, paths, block, critical) and global windows/cooldowns/speeds
  WeaponData      the 10 swords + Fists as data (class, stats, rarity, mesh id, size, grip, optional overrides)
  Loadouts        what each giver NPC hands out
  WeaponClasses   (weapon, kind, combo index) -> concrete attack table; block reduction per weapon
  CombatStates    state names + which inputs each state allows
  Animations      clip names per action + placeholder-pose fallbacks per set
  ClipLibrary     finds clip modules by convention (weapon -> class -> Fists -> Shared -> Default), samples them, attack time warp
  AnimationClips/ generated keyframe clips, one folder per set (Default, RecruitMedium, ...), see animation/AUTHORING.md
  Rig             R6 joint names, rest C0s, hand grip, holster spots
  Net             remote events
src/server  -> ServerScriptService.Server
  Main            bootstrap, forces R6 (StarterCharacter + avatar applied), player loadouts, Studio-only test hook
  StateMachine    Fighter: state, token-based cancelling, posture, attributes for clients
  CombatService   validates inputs, runs attacks / parry / block / dodge, sends FX
  Hitbox          spatial-query sweeps along the blade during active frames
  DamageResolver  i-frames, parry, block, guard break, hit, knockback
  Physics         short LinearVelocity pushes
  WeaponService   builds weapon Tools (R6 grip), gives loadouts, cosmetic handle copies
  HolsterService  sheathed weapons on the body (hip / back) while in the Backpack
  NpcService      Attacker / Parrier / Dodger / Blocker + 4 weapon givers
src/client  -> StarterPlayerScripts.Client
  Main            routes server FX to animations and effects
  InputController input, local prediction, sends inputs
  AnimController  picks clips: locomotion (velocity, Sprinting), Hold, attacks, Equip/Unequip, state holds
  ClipPlayer      layered keyframe player (locomotion < hold < action, per joint, pelvis lock)
  Poses           R6 placeholder poses for slots no clip set provides
  Effects         sounds, highlights, camera shake, parry flash, text pops, class-coloured critical particles
src/character -> StarterCharacterScripts
  Animate         empty on purpose: replaces Roblox's default Animate script
animation/       Blender pipeline (rig dump, build_rig, export_clips, render_preview, make_set, sets/, previews/)
  HUD             health, posture, cooldowns; overhead bars on other fighters
```

## Adding a weapon

1. Add a row to `WeaponData.Weapons` (and its id to `WeaponData.Order`). Pick a `Class` (`Light`,
   `Medium` or `Heavy`) and give it its own `Stats`:
   `Stats = { Damage = 9, PostureDamage = 12, WindupScale = 1.0 }`
   `Damage` and `PostureDamage` are for its M1 hits; `WindupScale` multiplies the class M1 windup
   only (below 1 is shorter, above 1 is longer). The swing and recovery run at the class speed.
   The weapon uses its class's animations (`AnimationClips/<Class>`), so no clips are needed.
2. Add its id to a loadout in `Loadouts.List`.

No combat code changes.

The **class** (`CombatConfig.Classes`) defines what every weapon of that class shares: combo length,
base timings (windup / active / recovery / final recovery), knockback, hitbox radius, M1 swing paths,
block damage reduction and the class **critical attack**. Every weapon of a class uses the class
critical as-is (it is not scaled by `Stats`) unless the weapon overrides it.

A weapon may override these optional fields (otherwise the class value is used):

| Field | Effect |
|---|---|
| `BlockReduction` | damage reduction while blocking |
| `Critical` | its own critical attack table (same shape as a class `Critical`) |
| `M1Paths` | its own list of M1 swing paths |
| `Reach` | fixed reach in studs instead of arm + blade length |

`Fists` is the unarmed weapon: `Unarmed = true`, class `Light`, no Tool and no mesh, and not in
`WeaponData.Order`. It is what a fighter uses with nothing equipped (`WeaponData.Resolve` falls back
to it for an empty or unknown id). It overrides the critical (Uppercut), the M1 paths, the block
reduction and uses a fixed `Reach`. Its animations are the `Fists` clip set; any weapon id can get its
own clip set (`AnimationClips/<WeaponId>`), looked up before the class set.

## Sword meshes

All 10 swords are imported (Studio Import 3D from `Sword_Collection_10_Optimized\GLB`) and their
mesh ids are in `WeaponData`. A weapon without a `MeshId` falls back to a placeholder blade of the
real size. The server sizes each mesh to `Size`, so importer scale doesn't matter.

Textures: scripts can't fill `SurfaceAppearance` maps at runtime, so every sword clones
`src/server/SwordAppearance.rbxmx` (base color + metalness + roughness of the shared atlas).
Keep its ids in sync with `WeaponData.SharedTextures`.

To add a new model: import it with Studio's Import 3D, delete the copy it drops into Workspace,
and put its mesh id in the weapon's `MeshId`.

## Animations (R6)

Every character is R6. Roblox's Animate script is replaced by an empty one, and our own keyframe
player animates every fighter on every client (no Animation assets: they can't be uploaded for
this place). Clips are made in Blender from Python set scripts and exported as Luau modules:

```powershell
& "C:Program FilesBlender FoundationBlender 5.2lender.exe" -b --python-exit-code 1 --python animation/make_set.py -- RecruitMedium
```

That writes `src/shared/AnimationClips/<Set>/*.luau` (picked up automatically, no registration),
preview sheets in `animation/previews/<Set>/` and checks the clips. Read `animation/AUTHORING.md`
before writing a set (axes, clip names, markers, layering, grips, quality bar).

- Sets resolve weapon id -> class -> `Fists` -> `Shared` -> `Default`; with no weapon drawn everyone
  uses the `Default` Idle / Walk / Run. Slots with no clip anywhere fall back to `src/client/Poses.luau`.
- Attack clips carry `WindupEnd` / `StrikeEnd` markers and are time-warped to the server timing
  (`WeaponClasses.BuildAttack`), so the hitbox and the visible cut line up for any weapon speed.
- Layers: locomotion < hold (weapon stance) < action, per joint, so you can swing while walking.
- Reference sets: `Default` (Idle, Walk, Run, Jump, Fall) and `RecruitMedium` (full weapon set).
- Critical windups get class-coloured particles on the weapon (Light cyan, Medium gold, Heavy
  red-orange, Fists white), with a burst at the strike.
- Sheathed weapons show on the body (Light / Medium left hip, Heavy on the back).

R6 is forced by `Main.server.luau` (a plain R6 StarterCharacter, then the player's avatar is applied
with `Humanoid:ApplyDescription`). `default.project.json` also sets `StarterPlayer.GameSettingsAvatar
= R6`, which a rebuilt place file keeps, but scripts and the Rojo plugin can't write that property
live and this Studio version doesn't apply it to play tests, so the StarterCharacter is what counts.
Shift-lock is turned off (`EnableMouseLockOption = false`) because LeftShift is sprint.

## Known limits

- Only `Default` and `RecruitMedium` have authored clips yet; other weapons use the R6 placeholder
  poses until their sets exist. Built-in Studio sounds.
- Equip / Unequip clips are cosmetic: the Tool appears / the holster copy shows at once, the clip
  plays around it.
- R6 via StarterCharacter: R15-only avatar items (layered clothing, R15 body parts) don't show.
- Players' dodge movement is applied on their own client (the server only grants i-frames).
- No stamina system by design (cooldowns only for now).
