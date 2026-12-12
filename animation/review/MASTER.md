# Bestowed animation quality review

For the implementation agent, the [Claude animator handoff](CLAUDE-ANIMATOR-HANDOFF.md) turns the eight scored critiques into an ordered correction pass with before/after acceptance checks.

**Scope:** 8 attack groups (19 clips across 4 weapons) reviewed in depth, plus a quick visual pass on 5 Heavy class clips. All findings come from Blender renders and measurements. No Roblox Studio check was done during the review.

**Biggest problems found:** Recruit's critical thrust ends aimed sideways, and Watchman's M1 cuts move too late in their active frames. Both were fixed in commit `3919125` and confirmed in a Studio play test on 2026-11-28 (standing still, 60 FPS; moving legs not tested). Gilded's two-handed grip held up in every sampled attack.

## Scores and status

| Weapon | M1 chain | Critical | First correction | Status |
|---|---:|---:|---|---|
| RecruitMedium | [6/10](RecruitMedium-combo.md) | [4/10](RecruitMedium-critical.md) | Aim the Piercing Thrust down the target lane. | Critical aim fixed (`3919125`). Combo open. |
| WatchmanMedium | [4/10](WatchmanMedium-combo.md) | [5/10](WatchmanMedium-critical.md) | Spread the four cuts across their active windows. | M1 spacing fixed (`3919125`). Critical open. |
| WayfarerMedium | [6/10](WayfarerMedium-combo.md) | [6/10](WayfarerMedium-critical.md) | Show the weapon-side start of M1_3 before the forward sweep. | Open |
| GildedRiftblade | [7/10](GildedRiftblade-combo.md) | [6/10](GildedRiftblade-critical.md) | Start the critical descent earlier, keeping the two-hand grip. | Open |

Scores are from the original review and have not been re-scored after fixes.

The Heavy [ground locomotion](Heavy-ground.md) and [ready stance and Block](Heavy-guard.md) got a visual pass only, with no scores. Each of the 8 attack reports has an implementation brief, acceptance criteria and a rebuild command.

## Recommended correction order

1. **Fix medium thrust aim.**
   - Recruit: was 52.65° left of facing. **Fixed:** now 6.2°, tip 0.66 stud off the lane.
   - Watchman: 38.75° left of facing. Open.
   - Wayfarer: blade yaw is near zero, but the tip sits 1.37 studs right. Open.

   Check blade angle and tip position separately. Compare the overhead sheets: [Recruit](context/RecruitMedium/sheet-02.png), [Watchman](context/WatchmanMedium/sheet-02.png), [Wayfarer](context/WayfarerMedium/sheet-02.png).
2. **Re-space active motion.** Keep windup lengths. Change the outgoing ease or add a passing pose. See [measured trajectories](metrics.tsv).
   - Watchman M1: at f18, 55% of active time had passed but only 2.5–5.3% of the tip path was covered. **Fixed:** now 44/29/36/42% for M1_1–M1_4 in Blender, 44/28/35/44% in Studio.
   - Medium criticals: all three covered under 2% of the tip path in the first 4 of 9 active frames. Recruit **fixed**. Watchman and Wayfarer open.
   - Gilded critical: at f59, 5 of 9 strike frames in, the tip is still slightly above its windup height. Open.
3. **Keep the next attack readable.** Wayfarer M1_3 hides its weapon-side chamber. Gilded M1_1 and M1_2 look almost the same on screen. Both chains already keep the upper body continuous, so change the path through the join before changing the shared end pose. Open.
4. **Recover through the body.** Several finishers and criticals hold the low contact pose, then raise sword and torso together. Instead, start the chest back over the support leg while the weapon is still extended. Feet sink into the floor in Recruit Critical (−0.29 stud) and Gilded Critical (−0.22 stud). Confirm which part of each contact is planted before editing keys. Recruit Critical foot **fixed** (lowest sole −0.048 stud in Blender, never below standing idle in Studio; working tree, not committed). Gilded and the chest-first recovery are open.

## Review groups

Each weapon has a combo group and a separate critical group. Holding M1 chains the numbered hits. R starts the critical, which has its own windup, active window and cooldown. Hold is the start and end pose for armed attacks. Equip and Unequip are reviewed as a pair per weapon. They play on separate Tool events.

| Sets | What to review |
|---|---|
| RecruitMedium, WatchmanMedium, WayfarerMedium | Four-hit M1 chain: three alternating sweeps and a vertical finisher. Separate Piercing Thrust critical. |
| GildedRiftblade, RecruitGreatsword, WatchmanGreatsword, WayfarerGreatsword | Three-hit M1 chain: opposing sweeps and a downward finisher. Separate guard-breaking Slamdown. Check both hands on the weapon's own hilt through windup and active frames. |
| SilverScout, Needle, Swiftsilver | Four-hit chain: sweep, reverse sweep, thrust, finishing sweep. Separate Quick Stab critical. |
| Fists | Four-hit unarmed chain: three thrusts and a finishing sweep. Separate rising Uppercut critical. Block uses the unarmed guard. |
| Shared | Parry and Roll each have their own input. Hitstun, Stagger and GuardBroken show different hit outcomes; compare them for readability. They never play as a sequence. |
| Default | Ground movement (Idle, Walk, Run). Separate airborne transition (Jump, Fall) back to ground movement. |
| Light, Medium, Heavy | Per class: Idle, Walk, Run, Hold (ready stance) and Block. All ten swords have their own Hold, so check which clip actually plays before blaming a class pose. |
| RecruitMedium locomotion and defense | Its own Walk, Run and Block override Medium. Idle falls back to Medium. Check its Hold over locomotion and its Hold-to-Block transition. |
| All ten sword sets | Equip and Unequip around Hold. Light and Medium draw from the left hip. Heavy draws from the back, over the right shoulder. The Tool changes at clip start. |

## Timing reference

| Medium sword | M1 windup / active / recovery (s) | Finisher recovery (s) | Critical windup / active / recovery (s) |
|---|---|---|---|
| Recruit | 0.220 / 0.120 / 0.150 | 0.450 | 0.500 / 0.150 / 0.400 |
| Watchman | 0.231 / 0.126 / 0.1575 | 0.4725 | 0.500 / 0.150 / 0.400 |
| Wayfarer | 0.220 / 0.120 / 0.150 | 0.450 | 0.500 / 0.150 / 0.400 |

All three medium sets put both markers on the server boundaries. Watchman's clips run 0.0005 s past the server total (0.515 s for M1_1–M1_3, 0.830 s for the finisher). This is a capture-alignment note, not an animation problem. The critical ignores the weapon's M1 speed multiplier.

[Attack timing comparison](attacks.tsv) lists all 51 attacks: authored windup end, strike end and clip end, their server equivalents, phase lengths and hitbox paths. Values come from the exported clips, `CombatConfig` and `WeaponData`, using the rules in `WeaponClasses.BuildAttack`, and match the repo's timing dump to its rounding.

[Clip inventory](clips.tsv) lists all 110 clips in 16 sets: equipment, duration, loop flag, keyed joints and frame range at 60 fps. Some endpoints fall between whole frames.

## How the client plays clips

These rules matter when judging transitions:

- Attacks fade in over 0.06 s and fade out over 0.25 s when done. A new action also fades the old one out.
- Hold blends over 0.2 s and drops out while running.
- At the attack move speed of 9 studs/s, Walk plays at 9/16 speed (if the character really moves at 9 studs/s).
- Pelvis lock counter-rotates a hip only when the winning RootJoint layer is above that hip's layer. Root translation still moves the legs.
- RightGrip follows the Tool weld as it appears and disappears.

Check both a settled attacking walk and the sprint-to-attack transition.

## What the evidence covers

**Captures:** Blender Workbench renders using the authored curves, each set's real mesh, the R6 hierarchy and preview pelvis-lock constraints. The sword is parented to RightGrip. Each capture folder has labeled PNGs, numbered sheets, a frame index and world-space joint measurements. Coverage: all 871 whole frames and every exact phase endpoint (914 labeled samples) across the 19 clips, plus 1,160 frames of eight layered sequences from sprint to attack and back to Walk/Hold.

**Motion CSVs:** joint orientations (quaternions), tip positions, velocities, angular speeds and accelerations. Very short fractional-frame steps can inflate peak values. Tip yaw is positive toward the character's left, measured from root facing. Ground depth uses the lowest mesh vertex, including foot corners. Targets and tolerances in the briefs are review goals, not measured limits.

**Moving sequences:** model buffered inputs, the phase time-warp, per-joint track weights, a Run-to-Walk switch at attack start, one gait phase, pelvis counter-rotation and the final release. The root stays fixed in space.

**Not verified:** live velocity changes, scheduling, avatar proportions, weld creation, hit registration and foot slip on a moving character. All of these need Studio. Full Equip/Unequip cycles have not been rated; only their entry poses were sampled.

## Remaining review work

The review stopped after Gilded to save budget. 91 clips have no full review (5 of them got the Heavy skim). Resume in this order:

1. Recruit, Watchman and Wayfarer Greatsword combos and criticals
2. Light class and its daggers
3. Fists
4. Shared
5. Locomotion
6. Equip/Unequip

See [coverage and reproducibility](PROGRESS.md).
