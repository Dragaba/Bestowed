# Heavy class · ready stance and Block

**Skimmed · Blender-only · unscored.** Inspected six positions per loop from front-right, right and top. Hold samples span 0–2.167 s, Block 0–1.333 s. The class Hold presents the blade on a forward diagonal in profile. Block turns it upright, placing a thick guard silhouette directly in front of the face in the three-quarter view. The two postures distinguish carrying from defending; a front observer has a poorer view of the head in Block. [Hold](../previews/Heavy/Hold.png) · [Block](../previews/Heavy/Block.png)

**Runtime context.** Every current greatsword supplies its own Hold, and all use the Heavy Block. The actual entry test is each weapon's ready pose into Heavy Block over the 0.08 s held-action fade. The spread legs visible in the class Hold preview cannot establish an authored Hold-leg defect: this clip leaves the hips and RootJoint to locomotion. Block's torso turn and the player's per-hip counter-rotation also affect the resulting silhouette.

**Unresolved.** The six samples support no correction to the class Hold. For Block, visual overlap should first be tested from head-on with Gilded's wider blade. No full-frame loop, grip-distance trace, per-weapon defense transition or in-game observation is claimed here.

## Implementation brief

Prioritize a Gilded Hold → Heavy Block → Gilded Hold test and repeat it with the Recruit Greatsword. Inspect the point and both fists on the settled guard, as well as hand separation during the blend. If the settled guard loses the face and the blade direction from the opponent's view, start in the Block `guard = P(...)` spec of `animation/sets/Heavy.py`. Move the two-hand target slightly toward the sword shoulder and check that the blade still protects the upper torso. Use the existing `bake`/solver and keep the 1.6 s loop and original defense timings. Acceptance requires readable entry and exit, two-hand grip inside the 0.5-stud tolerance and a clearly more upright blade than the weapon's neutral stance. Rebuild from the repository root.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python-exit-code 1 --python animation/make_set.py -- Heavy
```
