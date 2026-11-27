"""Builds the R6 armature in Blender from animation/rig_r6.json.

Run alone to get a .blend with the rig (and optionally a sword) to look at:
    blender -b --python animation/build_rig.py -- [--sword 04_Recruit_Medium] [--left] [--save out.blend]

Bones are named after the Roblox joints: RootJoint, Neck, Right Shoulder, Left Shoulder,
Right Hip, Left Hip, plus RightGrip (the Tool weld in the right hand, used as a wrist).
Every bone's rest matrix is the joint's frame (see r6.py), so a bone's local rotation (Euler
'ZYX') and location are exactly the Roblox joint transform. Bone heads sit on the joint pivots;
the direction a bone points is just the joint frame's +Y and has no meaning of its own.

Each body part gets a box mesh parented to its bone (the right arm is tinted red and the left
arm blue so mirrored poses are easy to read; the head has a nose box on the face side).
attach_sword() parents a sword GLB to the right hand at the grip (and, for two-handed preview,
can put a second marker on the left hand).
"""

import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6  # noqa: E402

ARMATURE = "R6"

PART_COLORS = {
    "Torso": (0.20, 0.32, 0.55, 1),
    "Head": (0.95, 0.80, 0.62, 1),
    "Right Arm": (0.85, 0.45, 0.40, 1),
    "Left Arm": (0.45, 0.55, 0.85, 1),
    "Right Leg": (0.22, 0.22, 0.25, 1),
    "Left Leg": (0.30, 0.30, 0.34, 1),
}
# The R6 head part is 2x1x1 but its mesh renders about 1.25 studs; boxes use the visual size.
VISUAL_SIZE = {"Head": (1.25, 1.25, 1.25)}


def _material(name, color):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = color
    return mat


def _box(name, size, color):
    sx, sy, sz = size
    mesh = bpy.data.meshes.new(name)
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    verts = [(x, y, z) for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(_material("M_" + name, color))
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _parent_to_bone(obj, arm, bone, world):
    obj.parent = arm
    obj.parent_type = "BONE"
    obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = world


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = r6.FPS
    scene.frame_start = 0
    return scene


def build(rig=None):
    """Creates the armature (named "R6") with box meshes. Returns the armature object."""
    rig = rig or r6.load_rig()
    h = rig["rootHeight"]
    frames = r6.joint_frames(rig)
    parts = r6.part_rest(rig)

    data = bpy.data.armatures.new(ARMATURE)
    arm = bpy.data.objects.new(ARMATURE, data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    data.display_type = "STICK"
    arm.show_in_front = True

    bpy.ops.object.mode_set(mode="EDIT")
    for name in r6.JOINTS:
        b = data.edit_bones.new(name)
        b.head = (0, 0, 0)
        b.tail = (0, 0.4, 0)
        b.matrix = r6.phi(frames[name], h)
        b.use_deform = False
    # Preview-only helper (never exported): where a left hand would hold a grip.
    lg = data.edit_bones.new("LeftGripPreview")
    lg.head = (0, 0, 0)
    lg.tail = (0, 0.3, 0)
    lg.matrix = r6.phi(parts["Left Arm"] @ r6.cframe(rig["rightGrip"]["handGrip"]), h)
    lg.use_deform = False
    for name, parent in r6.BONE_PARENT.items():
        if parent:
            data.edit_bones[name].parent = data.edit_bones[parent]
    lg.parent = data.edit_bones["Left Shoulder"]
    # Preview-only helpers for the pelvis lock (see set_pelvis_lock): unparented copies of the hips.
    for hip in ("Right Hip", "Left Hip"):
        lock = data.edit_bones.new("Lock " + hip)
        lock.head = (0, 0, 0)
        lock.tail = (0, 0.3, 0)
        lock.matrix = data.edit_bones[hip].matrix.copy()
        lock.use_deform = False
    bpy.ops.object.mode_set(mode="OBJECT")

    for pb in arm.pose.bones:
        pb.rotation_mode = "ZYX"
    for hip in ("Right Hip", "Left Hip"):
        con = arm.pose.bones[hip].constraints.new("COPY_ROTATION")
        con.name = "PelvisLock"
        con.target = arm
        con.subtarget = "Lock " + hip
        con.target_space = "WORLD"
        con.owner_space = "WORLD"
        con.influence = 0.0

    for part, bone in r6.PART_BONE.items():
        size = VISUAL_SIZE.get(part, rig["parts"][part]["size"])
        obj = _box(part, size, PART_COLORS[part])
        _parent_to_bone(obj, arm, bone, r6.phi(parts[part], h))
    # A nose so the facing is obvious (Roblox -Z is the face side).
    nose = _box("Nose", (0.3, 0.25, 0.3), (0.9, 0.3, 0.2, 1))
    _parent_to_bone(nose, arm, "Neck", r6.phi(parts["Head"] @ Matrix.Translation((0, 0, -0.7)), h))
    # A chest stripe on the torso front.
    stripe = _box("Chest", (1.4, 0.3, 0.1), (0.9, 0.85, 0.3, 1))
    _parent_to_bone(stripe, arm, "RootJoint", r6.phi(parts["Torso"] @ Matrix.Translation((0, 0.5, -0.52)), h))

    # Ground grid for foot contact.
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Ground"
    ground.data.materials.append(_material("M_Ground", (0.55, 0.55, 0.52, 1)))
    bpy.context.view_layer.objects.active = arm
    return arm


def keyed_joints(action):
    """Names of the bones an action has curves for."""
    from clipkit import channelbag
    bag = channelbag(action)
    out = set()
    if bag is not None:
        for fc in bag.fcurves:
            if fc.data_path.startswith('pose.bones["'):
                out.add(fc.data_path[len('pose.bones["'):fc.data_path.index('"]')])
    return out


def set_pelvis_lock(arm, action):
    """Mirrors the game's pelvis lock in Blender: when a clip turns the RootJoint but does not key
    a hip, that hip keeps its rest orientation in the world (the game keeps the walking legs the
    same way), instead of swinging with the torso."""
    keyed = keyed_joints(action) if action is not None else set()
    for hip in ("Right Hip", "Left Hip"):
        con = arm.pose.bones[hip].constraints.get("PelvisLock")
        if con:
            con.influence = 1.0 if ("RootJoint" in keyed and hip not in keyed) else 0.0


def attach_sword(arm, model_file, hand="Right"):
    """Imports a sword GLB from the pack and parents it at the grip of a hand.

    hand="Right" uses the RightGrip bone (exactly where Roblox puts a Tool: Rig.HandGrip, so the
    RightGrip bone's rotation angles the blade like in game). hand="Left" uses LeftGripPreview,
    for checking two-handed holds only. Returns (object, info) where info has tip / pommel
    distances from the grip center along the blade.
    """
    info = r6.sword_info(model_file)
    path = os.path.join(r6.SWORDS_DIR, "GLB", model_file + ".glb")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("no mesh in " + path)
    sword = meshes[0]
    bpy.context.view_layer.update()
    # Bake the imported node transform into the mesh: vertices are then in the pack's Blender
    # space (blade +Z, grip center at the origin).
    world = sword.matrix_world.copy()
    sword.parent = None
    sword.data.transform(world)
    sword.matrix_world = Matrix.Identity(4)
    for o in new:
        if o is not sword and o.name in bpy.data.objects:
            bpy.data.objects.remove(o)
    sword.name = "Sword_" + hand
    bone = "RightGrip" if hand == "Right" else "LeftGripPreview"
    bpy.context.view_layer.update()
    rest = arm.matrix_world @ arm.data.bones[bone].matrix_local
    _parent_to_bone(sword, arm, bone, rest @ r6.GLB_TO_ROBLOX.to_4x4())
    steel = _material("M_SwordSteel", (0.72, 0.74, 0.78, 1))
    sword.data.materials.clear()
    sword.data.materials.append(steel)
    sword["tip"] = info["tip"]
    sword["pommel"] = info["pommel"]
    return sword, info


def _args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = {"sword": None, "left": False, "save": None}
    i = 0
    while i < len(argv):
        if argv[i] == "--sword":
            out["sword"] = argv[i + 1]
            i += 1
        elif argv[i] == "--left":
            out["left"] = True
        elif argv[i] == "--save":
            out["save"] = argv[i + 1]
            i += 1
        i += 1
    return out


if __name__ == "__main__":
    a = _args()
    reset_scene()
    armature = build()
    if a["sword"]:
        attach_sword(armature, a["sword"], "Right")
        if a["left"]:
            attach_sword(armature, a["sword"], "Left")
    save = a["save"] or os.path.join(r6.BLEND_DIR, "rig_r6.blend")
    os.makedirs(os.path.dirname(save), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=save)
    print("saved", save)
