# Authoring animation clips for Bestowed (R6)

Everything here runs in Blender 5.2, headless. You write a Python *set script*; one command builds
the R6 rig, runs your script, checks the clips, exports them to Luau for the game and renders
preview sheets. The game finds new clip files by convention: there is nothing to register.

## 0. Rules for parallel authors

You may create or change **only**:

- `animation/sets/<YourSet>.py` (one script per set folder you own),
- the files it generates: `src/shared/AnimationClips/<YourSet>/*.luau`, `animation/previews/<YourSet>/*`,
  `animation/blend/<YourSet>.blend`.

Never edit shared code or data: `src/**` (other than your generated clip folder), `animation/*.py`,
`animation/rig_r6.json`, `animation/attack_timings.json`, this file, other people's sets, README / CONTEXT.
If the pipeline seems to need a change, write it down in your report instead.

**Do not use Studio.** It is shared and only the lead tests in it: no play mode, no `execute_luau`,
no screenshots. Use the checks and previews below.

Who owns what:

| Author | Set scripts (folder = SET) | Preview sword (`WEAPON`) |
|---|---|---|
| Fists + shared | `Fists.py` (unarmed attacks, Block), `Shared.py` (Parry, Roll, Hitstun, Stagger, GuardBroken) | `None` / a medium sword for Shared |
| Light | `Light.py` (+ optional per-weapon sets, e.g. `Needle.py`) | `01_Silver_Scout` |
| Medium | `Medium.py` (WatchmanMedium / WayfarerMedium use it; RecruitMedium has its own reference set) | `05_Watchman_Medium` |
| Heavy | `Heavy.py` (two-handed) | `07_Recruit_Greatsword`, `TWO_HANDED = True` |

`Default.py` and `RecruitMedium.py` are the reference sets (lead-owned). Copy their structure and quality.

## 1. Commands

```powershell
cd C:\Users\emili\OneDrive\Documents\Bestowed
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python-exit-code 1 --python animation/make_set.py -- Light
```

Options after the set name: `--check` (only check, write nothing), `--no-render` (check + export, no
previews), `--only M1_1,M1_2` (render only these). The run ends with `RESULT: OK` or `RESULT: FAILED`
(and exit code 1). It prints, per clip, duration / markers / keyed joints, then how the game will
stretch each attack segment for every weapon that uses the set, then `WARNING` / `ERROR` lines.
A run takes 10-40 s. Outputs:

- `src/shared/AnimationClips/<SET>/<Clip>.luau`: the clips (generated, never edit by hand; stale clips
  that your script no longer defines are deleted),
- `animation/previews/<SET>/<Clip>.png` (+ `.txt` with the column times) and `_rest.png`,
- `animation/blend/<SET>.blend`: open it in Blender if you want to scrub (optional).

Other tools (rarely needed): `animation/build_rig.py -- --sword 07_Recruit_Greatsword --left` saves a rig
.blend; `export_clips.py` / `render_preview.py` re-run one step on a saved .blend.

## 2. A set script

```python
SET = "Light"                  # folder under src/shared/AnimationClips (default: the file name)
WEAPON = "01_Silver_Scout"     # sword GLB shown in the right hand (file name in the sword pack's GLB folder)
TWO_HANDED = False             # True: also checks the left hand stays on the grip
PREVIEW = {}                   # optional: {"M1_1": [0, "WindupEnd", 0.2, "StrikeEnd", "end"]}

def build(kit):
    c = kit.clip("M1_1", duration=0.37)            # looped=True/False (default: looped for Idle/Walk/Run/Hold/Block/Fall)
    c.key(0.00, HOLD, ease="Sine.Out")
    c.key(0.15, {"Right Shoulder": (-8, -70, 85), "RightGrip": (0, 0, 60),
                 "RootJoint": {"rot": (0, 0, -30), "pos": (0, 0, -0.05)}}, ease="Quad.In")
    c.marker("WindupEnd", 0.15).marker("StrikeEnd", 0.25)
```

- `c.key(t, pose, ease)`: t in seconds. `pose` maps joint -> `(x, y, z)` degrees, or
  `{"rot": (x, y, z), "pos": (x, y, z)}`. Joints you leave out are not keyed at that time.
- `ease` is the easing from this key to that joint's next key: `"Linear"`, `"Constant"`, `"Bezier"`
  (smooth spline; exported as baked 60 fps samples), or `"<Style>.<In|Out|InOut>"` with Style in
  Sine, Quad, Cubic, Quart, Quint, Exponential, Circular, Back, Bounce, Elastic (Roblox easing names).
  `.In` = starts slow, ends fast (use INTO a strike); `.Out` = starts fast, settles (follow-through).
- `c.hold(t0, t1, pose)` keys the same pose twice; `c.marker(name, t)`.
- `kit.mirror(pose)` swaps left/right limbs and mirrors torso/neck (RightGrip is dropped).
  `kit.merge(a, b, ...)` combines poses (later wins).
- Looped clips are closed automatically (each joint returns to its first key at `duration`).
- If a joint uses `pos` in any key of a clip, its keys without `pos` get `pos = (0, 0, 0)`.
- Plain Python: build poses with functions and constants (see `sets/RecruitMedium.py`).

## 3. The rig and joint axes

R6, 1 stud = 1 Blender unit. Parts: Torso 2x2x1, arms and legs 1x2x1, head ~1.25. The HumanoidRootPart
center is 3 studs above the floor; shoulders pivot 0.5 above it, hips 1 below it.

A pose value is `CFrame.Angles(x, y, z)` (degrees) in the joint's own frame, i.e. the Roblox
Motor6D transform (`C0 = C0rest * CFrame.new(pos) * CFrame.Angles(x, y, z)`). Angles compose as Roblox
does: **Z is applied first, then Y, then X, all about the joint's fixed axes.** For an arm that reads
as: raise it (Z), swing the raised arm sideways around the vertical (Y), then tilt it in the frontal
plane (X). In Blender the bones use Euler mode `ZYX`, which is the same thing.

| Joint | +X | +Y | +Z | pos axes |
|---|---|---|---|---|
| `RootJoint` (torso; pivot at the torso center, legs are its children) | lean forward | lean (side-bend) to the character's left | turn left | X = left, Y = back, Z = up |
| `Neck` | look down | tilt head to the left | turn head left | (don't) |
| `Right Shoulder` | arm swings in across the body (`-X` = out to the right side) | raised arm swings to the left (across); hanging arm twists | **raise forward** (90 = horizontal, 180 = straight up) | (don't) |
| `Left Shoulder` | arm swings in across the body (`-X` = out to the left side) | raised arm swings to the left (out); `-Y` swings it across to the right | **swing back** (`-Z` raises it forward) | (don't) |
| `Right Hip` | leg swings in (across) | twist | leg forward | (don't) |
| `Left Hip` | leg swings in (across) | twist | leg back (`-Z` = forward) | (don't) |
| `RightGrip` (the wrist: the sword in the right hand; ignored without a Tool) | blade swings toward the body around the arm's axis (with the arm forward and blade up: blade tips to the left) | blade rolls around its own length (edge direction) | blade tips down toward the arm's line (+90 = the blade continues the arm, like a spear); `-Z` tips it up toward the forearm | (don't) |

Mirroring a right-side value onto the left side: `(x, y, z) -> (x, -y, -z)` (that is what `kit.mirror` does).

Handy facts:

- Blade pitch (relative to the torso) is about `Right Shoulder Z - RightGrip Z` while the arm is in front:
  arm Z 28 with grip Z -18 gives the blade ~46 deg up (the RecruitMedium Hold). Torso lean (RootJoint X)
  tips everything by that much more.
- Thrusts: arm `Z` ~90 and `RightGrip Z` 90 put arm and blade in one straight line.
- Horizontal slashes: arm `Z` 80-90, `RightGrip Z` 60-75 (blade nearly along the arm), sweep the arm's `Y`
  (negative = to the character's right, positive = across to the left) together with RootJoint `Z`.
- Overheads: arm `Z` 170+ with `RightGrip Z` about -10 puts the blade behind the head; chop down to arm `Z` 60.
- A torso lean drags the legs with it if the clip keys the hips; cancel it on the hips
  (lean forward by L: Right Hip `Z + L`, Left Hip `Z - L`).

## 4. Clip names, lookup chain and markers

| Clip | Layer | Timing in game |
|---|---|---|
| `M1_1` .. `M1_4` (Heavy: `M1_1` .. `M1_3`), `Critical` | action | **time-warped** to the server attack (below); needs markers |
| `Hold` | hold | the stance while the weapon is out (looped or held last frame); off while running |
| `Equip`, `Unequip` | action | natural speed, played when the Tool is equipped / unequipped (cosmetic) |
| `Block` | action | held while blocking (looped, or holds its last frame) |
| `Idle`, `Walk`, `Run` | locomotion | looped; Walk plays at speed/16, Run at speed/24 (authored for 16 and 24 studs/s) |
| `Jump`, `Fall` | locomotion | Jump holds its last frame, Fall loops |
| `Parry`, `Roll`, `Hitstun`, `Stagger`, `GuardBroken` | action | Roll is stretched to the 0.4 s dodge; the others play at natural speed and hold their last frame until the state ends |

Sets are looked up in order, first hit wins:
armed: `<weapon id>` -> `<class>` (Light / Medium / Heavy) -> `Fists` -> `Shared` -> `Default`;
unarmed: `Fists` -> `Shared` -> `Default`.
Locomotion (Idle / Walk / Run): weapon drawn: `<weapon id>` -> `<class>` -> `Default`; sheathed or fists:
always `Default` (everyone moves the same with no weapon out). If no set has a clip, the game falls back
to the old procedural poses, so missing clips never break anything.

**Markers and time warp.** Attack clips need `WindupEnd` and `StrikeEnd`
(`0 < WindupEnd < StrikeEnd <= Duration`). In game, clip time `0..WindupEnd` is stretched to the server
windup, `WindupEnd..StrikeEnd` to the active (hitbox) frames, and `StrikeEnd..Duration` to recovery. So
WindupEnd = the instant the blade starts cutting, StrikeEnd = the end of the cut (the hitbox sweep), and the
rest is follow-through and return. Author each segment at the real duration
(`animation/attack_timings.json`; make_set prints the factors and warns beyond x0.33-x3). The hitbox
paths there tell you which way each swing must go (Sweep yaw: negative = the character's right; Vertical
pitch: positive = up; Thrust = straight ahead): the blade must visibly travel that path during the
active segment.

## 5. Layering: what to key

Layers, bottom to top: **locomotion** (Idle/Walk/Run/Jump/Fall) < **hold** (Hold) < **action** (everything
else). A clip only drives the joints it keys; other joints show the layer below. New clips blend in over
~0.06-0.2 s and out over ~0.15-0.25 s.

- **Attacks, Block, Parry, Equip/Unequip:** key the upper body: `RootJoint`, `Neck`, both shoulders,
  `RightGrip`. Leave the hips alone so the player can swing while walking. Key the hips only for a
  committed full-body move (a finisher lunge, a heavy slam, Roll, Stagger, GuardBroken).
- **Pelvis lock:** R6 has no waist, so turning or leaning the `RootJoint` would swing the legs. When an
  upper layer keys `RootJoint` but not a hip, the game counter-rotates that hip so the legs keep the
  lower layer's pose (rotation only; the legs still follow the torso's position). Previews and checks
  do the same. So: never key a torso `pos` drop without also keying the hips (legs would sink into the floor).
- **Hold** keys the arms and `RightGrip` (+ optionally `RootJoint`/`Neck` for the stance). It sits above
  locomotion, so a weapon `Walk` should key only the legs and `RootJoint` (bob). Hold is switched off while
  running, so a weapon `Run` keys the whole body including the sword arm.
- **Locomotion** clips key everything they need (legs, torso bob/lean, arms).
- Start attacks from the Hold pose (or from the previous combo hit's end pose) and end them in a pose
  close to the next hit's start (or back in Hold for the last hit and Critical).

## 6. Hands and grips

- The game welds the sword with its grip center 0.25 studs up inside the right fist. With the arm
  hanging and `RightGrip` at 0, the blade points straight ahead, edges up and down, flats sideways
  (a hammer grip). The previews use exactly this placement.
- **One-handed** (Light, Medium): the right hand holds the sword; the left arm balances (forward
  in windups, back in strikes) and never crosses the blade.
- **Two-handed** (Heavy): the sword is still parented to the right hand. Pose the left arm so the left
  fist sits on the grip about 0.55 studs below the right hand (toward the pommel) in Hold, Block and
  through every attack's windup and strike; `TWO_HANDED = True` makes make_set warn when the left hand is
  more than 0.5 studs off. Let go only in follow-throughs or one-handed flourishes.
- **Fists:** no Tool, `RightGrip` does nothing. Jabs extend the arm forward (`Z` ~90) from a guard (`Z` 60-80).
- **Holsters (sheathed weapons):** Light and Medium hang on the left hip, hilt forward, blade slanting back
  and down; Heavy is across the back, hilt over the right shoulder. `Equip` reaches there and draws into
  Hold, `Unequip` puts it back. (The Tool appears / disappears in the hand at the start of the clip; the
  clips are cosmetic.)

## 7. Quality bar (Deepwoken-like)

- **Readable windup:** a clear anticipation (torso coils, weapon pulls back, the off arm counterbalances)
  that peaks exactly at `WindupEnd`. Criticals: a longer, unmistakable windup (the game adds class-colored
  particles; the pose must still read on its own).
- **Snappy strike:** `WindupEnd -> StrikeEnd` covers the whole cut along the hitbox path, accelerating
  (`.In` easing); the torso unwinds with it.
- **Follow-through:** overshoot past the strike and settle (`.Out`), never a dead stop at `StrikeEnd`.
- **Combo flow:** `M1_n`'s last key ~= `M1_(n+1)`'s first key; alternate directions as the hitbox paths do;
  each hit distinct (height, direction, footwork); the last hit is the biggest.
- **Weight per class:** Light quick and small, Medium balanced, Heavy big arcs, slow windups, two hands.
- **No clipping:** the blade never passes through the head, torso or legs, arms don't sink into the torso,
  feet and blade stay above the floor. make_set's warnings catch the obvious cases; also look at the sheets.
- Keep every clip close to the real timing; keep values sane (no 720 deg spins between keys).

## 8. Checking your work without Studio

1. `make_set.py` must end with `RESULT: OK`. Fix every `ERROR` (missing/invalid markers, unknown joints,
   looped attacks) and every clipping `WARNING` you can.
2. Read the stretch table: factors near 1.0 for your set's weapons.
3. Look at the previews (`animation/previews/<SET>/<Clip>.png`, open them with your image viewer / Read
   tool). Columns are the times in the `.txt`; default for attacks: start, mid-windup, WindupEnd,
   mid-strike, StrikeEnd, mid-recovery, end. Rows: 3/4 front-right view, right side view, top view (front
   at the bottom of the tile, the character's right on the tile's left). Right arm is red, left arm blue,
   yellow stripe = chest, red nose = face. Check that the blade follows the hitbox path between columns 3
   and 5, that consecutive combo clips connect, and that the silhouette reads.
4. `_rest.png` shows the grip at rest.

That is all the verification authors do; the lead tests in Studio.

## 9. How the game uses the files (for reference)

`src/shared/ClipLibrary.luau` discovers `AnimationClips/<Set>/<Clip>` modules at runtime and samples
them; `src/client/ClipPlayer.luau` blends the layers and writes the joints of every fighter on every client;
`src/client/AnimController.luau` picks the clips (velocity, `Sprinting`, `State` attributes, Tool equip,
attack events). Clip format: see the header of `animation/export_clips.py`.
