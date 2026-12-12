# WayfarerMedium · Piercing Thrust

**6/10 overall · Blender-only.** Critical 6/10. Of the three medium weapons this one best communicates a fencer's point-first attack. Its final blade axis faces forward. The strongest visual change still arrives in the last few active frames, and the point runs alongside the target lane.

## Evidence and timing

Authored and game boundaries coincide at 0.500 s, 0.650 s and 1.050 s. The active path is straight forward. The server adds 3.5 studs of reach. Frames below are local to the named clip at 60 fps unless marked as sequence frames. The camera sees the weapon side. Red marks the right arm and yellow marks the chest.

- Critical · [sheet 1](capture/WayfarerMedium/Critical/sheet-01.png) · [sheet 2](capture/WayfarerMedium/Critical/sheet-02.png) · [world-space motion](capture/WayfarerMedium/Critical/motion.csv)
- [Continuous layered reconstruction](sequence/WayfarerMedium/critical/play.html) · [sequence sheets and event times](sequence/WayfarerMedium/critical/).

## Frame-specific notes and correction priorities

1. **High · f30–39, 0.500–0.650 s · Right Shoulder, RootJoint, Right Hip, Left Hip.** The red arm and body silhouette are nearly unchanged through f35; the visible lunge then lands together. By f34 only 1.95% of the measured 2.80-stud active tip curve is complete. The sharp response would read better if the hand began to extend earlier while the rear leg continued driving. Keep the elongated anticipation, change the shoulder's outgoing Quint.In at CW to Quad.In, and add a forward passing key at about 0.567 s. Preserve the final reach at f39 and delay the last few degrees of rear-hip extension until then.
2. **Medium · f38–42, 0.6333–0.700 s · RootJoint, Right Shoulder, RightGrip.** The weapon correctly finishes parallel to the facing direction (measured yaw approximately 0°). The tip at f39 is 1.37 studs to the right of center, outside the 1.1-stud centerline radius before target size is considered. This is a numerical alignment concern; the side angle alone cannot establish a missed hit. Keep the straight blade, bring the hand about 0.3–0.5 stud toward the centerline using a small shoulder angle adjustment, then counter the resulting yaw at the wrist or chest. Inspect both wrist and tip from above.
3. **Medium · f35–51, 0.5833–0.850 s · RootJoint, both hips, Right Shoulder.** The clear long split stance is worth keeping. Both soles cross the floor during the drive (f37: right −0.24 stud, left −0.16). The body then remains low with the point extended across f40–51. Raise the root during the f35–39 passing and contact keys; reduce the front leg's angle if it still buries. At 0.72 s begin retracting the weapon shoulder while the rear leg continues supporting the torso. Bring the trailing foot up under the body later in recovery.

**Transitions.** The lift in the early windup and the wide, low chamber distinguish this from ordinary M1. The extended off arm preserves the weapon's open stance. The scripted return to Hold works as an endpoint, but the long, near-motionless extension makes the subsequent return look like a separate move. The moving reconstruction gives a single example of both hips yielding to walking.

The overhead view separates lateral tip travel from blade yaw on the marked frames. [Additional camera angle](context/WayfarerMedium/sheet-02.png)

## Scores

| Criterion | /10 |
|---|---:|
| Fluidity | 6 |
| Natural poses | 6 |
| Body mechanics | 5 |
| Timing and spacing | 4 |
| Weight and momentum | 6 |
| Visual impact | 6 |
| Movement arcs | 7 |
| Anticipation | 7 |
| Follow-through | 5 |
| Internal transitions | N/A |
| Gameplay responsiveness¹ | 5 |
| Animation identity | 8 |
| Overall polish | 6 |

¹ Responsiveness is an artistic estimate against the configured attack clock. Input latency and hit registration require Studio.

## Implementation brief

Edit only the Critical block in `animation/sets/WayfarerMedium.py`. Keep the existing RootJoint Z / Right Shoulder Y counter-rotation at extension as the alignment reference. Reposition the hand inward before adjusting the wrist; aim for about 0.3–0.5 stud of correction. Add a 0.567 s partial shoulder/hip passing key, lift the root during contact and start withdrawing the shoulder around 0.72 s. Preserve the initial high presentation, wide balancing arm, original marker times and final HOLD.

**Acceptance.** At f34 show forward drive and a distinct intermediate silhouette. Keep near-zero blade yaw while bringing the tip inside the 1.1-stud lateral lane at f39. The support sole should remain within 0.05 stud of floor during contact and the point should withdraw before the legs finish recovering. Keep both marker times, all server phase lengths and the one-handed RightGrip attachment. Preserve the hip holster and equipment handling keys. Compare the rebuilt three-quarter and top views against the evidence above, then test the same transition over moving legs.

Run from the repository root after authoring.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python-exit-code 1 --python animation/make_set.py -- WayfarerMedium
```
