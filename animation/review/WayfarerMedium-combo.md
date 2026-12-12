# WayfarerMedium · Four-hit M1 chain

**6/10 overall · Blender-only.** Segment scores: M1_1 7, M1_2 6, M1_3 5, M1_4 6. The open off arm, climbing backhand and rolling recoveries distinguish this chain at a glance. Two of its biggest flourishes hide where the following attack will travel.

## Evidence and timing

Authored and game boundaries coincide. Every windup ends at 0.220 s and active ends at 0.340 s. M1_1–3 end at 0.490 s and M1_4 at 0.790 s. Frames below are local to the named clip at 60 fps unless marked as sequence frames. The camera sees the weapon side. Red marks the right arm and yellow marks the chest.

- M1_1 · [consecutive frames](capture/WayfarerMedium/M1_1/sheet-01.png) · [world-space motion](capture/WayfarerMedium/M1_1/motion.csv)
- M1_2 · [consecutive frames](capture/WayfarerMedium/M1_2/sheet-01.png) · [world-space motion](capture/WayfarerMedium/M1_2/motion.csv)
- M1_3 · [consecutive frames](capture/WayfarerMedium/M1_3/sheet-01.png) · [world-space motion](capture/WayfarerMedium/M1_3/motion.csv)
- M1_4 · [sheet 1](capture/WayfarerMedium/M1_4/sheet-01.png) · [sheet 2](capture/WayfarerMedium/M1_4/sheet-02.png) · [world-space motion](capture/WayfarerMedium/M1_4/motion.csv)
- [Continuous layered reconstruction](sequence/WayfarerMedium/combo/play.html) · [sequence sheets and event times](sequence/WayfarerMedium/combo/).

## Frame-specific notes and correction priorities

1. **High · M1_3 · f8–17, 0.1333–0.2833 s · Right Shoulder, RightGrip, RootJoint.** The sword shortens to a sliver beside the head, then appears nearly vertical before the downward cut. At W the tip is 2.73 studs behind the root and 3.10 studs to the character's left. At f17 it is still 2.12 behind. The configured third sweep opens on the character's right and is near its forward midline by then. This is a verified silhouette and trajectory observation. A hit on a particular target remains unverified. Preserve the overhead flourish in M1_2 recovery, but open the M1_3 chamber on the weapon side: lower Right Shoulder Z from 164° as a first adjustment, rotate shoulder Y toward the right, and shorten the negative wrist pitch. Add a passing pose at about 0.28 s with the blade clearly forward. Verify the tip on the top view, since the hand alone can be on the correct side while the blade wraps behind the head.
2. **Medium · M1_1 into M1_2 · M1_1 f21–29.4, 0.350–0.490 s and M1_2 f0–12, 0–0.200 s · RightGrip, Right Shoulder.** The first horizontal cut is broad and the upward wrist roll makes a clear finish. Across the join, the blade remains almost edge-on and upright beside the face for much of the backhand's preparation. Let the hand drift outward before the blade settles vertically, and stage the next windup in a lower, wider left-side chamber. Adjust the W+A+0.06 wrist roll on hit 1 and the 0.10 s intermediate shoulder key on hit 2, while preserving END_1 on both sides. The backhand should continue rising through its active phase.
3. **High · M1_4 · f13.2–20.4, 0.220–0.340 s · RootJoint, Right Shoulder, Left Shoulder, both hips.** The outstretched blue arm and raised sword give the finisher an excellent outline. The sword remains high at f17, with only 4.24% of the measured drop traveled, then the chest, sword and legs land almost together. Change the outgoing W ease from Quint.In for the sword shoulder. Around 0.28 s, put the tip above and ahead of the face and let the body begin descending a frame before the wrist. Keep the curl back out to the side after impact; it separates this finisher from Recruit's.
4. **Medium · M1_4 · f29–37, 0.4833–0.6167 s · RootJoint, Right Hip, Left Hip.** The recovery silhouette rises on the sword side while the forward foot remains buried in the pad. The right and left sole minima occur at f35 (−0.19 stud) and f33 (−0.15 stud). Lift the root between W+A+0.12 and W+A+0.28 and reduce the trailing hip's swing only enough to keep the support foot down. Preserve the intentional lift in anticipation.

**Transitions.** All three internal handoffs preserve their named end poses and keep the flourish direction. The biggest interruption is perceptual: after M1_2's overhead loop, M1_3 hides the blade instead of revealing where the next cut begins. In the layered sequence the first three hits keep the gait; the final lunge claims both hips before the return to Hold.

The sampled end of Equip settles into the weapon guard without a visible jump. From a settled Hold the first attack begins with a turn of the weapon shoulder. The row covers the initial 0.06 s blend and the pose at 0.10 s. These samples cover the drawn sword only. [Equip → Hold and Hold → M1_1](context/WayfarerMedium/sheet-01.png)

## Scores

| Criterion | /10 |
|---|---:|
| Fluidity | 7 |
| Natural poses | 6 |
| Body mechanics | 6 |
| Timing and spacing | 5 |
| Weight and momentum | 6 |
| Visual impact | 7 |
| Movement arcs | 5 |
| Anticipation | 6 |
| Follow-through | 7 |
| Internal transitions | 7 |
| Gameplay responsiveness¹ | 5 |
| Animation identity | 8 |
| Overall polish | 6 |

¹ Responsiveness is an artistic estimate against the configured attack clock. Input latency and hit registration require Studio.

## Implementation brief

Edit only the M1_1 through M1_4 blocks in `animation/sets/WayfarerMedium.py`. Prioritize the M1_3 W and mid-active shoulder/grip keys, then the timing of the finisher drop, then separate the M1_1 recovery roll from the M1_2 chamber. Use c.key for partial joints, keep the shared END poses, preserve the left-arm silhouette and keep the early hits free of hip keys. Check landing height at f33–35 of M1_4. Respect the two opposite sweeps, third right-to-left sweep and overhead finisher with their original markers.

**Acceptance.** At M1_3 W the tip should be visible outside the weapon-side shoulder, then be forward during the middle third of active time. At M1_4 f17 the sword should have begun a substantial drop. The impact and outward recovery flourish should remain visually distinct, with support sole penetration under 0.05 stud during the planted portion. Keep both marker times, all server phase lengths and the one-handed RightGrip attachment. Preserve the hip holster and equipment handling keys. Compare the rebuilt three-quarter and top views against the evidence above, then test the same transition over moving legs.

Run from the repository root after authoring.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python-exit-code 1 --python animation/make_set.py -- WayfarerMedium
```
