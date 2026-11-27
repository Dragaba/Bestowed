"""Authoring API used by animation/sets/<Set>.py (runs inside Blender, called by make_set.py).

A set script defines  build(kit)  and uses:

    c = kit.clip("M1_1", duration=0.75)            # looped defaults: Idle/Walk/Run/Hold/Block/Fall
    c.key(0.00, {"Right Shoulder": (0, 0, 40)}, ease="Cubic.Out")
    c.key(0.25, {"Right Shoulder": (0, -60, 95), "RootJoint": {"rot": (0, 0, -25), "pos": (0, 0, -0.1)}},
          ease="Quint.In")
    c.marker("WindupEnd", 0.25)
    c.marker("StrikeEnd", 0.40)

Pose values: joint -> (x, y, z) degrees, applied like Roblox CFrame.Angles(x, y, z) in that joint's
frame (axes in AUTHORING.md), or {"rot": (x, y, z), "pos": (x, y, z)} (pos in studs, joint frame;
normally only RootJoint). Joints left out of a key are simply not keyed at that time; a joint the
clip never keys is not driven by the clip at all (lower layers show through).

ease: easing of the segment from this key to the joint's next key:
    "Linear", "Constant", "Bezier" (smooth spline, baked on export), or "<Style>.<In|Out|InOut>"
    with Style one of Sine, Quad, Cubic, Quart, Quint, Exponential, Circular, Back, Bounce, Elastic.

kit.mirror(pose) swaps left/right (Right Shoulder <-> Left Shoulder, hips) and mirrors RootJoint /
Neck, so a right-handed pose becomes its left-handed twin.
"""

import bpy

import r6

STYLE_TO_BLENDER = {
    "Sine": "SINE", "Quad": "QUAD", "Cubic": "CUBIC", "Quart": "QUART", "Quint": "QUINT",
    "Exponential": "EXPO", "Circular": "CIRC", "Back": "BACK", "Bounce": "BOUNCE", "Elastic": "ELASTIC",
}
DIR_TO_BLENDER = {"In": "EASE_IN", "Out": "EASE_OUT", "InOut": "EASE_IN_OUT"}

MIRROR_NAME = {
    "Right Shoulder": "Left Shoulder", "Left Shoulder": "Right Shoulder",
    "Right Hip": "Left Hip", "Left Hip": "Right Hip",
}


def parse_ease(ease):
    """'Cubic.Out' -> ('CUBIC', 'EASE_OUT')."""
    if ease in (None, "Linear"):
        return "LINEAR", "AUTO"
    if ease == "Constant":
        return "CONSTANT", "AUTO"
    if ease == "Bezier":
        return "BEZIER", "AUTO"
    style, _, direction = ease.partition(".")
    if style not in STYLE_TO_BLENDER or direction not in DIR_TO_BLENDER:
        raise ValueError("unknown ease %r (use e.g. 'Cubic.Out', 'Linear', 'Constant', 'Bezier')" % ease)
    return STYLE_TO_BLENDER[style], DIR_TO_BLENDER[direction]


def _split(value):
    if isinstance(value, dict):
        return tuple(value.get("rot", (0, 0, 0))), (tuple(value["pos"]) if "pos" in value else None)
    return tuple(value), None


class Clip:
    def __init__(self, kit, name, duration, looped):
        self.kit = kit
        self.name = name
        self.duration = float(duration)
        self.looped = bool(looped)
        self.action = bpy.data.actions.new(name)
        self.action["clip"] = name
        self.action["set"] = kit.set_name
        self.action["duration"] = self.duration
        self.action["looped"] = self.looped
        self.action.use_fake_user = True
        self.keys = []  # (t, joint, rot, pos, ease) in authoring order
        self.markers = {}

    def key(self, t, pose, ease="Cubic.InOut"):
        """Keys every joint in `pose` at time t (seconds)."""
        if t < 0 or t > self.duration + 1e-6:
            raise ValueError("%s: key at %.3f is outside 0..%.3f" % (self.name, t, self.duration))
        parse_ease(ease)
        for joint, value in pose.items():
            if joint not in r6.JOINTS:
                raise ValueError("%s: unknown joint %r (joints: %s)" % (self.name, joint, ", ".join(r6.JOINTS)))
            rot, pos = _split(value)
            self.keys.append((float(t), joint, rot, pos, ease))
        return self

    def hold(self, t0, t1, pose, ease="Linear"):
        """Keys the same pose at t0 and t1 (a still moment)."""
        self.key(t0, pose, ease)
        self.key(t1, pose, ease)
        return self

    def marker(self, name, t):
        self.markers[name] = float(t)
        return self

    # Writes the keys into the Blender action (called by Kit.finalize).
    def _bake(self, arm):
        arm.animation_data_create()
        arm.animation_data.action = self.action
        keys = list(self.keys)
        # Close loops: every joint returns to its first value at t = duration.
        if self.looped:
            first = {}
            last = {}
            for k in sorted(keys, key=lambda k: k[0]):
                first.setdefault(k[1], k)
                last[k[1]] = k
            for joint, k in first.items():
                if last[joint][0] < self.duration - 1e-6:
                    keys.append((self.duration, joint, k[2], k[3], last[joint][4]))
        uses_pos = {k[1] for k in keys if k[3] is not None}
        for t, joint, rot, pos, ease in sorted(keys, key=lambda k: k[0]):
            pb = arm.pose.bones[joint]
            pb.rotation_mode = "ZYX"
            frame = t * r6.FPS
            pb.rotation_euler = r6.rad(rot)
            pb.keyframe_insert("rotation_euler", frame=frame)
            paths = ["rotation_euler"]
            if joint in uses_pos:
                pb.location = pos if pos is not None else (0, 0, 0)
                pb.keyframe_insert("location", frame=frame)
                paths.append("location")
            interp, easing = parse_ease(ease)
            for fc in _bone_fcurves(self.action, joint, paths):
                for kp in fc.keyframe_points:
                    if abs(kp.co[0] - frame) < 1e-3:
                        kp.interpolation = interp
                        kp.easing = easing
        for name, t in self.markers.items():
            m = self.action.pose_markers.new(name)
            m.frame = int(round(t * r6.FPS))
            self.action["marker_" + name] = t  # exact time (pose markers are whole frames)
        for pb in arm.pose.bones:
            pb.rotation_euler = (0, 0, 0)
            pb.location = (0, 0, 0)


def channelbag(action):
    from bpy_extras import anim_utils
    if not action.slots:
        return None
    return anim_utils.action_get_channelbag_for_slot(action, action.slots[0])


def _bone_fcurves(action, joint, props):
    bag = channelbag(action)
    if bag is None:
        return []
    out = []
    for fc in bag.fcurves:
        for p in props:
            if fc.data_path == 'pose.bones["%s"].%s' % (joint, p):
                out.append(fc)
    return out


class Kit:
    def __init__(self, arm, set_name):
        self.arm = arm
        self.set_name = set_name
        self.clips = []
        self.JOINTS = list(r6.JOINTS)

    def clip(self, name, duration, looped=None):
        if looped is None:
            looped = name in r6.LOOPED_CLIPS
        if any(c.name == name for c in self.clips):
            raise ValueError("clip %r defined twice" % name)
        c = Clip(self, name, duration, looped)
        self.clips.append(c)
        return c

    @staticmethod
    def mirror(pose):
        out = {}
        for joint, value in pose.items():
            rot, pos = _split(value)
            x, y, z = rot
            name = MIRROR_NAME.get(joint, joint)
            if joint == "RightGrip":
                continue  # there is no left grip
            new_rot = (x, -y, -z)
            if pos is not None:
                out[name] = {"rot": new_rot, "pos": (-pos[0], pos[1], pos[2])}
            else:
                out[name] = new_rot
        return out

    @staticmethod
    def merge(*poses):
        """Later poses win per joint."""
        out = {}
        for p in poses:
            out.update(p)
        return out

    def finalize(self):
        for c in self.clips:
            c._bake(self.arm)
        self.arm.animation_data.action = None
