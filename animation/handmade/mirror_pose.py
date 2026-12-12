"""Mirror the pose on the current frame onto another frame (left <-> right), and key it.

In Blender: Scripting tab -> Text -> Open -> this file -> Run Script (Alt+P over the text editor).
Target: current frame + half the action length (frame 0 -> 15 in a 30-frame run).
Run it from the loop's first frame and it also copies that pose onto the last frame (clean loop).

SETTINGS live on the rig, so you change them without touching this file:
  Properties panel -> Object tab (orange square) -> Custom Properties
    Mirror Right Arm / Mirror Left Arm:
      swap      take the other arm's pose, mirrored (normal run arm swing)
      stay      keep this arm exactly as it is (an arm holding the sword)
      opposite  swing this same arm the other way (forward <-> back)
    Mirror Torso:   flip (lean/turn goes to the other side) or stay (keep it)
They're created the first time you run the script, with defaults per rig file:
  Light / Medium: right stay, left opposite.  Heavy: both stay.  Movement: both swap.

Legs always swap. RightGrip (the sword wrist) is never mirrored: it keeps its angle.
Mirror math is the same as clipkit.Kit.mirror: rotation (x, y, z) -> (x, -y, -z), location (-x, y, z).
"""

import bpy

ARM_MODES = ("swap", "stay", "opposite")
TORSO_MODES = ("flip", "stay")
DEFAULTS = {
    "Light": ("stay", "opposite"), "Medium": ("stay", "opposite"),
    "Heavy": ("stay", "stay"), "Movement": ("swap", "swap"),
}

arm = bpy.data.objects["R6"]
scene = bpy.context.scene
src = scene.frame_current
act = arm.animation_data.action if arm.animation_data else None

# Settings (created on the rig with defaults the first time).
right_def, left_def = DEFAULTS.get(arm.get("rig_file"), ("swap", "swap"))
for key, default in (("Mirror Right Arm", right_def), ("Mirror Left Arm", left_def), ("Mirror Torso", "flip")):
    if key not in arm:
        arm[key] = default
modes = {
    "Right Shoulder": str(arm["Mirror Right Arm"]).strip().lower(),
    "Left Shoulder": str(arm["Mirror Left Arm"]).strip().lower(),
}
torso_mode = str(arm["Mirror Torso"]).strip().lower()
for bone, m in modes.items():
    if m not in ARM_MODES:
        raise ValueError("%s: %r is not one of %s" % (bone, m, ", ".join(ARM_MODES)))
if torso_mode not in TORSO_MODES:
    raise ValueError("Mirror Torso: %r is not one of %s" % (torso_mode, ", ".join(TORSO_MODES)))

target = src + (round((act.frame_range[1] - act.frame_range[0]) / 2) if act else 15)

keyed_paths = set()
if act and act.slots:
    from bpy_extras import anim_utils
    bag = anim_utils.action_get_channelbag_for_slot(act, arm.animation_data.action_slot or act.slots[0])
    if bag:
        keyed_paths = {fc.data_path for fc in bag.fcurves}


def uses_loc(name, loc):
    return any(abs(v) > 1e-6 for v in loc) or ('pose.bones["%s"].location' % name) in keyed_paths


def read(name):
    pb = arm.pose.bones[name]
    return tuple(pb.rotation_euler), tuple(pb.location)


def mirrored(rot, loc):
    (x, y, z), (lx, ly, lz) = rot, loc
    return (x, -y, -z), (-lx, ly, lz)


OTHER = {"Right Shoulder": "Left Shoulder", "Left Shoulder": "Right Shoulder",
         "Right Hip": "Left Hip", "Left Hip": "Right Hip"}
BONES = ["RootJoint", "Neck", "Right Shoulder", "Left Shoulder", "Right Hip", "Left Hip"]

# Work out the pose for the target frame.
pose = {}
for name in ("RootJoint", "Neck"):
    pose[name] = read(name) if torso_mode == "stay" else mirrored(*read(name))
for name in ("Right Hip", "Left Hip"):
    pose[name] = mirrored(*read(OTHER[name]))
for name, m in modes.items():
    rot, loc = read(name)
    if m == "stay":
        pose[name] = (rot, loc)
    elif m == "opposite":
        pose[name] = ((rot[0], rot[1], -rot[2]), loc)
    else:
        pose[name] = mirrored(*read(OTHER[name]))

# Key the source pose (so an unkeyed pose isn't lost), and the loop's end if run from its start.
frames = [src]
if act and src == int(act.frame_range[0]):
    frames.append(int(act.frame_range[1]))
for name in BONES + ["RightGrip"]:
    pb = arm.pose.bones[name]
    if name == "RightGrip" and 'pose.bones["RightGrip"].rotation_euler' not in keyed_paths \
            and max(map(abs, pb.rotation_euler)) < 1e-6:
        continue  # untouched wrist
    loc = uses_loc(name, pb.location)
    for f in frames:
        pb.keyframe_insert("rotation_euler", frame=f)
        if loc:
            pb.keyframe_insert("location", frame=f)
    if name == "RightGrip":  # the wrist keeps its angle on the target frame too
        pb.keyframe_insert("rotation_euler", frame=target)

# Key the target pose without changing frames.
for name, (rot, loc) in pose.items():
    pb = arm.pose.bones[name]
    pb.rotation_mode = "ZYX"
    pb.rotation_euler = rot
    pb.keyframe_insert("rotation_euler", frame=target)
    if uses_loc(name, loc):
        pb.location = loc
        pb.keyframe_insert("location", frame=target)

scene.frame_set(src)
print("mirrored frame %d onto frame %d in %r | right arm: %s, left arm: %s, torso: %s"
      % (src, target, act.name if act else None, modes["Right Shoulder"], modes["Left Shoulder"], torso_mode))
