# Correction pass 03: implementation report

Pass 03 follows [HANDOFF-03](../review-after-02/director/HANDOFF-03.md). "Before" means pass 02 (`f0fe456`). Both sides use the same tools, frames and cameras.

**Where to look:**
- [compare.html](compare.html) has the before/after sheets, the Watchman foot crops and links to all players.
- 60 fps players, both gait phases (gait B is the walk cycle shifted half a cycle, so the other foot leads):

| Group | Pass 02 gait A | Pass 03 gait A | Pass 02 gait B | Pass 03 gait B |
|---|---|---|---|---|
| Recruit critical | [play](../review-after-02/sequence/RecruitMedium/critical/play.html) | [play](sequence/RecruitMedium/critical/play.html) | [play](sequence/RecruitMedium/critical-gaitB-pass02/play.html) | [play](sequence/RecruitMedium/critical-gaitB/play.html) |
| Watchman combo | [play](../review-after-02/sequence/WatchmanMedium/combo/play.html) | [play](sequence/WatchmanMedium/combo/play.html) | [play](sequence/WatchmanMedium/combo-gaitB-pass02/play.html) | [play](sequence/WatchmanMedium/combo-gaitB/play.html) |

- Pass-02 `.blend` files are in [blend-before/](blend-before/). Raw numbers are in [measure-pass02.txt](measure-pass02.txt) / [measure-pass03.txt](measure-pass03.txt) (JSON next to them), from [tools/measure03.py](tools/measure03.py). It uses the director's method: four-vertex flat-sole mean and the blade `tip` point.

**Scope kept:** only three clips changed: `RecruitMedium/Critical`, `WatchmanMedium/M1_2` and `WatchmanMedium/M1_3`. Set scripts changed: `animation/sets/RecruitMedium.py` and `WatchmanMedium.py`. No marker, duration or hitbox path changed. Both sets rebuild with `RESULT: OK`; the only warnings are the existing Equip/Unequip ones.

## Pass 1 · Recruit thrust in one push

**Changes (Critical block):**
- The 0.567 s passing key moved back to about 60% of its pass-02 distance from W: RootJoint (0,0,−29) pos (0,0.1,0.04), Neck (−3,0,23), Right Shoulder (−14,41,10), RightGrip Z 16, Left Shoulder (−6,−12,−70), hips 0 / −13.
- Its outgoing ease changed from Quad.In to Linear. Quad.In restarted every joint from zero speed at f34, which was the stall.
- New drive key at 0.617 s (f37): RootJoint (6,0,2) pos (0.08,−0.12,0.02), Neck (−7,0,−2), Right Shoulder (−8,7,43), RightGrip Z 46, Left Shoulder (−8,−5,−26), hips 18 / −2, Linear. The turn channels (root/neck Z, shoulder Y) sit on their straight line, so the point stays in the lane. The extension channels are only about 40% of the way to contact, so f37–39 carry the most travel.
- W (0.500 s, Quad.In), the f39 contact key and everything after it are unchanged.

**Measured, tip step per frame (stud):**

| Step into | f31 | f32 | f33 | f34 | f35 | f36 | f37 | f38 | f39 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pass 02 | 0.116 | 0.362 | 0.641 | 0.939 | **0.130** | 0.327 | 0.505 | 0.600 | 0.575 |
| Pass 03 | 0.079 | 0.242 | 0.420 | 0.614 | **0.577** | 0.552 | 0.510 | **0.682** | 0.487 |

Wrist forward travel per frame, pass 03: 0.056 / 0.176 / 0.308 / 0.448 / 0.501 / 0.488 / 0.460 / 0.661 / 0.515. In pass 02 it dropped from 0.726 into f34 to 0.108 into f35.

| Check | Target | Pass 02 | Pass 03 |
|---|---|---|---|
| f34→35 step vs f33→34 | ≥ half | 0.130 vs 0.939 (14%) | 0.577 vs 0.420 (137%) |
| Smallest step f34–39 | no displaced stall | 0.130 | 0.487 (f39) |
| Tip z at f30 / f34 | f34 ≥ f30 | 0.83 / 1.46 | 0.83 / 1.32 |
| Blade yaw at f39 | ≤ 10° | 6.2° | 6.2° |
| Lateral tip at f39 | ≤ 1.1 | 0.66 | 0.66 |
| Largest lateral tip f34–39 | ≤ 1.1 | 0.75 | 0.88 |
| Largest yaw f34–39 | | 10.4° | 10.0° (f34) |
| Wrist f46 vs f39 | behind | −2.05 vs −2.20 (0.15 back) | unchanged |

**Viewed:** [context sheet-02](context/RecruitMedium/sheet-02.png) (overhead f30–63): the blade stays pointed down the lane from f34 through contact.

**Flag for the director:**
- The largest step is f37→38 (0.682), not the contact step. f38→39 (0.487) is the smallest of the six after f33. The arm nears full extension there, so tip speed falls even on a linear segment. Judge in the player whether the accent still reads as contact.
- The drive is more even than pass 02, so f34 shows less extension: tip z 1.32 instead of 1.46, and wrist y 0.42 instead of −0.24.

## Pass 2 · Watchman weight transfer at f17–20

**Changes (M1_2 and M1_3 only):**
- New helper `lean()` adds RootJoint side bend (rot Y) on top of the existing `mix(w, s)` passing key. The blade, arm and neck keys are untouched.
- Passing key at 0.294 s: side bend +4° (M1_2) and −4° (M1_3).
- New RootJoint-only key at 0.317 s (f19): on the straight line from the passing key to StrikeEnd, plus +2.5° (M1_2) and −3.5° (M1_3) side bend. `torso_key()` builds it. Values in the clips:
  - M1_2 at 0.294: rot (2.4, 0.22, 11.56). At 0.317: rot (6.635, −0.646, −5.803), pos Z −0.019.
  - M1_3 at 0.294: rot (1.76, 0.83, −4.28). At 0.317: rot (7.689, 1.225, 9.695), pos Z −0.0253.
- StrikeEnd and catch keys (f21.42–27) are unchanged. Root height was not changed (`M12_DROP`/`M13_DROP` are 0).

**Measured, flat-sole mean (stud), right / left:**

| Frame | M1_2 pass 02 | M1_2 pass 03 | M1_3 pass 02 | M1_3 pass 03 |
|---|---|---|---|---|
| f14 | +0.080 / −0.070 | +0.080 / −0.070 | −0.076 / +0.107 | −0.077 / +0.107 |
| f15 | +0.057 / −0.052 | +0.062 / −0.057 | −0.056 / +0.075 | −0.062 / +0.082 |
| f16 | +0.004 / −0.010 | +0.025 / −0.032 | −0.009 / +0.007 | −0.033 / +0.030 |
| **f17** | −0.055 / +0.039 | **−0.008 / −0.011** | +0.046 / −0.066 | **−0.006 / −0.018** |
| **f18** | −0.091 / +0.072 | **−0.020 / −0.005** | +0.083 / −0.109 | **−0.000 / −0.034** |
| **f19** | −0.094 / +0.079 | **−0.012 / −0.012** | +0.093 / −0.110 | **−0.017 / −0.015** |
| **f20** | −0.065 / +0.061 | **−0.021 / +0.007** | +0.077 / −0.073 | **+0.012 / −0.023** |
| f21 | −0.003 / +0.017 | +0.007 / +0.003 | +0.036 / +0.002 | +0.018 / +0.014 |
| f21.42 | +0.031 / −0.008 | same | +0.012 / +0.044 | same |
| f22–27 | within ±0.023 | same | within ±0.021 | same |
| f28 | +0.020 / −0.022 | same | −0.025 / +0.051 | same |

- f17–20: the loaded sole is within ±0.034 on both hits (target ±0.05). Neither foot hangs: the highest sole there is +0.012.
- f21.42–27 catches: identical to pass 02.
- Tip path covered by f18: M1_2 28.1% → 27.7%, M1_3 34.1% → 33.9% (target ≥25%).

**Viewed:** [foot crops f16–24](watchman-m1_2-m1_3-feet-f16-24.png). The rows are M1_2 pass 02, M1_2 pass 03, M1_3 pass 02 and M1_3 pass 03. In pass 03 both feet stay level through f17–20.

**Flag, frames just outside the edit:**
- f16 moved from about ±0.01 to about ±0.03, and f15 got about 0.005 worse (−0.057 / −0.062). Both are still windup frames.
- f14 (−0.070 / −0.077) is unchanged from pass 02. It sits outside ±0.05 and comes from the windup pose `w`, which was not in the brief.

## Studio over moving legs (measured)

**Setup:**
- Pass-03 clips were patched into the scratch build `BestowedCheck2.rbxlx`. This is not the cloud place.
- Played at 60 FPS (checked). The player held W, then attacked, from two walk-cycle start points.
- Same sampler as pass 02: support sole = the lower four-corner foot mean relative to the floor, every frame. "Join" = the largest Torso jump relative to HumanoidRootPart from 0.05 s before to 0.08 s after each attack start. "Lead" = the foot ahead at the attack start.

| Hit | Run 1: lead, support min | Run 2: lead, support min | Pass 02 (A / B) | Largest join |
|---|---|---|---|---|
| Watchman M1_2 | L, −0.075 | R, −0.022 | −0.066 / −0.039 | 0.000 |
| Watchman M1_3 | L, −0.042 | R, −0.018 | −0.106 / −0.029 | 0.000 |
| Recruit Critical | R, −0.018 | L, −0.006 | −0.001 / −0.008 | 0.021 |
| Watchman M1_1 (unchanged, reference) | R, −0.064 | L, −0.085 | | 0.000 |

- Plain walking support was −0.001 to −0.019.
- In the first Recruit run with the left foot leading, the critical did not fire because of its cooldown. That sample was discarded and the run repeated after a wait.
- **Flag:** M1_2 with the left foot leading still dips −0.075 over moving legs, about the same as pass 02 (−0.066). The unchanged M1_1 dips as much (−0.064 / −0.085), which matches the pass-02 finding that this comes from the walk layer under the attacks. M1_3's worst case improved from −0.106 to −0.042.
- Studio runs were measured, not filmed. The moving-leg captures to watch are the gait A / B Blender players above.
- **Not checked:** hit registration.

## Targets missed or for the director to rule on

1. Recruit: the fastest step is f37→38, one frame before contact (see Pass 1).
2. Recruit: f34 tip z is 1.32. It still meets ≥ f30, but it is lower than pass 02's 1.46.
3. Watchman windup f14–16: f14 is outside ±0.05 (unchanged), f15 is slightly worse, f16 is still within ±0.05.
4. Watchman M1_2 over moving legs with the left foot leading: −0.075 in Studio (walk layer).

Nothing is committed.
