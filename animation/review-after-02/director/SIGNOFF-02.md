# Bestowed · Director sign-off · Pass 02

**Viewed · Two groups need another pass: Recruit critical and Watchman combo.** The Recruit thrust loses speed halfway to contact. Watchman’s catches have improved, but its feet lose support immediately before them. Gilded combo, Recruit combo and Wayfarer combo clear this review. [Animator handoff](HANDOFF-03.md)

## Decisions on the five revised groups

**Revise · Recruit critical · 6→7 [viewed].** Keep the low hip draw and the withdrawal. The point comes up into the lane, and the hand comes back while the chest remains forward. The remaining fault is between those poses. Compare f33→34 with f34→35: the first pair covers ground, the second looks almost held, then the arm drives again. It reads as two pushes within one thrust. **Measured ·** Consecutive tip travel into f33–37 is 0.641, 0.939, **0.130**, 0.327 and 0.505 studs. The drop immediately after f34 is 86%. The contact still lands at 6.18° yaw and 0.66 stud from center. [Consecutive release frames, top row](Recruit-decisions.jpg) · [Overhead view](../context/RecruitMedium/sheet-02.png)

**Revise · Watchman combo · 7→7 [viewed].** The second and third catches sit more squarely over the feet, the blade passes through the front, and the third catch still sets up the overhead. Keep those poses. The f20 exception belongs to a larger problem across f17–20: the stance rolls onto the opposite foot during the stroke, then rights itself just before the catch. **Measured ·** At f19, M1_2’s right sole changes from +0.018 to −0.094 and M1_3’s left sole from +0.031 to −0.110. Both are flat-foot means from the isolated rig. The regression exists in Blender without the walk layer. **Viewed · Require correction** through this interval on both hits. [Active frames](Watchman-active-feet.jpg) · [Catches](../watchman-m1_2-m1_3-soles.png)

**Approve · Gilded Riftblade combo · 7→8 [viewed].** Hit one ends with the fork high to screen-right. By hit two f10, the hands are by the brow and the point cuts across the sky to screen-left. The reversal survives at player size. By f22 the blade has returned to the starting diagonal, but the opponent has already seen the reload. The falling crescent follows naturally and both hands carry it. **Accept f22 as is.** [Shoulder camera, f0/f10/f22](../gilded-m1_2-shoulder-f0-f10-f22.png)

**Approve with notes · Recruit combo · 7→8 [viewed].** Hit three now settles under the diagonal cut. On the finisher, the chest comes off the front leg while the point still hangs near the floor. There is a sharp initial lift around f29, but the head stays connected to the torso and the blade finishes rising after it. **Accept the neck accent and the M1_3 f13 ground exception.** **Measured ·** M1_4 neck z rises 0.061 stud from f28 to f29, then another 0.137 from f29 to f35. Most of the *entire* recovery rise does not occur in one frame. M1_3’s right sole at f13 is −0.082 in both versions, versus −0.029 at the repaired f24 catch. [Side recovery](../recruit-m1_4-side-recovery.png)

**Approve with notes · Wayfarer combo · 7→8 [viewed].** The right leg supports the wide coil and the catch without the conspicuous height mismatch of pass 01. The high right-side chamber still shows the direction of hit three after the overhead roll. **Accept f16 as is.** **Measured ·** At f16 the right sole is +0.054 while the left is −0.048, with the right returning to +0.015 at f17. At f17 the tip is already 5.12 studs forward. [Coil and catch](../wayfarer-m1_3-soles.png)

**Accept with a limitation · Studio walk-layer dips [reported].** The animator recorded two lead-foot phases. The lowest support mean was −0.106 on Watchman M1_3 phase A versus −0.029 in phase B. An unchanged Gilded hit reached −0.097. The Studio runs were unfilmed and hit registration was unchecked. **Measured · Director’s ruling:** accept that residual for this attack-clip pass. The isolated Watchman regression above is independently reproducible. The Studio minima alone cannot establish its contribution to a moving strike. [Studio results](../REPORT-02.md)

## Independent Blender spot checks

**Measured ·** Blender 5.2.2 evaluated both sets of saved rigs with the preview pelvis lock. Frames are clip-local at 60 fps. Distances are world-space studs, forward is −Y, and sole means average the four lowest vertices. Gilded’s angle is the wrist-to-tip direction projected onto the weapon-side camera plane. [Sampler](check_blends.py) · [Raw results](blender-checks.json)

| Measured check | Pass 01 | Pass 02 |
|---|---:|---:|
| Recruit critical tip z, f30 / f34 | 0.827 / 0.581 | 0.827 / 1.455 |
| Recruit critical wrist y, f39 / f46 | −2.204 / −2.304 | −2.204 / −2.049 |
| Recruit critical chest pivot y, f39 / f46 | −0.450 / −0.498 | −0.450 / −0.498 |
| Gilded M1_2 screen angle, f0 / f10 / f22 | 56.7° / 58.2° / 49.5° | 56.7° / 138.9° / 52.5° |
| Recruit M1_4 neck / tip rise onset from f27 (≥0.03 / ≥0.10) | f30 / f30 | f29 / f32 |
| Recruit M1_3 right sole, f24 | −0.123 | −0.029 |
| Watchman M1_2 left at f24 / M1_3 right at f21.42 | −0.142 / −0.124 | +0.015 / +0.012 |
| Wayfarer M1_3 right sole, f12 coil / f24 catch | −0.131 / −0.138 | −0.003 / −0.002 |

## Previously approved clips

**Measured ·** Each generated Critical clip has the identical Git blob in `543ede0` and `f0fe456`. The evaluated wrist, blade, chest, neck and sole samples also match between the saved rigs.

| Verdict | Group | Pass 01 → 02 overall | Identical clip blob |
|---|---|---:|---|
| Approve [measured] | Watchman critical | 8→8 | `d84d6f5f` |
| Approve with notes [measured] | Wayfarer critical | 7→7 | `a16929fe` |
| Approve [measured] | Gilded Slamdown | 8→8 | `8eff5488` |

## Scores out of 10

**Viewed ·** Pass 01 → pass 02. Responsiveness grades reflect the visible attack timing. **Measured ·** All ten before/after players ran at their native 60 fps clock. The monitor saw every numbered image over repeated loops. **Viewed ·** I inspected sampled player output, the four requested close views, the overhead thrust and consecutive frames around the disputed beats. [Playback log](playback.json) · [Compare both passes](../compare.html)

| Criterion | Gilded combo | Recruit critical | Recruit combo | Watchman combo | Wayfarer combo |
|---|---:|---:|---:|---:|---:|
| Fluidity | 7→8 | 6→6 | 7→7 | 7→7 | 7→8 |
| Natural poses | 7→8 | 6→7 | 6→7 | 6→7 | 7→8 |
| Body mechanics | 7→8 | 5→7 | 6→7 | 5→6 | 6→8 |
| Timing and spacing | 7→8 | 6→6 | 7→7 | 8→8 | 7→7 |
| Weight and momentum | 8→8 | 5→6 | 6→7 | 7→7 | 7→8 |
| Visual impact | 8→8 | 6→7 | 7→7 | 7→7 | 8→8 |
| Movement arcs | 8→8 | 6→8 | 7→7 | 8→8 | 8→8 |
| Anticipation | 6→8 | 7→7 | 7→7 | 7→7 | 8→8 |
| Follow-through | 7→7 | 4→7 | 6→8 | 7→7 | 7→7 |
| Internal transitions | 6→8 | N/A | 8→8 | 8→8 | 8→8 |
| Gameplay responsiveness | 7→8 | 7→7 | 7→7 | 8→8 | 7→7 |
| Animation identity | 8→8 | 7→7 | 7→7 | 8→8 | 8→8 |
| Overall polish | 7→8 | 6→7 | 7→8 | 7→7 | 7→8 |

