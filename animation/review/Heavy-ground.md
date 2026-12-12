# Heavy class · Idle, Walk and Run

**Skimmed · Blender-only · unscored.** Inspected six sampled poses per loop from three angles on the class preview rig with the Recruit Greatsword. The walk lengthens the lead/trail separation across columns 1–4, and the run both lengthens the stride and moves the blade across the shoulder. Idle and Walk supply the torso and hips; the drawn weapon's Hold supplies its own arms. Judge each weapon's carry from the composite. [Idle](../previews/Heavy/Idle.png) · [Walk](../previews/Heavy/Walk.png) · [Run](../previews/Heavy/Run.png)

**Medium · artistic judgment · Run f0–27, 0–0.450 s sampled · Right Shoulder, Left Shoulder, RightGrip, RootJoint.** In the side row, the legs switch leads, but the silhouette from grip to shoulder stays nearly identical. The heavy blade is clearly kept under control. Its response to each footfall is hard to see. The source solves a single carry pose and copies the same three arm/wrist values onto both stride extremes. The root still moves the entire upper body. This is a candidate for a small delayed change in blade pitch, contingent on full-frame inspection.

**Idle and Walk.** The low-amplitude idle gives the drawn weapon a stable base. At Walk 0.14, 0.28 and 0.42 s the side view passes from a narrowing stance into the opposite lead. The samples do not resolve the instant a sole plants. No conclusion on slipping or ground penetration. The phase-preserving Walk/Run blend and per-weapon arm transitions need a dedicated moving-ground pass. No every-frame capture, velocity analysis, full sequence score or gameplay test for these three loops.

## Implementation brief

Before editing, capture a complete class Run and a Walk-to-Run phase match with one drawn greatsword at 16 and 24 studs/s. If the rigid carry persists, adjust only the Run block of `animation/sets/Heavy.py`. Build two closely related carry specs with `P(carry, d=..., h=...)` and solve both shoulders and RightGrip together. Test a 3–5° blade-pitch change that settles 1–2 frames after footfall. Use partial `c.key` calls for the arm set. Preserve the 0.54 s loop, stride phase, shoulder carry, both-hand contact and all hip/back holster definitions. Acceptance requires a visible difference on alternate contacts, a closed loop, and a left fist within the project's 0.5-stud grip tolerance throughout. Rebuild from the repository root.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python-exit-code 1 --python animation/make_set.py -- Heavy
```
