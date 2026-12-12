# Hand-animating in Blender

Four rig files, one per animation set:

| File | What's in it | Exports to |
|---|---|---|
| `Rig_Light.blend` | R6 rig + Silver Scout sword, Light clips | `AnimationClips/Light` |
| `Rig_Medium.blend` | R6 rig + Watchman sword, Medium clips | `AnimationClips/Medium` |
| `Rig_Heavy.blend` | R6 rig + Recruit Greatsword (two-handed), Heavy clips | `AnimationClips/Heavy` |
| `Rig_Movement.blend` | R6 rig, no sword: Idle, Walk, Run, Jump, Fall, Crouch, CrouchWalk | `AnimationClips/Default` |

Each clip is already an empty **action** named `<Set> <Clip>` (e.g. `Light M1_1`) with the right length.
Attack actions also have the `WindupEnd` and `StrikeEnd` markers placed at the real server timing.

## Animating

1. Open a rig file and go to the **Animation** workspace (tab at the top).
2. In the Dope Sheet, switch the mode to **Action Editor**. Pick a clip from the action dropdown.
3. Click a body part's outline to select its bone (the boxes themselves can't be selected).
   Rotate with `R`, move with `G` (limbs can move off the body), insert a key with `I`.
   - Red = right side, blue = left side, yellow = torso and head.
   - The small ball at the right hand is `RightGrip`, the wrist. Rotate it to angle the sword.
4. Attacks: in the Action Editor, turn on **Marker > Show Pose Markers** to see `WindupEnd` / `StrikeEnd`.
   - Windup peaks at `WindupEnd`. The blade cuts between the two markers: that's when the hitbox is live.
   - The action's custom property `hitbox_path` says which way the cut must travel (Sweep yaw: negative =
     character's right; Vertical pitch: positive = up).
   - You can move the markers. The game stretches each segment to the server timing either way.
5. Clip length = the action's **Manual Frame Range** end (Action panel in the sidebar, `N`). 60 fps.
6. Heavy: a small sphere on the grip (`LeftHandTarget`) shows where the left fist goes. Pose the left arm so the
   blue ball on the left hand sits on that sphere during Hold, Block, windups and strikes.
7. Save (`Ctrl+S`).

Rules the game applies (from `animation/AUTHORING.md`):
- Attacks, Block, Equip: key the upper body only, so players can swing while walking.
  If you turn or lean the torso in such a clip, the game keeps the legs still; Blender won't show that.
- Movement clips key the whole body.
- Looped clips (Idle, Walk, Run, Hold, Block, Fall, Crouch) must end on the same pose they start on.

## Exporting to the game

```powershell
cd C:\Users\emili\OneDrive\Documents\Bestowed
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b animation/handmade/Rig_Light.blend --python-exit-code 1 --python animation/handmade/export_handmade.py
```

Add `-- --only M1_1,M1_2` to export only some clips. Actions with no keys are skipped, so the old
generated clip stays in the game until you animate its replacement. Rojo syncs the new `.luau` into Studio.

- If `animation/sets/<Set>.py` still defines a clip you've hand-animated, running `make_set.py` for that
  set overwrites it. Remove the clip from the set script first, or don't run `make_set` for that set.
- `Crouch` / `CrouchWalk` play while crouched (C toggles crouch). The game copies are exported from the
  drafts for now (`--only Crouch,CrouchWalk --include-drafts`); export again once you finish them.

## Drafts

`draft_style.py` fills every empty action of a rig file with a rough draft in the style of your
`Default Run` (contact keys only, mirrored middle pose, Auto Clamped Bezier, limbs that slide with
their swing, crouch + lean + side roll). Drafted actions are named `... (draft)` and carry the custom
property `draft`. `export_handmade.py` skips them: when a draft is finished, delete the `draft`
property (Action panel, `N` sidebar > Custom Properties) and the ` (draft)` suffix, then export.
Actions that already have keys are never touched.

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b animation/handmade/Rig_Light.blend --python-exit-code 1 --python animation/handmade/draft_style.py
```

## Rebuilding the rigs

`build_handmade.py` creates any missing rig file. It never touches existing ones (they hold your work)
unless you pass `--force`.
