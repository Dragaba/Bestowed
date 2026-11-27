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
  Animations      animation slots per weapon (Fists), class and shared (real Id or placeholder pose name)
  Net             remote events
src/server  -> ServerScriptService.Server
  Main            bootstrap, player loadouts, Studio-only test hook
  StateMachine    Fighter: state, token-based cancelling, posture, attributes for clients
  CombatService   validates inputs, runs attacks / parry / block / dodge, sends FX
  Hitbox          spatial-query sweeps along the blade during active frames
  DamageResolver  i-frames, parry, block, guard break, hit, knockback
  Physics         short LinearVelocity pushes
  WeaponService   builds weapon Tools, gives loadouts
  NpcService      Attacker / Parrier / Dodger / Blocker + 4 weapon givers
src/client  -> StarterPlayerScripts.Client
  Main            routes server FX to animations and effects
  InputController input, local prediction, sends inputs
  AnimController  real animations or procedural placeholder poses
  Poses           placeholder pose library
  Effects         sounds, highlights, camera shake, parry flash, text pops
  HUD             health, posture, cooldowns; overhead bars on other fighters
```

## Adding a weapon

1. Add a row to `WeaponData.Weapons` (and its id to `WeaponData.Order`). Pick a `Class` (`Light`,
   `Medium` or `Heavy`) and give it its own `Stats`:
   `Stats = { Damage = 9, PostureDamage = 12, Speed = 1.0 }`
   `Damage` and `PostureDamage` are for its M1 hits; `Speed` multiplies the class attack times
   (below 1 is faster, above 1 is slower).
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
reduction and uses a fixed `Reach`. Its animations live in `Animations.Weapons.Fists`; any weapon id can
get its own animation slots there (looked up before the class slots).

## Sword meshes

All 10 swords are imported (Studio Import 3D from `Sword_Collection_10_Optimized\GLB`) and their
mesh ids are in `WeaponData`. A weapon without a `MeshId` falls back to a placeholder blade of the
real size. The server sizes each mesh to `Size`, so importer scale doesn't matter.

Textures: scripts can't fill `SurfaceAppearance` maps at runtime, so every sword clones
`src/server/SwordAppearance.rbxmx` (base color + metalness + roughness of the shared atlas).
Keep its ids in sync with `WeaponData.SharedTextures`.

To add a new model: import it with Studio's Import 3D, delete the copy it drops into Workspace,
and put its mesh id in the weapon's `MeshId`.

## Known limits

- Placeholder poses and built-in Studio sounds; animation slots are in `src/shared/Animations.luau`.
- Players' dodge movement is applied on their own client (the server only grants i-frames).
- No stamina system by design (cooldowns only for now).
