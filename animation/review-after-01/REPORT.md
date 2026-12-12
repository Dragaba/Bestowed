# Correction pass 01: implementation report for the animation director

All three passes from [CLAUDE-ANIMATOR-HANDOFF.md](../review/CLAUDE-ANIMATOR-HANDOFF.md) are implemented across the eight scored groups.

**Where to look:**
- [compare.html](compare.html) shows each capture sheet before and after, side by side, with the same frames, cameras and tools.
- Every group has a 60 fps real-time player for both versions. The links are in compare.html, and the files are `../review/sequence/<Set>/<group>/play.html` (before) and `sequence/<Set>/<group>/play.html` (after).
- All measurements below are from Blender unless marked as Studio.

**What was kept:**
- Combat timings did not change. Every WindupEnd/StrikeEnd marker, clip duration, server phase and hitbox path is the same.
- Holsters, Equip/Unequip, the R6 rig and the one-handed RightGrip are untouched. Hips stay unkeyed on the upper-body hits.
- `verify.mjs` reproduces the baseline coverage: 19 clips, 871 integer frames, 914 samples and 1,160 sequence frames.

**Files:**
- Set scripts edited: `animation/sets/RecruitMedium.py`, `WatchmanMedium.py`, `WayfarerMedium.py`, `GildedRiftblade.py`.
- Regenerated clips: `src/shared/AnimationClips/<Set>/*.luau`.
- The pre-edit `.blend` files are saved in [blend-before/](blend-before/).
- [metrics.tsv](metrics.tsv) holds the after values; compare it with [../review/metrics.tsv](../review/metrics.tsv).

## Pass 1: the three medium thrusts (contact f39)

| Critical | Blade yaw at f39 (target ≤ 10°) | Tip lateral at f39 (target ≤ 1.1) | Tip path done by f34 | Lowest sole (target ≥ −0.05) |
|---|---|---|---|---|
| Recruit | 52.65° → **6.2°** (Studio 6.1°) | 3.02 → **0.66** (Studio 0.66) | 1.6% → **32.6%** | −0.29 → **−0.05** (Studio: never below idle) |
| Watchman | 38.75° → **4.1°** | 1.95 → **0.72** | 1.7% → **40.4%** | −0.20 → **−0.04** |
| Wayfarer | 0.0° → **9.2°** | 1.37 → **0.45** | 2.0% → **49.6%** | −0.24 → **−0.04** |

**Recruit** (commits `3919125`, `62a766b`):
- Edits:
  - The chamber shoulder yaw now points the low draw down the lane.
  - New passing key at 0.567 s.
  - The ease out of W is Quad.In.
  - At extension the shoulder counter-yaws the chest.
  - The root no longer drops, so the feet stay on the floor.
- The thrust stays inside 0.99 stud of the lane for the rest of the active window, measured in Studio.

**Watchman:**
- Edits:
  - Both warning beats are kept: the 0.16 s salute and the 0.36 s chamber.
  - The chamber root is raised.
  - The ease out of W is Quad.In.
  - New passing key at 0.567 s: the chest drives before the hand.
  - At extension the shoulder counter-yaws the chest.
  - The 0.81 s near-repeat of the contact pose is replaced by a short lockout at 0.71 s, then a withdraw key at 0.86 s. The hand draws back toward the right chest while the hips still carry the weight.
- Withdrawal visibly starts around f46 (0.77 s).

**Wayfarer:**
- Edits:
  - The upright presentation, wide off arm and straight blade are kept.
  - The ease out of W is Quad.In.
  - New passing key at 0.567 s.
  - The contact key turns the chest more and counter-yaws the shoulder, so the hand moves inward.
  - New partial key at 0.72 s on the shoulder and grip starts the withdrawal.
  - The 0.81 s key now pulls back instead of repeating contact.
  - New 0.93 s key keeps the trailing foot planted.
  - The root is raised so the driving foot no longer sinks at f37: −0.24 → +0.01.
- Hand travel f30→f34 is 0.03 → 0.98 stud.
- **Short of target:** the hand moved inward 0.28 stud against a 0.3–0.5 target. Moving it further pushes blade yaw past 10°, because yaw follows chest and shoulder yaw degree for degree. The tip is well inside the lane.

## Pass 2: M1 chain rhythm

**Watchman (compact, four decisive cuts)**

Tip path covered by f18 (target ≥ 25%):

| Hit | Before | After |
|---|---:|---:|
| M1_1 | 5.3% | 43.9% |
| M1_2 | 2.5% | 28.8% |
| M1_3 | 4.4% | 35.6% |
| M1_4 | 5.1% | 42.4% |

- Peak active tip speed fell from 430–660 to 130–204 studs/s, so the cut is spread across the window instead of snapping at the end.
- M1_2 now passes through several readable angles between f15 and f21.42: pitch 73 → 56 → 41 → 27 → 13, yaw 151 → 42 → 4 → −32 → −84.
- Each catch now exits differently:
  - M1_1 keeps sweeping left.
  - M1_2 drops the tip to the right.
  - M1_3 drops the wrist while the chest starts rising.
- END_1/2/3 and the deliberate windups are kept.

**Recruit (one phrase)**
- M1_1 and M1_2 have a passing key at 0.280 s with the hand at the sternum and the point forward. The shoulder swing at W is smaller.
- The tip now crosses forward at f17.4 and f17.0, about 0.29 s. Before, it crossed at f18.8 and f18.5.
- At f17 the tip angle is −67° → −17° on M1_1 and +61° → −4° on M1_2.
- The M1_2 wrist lift now happens inside the W+A+0.07 key, with the shoulder leading. The tip is up by f23, which removes the late second lift. HIGH_RIGHT and M1_3's high-to-low shape are kept.
- M1_4:
  - The chest starts back at about 0.47 s.
  - At 0.59 s the chest is up (neck at rest height) while the point is still low (1.33 high).
  - The 0.44 s and 0.59 s silhouettes are distinct.
  - The right foot's lowest point went from −0.17 to −0.05.

**Wayfarer (wide flourish, legible next cut)**
- The M1_2 overhead roll is kept.
- M1_3 used to finish loading behind the body on the left. It now loads outside the right shoulder: at W the tip is at x −3.11 and z 7.72 (was +3.10 and 3.99).
- A new passing key at 0.28 s puts the point forward at f17 (y −5.12).
- M1_4 descent by f17 is 2.2% → 36.6%, with the tip ahead of the face. The ease out of W is Quad.In.
- During the M1_4 landing (f33–47) the lowest foot point is −0.19 → −0.05 or better.
- The outward flourish after impact is kept.

**Gilded Riftblade (opposed crescents into a centred overhead)**
- HIGH_L_END, R_READY and the two-hand grip are kept.
- M1_2 has a new high-left reload at 0.17 s: both fists rise and move back (wrist z 3.46 → 3.77), and the tip opens farther left and back.
- Both crescents get a forward passing waypoint at 0.455 s:
  - M1_1 tip angle is 49° → 0°.
  - M1_2 tip angle is −45° → 0°.
- M1_3 root is raised: the lowest foot point is −0.17 → −0.06.
- Left-fist grip error stays at a maximum of 0.11–0.14 stud on every hit, the same as before.

## Pass 3: Slamdown

- `top2` ease is now Quad.In (was Quint.In).
- New solved waypoint `mid` at 0.975 s.
- The slam and recovery root is raised: the lowest foot point after the slam is −0.22 → −0.05.

| Measure | Before | After |
|---|---|---|
| Tip height at f54 (release) | 9.50 | 9.50 |
| Tip height at f59 | 9.60 (still above release) | **7.08**, about 5 studs ahead of the face |
| Tip height at f63 | 0.19 | 0.36 |
| Tip path covered at mid-strike | 8.7% | 51.8% |
| Peak tip speed | 278 studs/s at f63 | 206 studs/s at f60 |
| Left-fist error, f0–63 (target ≤ 0.5) | 0.111 | 0.118 |

- In recovery the chest is back over the support leg by f82 while the tip stays low (1.2–1.9 high). The tip only lifts after f85.

## Still outstanding

1. **Recruit M1_4:** the point starts rising with the chest at about f28–30, not 2–3 frames after it. It is still low at 0.59 s, but the overlap is weaker than asked.
2. **Wayfarer critical:** the hand moved inward 0.28 stud against the 0.3–0.5 target. This is a trade-off with the 10° yaw limit.
3. **Feet not in the brief's planted windows, unchanged from baseline:**
   - Gilded critical windup: −0.12 (f17–19 and f43–44).
   - Watchman M1_2 to M1_4 at the hit and catch: −0.12 to −0.16.
   - Recruit M1_3: −0.12.
   - Wayfarer M1_3: −0.14.
   - Wayfarer M1_4 f0: −0.10, inherited from END_3.
4. **Not looked at:** catch-pose silhouettes, and moving-legs transitions (the Blender sequences use one gait phase with the root fixed).
5. **Studio:**
   - Only the Recruit critical and the Watchman M1 spacing have been checked in Studio.
   - Live foot slip and hit registration were not checked for the other groups.
   - Scores are left for the director.

Nothing is committed yet.
