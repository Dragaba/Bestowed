# GildedRiftblade · Slamdown

**6/10 overall · Blender-only.** Critical 6/10. The low side circle, rising blade and two-handed overhead read as a special attack even without particles. The active descent is too late for the configured guard-breaking sweep, and the long low hold resembles the M1 finisher after impact.

## Evidence and timing

Authored and server boundaries coincide at 0.900 s, 1.050 s and 1.650 s. Heavy Slamdown breaks block and sweeps vertically from +85° to −35°. Frames below are local to the named clip at 60 fps unless marked as sequence frames. The camera sees the weapon side. Red marks the right arm and yellow marks the chest.

- Critical · [sheet 1](capture/GildedRiftblade/Critical/sheet-01.png) · [sheet 2](capture/GildedRiftblade/Critical/sheet-02.png) · [world-space motion](capture/GildedRiftblade/Critical/motion.csv)
- [Continuous layered reconstruction](sequence/GildedRiftblade/critical/play.html) · [sequence sheets and event times](sequence/GildedRiftblade/critical/).

## Frame-specific notes and correction priorities

1. **High · f54–63 (0.900–1.050 s) · RootJoint, Right Shoulder, Left Shoulder, RightGrip.** At f59, five frames into a nine-frame strike, the tip is still 9.60 studs high, slightly higher than its 9.50-stud windup endpoint. Only 8.70% of its sampled path has elapsed. The server is already about +18° into the upper-forward quadrant on its way from +85° to −35°. The profile changes from almost upright at f59 to near-horizontal at f62, then points down at f63. Replace the outgoing Quint.In at top2 with a gentler ease and put a real solved waypoint around 0.975 s that aims the blade forward/up. Preserve the heavy anticipation through CW, initiate with the chest and let the hands follow, then land on the original marker with the blade still traveling down. [Side profile](context/GildedRiftblade/sheet-02.png)
2. **Medium · f63–85 (1.050–1.4167 s) · RootJoint, both hips, RightGrip.** The point stays close to the floor, the chest stays forward and both hands hold essentially the impact silhouette. The +0.12 and +0.32 s recovery waypoints differ by only a degree of lean and a small shift of blade aim. At f70 the right sole reaches −0.22 stud. Keep a short grounded impact accent, then transfer the body back onto the rear foot while the blade remains low. Change the +0.32 waypoint to less forward lean, a higher root and a point beginning its return. Keep the counterweight of both hands. [Recovery sheet](capture/GildedRiftblade/Critical/sheet-03.png)

**Transition and identity.** The wide opening circle makes this distinguishable from the normal overhead before active time. Both actions finish with a similar low two-handed silhouette. Make the critical's recovery show a slower, heavier lift from the floor, with the body moving before the tip. The reconstructed return to the upright Hold crosses into walking again after the final fade. The worst isolated left-fist grip error was 0.118 stud, well within the project tolerance.

The side view isolates the vertical descent and low recovery on the marked frames. [Additional camera angle](context/GildedRiftblade/sheet-02.png)

## Scores

| Criterion | /10 |
|---|---:|
| Fluidity | 6 |
| Natural poses | 6 |
| Body mechanics | 6 |
| Timing and spacing | 4 |
| Weight and momentum | 6 |
| Visual impact | 8 |
| Movement arcs | 6 |
| Anticipation | 8 |
| Follow-through | 5 |
| Internal transitions | N/A |
| Gameplay responsiveness¹ | 4 |
| Animation identity | 8 |
| Overall polish | 6 |

¹ Responsiveness is an artistic estimate against the configured attack clock. Input latency and hit registration require Studio.

## Implementation brief

Edit only the Critical block in `animation/sets/GildedRiftblade.py`. In GildedRiftblade.py retain the 0.30, 0.62, 0.80 and 0.90 s buildup. Use P(top2, ...) and a solved passing waypoint around 0.975 s to spend more of the active window on the descent; adjust d, h and root together in E.bake. Replace the +0.32 s near-duplicate slam with an earlier shift of weight and delayed blade lift. Adjust slam rpos and LUNGE jointly to correct the support-foot intersection. Keep the original 0.90/0.15/0.60 s phases, two-handed grip and guard-breaking vertical path.

**Acceptance.** At f59 the tip should have visibly descended and moved ahead of the face in profile. Maintain a low endpoint at f63. At +0.32 s the chest should have visibly recovered while the blade still reads heavy. Keep hand error below 0.5 stud, the supporting sole near ground, and the longer opening circle distinct from M1_3. Keep both marker times, all server phase lengths and the weapon parent on RightGrip and the left fist on the grip. Preserve the back holster and equipment handling keys. Compare the rebuilt three-quarter and top views against the evidence above, then test the same transition over moving legs.

Run from the repository root after authoring.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python-exit-code 1 --python animation/make_set.py -- GildedRiftblade
```
