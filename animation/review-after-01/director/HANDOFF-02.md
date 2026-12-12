# Bestowed · Animator handoff 02

## Director’s notes from the rendered frames

| Group | Viewed · What needs another pass | Director’s direction |
|---|---|---|
| Gilded Riftblade combo | M1_2 f0, f10 and f22 give the viewer the same high diagonal. Hit two announces itself when the weapon is already cutting. | Make the reload visible in silhouette from the weapon-side camera. Keep the joined fists and the established first catch. |
| Recruit critical | The point dips toward the floor at f34. The extended pose at f48 could stand in for f39. | Keep the low hip draw. Send the point upward into its lane in one drive. Break the lockout with the hand before shifting the chest back. |
| Recruit combo | M1_4 f27–33 lifts chest and point together. M1_3 loads a foot into the pad. | Give the sword a short delay after the chest starts up. Restore support under hit three. |
| Watchman combo | The cuts and their exits read. The stance under the second and third catches needs work. | Preserve the new blade spacing and change how the body settles over the loaded sole. |
| Wayfarer combo | Hit three’s new chamber and next overhead read. Its right foot loses the ground plane in both the coil and the catch. | Preserve the wide roll and the airborne fourth hit. Correct hit three’s support at both ends of the sweep. |

**Viewed ·** Use the three enlarged rows to compare the disputed Gilded reload, Recruit thrust and Recruit finisher poses. [Decision frames](decision-frames.jpg) · [Sign-off and Blender measurements](SIGNOFF.md)

## Pass 1 · Make Gilded’s second windup visible

**Viewed · Direction.** In `animation/sets/GildedRiftblade.py`, stage M1_2’s existing 0.17 s `P(...)` waypoint against f0 `HIGH_L_END` and f22.8 `HIGH_L_COIL`. Try carrying the joined hands above the brow and tipping the fork farther across the skyline before it rolls into the falling crescent. Adjust hand target `h`, blade direction `d` and chest coil together through `E.bake`.

**Viewed · Acceptance.** Freeze f0/f10/f22 at the original camera and player size. At f10 the hands should clear the face or the blade should break the starting diagonal by an immediately visible amount. Play the join from hit one’s catch. The change of intention must read before f22.8 and must flow into the stroke without a second stop. **Measured · Regression targets.** Preserve the forward pass around f27.3, opposite directions of the crescents, shared endpoints and maximum fist error ≤0.15 stud on each hit.

## Pass 2 · Separate the two Recruit recoveries

| Clip | Viewed · Keys to change | Acceptance for the rebuild |
|---|---|---|
| Critical | Adjust Right Shoulder and RightGrip at 0.567 s so the wrist’s forward travel carries the point toward contact. Blend through that passing key. Retain a short impact accent at f39, then replace the near-repeat at 0.80 s with a partial hand-back pose around f44–46 while RootJoint still leans into the lunge. | **Viewed:** recognizable low hip draw, one continuous drive, visible withdrawal before the chest comes back. **Measured target:** tip z at f34 at least its f30 value (currently 0.58 versus 0.83). At f46 the wrist should be measurably closer to the chest than at f39. Retain ≤10° yaw and ≤1.1 stud lateral at f39. |
| M1_4 | Keep the low catch near 0.44 s. Start RootJoint and Neck recovery near f28. Counter the chest lift with a partial Right Shoulder/RightGrip pose, then let the point climb 2–3 frames later. Carry that release through 0.59 s. | **Viewed:** at speed, the body visibly recovers the weight before the point follows. **Measured target:** using f27 as reference, compare the first frame the neck rises ≥0.03 stud with the first frame the tip rises ≥0.10. Tip onset should trail by 2–3 frames, continue smoothly upward and remain near the current 1.33-stud height at 0.59 s. |

## Pass 3 · Restore support under the medium catches

**Measured ·** The listed depths use all four lower vertices on a flat foot in the isolated Blender preview. The affected spans below use a four-vertex mean below −0.10 stud. **Viewed · Direction.** In each set’s indicated M1 block, adjust the torso lean/turn at the cited keys, checking the height of each hip pivot. Compensate at the weapon shoulder and grip to preserve the cut. Keep the walking hips available. A whole-body lift alone can leave the opposite foot floating.

| Set / clip | Measured · Frames to repair | Keys to inspect |
|---|---|---|
| Recruit M1_3 | f21–26, right sole −0.123 at f24 | StrikeEnd and the following +0.07 s catch |
| Watchman M1_2 / M1_3 | f21.42–27 on each, left −0.142 at hit two f24 and right −0.124 at hit three f21.42 | StrikeEnd and +0.05 s catch on both hits, blending into END_2 / END_3 |
| Wayfarer M1_3 | f8–14 and f20–26, right sole −0.131 at f12 and −0.138 at f24 | Approach to WindupEnd, the high chamber, StrikeEnd and first catch |

**Measured · Acceptance targets.** At each listed flat-foot plant, bring the loaded sole within ±0.05 stud of the floor. Compare both soles against pass 01 at every integer frame and the exact markers. Keep Watchman’s four f18 path percentages ≥25%, Recruit’s shared high entry, and Wayfarer’s forward M1_3 pass at f17. **Viewed · Acceptance.** In the continuous player the leg receiving the weight should meet the pad without a torso pop at the next start. Verify the joins over stepping legs in Studio, including the opposite lead foot.

## Rebuild and return

**Viewed · Director’s delivery instructions.** Rebuild the four affected sets from the repository root. Review only the revised clips and their joins against pass 01. Return matching weapon-side sheets, an overhead Recruit thrust, side-view recovery and sole checks, and the affected before/after players in a fresh review folder. Include the measured thresholds above and identify which leg phases were inspected in Studio.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
foreach ($set in 'GildedRiftblade','RecruitMedium','WatchmanMedium','WayfarerMedium') {
    & $blender -b --python-exit-code 1 --python animation/make_set.py -- $set
    if ($LASTEXITCODE -ne 0) { throw "Rebuild failed for $set" }
}
```

