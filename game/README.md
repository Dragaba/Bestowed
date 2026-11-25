# Bestowed (working project)

Built from **Test Game v04** (native Tools, procedural poses, dummies) and wired to
**CombatShared** (posture, combos, weapon classes), which no earlier snapshot used.

## Run

```powershell
cd game
rojo serve
```

Connect with the Rojo Studio plugin in an empty Baseplate, then press Play.
Or build a place file: `rojo build -o Bestowed.rbxlx`.

## Layout

| Path | What |
|---|---|
| `src/ReplicatedStorage/CombatShared.lua` | All tunables: combat timings, weapons, blessing moves, loadouts, dummy stats |
| `src/ServerScriptService/BestowedServer.server.lua` | Remotes, loadouts, input, blessing bolt |
| `src/ServerScriptService/Modules/Combat.lua` | Fighter state + `resolveHit` (i-frames, block cone, parry, chip, posture, guard break, hitstun, knockback), M1 combos |
| `src/ServerScriptService/Modules/World.lua` | Arena, spawn, weapon stands, training dummies |
| `src/ServerScriptService/Modules/Tools.lua` | Placeholder weapon / blessing Tools built from CombatShared |
| `src/StarterPlayer/StarterPlayerScripts/BestowedClient.client.lua` | Input, procedural poses, dodge/knockback push, VFX, HUD |

## Controls

1-0 equip · Click attack/cast · F hold to block (pressing F just before a hit = parry) · Q dodge (toward movement) · E at a weapon stand.

## What works

- **Weapons:** Fists, Dagger, Rapier, Sword and Greatsword, each with its own damage, range, swing arc, wind-up, combo length, end lag and posture damage. Pick one from the stands behind spawn; the choice is kept when you respawn.
- **Combos:** the M1 chain counts up, resets after `M1Reset` seconds, and the last hit has end lag and knockback. A swing still winding up is cancelled if you get stunned, parried or dodge.
- **Block:** works in a front cone, lets 20% chip damage through, slows you to walk speed 8, and builds posture.
- **Posture:** full posture means a guard break and a 2 s stun. Posture regenerates after 2 s without being hit, and a parry refunds some of it.
- **Parry:** a 0.28 s window when F is pressed, with a 0.9 s cooldown so it can't be spammed. Parrying a melee hit staggers the attacker for 1.4 s.
- **Dodge:** i-frames, a cooldown, and a push in the direction you're moving.
- **Hitstun:** briefly stops you moving, jumping and acting.
- **Dummies:** two attack dummies with readable wind-ups, and one guard dummy that always blocks, for practising guard breaks. Each shows HP and posture bars.
- **HUD:** HP bar, posture bar (turns red near full), current weapon, and status (stunned or guarding).

## Not built yet

- The individual blessing moves in `CombatShared.Moves` (Fire Call, Water Javelin, etc.). Fire, Water and Wind still use one shared placeholder bolt.
- Loadout and blessing selection, character selection, the spawn island, NPCs that hand out weapons, and the other islands.
- Real weapon models (the Cannon Greatsword `.glb` is in `snapshots/`), uploaded animations, touch controls, and saving progress with DataStore.
