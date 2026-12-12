"""Helpers for the class clip sets (Light / Medium / Heavy).

Every weapon of a class plays the class set. A weapon's own numbers (damage, posture damage,
windup length) live in src/shared/WeaponData.luau; the clips are not copied per weapon.

    adopt(kit, module, names)       build another set script into a scratch kit and keep only `names`
    bake_action(kit, ...)           turn a slice of a Blender action into a clip, one key per frame
"""

import math
import os

import bpy

import clipkit
import r6
import refstyle


def set_module(name):
    """Loads animation/sets/<name>.py as a module (without building it as its own set)."""
    import importlib.util
    import sys
    if r6.SETS_DIR not in sys.path:
        sys.path.insert(0, r6.SETS_DIR)
    path = os.path.join(r6.SETS_DIR, name + ".py")
    spec = importlib.util.spec_from_file_location("source_" + name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ATTACKS = ("Hold", "M1_1", "M1_2", "M1_3", "M1_4", "M1_5", "Critical", "Equip", "Unequip")


def adopt(kit, module, names=ATTACKS):
    """Runs module.build into a scratch kit and moves the clips in `names` into `kit`.

    A clip already in `kit` with the same name is replaced."""
    scratch = clipkit.Kit(kit.arm, kit.set_name)
    module.build(scratch)
    for clip in scratch.clips:
        if clip.name in names:
            refstyle._drop(kit, {clip.name})
            clip.kit = kit
            clip.action["set"] = kit.set_name
            kit.clips.append(clip)
        else:
            bpy.data.actions.remove(clip.action)


def load_action(blend_name, action_name):
    """Appends one action from animation/blend/<blend_name>.blend and returns it."""
    path = os.path.join(r6.BLEND_DIR, blend_name + ".blend")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        if action_name not in src.actions:
            raise ValueError("%s has no action %r (has: %s)" % (path, action_name, ", ".join(src.actions)))
        dst.actions = [action_name]
    action = dst.actions[0]
    action.use_fake_user = False
    return action


def _curves(action):
    out = {}
    bag = clipkit.channelbag(action)
    for fc in bag.fcurves:
        if not fc.data_path.startswith('pose.bones["'):
            continue
        joint = fc.data_path.split('"')[1]
        prop = fc.data_path.rsplit(".", 1)[1]
        out[(joint, prop, fc.array_index)] = fc
    return out


def sample(action, frame, joints=None):
    """{joint: {"rot": degrees (ZYX euler), "pos": studs}} of the action at a frame."""
    curves = _curves(action)
    pose = {}
    for joint in joints or r6.JOINTS:
        rot = [curves[(joint, "rotation_euler", i)].evaluate(frame) if (joint, "rotation_euler", i) in curves
               else 0.0 for i in range(3)]
        has_pos = any((joint, "location", i) in curves for i in range(3))
        if not has_pos and not any((joint, "rotation_euler", i) in curves for i in range(3)):
            continue
        value = {"rot": tuple(math.degrees(v) for v in rot)}
        if has_pos:
            value["pos"] = tuple(curves[(joint, "location", i)].evaluate(frame) if (joint, "location", i) in curves
                                 else 0.0 for i in range(3))
        pose[joint] = value
    return pose


def bake_action(kit, action, name, first, last, markers=None, joints=None, looped=False):
    """Clip `name` = frames first..last of `action` (60 fps), one Linear key per frame.

    markers: {marker name: absolute frame in the action}."""
    duration = (last - first) / r6.FPS
    refstyle._drop(kit, {name})
    clip = kit.clip(name, duration, looped)
    for f in range(first, last + 1):
        clip.key((f - first) / r6.FPS, sample(action, f, joints), ease="Linear")
    for marker, frame in (markers or {}).items():
        clip.marker(marker, (frame - first) / r6.FPS)
    return clip
