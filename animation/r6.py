"""Shared constants and math for the Bestowed R6 animation pipeline (runs inside Blender).

Axis conversion, Roblox -> Blender
----------------------------------
Roblox: X = character's right, Y = up, Z = back (a character faces -Z).
Blender: Z up, and the character faces -Y (Blender's front view looks at its face), so its left
side is +X (the usual Blender rig convention).

    blender_vector = B @ roblox_vector,   B = [[-1, 0, 0], [0, 0, 1], [0, 1, 0]]
    i.e. (x, y, z)_roblox -> (-x, z, y)_blender

B is a proper rotation (det +1) and its own inverse. A Roblox frame F = (R, p) in
HumanoidRootPart space is placed in Blender as  phi(F) = T(0, 0, rootHeight) @ B4 @ F  (its
axes become B @ R's columns). Because phi(F @ G) = phi(F) @ G, every LOCAL transform is
numerically identical in both programs: a bone's local rotation / location relative to its rest
pose IS the Roblox joint transform T (Motor6D: C0 = C0rest * T). No per-axis conversion is needed
when exporting, as long as the bones are built with build_rig.py.

Rotations are Euler angles in Blender's 'ZYX' mode, which is the same matrix as Roblox's
CFrame.Angles(x, y, z) (= Rx @ Ry @ Rz).
"""

import json
import math
import os

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RIG_JSON = os.path.join(HERE, "rig_r6.json")
TIMINGS_JSON = os.path.join(HERE, "attack_timings.json")
SETS_DIR = os.path.join(HERE, "sets")
PREVIEW_DIR = os.path.join(HERE, "previews")
BLEND_DIR = os.path.join(HERE, "blend")
CLIPS_DIR = os.path.join(REPO, "src", "shared", "AnimationClips")
SWORDS_DIR = r"C:\Users\emili\bestowed swords\Sword_Collection_10_Optimized"

FPS = 60

JOINTS = ["RootJoint", "Neck", "Right Shoulder", "Left Shoulder", "Right Hip", "Left Hip", "RightGrip"]
# Which bone moves which part.
PART_BONE = {
    "Torso": "RootJoint",
    "Head": "Neck",
    "Right Arm": "Right Shoulder",
    "Left Arm": "Left Shoulder",
    "Right Leg": "Right Hip",
    "Left Leg": "Left Hip",
}
BONE_PARENT = {
    "RootJoint": None,
    "Neck": "RootJoint",
    "Right Shoulder": "RootJoint",
    "Left Shoulder": "RootJoint",
    "Right Hip": "RootJoint",
    "Left Hip": "RootJoint",
    "RightGrip": "Right Shoulder",
}
# Clips the game treats as attacks (need WindupEnd and StrikeEnd markers).
ATTACK_CLIPS = {"M1_1", "M1_2", "M1_3", "M1_4", "M1_5", "Critical"}
KNOWN_CLIPS = ATTACK_CLIPS | {
    "Hold", "Equip", "Unequip", "Block", "Idle", "Walk", "Run", "Jump", "Fall",
    "Parry", "Roll", "Hitstun", "Stagger", "GuardBroken",
}
LOOPED_CLIPS = {"Idle", "Walk", "Run", "Hold", "Block", "Fall"}

B3 = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
# GLB swords imported into Blender: local (bx, by, bz) is Roblox handle-local (bx, bz, -by).
GLB_TO_ROBLOX = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))


def load_rig(path=RIG_JSON):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def cframe(comps):
    """Roblox CFrame components (x, y, z, R00..R22) -> 4x4 Matrix in Roblox space."""
    x, y, z, r00, r01, r02, r10, r11, r12, r20, r21, r22 = comps
    return Matrix(((r00, r01, r02, x), (r10, r11, r12, y), (r20, r21, r22, z), (0, 0, 0, 1)))


def angles(x, y, z):
    """Roblox CFrame.Angles(x, y, z) (radians) as a 4x4 matrix."""
    return (Matrix.Rotation(x, 4, "X") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(z, 4, "Z"))


def phi(m_roblox, root_height):
    """Roblox HumanoidRootPart-space frame -> Blender armature-space matrix."""
    b4 = B3.to_4x4()
    return Matrix.Translation((0, 0, root_height)) @ b4 @ m_roblox


def joint_frames(rig):
    """Rest frame of every joint (the frame clip values are expressed in), Roblox HRP space."""
    parts = {name: cframe(p["cframe"]) for name, p in rig["parts"].items()}
    out = {}
    for name in JOINTS:
        j = rig["joints"][name]
        out[name] = parts[j["part0"]] @ cframe(j["frame"])
    return out


def part_rest(rig):
    return {name: cframe(p["cframe"]) for name, p in rig["parts"].items()}


def load_timings():
    if not os.path.exists(TIMINGS_JSON):
        return {}
    with open(TIMINGS_JSON, "r", encoding="utf-8") as f:
        return json.load(f).get("weapons", {})


def sword_info(model_file):
    """Size data for a sword GLB from the pack's manifest.json (grip center, length...)."""
    manifest = os.path.join(SWORDS_DIR, "manifest.json")
    with open(manifest, "r", encoding="utf-8") as f:
        data = json.load(f)
    for m in data["models"]:
        if m["file"] == model_file:
            w, t, length = m["dimensions_studs"]
            grip = m["grip_center_studs"]
            return {"file": model_file, "width": w, "thickness": t, "length": length,
                    "grip": grip, "tip": length - grip, "pommel": -grip}
    raise KeyError("no sword %r in manifest.json" % model_file)


def deg(v):
    return tuple(math.degrees(a) for a in v)


def rad(v):
    return tuple(math.radians(a) for a in v)


def vec(v):
    return Vector(v)
