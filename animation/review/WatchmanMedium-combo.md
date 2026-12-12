# WatchmanMedium · Four-hit M1 chain

**4/10 overall · Blender-only.** Segment scores: M1_1 5, M1_2 4, M1_3 4, M1_4 4. The compact set guard suits a measured swordsman. In the complete chain each telegraph resolves with nearly the same late jump and low-motion catch. A player can read four threats more readily than four traveling cuts.

## Evidence and timing

Windup ends at 0.231 s and active ends at 0.357 s in both versions. M1_1–3 end at 0.515 s authored and 0.5145 s in game. M1_4 ends at 0.830 s authored and 0.8295 s in game. Frames below are local to the named clip at 60 fps unless marked as sequence frames. The camera sees the weapon side. Red marks the right arm and yellow marks the chest.

- M1_1 · [consecutive frames](capture/WatchmanMedium/M1_1/sheet-01.png) · [world-space motion](capture/WatchmanMedium/M1_1/motion.csv)
- M1_2 · [consecutive frames](capture/WatchmanMedium/M1_2/sheet-01.png) · [world-space motion](capture/WatchmanMedium/M1_2/motion.csv)
- M1_3 · [consecutive frames](capture/WatchmanMedium/M1_3/sheet-01.png) · [world-space motion](capture/WatchmanMedium/M1_3/motion.csv)
- M1_4 · [sheet 1](capture/WatchmanMedium/M1_4/sheet-01.png) · [sheet 2](capture/WatchmanMedium/M1_4/sheet-02.png) · [world-space motion](capture/WatchmanMedium/M1_4/motion.csv)
- [Continuous layered reconstruction](sequence/WatchmanMedium/combo/play.html) · [sequence sheets and event times](sequence/WatchmanMedium/combo/).

## Frame-specific notes and correction priorities

1. **High · all four active phases · f13.86–21.42, 0.231–0.357 s · RootJoint, Right Shoulder, RightGrip.** Compare f18 (0.300 s) with the windup marker and then with f21. At f18, 55% of active time has elapsed. In combo order, only 5.3%, 2.5%, 4.4% and 5.1% of each measured tip path has elapsed. For M1_2 the blade is still tall alongside the face; three frames later it is almost horizontal to the other side. All four W keys use Quint.In. A long anticipation followed by this late acceleration leaves the visible blade behind the linear server sweep. Preserve the compact guard, replace the outgoing W ease on the sword arm with Quad.In or Sine.In, and insert a passing pose at about 0.294 s. On hits 1–3 aim the tip through the forward sector there; on hit 4 bring the sword down through the upper-forward quadrant. Separate the torso drive from the wrist turn by 1–2 frames. Check each path independently.
2. **Medium · M1_1/2/3 · f21.42–27, 0.357–0.450 s · Right Shoulder, RightGrip, Left Shoulder.** Each cut arrives, holds a near-identical outline and then resets to END_1, END_2 or END_3. The W+A+0.05 keys barely change arm and grip. The catch suits the weapon, but repeating it on three successive beats erases the direction of travel. On hit 1 allow a small continued sweep toward the left, on hit 2 let the tip descend to the right, and on hit 3 let the wrist continue downward as the chest begins rising into hit 4. Retain the named shared endpoints; vary intermediate keys. Start the off-hand rebalance after the sword hand reaches each endpoint.
3. **Medium · M1_4 · f23–40, 0.3833–0.6667 s · RootJoint, Right Shoulder, Right Hip, Left Hip.** The overhead reads above the silhouette, then the weapon stays close to the ground and the torso keeps the same forward inclination across most of the recovery. The +0.10 and +0.26 recovery poses both keep roughly 22° of forward lean. Reduce the latter lean toward 12–15°, reduce its negative root Z translation, and let the wrist remain down while the chest rises. The left sole reaches −0.16 stud at f21.42. Check the sole through the impact and the return separately.

**Transitions.** END_1/2/3 match the next upper-body first keys. M1_2 and M1_3 make distinct high-left and high-right chambers, yet each compressed active phase travels too briefly to establish its own weight. The walk continues under the first three actions in the moving reconstruction. M1_4 supplies its own hips through the lunge and returns them to the walk after the final recovery.

The sampled end of Equip settles into the weapon guard without a visible jump. From a settled Hold the first attack begins with a lowering point beside the red arm. The row covers the initial 0.06 s blend and the pose at 0.10 s. These samples cover the drawn sword only. [Equip → Hold and Hold → M1_1](context/WatchmanMedium/sheet-01.png)

## Scores

| Criterion | /10 |
|---|---:|
| Fluidity | 4 |
| Natural poses | 6 |
| Body mechanics | 5 |
| Timing and spacing | 3 |
| Weight and momentum | 4 |
| Visual impact | 5 |
| Movement arcs | 5 |
| Anticipation | 7 |
| Follow-through | 3 |
| Internal transitions | 6 |
| Gameplay responsiveness¹ | 3 |
| Animation identity | 6 |
| Overall polish | 4 |

¹ Responsiveness is an artistic estimate against the configured attack clock. Input latency and hit registration require Studio.

## Implementation brief

Edit only the M1_1 through M1_4 blocks in `animation/sets/WatchmanMedium.py`. Keep END_1/2/3 and the 1.05 M1 speed multiplier. In all four W keys move away from Quint.In, add an approximately 0.294 s partial shoulder/root passing key, and let RightGrip catch up one or two frames later. Sweep right-to-left, reverse, then right-to-left for hits 1–3. Keep the final +80° to −20° vertical path. Give the existing +0.05 overshoots different directions and bring the finisher chest up during +0.10 to +0.26. Keep both hips unkeyed until the finisher.

**Acceptance.** At f18 the point should have visibly left each chamber and covered at least a quarter of its active curve as a first-pass spacing target. At least two intermediate active frames should clearly show the direction of the cut. Preserve the matched endpoints, the finisher's longer lockout and a planted support foot. Keep both marker times, all server phase lengths and the one-handed RightGrip attachment. Preserve the hip holster and equipment handling keys. Compare the rebuilt three-quarter and top views against the evidence above, then test the same transition over moving legs.

Run from the repository root after authoring.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python-exit-code 1 --python animation/make_set.py -- WatchmanMedium
```
