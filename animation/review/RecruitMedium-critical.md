# RecruitMedium · Piercing Thrust (Critical)

**Review score: 4/10 (Blender-only).** The low chamber reads as different from the high combo finisher. The problem is the strike: the blade sweeps across the target lane and ends aimed far left of the character's facing. A thrust that does not go straight defeats the point of Piercing Thrust.

**Current status:** priorities 1 and 2 are fixed in commit `3919125`. The foot sinking from priority 3 is fixed in the working tree (not committed yet). All three are confirmed in Studio. The arm pull-back part of priority 3 is still open.

## Status after fix (commit 3919125)

| Check | Target | Before | After (Blender) | After (Studio) | Result |
|---|---|---:|---:|---:|---|
| Blade yaw at contact (f39) | within 10° of forward | 52.65° left | 6.2° | 6.1° | Pass |
| Tip lateral offset at contact | inside 1.1-stud thrust radius | 3.02 studs left | 0.66 stud | 0.66 stud | Pass |
| Tip lateral offset, second half of active | inside 1.1 studs | not measured | not measured | max 0.99 stud | Pass |
| Forward hand travel by f34 | clearly visible | 1.60% of tip path | 1.41 studs | 1.39 studs | Pass |
| Lowest sole, whole clip | within 0.05 stud of floor | −0.29 stud (f51) | −0.048 stud (rest −0.02) | −0.052 stud, never below standing idle (−0.052) | Pass (foot fix) |
| Transition over moving legs | reads cleanly | not tested | not tested | not tested | Open |

Blender fix evidence is in [fixes/](fixes/).

**Studio check (2026-11-28):** play test of a fresh `rojo build` at 60 FPS. The player pressed R with the Recruit Sword equipped while standing still. A client script sampled the sword tip, wrist and leg corners every frame relative to HumanoidRootPart, timed from the key press. The `Phase` attribute lags the client animation by about 0.05–0.07 s because of replication. Moving legs and hit registration were not tested.

**What changed in the Critical block of `animation/sets/RecruitMedium.py`:**
- Chamber Right Shoulder Y moved from −10/−14 to +40/+52, so the point aims down the lane before the strike.
- New passing key at 0.567 s (f34), with the wrist already moving forward.
- Outgoing ease at W changed from Quint.In to Quad.In.
- At extension, Right Shoulder Y is −16 (counter-yaw against the chest) and root X is +0.2.
- Marker times (0.500 / 0.650 / 1.050 s) and all server phase lengths are unchanged.

**Foot fix (working tree, after `3919125`):** RootJoint `pos` Z (up) only, so the torso no longer drops below the planted feet.
- Chamber: 0.22 s from −0.05 to +0.04, 0.50 s from −0.08 to +0.06.
- Passing key 0.567 s: from −0.10 to +0.03.
- Extension 0.65 s and 0.80 s: from −0.22/−0.24 to 0.
- New RootJoint-only recovery key at 0.90 s: rot (10, 0, 17), pos (0.1, −0.25, 0.07), Cubic.InOut.
- Blade aim and hand travel are unchanged (6.2°, 0.66 stud, 1.41 studs in Blender). The back foot lifts up to 0.09 stud during the extension, which reads as a heel lift in the lunge.

## Timing

Authored markers match the server boundaries: windup ends at 0.500 s, active ends at 0.650 s and the clip ends at 1.050 s. The active hitbox path is straight forward, and the server adds 3.5 studs of reach.

Frame numbers (f) are local to the clip at 60 fps unless marked as sequence frames. The camera views the weapon side. Red marks the right arm and yellow marks the chest.

**Evidence (pre-fix):**
- Critical: [sheet 1](capture/RecruitMedium/Critical/sheet-01.png) · [sheet 2](capture/RecruitMedium/Critical/sheet-02.png) · [world-space motion](capture/RecruitMedium/Critical/motion.csv)
- [Continuous layered playback](sequence/RecruitMedium/critical/play.html) · [sequence sheets and event times](sequence/RecruitMedium/critical/)
- [Overhead view](context/RecruitMedium/sheet-02.png): separates the tip's sideways travel from the blade's yaw.

## Findings

### 1. Thrust sweeps sideways instead of going straight. High. **Fixed.**
*f30–39 (0.500–0.650 s) · RootJoint, Right Shoulder, RightGrip*

At the windup marker the tip was 4.33 studs to the right and only 0.49 forward. At contact it was 3.02 studs left and 4.57 forward. The blade finished 52.65° left of straight ahead, and the tip covered 10.04 studs along its curve. That is a sweep, while the server checks a straight thrust.

Recommended fix: rotate the chest less across the target at both keys. Counter the remaining RootJoint Z with Right Shoulder Y at the strike (start near −22° against the +22° chest yaw), keep RightGrip Z near 90° for extension, and aim the chamber down the attack lane before W.

### 2. Nothing moves until the last active frame. High. **Fixed.**
*f30–39 (0.500–0.650 s) · Right Shoulder, RootJoint, both hips*

At f34, four of nine active frames in, the pose still looked like the windup. Only 1.60% of the tip path was complete. The biggest step came at f39, at 265 studs/s. The off arm, sword arm and body all launched together at the end.

Recommended fix: use Quad.In on the shoulder from W. Add a passing pose at f34–35 with the wrist already moving forward. Start a smaller torso drive 1–2 frames before the hand. Keep peak reach at f39.

### 3. Body stays tipped and the foot sinks into the floor. Medium. **Foot fixed; arm pull-back open.**
*f39–53 (0.650–0.883 s) · RootJoint, Right Hip, Left Hip*

The extension reads well, but the body stays tipped forward, the feet cut into the floor and the arm barely pulls back. The right sole reaches −0.29 stud at f51 (0.850 s).

Recommended fix: raise the root at the 0.65 s and 0.80 s keys. Reduce the trailing hip angle until the support sole meets the floor. Start pulling the arm back from the shoulder (R6 has no elbow) before the torso is fully upright.

## Transitions

Hold leads cleanly into the chamber, and the last key returns to the same guard. Both hips are keyed for the whole clip, including near-neutral endpoints, so the attack overrides walking legs. Check the hand-back to Walk during the 0.25 s fade. The reviewed gait phase is only one example: a standing pose and a moving-foot pose can meet at different angles.

## Scores (pre-fix)

| Criterion | /10 |
|---|---:|
| Fluidity | 5 |
| Natural poses | 5 |
| Body mechanics | 4 |
| Timing and spacing | 4 |
| Weight and momentum | 5 |
| Visual impact | 6 |
| Movement arcs | 3 |
| Anticipation | 5 |
| Follow-through | 5 |
| Internal transitions | N/A |
| Gameplay responsiveness¹ | 4 |
| Animation identity | 4 |
| Overall polish | 4 |

¹ An artistic estimate against the attack timing. Input latency and hit registration need testing in Studio.

The clip has not been re-scored since the fix.

## Remaining work

Edit only the Critical block in `animation/sets/RecruitMedium.py`.

1. Fix the sole depth: lift the root at 0.65/0.80 s and tune both hips against the floor, then settle back to HOLD at 1.05 s.
2. Check that the point stays in the lane through the second half of the active window.
3. Compare the rebuilt three-quarter and overhead views against the evidence above.
4. Test the transition over moving legs in Studio.

Do not change marker times, server phase lengths, the one-handed RightGrip attachment, the hip holster or the equip keys.

Rebuild from the repository root:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python-exit-code 1 --python animation/make_set.py -- RecruitMedium
```
