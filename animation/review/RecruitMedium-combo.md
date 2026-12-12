# RecruitMedium · Four-hit M1 chain

**Review score: 6/10 (Blender-only).** Per hit: M1_1 6, M1_2 6, M1_3 7, M1_4 5.

The first cut gives a clear warning from the right side. The reverse cut, high diagonal and overhead each have a different silhouette. The chain loses the most weight after the overhead (M1_4) lands.

**Current status:** all three findings are open. None has been fixed or checked in Studio.

## Timing

Authored markers match the server boundaries on every hit:

| Hit | Windup ends | Active ends | Clip ends |
|---|---:|---:|---:|
| M1_1–M1_3 | 0.220 s | 0.340 s | 0.490 s |
| M1_4 | 0.220 s | 0.340 s | 0.790 s |

Frame numbers (f) are local to each clip at 60 fps unless marked as sequence frames. The camera views the weapon side. Red marks the right arm and yellow marks the chest. Tip bearing is the tip's angle from the character's forward axis.

**Evidence:**
- M1_1: [frames](capture/RecruitMedium/M1_1/sheet-01.png) · [world-space motion](capture/RecruitMedium/M1_1/motion.csv)
- M1_2: [frames](capture/RecruitMedium/M1_2/sheet-01.png) · [world-space motion](capture/RecruitMedium/M1_2/motion.csv)
- M1_3: [frames](capture/RecruitMedium/M1_3/sheet-01.png) · [world-space motion](capture/RecruitMedium/M1_3/motion.csv)
- M1_4: [sheet 1](capture/RecruitMedium/M1_4/sheet-01.png) · [sheet 2](capture/RecruitMedium/M1_4/sheet-02.png) · [world-space motion](capture/RecruitMedium/M1_4/motion.csv)
- [Continuous layered playback](sequence/RecruitMedium/combo/play.html) · [sequence sheets and event times](sequence/RecruitMedium/combo/)
- [Equip to Hold, and Hold to M1_1](context/RecruitMedium/sheet-01.png)

## Findings

### 1. M1_1 and M1_2 cross the front too late. High. Open.
*f13.2–20.4 (0.220–0.340 s) · RootJoint, Right Shoulder, RightGrip*

The sword arm hangs wide through the early active frames, then the blade switches sides at the last moment. At f17 (0.283 s) the tip bearings are still −67° (M1_1) and +62° (M1_2). By then the server's linear sweeps have already passed the centerline, so the visual cut lags the real hitbox.

Recommended fix:
- In each W key, replace the single all-joint Quad.In with a two-part arc.
- Add an upper-body passing pose at about 0.280 s: hand in front of the sternum, point forward. Set it from the overhead view.
- Reduce the shoulder Y swing at W and let the wrist finish the sweep.
- Keep forehand on M1_1 and backhand on M1_2.

### 2. M1_2 recovery looks like a second, short attack. Medium. Open.
*M1_2 f25–29.4 (0.417–0.490 s), then M1_3 f0–6 (0–0.100 s) · Right Shoulder, RightGrip*

In the last recovery frames of M1_2 the blade lifts almost upright beside the face, then keeps rising into M1_3's high diagonal. The poses at the join match, but the late lift reads as an extra mini-swing.

Recommended fix:
- Move the lift earlier, into the existing W+A+0.07 key.
- Start the shoulder lift about two frames before the wrist rotation.
- Keep HIGH_RIGHT on both sides of the M1_2/M1_3 boundary.
- Keep M1_3's high-to-low shape. At f20.4 its tip is 2.37 studs above the floor, against 4.17 on M1_1. That height gap is what makes hit 3 readable.

### 3. M1_4 recovery stays crouched, then rises in one block. High. Open.
*f21–39 (0.350–0.650 s) · RootJoint, Right Shoulder, RightGrip, both hips*

The blade stays low by the shin, and the torso and lunge stay compressed for most of this range. Between 0.44 and 0.59 s the shoulder and hips barely rotate. Then head and weapon rise together. The right sole also sinks to −0.17 stud at f41 (0.683 s), measured on the review floor mesh.

Recommended fix:
- Keep a short impact accent after contact.
- Start moving the torso back over the support leg near 0.47 s.
- Let the wrist trail that rise by 2–3 frames. At 0.59 s the chest should be clearly higher while the point is still low.
- Raise the root locally or reduce the lean until the support foot is planted.

## Transitions

The blade carries across the body from hit to hit without returning to neutral. M1_3's low finish sets up the overhead. The lift from M1_4's entry to the two-handed high pose is much faster than its reset.

M1_1–M1_3 leave the hips to locomotion. M1_4 keys both hips, so an attacking walk can turn into a single lunge. Keep the matched upper-body entry and return the legs gradually during the existing final fade.

Equip ends in the weapon guard without a visible jump. From a settled Hold, M1_1 starts with a turn of the sword shoulder. These samples cover the 0.06 s blend-in and the pose at 0.10 s, with the sword drawn only.

## Scores

| Criterion | /10 |
|---|---:|
| Fluidity | 6 |
| Natural poses | 6 |
| Body mechanics | 6 |
| Timing and spacing | 5 |
| Weight and momentum | 6 |
| Visual impact | 7 |
| Movement arcs | 6 |
| Anticipation | 7 |
| Follow-through | 5 |
| Internal transitions | 7 |
| Gameplay responsiveness¹ | 5 |
| Animation identity | 7 |
| Overall polish | 6 |

¹ An artistic estimate against the attack timing. Input latency and hit registration need testing in Studio.

## Implementation brief

Edit only the M1_1 to M1_4 blocks in `animation/sets/RecruitMedium.py`. Work in this order:

1. Add the passing poses for M1_1 and M1_2 (finding 1).
2. Loosen the M1_4 recovery (finding 3). Use `kit.merge` for its hips.
3. Overlap the M1_2 wrist lift (finding 2).

Use `c.key(t, partial_pose, ease=...)` to time joints independently.

Do not change:
- the four server paths: −70° to +70°, the reverse, a repeat, then +80° to −20° pitch
- HIGH_RIGHT shared between M1_2 and M1_3
- unkeyed hips on M1_1–M1_3
- the final HOLD pose at 0.790 s
- marker times, server phase lengths, the one-handed RightGrip attachment, the hip holster and the equip keys

**Acceptance:**
- M1_1 and M1_2 cross the front during the middle third of the active window.
- In M1_4 recovery, the chest starts rising before the sword. The 0.44 s and 0.59 s silhouettes are clearly different.
- The support sole stays within 0.05 stud of the floor while planted.
- Rebuilt three-quarter and overhead views improve on the evidence above.
- The chain still reads well over moving legs (test in Studio).

Rebuild from the repository root:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python-exit-code 1 --python animation/make_set.py -- RecruitMedium
```
