# Bestowed · Animator handoff 03

## Director’s notes from the rendered frames

| Clip | Viewed · What still fails | Direction |
|---|---|---|
| Recruit critical | The first surge carries the hand through f34. At f35 the point barely advances, then it accelerates again. | Carry speed through the passing pose. Keep the low draw, contact silhouette and early hand withdrawal. [Release, upper row](Recruit-decisions.jpg) |
| Watchman M1_2 and M1_3 | Both catches look planted. Just before them, the two feet trade height abruptly as the chest turns. | Correct the mid-swing weight transfer at f17–20 and blend into the existing catches. [Crops at f16–24](Watchman-active-feet.jpg) |

## Pass 1 · Carry Recruit’s thrust through f34

**Measured ·** Tip step lengths into f33/f34/f35/f36/f37 are 0.641/0.939/0.130/0.327/0.505 stud. Wrist forward travel also falls from 0.726 into f34 to 0.108 into f35. Both the weapon and the hand brake at the same key.

**Viewed · Direction.** In `animation/sets/RecruitMedium.py`, adjust the Critical segment from `CW` through 0.567 s into `CW + CA`. Start by changing the outgoing `Quad.In` on the 0.567 s key. If the entry still surges, redistribute the approach into that key. Keep shoulder and grip aligned down the lane as the chest advances.

**Viewed · Acceptance.** In the weapon-side player the low draw should extend in one push, with the strongest accent at contact. **Measured · Rebuild targets.** As a first spacing check, keep the f34→35 tip step at least half the f33→34 step and inspect all nine active steps for a displaced stall. Keep f34 tip z ≥ f30, contact yaw ≤10°, lateral tip ≤1.1 studs, and the f46 wrist behind its f39 position while the chest remains forward.

## Pass 2 · Support Watchman’s two passing poses

**Measured ·** At f18/f19/f20 the affected sole reads −0.091/−0.094/−0.065 on hit two (right) and −0.109/−0.110/−0.073 on hit three (left). At f19 in pass 01 those same soles were +0.018 and +0.031. The changed isolated poses account for a real loss of support during the cut.

**Viewed · Direction.** In `animation/sets/WatchmanMedium.py`, keep the weapon path through `PASS_AT`. Shape RootJoint side bend and root height separately from the current `mix(w, s)` at the passing key. If needed, add a torso-only passing key near f19 and ease into the existing StrikeEnd pose at f21.42. Check both feet together so lifting one foot out of the floor does not leave the other hanging. Preserve the compact catches and leave the gait hips available.

**Measured · Rebuild targets.** Bring the lower flat-sole mean inside ±0.05 stud at each integer frame f17–20 on both hits. Keep the repaired loaded soles inside ±0.05 through f21.42–27 and the f18 tip path ≥25% on both hits. **Viewed · Acceptance.** From the weapon-side camera, the feet should carry the turning chest into the catch without an extra rocking step. Return the same f16–24 crop and one stepping sequence per lead foot so the join can be judged at speed.

## Rebuild and return

**Viewed · Director’s delivery instructions.** Rebuild these two sets from the repository root. Return paired pass-02/pass-03 players, the Recruit tip-step series and Watchman’s right/left sole means at the named frames. Show the frames immediately outside each edited interval as well.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
foreach ($set in 'RecruitMedium','WatchmanMedium') {
    & $blender -b --python-exit-code 1 --python animation/make_set.py -- $set
    if ($LASTEXITCODE -ne 0) { throw "Rebuild failed for $set" }
}
```

