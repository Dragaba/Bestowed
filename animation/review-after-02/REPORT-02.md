# Correction pass 02: implementation report

Pass 02 follows [HANDOFF-02](../review-after-01/director/HANDOFF-02.md). "Before" means pass 01 (`543ede0`). Both sides use the same tools, frames and cameras.

**Where to look:**
- [compare.html](compare.html) has the before/after sheets side by side, the four views you asked for, and links to the 60 fps players.
- Pass-01 `.blend` files are saved in [blend-before/](blend-before/).

**Approved clips untouched:** Watchman critical, Wayfarer critical and Gilded Slamdown are byte-identical to pass 01, checked with git diff. No marker, duration or hitbox path changed. Hips stay unkeyed on the upper-body hits.

**Changed files:** `animation/sets/{GildedRiftblade,RecruitMedium,WatchmanMedium,WayfarerMedium}.py` and these clips:
- `GildedRiftblade/M1_2`
- `RecruitMedium/{Critical,M1_3,M1_4}`
- `WatchmanMedium/{M1_2,M1_3}`
- `WayfarerMedium/M1_3`

All four sets rebuild with `RESULT: OK`. The only warnings are the existing Equip/Unequip ones.

## Pass 1 · Gilded hit-two reload

**Changes:**
- The 0.17 s waypoint is now `P(root=(-4,0,25), d=(0.62,0.50,0.12), ax=SW_R, h=(-0.3,1.25,0.5))`, eased Sine.InOut.
- New waypoint at 0.29 s: `P(root=(0,0,55), d=(-0.60,0.85,0.0), ax=SW_R, h=(-0.28,0.8,0.68))`, eased Sine.In.
- The W key is now plain `HIGH_L_COIL`.
- The f0 ease is now Sine.InOut.

**Measured** (blade angle is in the screen plane of the weapon-side camera):

| Frame | Blade angle, pass 01 | Blade angle, pass 02 | Wrist height, pass 01 | Wrist height, pass 02 |
|---|---:|---:|---:|---:|
| f0 | 56.7° | 56.7° | 3.40 | 3.40 |
| f10 | 58.2° | **138.9°** | 3.77 | **4.45** (brow level) |
| f22 | 49.5° | 52.5° | 3.49 | 3.54 |

- The forward pass at f27.3 is unchanged (6.4°).
- The two crescents still go in opposite directions, and the shared endpoints are kept.
- Maximum left-fist error per hit is 0.119 / 0.141 / 0.111, all under 0.15.

**Viewed** in [the shoulder sheet](gilded-m1_2-shoulder-f0-f10-f22.png): at f10 the blade lies back across the skyline to the left, with the fists raised over the shoulder. The swing has no dwell; the largest per-frame step is about 20°.

**Still open:** f22 comes back to the HIGH_L_COIL diagonal, 0.8 frames before that kept endpoint. The new silhouette peaks around f8–14. Making f22 itself different would mean changing HIGH_L_COIL.

## Pass 2 · Recruit recoveries

**Critical changes:**
- At 0.567 s, Right Shoulder Z goes from 22 to 34.
- New partial key at 0.75 s (f45): Right Shoulder (0,−10,66), RightGrip Z 58, Left Shoulder (−10,0,42).
- The 0.80 s key now keeps only RootJoint, Neck and the hips, so the chest is still in the lunge.
- The f39 impact key is untouched.

**M1_4 changes:**
- New key at 0.51 s: RootJoint (19,0,4) pos (0,−0.19,−0.045), Neck X −10.5, hips 47/−5, Right Shoulder Z 50, RightGrip Z 58.
- New partial key at 0.535 s: Right Shoulder Z 48, RightGrip Z 56.

| Target | Pass 01 | Pass 02 |
|---|---|---|
| Critical tip height at f30 / f34 (f34 must be ≥ f30) | 0.83 / 0.58 | 0.83 / **1.46** |
| Critical wrist from f39 to f46 | 0.10 further forward | **0.16 back**; wrist-to-torso distance 2.18 → 1.98 |
| Critical blade yaw / lateral tip at f39 | 6.18° / 0.66 | 6.18° / 0.66 |
| M1_4 first frame neck rises ≥0.03 (reference f27) | f30 | f29 |
| M1_4 first frame tip rises ≥0.10 | f30 | **f32** (3 frames behind the neck) |
| M1_4 tip height at 0.59 s | 1.33 | 1.33 |

- The overhead thrust is in [context sheet-02](context/RecruitMedium/sheet-02.png). The side recovery view is in [recruit-m1_4-side-recovery.png](recruit-m1_4-side-recovery.png).
- **Note:** the M1_4 neck rise is weighted to the front: +0.085 by f29, with most of it in one frame. Judge it in the player.

## Pass 3 · Feet under the medium catches

Sole values are the mean of the four lower vertices of a flat foot, in Blender (the director's method).

| Clip | Fix | Loaded sole, pass 01 | Loaded sole, pass 02 |
|---|---|---|---|
| Recruit M1_3, f21–26 | RootJoint X at StrikeEnd 14 → 1, at the catch 16 → 3; Right Shoulder Z 52 → 50 | −0.123 at f24 | −0.018 to −0.035 (−0.029 at f24) |
| Watchman M1_2, f21.42–27 | RootJoint side bend and drop at StrikeEnd (14,−9,−36), pos Z −0.03, and at the catch (16,−16,−41), pos Z −0.08 | left −0.142 at f24 (other foot +0.220) | within ±0.031 (f24: −0.023 / +0.015) |
| Watchman M1_3, f21.42–27 | StrikeEnd (18,11.5,34), pos Z −0.04; catch (14,12,38), pos Z −0.04 | right −0.124 at f21.42 (other foot +0.222) | within ±0.044 |
| Wayfarer M1_3, f8–14 coil | RootJoint side bend Y +8 at 0.09 s and +10 at W; Right Shoulder Z 98 → 87 | −0.131 at f12 | −0.004 to +0.015 |
| Wayfarer M1_3, f20–26 catch | Side bend +8 at StrikeEnd and +10 at the catch; Right Shoulder Z 48 → 58 | −0.138 at f24 | −0.015 to +0.003 |

**Kept:**
- Watchman tip path covered by f18 is 43.9 / 28.1 / 34.1 / 42.4%. All are ≥25%; hits two and three are about 1 point lower than in pass 01.
- Recruit's shared HIGH_RIGHT entry is kept. M1_3's tip at f20.4 is 2.39 high (was 2.37).
- Wayfarer M1_3 chamber tip is at x −3.14, z 7.78 (was −3.11, 7.72). The forward pass at f17 is unchanged (y −5.12).

**Just outside the repaired spans:**
- Watchman f20: −0.065 on M1_2 and −0.073 on M1_3. These are the same size as in pass 01, with the sign flipped.
- Wayfarer f16: +0.054.
- Recruit M1_3 f13: −0.082, unchanged from pass 01.

The sole sheets are [watchman-m1_2-m1_3-soles.png](watchman-m1_2-m1_3-soles.png) and [wayfarer-m1_3-soles.png](wayfarer-m1_3-soles.png). They have no labels; the row order is listed in compare.html.

## Studio check over moving legs (measured)

**Setup:**
- A fresh `rojo build` of the working tree, played at 61 FPS with the R6 character.
- The player held W while attacking. Each chain was started at two different points in the walk cycle (phase A and phase B, about half a step apart), so the lead foot differs between them.
- Every frame I recorded the support sole (the lower of the two four-corner foot means, relative to the floor) and the Torso's per-frame jump relative to HumanoidRootPart. A "join" jump is measured from 0.05 s before to 0.08 s after each attack starts.
- For comparison, plain walking gives a support sole of −0.001 to −0.023.

| Hit (changed clips) | Support sole minimum, phase A / B | Largest join jump |
|---|---|---|
| Recruit M1_3 | −0.052 / −0.083 | 0.000 |
| Recruit M1_4 | −0.018 / −0.013 | 0.015 |
| Recruit Critical | −0.001 / −0.008 | 0.022 |
| Watchman M1_2 | −0.066 / −0.039 | 0.000 |
| Watchman M1_3 | −0.106 / −0.029 | 0.000 |
| Wayfarer M1_3 | −0.050 / −0.027 | 0.000 |
| Gilded M1_2 | −0.061 / −0.047 | 0.025 |

**Results:**
- No torso pop at any join: the largest join jump across all runs was 0.038 stud.
- Over walking legs the support foot can still dip 0.05–0.11 depending on where the step falls. The worst case was Watchman M1_3 in phase A (−0.106).
- Unchanged hits dip about as much (Recruit M1_1 −0.078, Gilded M1_3 −0.097), so the dip comes from the walk layer under the attacks, not from these clips.
- **Not checked:** hit registration. Studio runs were measured but not filmed.

## Still open

1. Gilded M1_2 at f22 still matches f0, as the kept HIGH_L_COIL endpoint requires. The reload reads at f8–14.
2. Recruit M1_4's neck rise is mostly in one frame (f28 → f29).
3. Feet at frames just outside the repaired spans: Watchman f20, Wayfarer f16, Recruit M1_3 f13.
4. The walk layer causes dips under all attacks, up to −0.11 stud, which is a locomotion and blend issue rather than an attack-clip issue.

Nothing is committed.
