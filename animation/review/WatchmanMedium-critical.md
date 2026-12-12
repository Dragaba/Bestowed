# WatchmanMedium · Piercing Thrust

**5/10 overall · Blender-only.** Critical 5/10. Raising the point in front of the face before lowering it to the hip gives this weapon a recognizable two-beat threat. Its thrust then swings across the lane and spends most of recovery near full extension.

## Evidence and timing

Authored and game boundaries coincide at 0.500 s, 0.650 s and 1.050 s. The active path is straight forward. The server adds 3.5 studs of reach. Frames below are local to the named clip at 60 fps unless marked as sequence frames. The camera sees the weapon side. Red marks the right arm and yellow marks the chest.

- Critical · [sheet 1](capture/WatchmanMedium/Critical/sheet-01.png) · [sheet 2](capture/WatchmanMedium/Critical/sheet-02.png) · [world-space motion](capture/WatchmanMedium/Critical/motion.csv)
- [Continuous layered reconstruction](sequence/WatchmanMedium/critical/play.html) · [sequence sheets and event times](sequence/WatchmanMedium/critical/).

## Frame-specific notes and correction priorities

1. **High · f30–39, 0.500–0.650 s · RootJoint, Right Shoulder, RightGrip.** The loaded right hand sits beside the hip. Through f34 the blade barely advances. At f39 its tip is 1.95 studs left of the root's forward line and its blade axis points 38.75° left. The configured attack points straight ahead with a 1.1-stud hitbox radius. Keep the 0.16 s salute and the subsequent low chamber. At f30 reduce the outward turn of the sword arm and put the point ahead of the hand. At f39 begin with Right Shoulder Y around −14° to counter the +14° RootJoint Z, then tune the top-view tip position and angle together. RightGrip Z should stay near 90° at extension.
2. **High · f30–39, 0.500–0.650 s · RootJoint, Right Shoulder, Left Shoulder.** With Quint.In across all joints only 1.72% of the sampled 8.44-stud tip path is complete by f34. The red arm turns into a nearly straight horizontal line in the last two tiles. Reduce the outgoing W ease to Quad.In; key a partially extended sword shoulder at 0.567 s. Bring the chest forward first, then pull the off arm behind the torso as the point reaches contact. Keep the silhouette of the initial salute distinct from the actual thrust.
3. **Medium · f39–54, 0.650–0.900 s · Right Shoulder, RootJoint, both hips.** The outstretched arm and compressed base stay almost identical from f40 to f51. The 0.81 s follow key increases extension and lean just slightly. Retain 2–3 frames of follow-through, then begin retracting the wrist diagonally toward the right chest and shifting weight back. Move the hip recovery earlier; the right sole reaches −0.19 stud at f53, well after the strike.

**Transitions.** The returned upright blade makes a clean link to Watchman's guard. The moving reconstruction shows the legs narrow as the critical claims the hips, then a walk step reappears during the fade. Check a second gait phase in Studio before classifying that transfer as a runtime pop.

The overhead view separates lateral tip travel from blade yaw on the marked frames. [Additional camera angle](context/WatchmanMedium/sheet-02.png)

## Scores

| Criterion | /10 |
|---|---:|
| Fluidity | 5 |
| Natural poses | 6 |
| Body mechanics | 5 |
| Timing and spacing | 4 |
| Weight and momentum | 5 |
| Visual impact | 6 |
| Movement arcs | 4 |
| Anticipation | 7 |
| Follow-through | 4 |
| Internal transitions | N/A |
| Gameplay responsiveness¹ | 4 |
| Animation identity | 6 |
| Overall polish | 5 |

¹ Responsiveness is an artistic estimate against the configured attack clock. Input latency and hit registration require Studio.

## Implementation brief

Edit only the Critical block in `animation/sets/WatchmanMedium.py`. Retain the 0.16 s upright salute. Adjust the CW and CW+CA poses so the point stays forward, beginning with Right Shoulder Y ≈ −14° at strike. Add a partial Right Shoulder key at 0.567 s with an earlier chest drive, using Quad.In out of the chamber. Start retracting before the current 0.81 s near-duplicate extension and lift the supporting side during recovery. Keep the final HOLD at 1.05 s.

**Acceptance.** Preserve the two-beat warning. By f34 the arm should be visibly traveling, and at contact the blade should lie within roughly 10° of forward with lateral tip offset within 1.1 studs. The tip should begin withdrawing while the body is still weighted forward. Check sole height through f53. Keep both marker times, all server phase lengths and the one-handed RightGrip attachment. Preserve the hip holster and equipment handling keys. Compare the rebuilt three-quarter and top views against the evidence above, then test the same transition over moving legs.

Run from the repository root after authoring.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python-exit-code 1 --python animation/make_set.py -- WatchmanMedium
```
