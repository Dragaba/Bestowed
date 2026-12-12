"""Builds the hand-animation rig files in animation/handmade/ (one per class plus movement).

    blender -b --python animation/handmade/build_handmade.py -- [--force] [Light Medium Heavy Movement]

Each file has the R6 rig from animation/build_rig.py (same bones, so export is exact), the class's
sword in the right hand, clickable bone outlines, and one empty action per clip the game plays,
named "<Set> <Clip>" with its length and, for attacks, WindupEnd / StrikeEnd markers already placed
at the real server timings. Pick an action in the Action Editor and animate.

Existing rig files are never overwritten (they hold your work) unless you pass --force.
Export with export_handmade.py. Workflow: animation/handmade/README.md.
"""

import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import r6  # noqa: E402
import build_rig  # noqa: E402

# Representative weapon per class: its sword is shown and its timings place the attack markers.
CLASSES = {
    "Light": {"sword": "01_Silver_Scout", "timing": ["SilverScout"], "two_handed": False, "m1": 4},
    "Medium": {"sword": "05_Watchman_Medium", "timing": ["WatchmanMedium", "RecruitMedium"], "two_handed": False, "m1": 4},
    "Heavy": {"sword": "07_Recruit_Greatsword", "timing": ["RecruitGreatsword"], "two_handed": True, "m1": 3},
}
# Non-attack clips: (clip, seconds, looped). Lengths match the current generated clips.
CLASS_CLIPS = [
    ("Hold", 1.6, True), ("Idle", 1.6, True), ("Walk", 0.64, True), ("Run", 0.48, True),
    ("Block", 1.4, True), ("Equip", 0.5, False), ("Unequip", 0.5, False),
]
MOVEMENT_CLIPS = [  # set "Default": everyone uses these with no weapon out
    ("Idle", 2.4, True), ("Walk", 0.72, True), ("Run", 0.5, True), ("Jump", 0.35, False),
    ("Fall", 0.8, True), ("Crouch", 1.2, True), ("CrouchWalk", 0.8, True),
]

COLL_CONTROLS = "Controls"
COLL_HELPERS = "Helpers (hidden)"


def _timing(names, klass):
    weapons = r6.load_timings()
    for n in names:
        if n in weapons:
            return n, weapons[n]
    for n, w in weapons.items():
        if w.get("Class") == klass:
            return n, w
    return None, None


def _action(set_name, clip, seconds, looped, markers=None):
    act = bpy.data.actions.new("%s %s" % (set_name, clip))
    act["set"] = set_name
    act["clip"] = clip
    act["looped"] = looped
    act.use_fake_user = True
    act.use_frame_range = True
    act.frame_start = 0
    act.frame_end = max(1, round(seconds * r6.FPS))
    act.use_cyclic = looped
    for name, t in (markers or {}).items():
        m = act.pose_markers.new(name)
        m.frame = round(t * r6.FPS)
    return act


def _make_actions(set_name, klass):
    acts = []
    if klass is None:
        for clip, sec, loop in MOVEMENT_CLIPS:
            acts.append(_action(set_name, clip, sec, loop))
        return acts, None
    cfg = CLASSES[klass]
    for clip, sec, loop in CLASS_CLIPS:
        acts.append(_action(set_name, clip, sec, loop))
    wname, w = _timing(cfg["timing"], klass)
    attacks = []
    if w:
        for i, a in enumerate(w["M1"][: cfg["m1"]]):
            attacks.append(("M1_%d" % (i + 1), a))
        attacks.append(("Critical", w["Critical"]))
    for clip, a in attacks:
        wu, ac, rc = a["Windup"], a["Active"], a["Recovery"]
        acts.append(_action(set_name, clip, wu + ac + rc, False,
                            {"WindupEnd": wu, "StrikeEnd": wu + ac}))
        path = a.get("Path", {})
        acts[-1]["hitbox_path"] = "%s %s -> %s" % (path.get("Type", "?"), path.get("From", ""), path.get("To", ""))
        if "Name" in a:
            acts[-1]["move_name"] = a["Name"]
    return acts, wname


def _shape_from_box(src, name, scale=1.08):
    """A wire copy of a body box, used as the bone's clickable custom shape."""
    me = src.data.copy()
    me.name = "WGT_" + name
    me.transform(Matrix.Scale(scale, 4))
    me.materials.clear()
    obj = bpy.data.objects.new("WGT_" + name, me)
    return obj


def _sphere(name, radius):
    me = bpy.data.meshes.new(name)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=radius)
    bm.to_mesh(me)
    bm.free()
    return bpy.data.objects.new(name, me)


def _set_shape(pb, shape, bone_rest, part_rest):
    off = bone_rest.inverted() @ part_rest
    pb.custom_shape = shape
    pb.use_custom_shape_bone_size = False
    pb.custom_shape_translation = off.translation
    pb.custom_shape_rotation_euler = off.to_euler()
    pb.bone.show_wire = True


def _setup_controls(arm, klass):
    rig = r6.load_rig()
    h = rig["rootHeight"]
    parts = r6.part_rest(rig)
    data = arm.data
    widgets = bpy.data.collections.new("Widgets (ignore)")
    bpy.context.scene.collection.children.link(widgets)
    widgets.hide_viewport = True
    widgets.hide_render = True

    controls = data.collections.new(COLL_CONTROLS)
    helpers = data.collections.new(COLL_HELPERS)
    for b in data.bones:
        (controls if b.name in r6.JOINTS else helpers).assign(b)
    helpers.is_visible = False

    for part, bone in r6.PART_BONE.items():
        src = bpy.data.objects[part]
        shape = _shape_from_box(src, bone)
        widgets.objects.link(shape)
        bone_rest = data.bones[bone].matrix_local
        part_rest = r6.phi(parts[part], h)
        _set_shape(arm.pose.bones[bone], shape, bone_rest, part_rest)
        src.hide_select = True  # clicks go to the bone outline, not the box
    for o in ("Nose", "Chest", "Ground"):
        bpy.data.objects[o].hide_select = True

    # RightGrip (the wrist / sword angle): a small ball at the grip.
    ball = _sphere("WGT_RightGrip", 0.28)
    widgets.objects.link(ball)
    pb = arm.pose.bones["RightGrip"]
    pb.custom_shape = ball
    pb.use_custom_shape_bone_size = False
    pb.bone.show_wire = True

    # Colors: right side red, left side blue, center yellow (Blender bone color sets).
    side = {"Right Shoulder": "THEME01", "Right Hip": "THEME01", "RightGrip": "THEME01",
            "Left Shoulder": "THEME04", "Left Hip": "THEME04", "RootJoint": "THEME09", "Neck": "THEME09"}
    for name, palette in side.items():
        data.bones[name].color.palette = palette

    if klass and CLASSES[klass]["two_handed"]:
        # Where the left fist should sit on the grip (0.55 studs toward the pommel).
        grip = arm.matrix_world @ data.bones["RightGrip"].matrix_local
        target = bpy.data.objects.new("LeftHandTarget", None)
        target.empty_display_type = "SPHERE"
        target.empty_display_size = 0.18
        target.show_in_front = True
        bpy.context.scene.collection.objects.link(target)
        build_rig._parent_to_bone(target, arm, "RightGrip", grip @ Matrix.Translation((0, -0.55, 0)))
        target.hide_select = True
        # And the left fist's grip point, shown as a ball on the left arm: put it on the target.
        lball = _sphere("WGT_LeftGrip", 0.12)
        widgets.objects.link(lball)
        lp = arm.pose.bones["LeftGripPreview"]
        lp.custom_shape = lball
        lp.use_custom_shape_bone_size = False
        lp.bone.show_wire = True
        lp.bone.hide_select = True
        controls.assign(data.bones["LeftGripPreview"])
        helpers.unassign(data.bones["LeftGripPreview"])

    data.display_type = "WIRE"
    arm.show_in_front = True


def build_file(name, out_path):
    klass = name if name in CLASSES else None
    set_name = name if klass else "Default"
    build_rig.reset_scene()
    arm = build_rig.build()
    if klass:
        cfg = CLASSES[klass]
        build_rig.attach_sword(arm, cfg["sword"], "Right")
        bpy.data.objects["Sword_Right"].hide_select = True
    _setup_controls(arm, klass)
    acts, timing_weapon = _make_actions(set_name, klass)

    scene = bpy.context.scene
    scene.render.fps = r6.FPS
    scene.frame_start = 0
    scene.frame_end = int(acts[0].frame_end)
    scene.frame_current = 0
    arm.animation_data_create()
    arm.animation_data.action = acts[0]
    for pb in arm.pose.bones:
        pb.rotation_mode = "ZYX"
        pb.lock_location = (False, False, False)  # limbs may move off the body (exported as Pos)
    arm["rig_file"] = name
    arm["timing_weapon"] = timing_weapon or ""

    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.view_layer.objects:
        o.select_set(o == arm)
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    print("saved", out_path, "actions:", ", ".join(a.name for a in acts),
          "| timings from", timing_weapon)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    force = "--force" in argv
    names = [a for a in argv if not a.startswith("--")] or ["Light", "Medium", "Heavy", "Movement"]
    for n in names:
        if n not in CLASSES and n != "Movement":
            raise SystemExit("unknown rig %r (Light, Medium, Heavy, Movement)" % n)
        out = os.path.join(HERE, "Rig_%s.blend" % n)
        if os.path.exists(out) and not force:
            print("skip", out, "(exists; --force to rebuild, which loses its animation)")
            continue
        build_file(n, out)


if __name__ == "__main__":
    main()
