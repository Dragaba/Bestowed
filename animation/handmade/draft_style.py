"""Drafts every EMPTY action of a rig file in the style of the hand-made "Default Run".

    blender -b animation/handmade/Rig_Light.blend --python-exit-code 1 --python animation/handmade/draft_style.py

What "the Default Run style" means here (read from the action itself, see style_report()):
  - few keys: contact poses only, at the start, the middle and the end (end = start on loops);
  - the middle pose is the start pose mirrored (legs swap; arms per the rig's mirror_pose.py modes);
  - Bezier keys with Auto Clamped handles (smooth ease in and out of every contact);
  - every bone keyed at the ends (rotation, location, scale), rotation + location in between;
  - limbs SLIDE along their swing (bone location), not just rotate: legs about 0.74 studs fore/aft,
    arms about 0.3, so the stride reads longer;
  - torso: crouched (RootJoint z), constant forward lean (RootJoint X), side roll that alternates
    with the stride (RootJoint Y), no twist; neck still.

Poses that aren't a gait come from the current game clips (animation/blend/<Set>.blend), keyed only at
the contacts (attacks: start, WindupEnd, mid-strike, StrikeEnd, end), then given the same slides.
Attacks, Hold, Block, Equip and Unequip key the upper body only (the game's rule).

Every drafted action gets the custom property draft = True and " (draft)" after its name.
export_handmade.py skips drafts: delete the property (and the suffix) once you've finished the clip.
Actions that already have keys are never touched.
"""

import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ANIM = os.path.dirname(HERE)
sys.path.insert(0, ANIM)
from clipkit import channelbag  # noqa: E402

FPS = 60
BONES = ["RootJoint", "Neck", "Right Shoulder", "Left Shoulder", "Right Hip", "Left Hip", "RightGrip"]
HIPS = ("Right Hip", "Left Hip")
UPPER_ONLY = {"Hold", "Block", "Equip", "Unequip", "M1_1", "M1_2", "M1_3", "M1_4", "M1_5", "Critical"}
ARM_MODES = {"Light": ("stay", "opposite"), "Medium": ("stay", "opposite"),
             "Heavy": ("stay", "stay"), "Movement": ("swap", "swap")}
RUN_FILE = os.path.join(HERE, "Rig_Movement.blend")
RUN_ACTION = "Default Run"
SUFFIX = " (draft)"


# ------------------------------------------------------------------------------------------ actions
def curves(act):
    bag = channelbag(act)
    out = {}
    for fc in (bag.fcurves if bag else []):
        if fc.data_path.startswith('pose.bones["'):
            out[(fc.data_path.split('"')[1], fc.data_path.rsplit(".", 1)[1], fc.array_index)] = fc
    return out


def sampler(act):
    """pose(frame) -> {bone: [rot_deg xyz, loc xyz]} for every bone (missing channels = 0)."""
    cv = curves(act)

    def pose(frame):
        out = {}
        for b in BONES:
            rot = [math.degrees(cv[(b, "rotation_euler", i)].evaluate(frame)) if (b, "rotation_euler", i) in cv
                   else 0.0 for i in range(3)]
            loc = [cv[(b, "location", i)].evaluate(frame) if (b, "location", i) in cv else 0.0 for i in range(3)]
            out[b] = [rot, loc]
        return out
    return pose


def copy_pose(p):
    return {b: [list(r), list(l)] for b, (r, l) in p.items()}


def load_actions(path, names):
    """Appends the actions whose "clip" property (or name) is in `names`. Matching is by the property
    because make_set can leave a clip's action renamed (e.g. "Hold.001")."""
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.actions = list(src.actions)
    got, extra = {}, []
    for a in dst.actions:
        if a is None:
            continue
        key = a.get("clip") or a.name
        if key in names and key not in got:
            got[key] = a
        else:
            extra.append(a)
    for a in extra:
        bpy.data.actions.remove(a)
    missing = [n for n in names if n not in got]
    return got, missing


# ------------------------------------------------------------------------------------------ mirror (mirror_pose.py math)
def mirrored(rot, loc):
    return [rot[0], -rot[1], -rot[2]], [-loc[0], loc[1], loc[2]]


OTHER = {"Right Shoulder": "Left Shoulder", "Left Shoulder": "Right Shoulder",
         "Right Hip": "Left Hip", "Left Hip": "Right Hip"}


def mirror_pose(p, right_mode, left_mode, torso="flip"):
    out = copy_pose(p)
    for b in ("RootJoint", "Neck"):
        if torso == "flip":
            out[b] = list(mirrored(*p[b]))
    for b in HIPS:
        out[b] = list(mirrored(*p[OTHER[b]]))
    for b, m in (("Right Shoulder", right_mode), ("Left Shoulder", left_mode)):
        r, l = p[b]
        if m == "opposite":
            out[b] = [[r[0], r[1], -r[2]], list(l)]
        elif m == "swap":
            out[b] = list(mirrored(*p[OTHER[b]]))
    return out


# ------------------------------------------------------------------------------------------ the Run's style
class Style:
    """Numbers read from Default Run."""

    def __init__(self, act):
        cv = curves(act)
        frames = sorted({k.co[0] for fc in cv.values() for k in fc.keyframe_points})
        self.key_frames = frames
        self.length = act.frame_end
        pose = sampler(act)
        self.a = pose(frames[0])                       # first contact
        self.b = pose(frames[len(frames) // 2])        # middle contact
        root = self.a["RootJoint"]
        self.crouch = root[1][2]
        self.lean = root[0][0]
        self.roll = root[0][1]
        self.grip = self.a["RightGrip"]
        # Limb slides as a function of swing, in right-side terms (left bones are mirrored first).
        rs_a, rs_b = self.right("Right Shoulder", self.a), self.right("Right Shoulder", self.b)
        rh_a, rh_b = self.right("Right Hip", self.a), self.right("Right Hip", self.b)
        self.arm_pts = sorted([(rs_a[0][2], rs_a[1]), (rs_b[0][2], rs_b[1])])
        self.leg_pts = sorted([(rh_a[0][2], rh_a[1]), (rh_b[0][2], rh_b[1])])
        self.interp = {fc.keyframe_points[0].interpolation for fc in cv.values()}
        self.handles = {fc.keyframe_points[0].handle_left_type for fc in cv.values()}
        self.curve_count = len(cv)
        self.key_count = sum(len(fc.keyframe_points) for fc in cv.values())

    @staticmethod
    def right(bone, pose):
        r, l = pose[bone]
        return mirrored(r, l) if bone.startswith("Left") else (list(r), list(l))

    def slide(self, bone, swing):
        """Location for a limb swung `swing` degrees (Z, right-side terms) away from its clip's middle."""
        pts = self.leg_pts if bone in HIPS else self.arm_pts
        (z0, l0), (z1, l1) = pts                      # back contact, forward contact
        if swing >= 0:
            t = min(1.0, swing / z1) if z1 > 0 else 0.0
            loc = [v * t for v in l1]
        else:
            t = min(1.0, swing / z0) if z0 < 0 else 0.0
            loc = [v * t for v in l0]
        return loc

    def report(self):
        a, b = self.a, self.b
        lines = [
            "Default Run: %d frames (%.2f s), %d curves, %d keys, keys at frames %s" % (
                self.length, self.length / FPS, self.curve_count, self.key_count, [int(f) for f in self.key_frames]),
            "  interpolation %s, handles %s" % (sorted(self.interp), sorted(self.handles)),
            "  torso: crouch z %.2f, lean X %.1f deg, side roll Y %+.1f -> %+.1f, twist Z %.1f; neck %s" % (
                self.crouch, self.lean, a["RootJoint"][0][1], b["RootJoint"][0][1], a["RootJoint"][0][2],
                [round(v, 1) for v in a["Neck"][0]]),
            "  right arm Z %+.1f -> %+.1f, slide %s -> %s" % (
                a["Right Shoulder"][0][2], b["Right Shoulder"][0][2],
                [round(v, 2) for v in a["Right Shoulder"][1]], [round(v, 2) for v in b["Right Shoulder"][1]]),
            "  left arm  Z %+.1f -> %+.1f, slide %s -> %s" % (
                a["Left Shoulder"][0][2], b["Left Shoulder"][0][2],
                [round(v, 2) for v in a["Left Shoulder"][1]], [round(v, 2) for v in b["Left Shoulder"][1]]),
            "  right leg Z %+.1f -> %+.1f, slide %s -> %s" % (
                a["Right Hip"][0][2], b["Right Hip"][0][2],
                [round(v, 2) for v in a["Right Hip"][1]], [round(v, 2) for v in b["Right Hip"][1]]),
            "  left leg  Z %+.1f -> %+.1f, slide %s -> %s" % (
                a["Left Hip"][0][2], b["Left Hip"][0][2],
                [round(v, 2) for v in a["Left Hip"][1]], [round(v, 2) for v in b["Left Hip"][1]]),
            "  wrist (RightGrip) %s held" % [round(v, 1) for v in self.grip[0]],
        ]
        return "\n".join(lines)


def add_slides(style, keys, bones):
    """Limbs slide along their swing: location from the Run's swing->slide relation, measured from
    the clip's average swing so a held pose doesn't drift."""
    for b in bones:
        if b not in ("Right Shoulder", "Left Shoulder") + HIPS:
            continue
        zs = [Style.right(b, p)[0][2] for _, p in keys]
        mid = (max(zs) + min(zs)) / 2
        for _, p in keys:
            r, l = Style.right(b, p)
            s = style.slide(b, r[2] - mid)
            l = [l[i] + s[i] for i in range(3)]
            p[b] = list(mirrored(r, l)) if b.startswith("Left") else [r, l]


# ------------------------------------------------------------------------------------------ poses
def gait(style, amp, lean, crouch, roll_scale=1.0):
    """The Run's two contacts scaled to `amp` of its swing, with its own torso numbers swapped in."""
    out = []
    for src in (style.a, style.b):
        p = copy_pose(src)
        for b in ("Right Shoulder", "Left Shoulder") + HIPS:
            p[b] = [[v * amp for v in src[b][0]], [v * amp for v in src[b][1]]]
        r = src["RootJoint"][0]
        p["RootJoint"] = [[lean, r[1] * roll_scale, 0.0], [0.0, 0.0, crouch]]
        out.append(p)
    return out


def hold_arms(p, hold, bones):
    for b in bones:
        p[b] = [list(hold[b][0]), [0.0, 0.0, 0.0]]


def time_map(src_act, n_target, markers):
    """Target frame -> source frame. Attacks map WindupEnd / StrikeEnd segments onto each other."""
    dur = float(src_act.get("duration", src_act.frame_range[1] / FPS)) * FPS
    sw, ss = src_act.get("marker_WindupEnd"), src_act.get("marker_StrikeEnd")
    if markers and sw is not None and ss is not None:
        tw, ts = markers["WindupEnd"], markers["StrikeEnd"]
        pts = [(0, 0), (tw, sw * FPS), (ts, ss * FPS), (n_target, dur)]
    else:
        pts = [(0, 0), (n_target, dur)]

    def f(t):
        for (a, sa), (b, sb) in zip(pts, pts[1:]):
            if t <= b:
                return sa + (sb - sa) * ((t - a) / (b - a) if b > a else 0)
        return dur
    return f


# ------------------------------------------------------------------------------------------ keying
def key_action(arm, act, keys, bones, still_bones=()):
    """keys: [(frame, pose)]. Ends get rotation, location and scale on every bone (like the Run);
    the middle keys get rotation + location. still_bones are keyed at the ends only."""
    arm.animation_data_create()
    arm.animation_data.action = act
    first, last = keys[0][0], keys[-1][0]
    for b in bones:
        pb = arm.pose.bones[b]
        pb.rotation_mode = "ZYX"
        for frame, p in keys:
            if b in still_bones and frame not in (first, last):
                continue
            r, l = p[b]
            pb.rotation_euler = [math.radians(v) for v in r]
            pb.location = l
            pb.keyframe_insert("rotation_euler", frame=frame, group=b)
            pb.keyframe_insert("location", frame=frame, group=b)
            if frame in (first, last):
                pb.scale = (1, 1, 1)
                pb.keyframe_insert("scale", frame=frame, group=b)
    for fc in channelbag(act).fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"
            k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
        fc.update()
    for pb in arm.pose.bones:
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)


def mid(n):
    return int(n / 2 + 0.5)


def lowest_leg_point(arm, act, frames):
    legs = [bpy.data.objects[n] for n in ("Right Leg", "Left Leg")]
    arm.animation_data.action = act
    low = []
    for f in frames:
        bpy.context.scene.frame_set(int(f))
        low.append(min(min((o.matrix_world @ v.co).z for v in o.data.vertices) for o in legs))
    return min(low)


def fit_floor(arm, act, target):
    """Moves the RootJoint height keys so the lowest foot point over the clip equals `target`
    (the Run's own deepest foot point), so a crouch doesn't sink through the floor."""
    frames = range(int(act.frame_start), int(act.frame_end) + 1, 2)
    delta = target - lowest_leg_point(arm, act, frames)
    for fc in channelbag(act).fcurves:
        if fc.data_path == 'pose.bones["RootJoint"].location' and fc.array_index == 2:
            for k in fc.keyframe_points:
                k.co[1] += delta
                k.handle_left[1] += delta
                k.handle_right[1] += delta
            fc.update()
    return delta


# ------------------------------------------------------------------------------------------ main
def main():
    arm = bpy.data.objects.get("R6")
    if arm is None:
        raise SystemExit("no R6 armature: open a Rig_*.blend file")
    rig = arm.get("rig_file", "")
    if rig not in ARM_MODES:
        raise SystemExit("unknown rig_file %r" % rig)
    right_mode, left_mode = ARM_MODES[rig]
    original = arm.animation_data.action if arm.animation_data else None  # left active when saving

    run = bpy.data.actions.get(RUN_ACTION)
    loaded_run = None
    if run is None:
        got, _ = load_actions(RUN_FILE, ["Run"])   # Rig_Movement's only clip "Run" is "Default Run"
        if "Run" not in got:
            raise SystemExit("%s has no %r action" % (RUN_FILE, RUN_ACTION))
        run = loaded_run = got["Run"]
    style = Style(run)
    print(style.report())
    # The Run's deepest foot point: crouch drafts are fitted to the same floor contact.
    run_floor = lowest_leg_point(arm, run, range(int(run.frame_start), int(run.frame_end) + 1, 2))
    print("  deepest foot point %.2f" % run_floor)

    empty = [a for a in bpy.data.actions if a.get("clip") and a.get("set") and not curves(a)]
    if not empty:
        print("RESULT: OK (nothing empty to draft)")
        return
    set_name = empty[0]["set"]
    gen_path = os.path.join(ANIM, "blend", "%s.blend" % set_name)
    src, missing = load_actions(gen_path, sorted({a["clip"] for a in empty} | {"Hold"}))
    hold = sampler(src["Hold"])(0) if "Hold" in src else None
    full_bones = BONES
    upper_bones = [b for b in BONES if b not in HIPS]
    sword = rig != "Movement"

    for act in empty:
        clip = act["clip"]
        n = int(act.frame_end)
        bones = upper_bones if clip in UPPER_ONLY else full_bones
        still = () if sword else ("RightGrip",)
        markers = {m.name: m.frame for m in act.pose_markers}
        keys = None
        source = "Default Run"

        if clip in ("Run", "Walk", "CrouchWalk"):
            amp, lean, crouch, roll = {
                "Run": (1.0, style.lean, style.crouch, 1.0),
                "Walk": (0.55, style.lean * 0.35, style.crouch * 0.35, 0.5),
                "CrouchWalk": (0.6, 15.0, -0.5, 0.5),
            }[clip]
            a, b = gait(style, amp, lean, crouch, roll)
            if clip == "CrouchWalk":   # keep the legs under the leaning torso
                for p in (a, b):
                    p["Right Hip"][0][2] += lean
                    p["Left Hip"][0][2] -= lean
            if sword and hold:
                held = ["Right Shoulder", "RightGrip"] + (["Left Shoulder"] if left_mode == "stay" else [])
                for p in (a, b):
                    hold_arms(p, hold, held)
                source += " + %s Hold arms" % set_name
            keys = [(0, a), (mid(n), b), (n, copy_pose(a))]
        elif clip == "Crouch":
            L = 15.0
            a = {bn: [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0]] for bn in BONES}
            a["RootJoint"] = [[L, 0.0, 0.0], [0.0, 0.0, -0.5]]
            a["Right Hip"][0][2] = 50 + L     # staggered: right foot forward, left back (height fitted below)
            a["Left Hip"][0][2] = 50 - L
            a["Right Shoulder"][0][2] = 15
            a["Left Shoulder"][0][2] = -15
            a["RightGrip"] = [list(style.grip[0]), [0.0, 0.0, 0.0]]
            b = copy_pose(a)
            b["RootJoint"] = [[L + 2, 0.0, 0.0], [0.0, 0.0, -0.53]]
            b["Right Shoulder"][0][2] += 3
            b["Left Shoulder"][0][2] -= 3
            keys = [(0, a), (mid(n), b), (n, copy_pose(a))]
            add_slides(style, keys, bones)
            source = "synthesized crouch"
        elif clip in src:
            s = src[clip]
            pose = sampler(s)
            f = time_map(s, n, markers if "WindupEnd" in markers else None)
            if "WindupEnd" in markers:
                w, st = markers["WindupEnd"], markers["StrikeEnd"]
                frames = [0, w, int((w + st) / 2 + 0.5), st, n]
            elif act.get("looped"):
                frames = [0, mid(n), n]
            else:
                frames = [0, int(n / 3 + 0.5), int(2 * n / 3 + 0.5), n]
            frames = sorted(set(frames))
            keys = [(fr, pose(f(fr))) for fr in frames]
            if act.get("looped"):
                if clip == "Fall":   # the Run's mirrored middle contact
                    keys[1] = (keys[1][0], mirror_pose(keys[0][1], "swap", "swap"))
                keys[-1] = (n, copy_pose(keys[0][1]))
                if clip == "Idle":   # breathe: settle and lean a little at the middle contact
                    keys[1][1]["RootJoint"][1][2] -= 0.03
                    keys[1][1]["RootJoint"][0][0] += 1.5
            if not sword:
                for _, p in keys:
                    p["RightGrip"] = [list(style.grip[0]), [0.0, 0.0, 0.0]]
            add_slides(style, keys, bones)
            source = "%s.blend %s" % (set_name, clip)
        else:
            print("skip  %-22s no source pose (missing from %s)" % (act.name, gen_path))
            continue

        key_action(arm, act, keys, bones, still)
        if clip in ("Crouch", "CrouchWalk"):
            delta = fit_floor(arm, act, run_floor)
            source += ", root height fitted to the floor (%+.2f)" % delta
        act["draft"] = True
        act["draft_note"] = ("Draft in the Default Run style (draft_style.py) from %s. Delete this action's "
                             "'draft' property once it's finished so export_handmade.py exports it." % source)
        act.name = act.name + SUFFIX
        print("draft %-22s %3d frames  keys at %s  bones: %s  from %s" % (
            act.name, n, [k[0] for k in keys], "upper body" if bones is upper_bones else "full body", source))

    for a in list(src.values()):
        bpy.data.actions.remove(a)
    if loaded_run:
        bpy.data.actions.remove(loaded_run)
    arm.animation_data.action = original or next((a for a in bpy.data.actions if a.get("clip")), None)
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 1
    bpy.ops.wm.save_mainfile()
    print("RESULT: OK saved", bpy.data.filepath)


if __name__ == "__main__":
    main()
