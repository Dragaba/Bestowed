# GildedRiftblade · Three-hit greatsword chain

**7/10 overall · Blender-only.** M1_1 7, M1_2 6, M1_3 7. The low-to-high and high-to-low cuts form an intelligible pair before the centered overhead. The forked blade and joining hands move as a unit. The main improvement is making the second attack start visibly before its active window.

## Evidence and timing

Authored and server boundaries coincide at 0.380 s and 0.530 s. Hits 1 and 2 end at 0.750 s; hit 3 ends at 1.130 s. Frames below are local to the named clip at 60 fps unless marked as sequence frames. The camera sees the weapon side. Red marks the right arm and yellow marks the chest.

- M1_1 · [sheet 1](capture/GildedRiftblade/M1_1/sheet-01.png) · [sheet 2](capture/GildedRiftblade/M1_1/sheet-02.png) · [world-space motion](capture/GildedRiftblade/M1_1/motion.csv)
- M1_2 · [sheet 1](capture/GildedRiftblade/M1_2/sheet-01.png) · [sheet 2](capture/GildedRiftblade/M1_2/sheet-02.png) · [world-space motion](capture/GildedRiftblade/M1_2/motion.csv)
- M1_3 · [sheet 1](capture/GildedRiftblade/M1_3/sheet-01.png) · [sheet 2](capture/GildedRiftblade/M1_3/sheet-02.png) · [world-space motion](capture/GildedRiftblade/M1_3/motion.csv)
- [Continuous layered reconstruction](sequence/GildedRiftblade/combo/play.html) · [sequence sheets and event times](sequence/GildedRiftblade/combo/).

## Frame-specific notes and correction priorities

1. **Medium · M1_1 recovery f34–45 (0.5667–0.750 s) into M1_2 f0–22.8 (0–0.380 s) · RootJoint, Right Shoulder, Left Shoulder, RightGrip.** The high finish of the first crescent and the chamber of the next are both read as the same steep diagonal to screen-right. This is especially apparent at sequence f54–86. The tip does move in depth (from z=8.22 to 6.55 over the second windup), but the silhouette gives the opponent little new information. Keep HIGH_L_END as the shared handoff. In M1_2 add a waypoint about 0.17 s in that carries both fists upward and slightly back, with the point held wider left. Deepen the chest coil before bringing the point down to HIGH_L_COIL. Use the established P / E.bake approach so the solver keeps the left fist attached.
2. **Medium · M1_1/2 · f22.8–31.8 (0.380–0.530 s) · RootJoint, both shoulders, RightGrip.** The rising and falling diagonals convincingly differ in height. Across the middle of their active windows the blade lags the lateral sweep: at f27, 0.450 s, the tip still bears −54° and +48°, respectively. At the same time the linear server sweeps are within 6° of forward. Keep the crescents but redistribute the horizontal part of the arc. Move the forward dvia target into a real waypoint around 0.455 s, with intermediate blade elevation, and let the final upward or downward pitch complete later. Reassess in top and side views.
3. **Medium · M1_3 · f30–43 (0.500–0.7167 s) · RootJoint, Right Hip, Left Hip.** The blade drops cleanly down the center and finishes 0.34 stud above ground at f31.8. The body stays pitched onto the front leg across the first recovery beat. At f31 both foot meshes reach about −0.17 stud. Raise the cut waypoint's rpos Z and the first recovery waypoint in small increments; use a less forward-leaning recovery earlier if both soles still intersect. Keep the tip low and let the chest rise first.

**Transitions and grip.** The low exit from M1_2 is a useful springboard for the overhead. The long final recovery returns to the upright ready tip in two readable phases. Equip settles into Hold with little blade drift in the sampled late draw, and Hold to M1_1 begins with the point dipping. In the moving sequence the first two hits retain the stepping hips. The finisher takes both hips. Maximum sampled distance of the left fist from its grip target was 0.122, 0.144 and 0.111 stud in combo order, all comfortably inside the 0.5-stud authoring warning. Preserve that relationship. [Entry poses](context/GildedRiftblade/sheet-01.png)

The sampled end of Equip settles into the weapon guard without a visible jump. From a settled Hold the first attack begins with a dip of the upright blade. The row covers the initial 0.06 s blend and the pose at 0.10 s. These samples cover the drawn sword only. [Equip → Hold and Hold → M1_1](context/GildedRiftblade/sheet-01.png)

## Scores

| Criterion | /10 |
|---|---:|
| Fluidity | 7 |
| Natural poses | 7 |
| Body mechanics | 6 |
| Timing and spacing | 6 |
| Weight and momentum | 7 |
| Visual impact | 8 |
| Movement arcs | 7 |
| Anticipation | 6 |
| Follow-through | 7 |
| Internal transitions | 7 |
| Gameplay responsiveness¹ | 6 |
| Animation identity | 8 |
| Overall polish | 7 |

¹ Responsiveness is an artistic estimate against the configured attack clock. Input latency and hit registration require Studio.

## Implementation brief

Edit only the M1_1 through M1_3 blocks in `animation/sets/GildedRiftblade.py`. Keep the weapon-specific waypoints in GildedRiftblade.py and use P(...) and E.bake(kit, c, waypoints). Keep HIGH_L_END and R_READY shared. Key an intermediate high-left reload in M1_2 around 0.17 s. Bring the blade across forward near 0.455 s on both crescents, retaining opposite height changes and ±80° sweep directions. Lift M1_3's cut rpos Z enough to plant both feet. Keep the +85° to −25° final path, W/A/R/R3 values and hand gap.

**Acceptance.** At the join, the observer should be able to distinguish the next windup from the previous flourish. At mid-active the tip should pass near forward on both lateral swings. Keep the left fist inside the existing grip tolerance and the planted sole within 0.05 stud of the floor. Retain the final low tip and graceful return to guard. Keep both marker times, all server phase lengths and the weapon parent on RightGrip and the left fist on the grip. Preserve the back holster and equipment handling keys. Compare the rebuilt three-quarter and top views against the evidence above, then test the same transition over moving legs.

Run from the repository root after authoring.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python-exit-code 1 --python animation/make_set.py -- GildedRiftblade
```
