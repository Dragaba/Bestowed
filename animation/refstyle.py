"""Reference-style M1 chains and Hold poses for every weapon set.

Source: the procedural motion reference in animation/previews/R6Showcase/reference_v3.py
("Motion Reference revised.mp4"). That script poses a free-standing figure from per-weapon key tables:

    (time, chest yaw, chest lean, sword-arm azimuth, sword-arm elevation, blade azimuth, blade elevation, advance)

sampled with a monotone cubic Hermite (passing poses keep their speed, reversals ease to zero). The chest
leads by 0.035 s, the blade trails by 0.022 s. Its world frame is ours: forward -Y, right -X, up +Z.

This module turns those tables into R6 joint angles:
  * RootJoint / Neck / arms / RightGrip: the reference's world rotations of the torso, head, arm boxes and
    blade, expressed as deltas from the rest pose and converted into each joint's own frame,
  * two-handed weapons go through the Heavy pose engine (E.P / E.bake) so both fists stay on the grip,
  * the reference timing (one hit every ~0.6 s) is remapped onto each weapon's server phases: the coil key
    lands on WindupEnd, the reference contact on the middle of the active window, and the clip ends where
    the next hit's preparation begins, so the chain stays continuous,
  * the body "advance" (the reference figure slides forward) is not used: the server owns movement, and a
    root slide would slide the planted feet.

Per-weapon character: `style` scales the arcs around the rest pose (arc, turn) and offsets the lean, so
the three swords of a family share the reference motion but keep their own size.
"""

import math
from bisect import bisect_right

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

# ------------------------------------------------------------------------------- reference tables
ROWS = {
    "Dagger": [
        (0, -12, 9, -45, -48, -36, 53, 0), (.28, -12, 9, -45, -48, -36, 53, 0),
        (.46, -41, 4, -94, -19, -107, 51, .04), (.60, 25, 17, 15, -9, 51, 10, .43), (.69, 32, 18, 37, -18, 73, 1, .48),
        (.82, 37, 12, 41, 13, 81, 23, .43), (.97, -30, 8, -68, 3, -88, 35, .55), (1.07, -36, 7, -82, -12, -108, 28, .58),
        (1.24, -19, 16, -55, -46, -15, -8, .41), (1.39, 13, 26, -6, 0, 4, 4, .92), (1.51, 14, 19, -8, -1, 9, 13, .98),
        (1.72, -31, 5, -65, 39, -119, 77, .67), (1.89, 38, 24, 37, -21, 89, -24, 1.13), (2.07, 40, 17, 41, -29, 102, -22, 1.19),
        (2.26, 5, 12, -39, -23, -49, 29, 1.07), (2.48, -11, 8, -73, 1, -71, 131, 1.00), (2.70, -15, 6, -78, 7, -76, 270, .97),
        (2.90, -12, 8, -59, -18, -47, 367, .98), (3.16, -12, 9, -45, -48, -36, 413, .99), (3.46, -12, 9, -45, -48, -36, 413, .99)],
    "Sword": [
        (0, -17, 5, -45, -47, -23, 59, 0), (.26, -17, 5, -45, -47, -23, 59, 0),
        (.64, -54, -8, -89, 34, -126, 58, -.10), (.88, 26, 17, 30, -6, 55, -6, .53), (1.00, 41, 18, 61, -22, 96, -18, .63),
        (1.23, 44, 4, 51, 18, 99, 19, .58), (1.50, -39, 14, -74, 8, -101, 7, 1.01), (1.67, -46, 8, -89, 4, -125, 13, 1.04),
        (1.92, -32, 18, -60, -47, -102, -20, .82), (2.16, 30, -4, 29, 41, 53, 58, 1.25), (2.31, 39, -8, 42, 63, 72, 86, 1.29),
        (2.60, -11, -14, -36, 61, -62, 115, 1.12), (2.85, 16, 26, 13, -23, 23, -27, 1.69), (3.04, 26, 25, 32, -36, 44, -28, 1.74),
        (3.34, -5, 12, -54, -19, -65, -10, 1.54), (3.59, -21, 1, -83, 9, -92, 93, 1.46),
        (3.91, -16, -5, -75, 29, -138, 137, 1.43), (4.16, -8, 2, -56, 6, -53, 75, 1.45),
        (4.47, -17, 5, -45, -47, -23, 59, 1.46), (4.78, -17, 5, -45, -47, -23, 59, 1.46)],
    "Greatsword": [
        (0, -16, 9, -12, -23, -26, 58, 0), (.39, -16, 9, -12, -23, -26, 58, 0),
        (.84, -56, -6, -60, 17, -116, 34, -.14), (1.00, -59, -8, -64, 25, -132, 40, -.19),
        (1.34, 28, 22, 41, -17, 68, -9, .66), (1.54, 46, 20, 63, -27, 102, -16, .78),
        (1.89, 46, 1, 47, 4, 111, 17, .59), (2.04, 48, -2, 50, 10, 117, 32, .54),
        (2.37, -34, 19, -49, -4, -80, 0, 1.12), (2.60, -51, 13, -63, -12, -117, 3, 1.22),
        (2.91, -40, 23, -65, -38, -109, -18, 1.02), (3.08, -44, 24, -68, -37, -119, -19, .93),
        (3.41, 21, -6, 32, 30, 49, 60, 1.49), (3.66, 36, -12, 48, 51, 72, 93, 1.58),
        (4.00, 9, -16, -20, 49, -109, 84, 1.42), (4.19, -18, -17, -42, 53, -132, 103, 1.37),
        (4.53, 16, 31, 20, -21, 25, -18, 2.15), (4.70, 25, 32, 30, -29, 45, -22, 2.25),
        (4.94, 26, 26, 32, -24, 53, -18, 2.22), (5.24, -6, 10, -44, -13, -71, 8, 2.01),
        (5.55, -30, -3, -62, 15, -106, 49, 1.96), (5.92, -23, -7, -48, 33, -72, 85, 1.91),
        (6.23, -7, 2, -9, 4, -7, 79, 1.93), (6.65, -16, 9, -12, -23, -26, 58, 1.94), (7.00, -16, 9, -12, -23, -26, 58, 1.94)],
}
HITS = {"Dagger": [.52, .89, 1.32, 1.80, 2.25], "Sword": [.76, 1.35, 2.02, 2.73, 3.33],
        "Greatsword": [1.15, 2.19, 3.23, 4.36, 5.22]}

# The reference retimes the dagger so each light hit gets its own preparation and endpoint.
_old = [k[0] for k in ROWS["Dagger"]]
_new = [0, .28, .50, .70, .85, 1.05, 1.25, 1.38, 1.62, 1.84, 2.02, 2.30, 2.54, 2.78, 3.01, 3.25, 3.49, 3.72, 3.99, 4.25]


def _interp(t, xs, ys):
    i = max(0, min(len(xs) - 2, bisect_right(xs, t) - 1))
    u = (t - xs[i]) / (xs[i + 1] - xs[i])
    return ys[i] + (ys[i + 1] - ys[i]) * max(0.0, min(1.0, u)) if t <= xs[-1] else ys[-1] + (t - xs[-1])


ROWS["Dagger"] = [(nt, *k[1:]) for nt, k in zip(_new, ROWS["Dagger"])]
HITS["Dagger"] = [_interp(t, _old, _new) for t in HITS["Dagger"]]

# Our greatsword chain has three hits (two opposed sweeps and an overhead finisher): the reference's rising
# third cut (keys 2.91-3.66) is left out and its overhead chop (hit 4) becomes our third hit.
_g = ROWS["Greatsword"]
_cut0, _cut1 = 2.91, 4.00
ROWS["Greatsword3"] = [k for k in _g if k[0] < _cut0] + [(k[0] - (_cut1 - _cut0), *k[1:]) for k in _g if k[0] >= _cut1]
HITS["Greatsword3"] = [1.15, 2.19, 4.36 - (_cut1 - _cut0)]


def sample(keys, t):
    """Monotone cubic Hermite (identical to the reference)."""
    i = max(0, min(len(keys) - 2, bisect_right([k[0] for k in keys], t) - 1))
    a, b = keys[i:i + 2]
    dt = b[0] - a[0]
    u = max(0.0, min(1.0, (t - a[0]) / dt))

    def slope(j, c):
        if j in (0, len(keys) - 1):
            return 0.0
        p, q, r = keys[j - 1:j + 2]
        lo = (q[c] - p[c]) / (q[0] - p[0])
        hi = (r[c] - q[c]) / (r[0] - q[0])
        return 2 * lo * hi / (lo + hi) if lo * hi > 0 else 0.0

    return [a[c] * (2 * u ** 3 - 3 * u * u + 1) + b[c] * (3 * u * u - 2 * u ** 3)
            + (slope(i, c) * (u ** 3 - 2 * u * u + u) + slope(i + 1, c) * (u ** 3 - u * u)) * dt
            for c in range(1, len(a))]


# ------------------------------------------------------------------------------------- geometry
UP = Vector((0, 0, 1))


def rot(axis, deg):
    return Quaternion(axis, math.radians(deg))


def direction(yaw, elev):
    a, b = math.radians(yaw), math.radians(elev)
    return Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))


def chest(yaw, lean):
    return (rot(UP, yaw) @ rot(Vector((1, 0, 0)), lean)).to_matrix()


def blade_frame(d, yaw, pitch, roll):
    edge = direction(yaw, pitch + 90)
    m = Matrix((edge, d.cross(edge), d)).transposed()
    return m @ rot(UP, roll).to_matrix()


def arm_frame(d, root):
    """World rotation of an R6 arm box pointing along d (sleeve face kept stable, as in the reference)."""
    axis = -d
    across = root @ Vector((1, 0, 0))
    x = across - axis * axis.dot(across)
    if x.length < .06:
        x = Vector((0, 1, 0)).cross(axis)
    x.normalize()
    return Matrix((x, axis.cross(x), axis)).transposed()


class Rig:
    """Rest-frame data of the R6 armature (read while it is still in its rest pose)."""

    def __init__(self, arm):
        bpy.context.view_layer.update()
        self.B = {n: arm.data.bones[n].matrix_local.to_3x3() for n in
                  ("RootJoint", "Neck", "Right Shoulder", "Left Shoulder", "RightGrip")}
        sword = bpy.data.objects.get("Sword_Right")
        self.S0 = sword.matrix_world.to_3x3() if sword else Matrix.Identity(3)
        self.prev = {}

    def local(self, joint, delta):
        """Euler (deg, Roblox x,y,z = Blender ZYX) of `joint` whose armature-space delta is `delta`."""
        B = self.B[joint]
        m = B.inverted() @ delta @ B
        prev = self.prev.get(joint)
        e = m.to_euler("ZYX", prev) if prev is not None else m.to_euler("ZYX")
        self.prev[joint] = e
        return tuple(round(math.degrees(a), 3) for a in e)


# --------------------------------------------------------------------------------------- styling
REST_INDEX = 0


def params(rows, t, style):
    """Reference channels at time t with the chest lead / blade trail and the weapon's style applied."""
    yaw, lean = sample(rows, t + .035)[:2]
    ay, ap = sample(rows, t)[2:4]
    by, bp = sample(rows, t - .022)[4:6]
    r = rows[REST_INDEX]
    k_turn, k_arc = style.get("turn", 1.0), style.get("arc", 1.0)
    yaw = r[1] + (yaw - r[1]) * k_turn
    ay = r[3] + (ay - r[3]) * k_arc
    by = r[5] + (by - r[5]) * k_arc
    lean = lean + style.get("lean", 0.0)
    return yaw, lean, ay, ap, by, bp


def blend_params(p, q, w):
    return tuple(a + (b - a) * w for a, b in zip(p, q))


def one_hand_pose(rig, prm, style):
    yaw, lean, ay, ap, by, bp = prm
    lean *= .12                                  # the reference scales the table lean down for weapons
    root = chest(yaw, lean)
    head = chest(yaw * .27, lean * .18)
    ad = direction(ay, ap)
    d = direction(by, bp)
    q_arm = arm_frame(ad, root)
    counter = direction(35 - yaw * .94 + style.get("off_az", 0.0), -49 - yaw * .78 - lean * .14 + style.get("off_el", 0.0))
    q_off = arm_frame(counter, root)
    blade = blade_frame(d, by, bp, 9 * math.sin(math.radians(by)))
    ri = root.inverted()
    return {
        "RootJoint": rig.local("RootJoint", root),
        "Neck": rig.local("Neck", ri @ head),
        "Right Shoulder": rig.local("Right Shoulder", ri @ q_arm),
        "Left Shoulder": rig.local("Left Shoulder", ri @ q_off),
        "RightGrip": rig.local("RightGrip", q_arm.inverted() @ blade @ rig.S0.inverted()),
    }


def heavy_spec(E, rig, prm, prev_d, prev_e, style):
    """Heavy pose-engine spec (both fists on the grip) for one reference sample."""
    yaw, lean, ay, ap, by, bp = prm
    lean *= .12
    root = chest(yaw, lean)
    d = direction(by, bp)
    # hands: the reference's front fist, in the torso frame (centre of the torso = 0), scaled to R6
    shoulders = [root @ Vector((x, 0, 1.60)) for x in (-1.24, 1.24)]
    gap = .73
    axis = shoulders[1] + d * gap - shoulders[0]
    half = axis.length * .5
    axis.normalize()
    aim = direction(ay * .70, max(-46, min(62, ap))) * 1.6 + Vector((0, -.40, 0))
    normal = (aim - axis * aim.dot(axis)).normalized()
    front = shoulders[0] + axis * half + normal * math.sqrt(max(0.0, 1.61 ** 2 - half ** 2))
    loc = root.inverted() @ (front - root @ Vector((0, 0, .99)))
    loc *= style.get("reach", 0.95)
    # cutting edge leads the blade's motion (the reference's banking), held when the blade is still
    e = prev_e
    if prev_d is not None:
        mv = d - prev_d
        mv -= d * mv.dot(d)
        if mv.length > 1e-3:
            e = mv.normalized()
            if prev_e is not None and e.dot(prev_e) < -0.2 and mv.length < 0.02:
                e = prev_e
    if e is None:
        e = direction(by, bp + 90)
    rr = rig.local("RootJoint", root)
    rig.prev.pop("RootJoint", None)
    to_ruf = lambda v: (-v.x, v.z, -v.y)
    spec = E.P(root=rr, d=to_ruf(d), e=to_ruf(e), h=to_ruf(loc), look=0.73)
    return spec, d, e


# ------------------------------------------------------------------------------------ time maps
def _keys_before(rows, t):
    return max(k[0] for k in rows if k[0] < t)


def _keys_after(rows, t, n=1):
    after = sorted(k[0] for k in rows if k[0] > t)
    return after[min(n, len(after)) - 1]


def chain_maps(kind, phases):
    """phases: [(W, A, R)] per hit. Returns per hit [(ref_t, clip_t), ...] anchors and the clip length."""
    rows, hits = ROWS[kind], HITS[kind]
    out = []
    start = rows[1][0]                                   # end of the rest hold
    for i, (W, A, R) in enumerate(phases):
        h = hits[i]
        coil = _keys_before(rows, h)
        anchors = [(start, 0.0), (coil, W), (h, W + A * .5)]
        if i + 1 < len(phases):
            nW, nA, nR = phases[i + 1]
            ncoil = _keys_before(rows, hits[i + 1])
            end = h + (ncoil - h) * (A * .5 + R) / (A * .5 + R + nW)
            anchors.append((end, W + A + R))
            start = end
        else:
            follow = _keys_after(rows, h, 2)
            anchors.append((follow, W + A + R * .45))
        out.append(anchors)
    return out


def ref_time(anchors, t):
    xs = [a[1] for a in anchors]
    ys = [a[0] for a in anchors]
    if t >= xs[-1]:
        return ys[-1]
    return _interp(t, xs, ys)


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------------------------------- build
def _drop(kit, names):
    keep = []
    for c in kit.clips:
        if c.name in names:
            bpy.data.actions.remove(c.action)
        else:
            keep.append(c)
    kit.clips[:] = keep


def restyle(kit, kind, phases, style=None, E=None, step=1 / 60, hold_duration=2.4):
    """Replace the set's Hold and M1_1..M1_n with the reference motion.

    kind: "Sword", "Dagger" or "Greatsword3"; phases: [(W, A, R)] per hit (server phase lengths);
    E: the Heavy pose engine module for two-handed weapons."""
    style = style or {}
    n = len(phases)
    _drop(kit, {"Hold"} | {"M1_%d" % (i + 1) for i in range(n)})
    rows = ROWS[kind]
    rig = Rig(kit.arm)
    rest = params(rows, 0.0, style)
    heavy = E is not None

    def pose_at(prm, state):
        if heavy:
            spec, state["d"], state["e"] = heavy_spec(E, rig, prm, state.get("d"), state.get("e"), style)
            return spec
        return one_hand_pose(rig, prm, style)

    # Hold: the reference rest, breathing
    c = kit.clip("Hold", duration=hold_duration, looped=True)
    breathe = blend_params(rest, (rest[0] - 2, rest[1] + 4, rest[2], rest[3] + 3, rest[4] + 2, rest[5] - 3), 1.0)
    rig.prev.clear()
    if heavy:
        st = {}
        E.bake(kit, c, [(0.0, pose_at(rest, st), "Sine.InOut"), (hold_duration / 2, pose_at(breathe, st), "Sine.InOut"),
                        (hold_duration, pose_at(rest, st), "Linear")])
    else:
        c.key(0.0, pose_at(rest, {}), ease="Sine.InOut")
        c.key(hold_duration / 2, pose_at(breathe, {}), ease="Sine.InOut")
        rig.prev.clear()
        c.key(hold_duration, pose_at(rest, {}), ease="Linear")

    maps = chain_maps(kind, phases)
    for i, ((W, A, R), anchors) in enumerate(zip(phases, maps)):
        dur = W + A + R
        c = kit.clip("M1_%d" % (i + 1), duration=dur)
        rig.prev.clear()
        last = i == n - 1
        blend_from = W + A + R * .45
        steps = max(2, round(dur / step))
        times = sorted({round(dur * j / steps, 6) for j in range(steps + 1)} | {W, W + A})
        st = {}
        wps = []
        for t in times:
            prm = params(rows, ref_time(anchors, t), style)
            if last and t > blend_from:
                prm = blend_params(prm, rest, smooth((t - blend_from) / (dur - blend_from)))
            p = pose_at(prm, st)
            if heavy:
                wps.append((t, p, "Linear"))
            else:
                c.key(t, p, ease="Linear")
        if heavy:
            E.bake(kit, c, wps, step=step)
        c.marker("WindupEnd", W).marker("StrikeEnd", W + A)
    return kit


# ===================================================================================== locomotion
# Walk / Run / Jump / Fall from the same reference (its unarmed movement shots), on our clip lengths
# (Walk and Run cadence follow the game's speeds). Legs are rigid in R6, so the reference's swing-leg lift
# is not reproduced; its hip drop (the body lowers as the legs spread, so the support sole stays on the
# floor) is, through RootJoint position Z.
LEG_HALF_DEPTH, LEG_LENGTH = 0.5, 2.0


def _legrot(pitch_deg):
    return rot(Vector((1, 0, 0)), -pitch_deg).to_matrix()


def _ground(q):
    """How far below the hip pivot the lowest corner of an R6 leg is."""
    return max(-(q @ Vector((0, y, -LEG_LENGTH))).z for y in (-LEG_HALF_DEPTH, LEG_HALF_DEPTH))


def _walk(u):
    contact, swing = .55, .85
    g = 2 * math.pi * u
    lean, yaw = 6 + 2 * math.cos(2 * g), 5 * math.sin(g)
    pitch, support = [], []
    for i in range(2):
        p = (u + i * .5) % 1
        if p < contact:
            off = swing * (1 - 2 * p / contact)
            support.append(i)
        else:
            off = -swing + 2 * swing * smooth((p - contact) / (1 - contact))
        pitch.append(math.degrees(math.asin(off / 1.98)))
    arms = [direction(-10 if i == 0 else 10, -89 - pitch[i] * .91) for i in range(2)]
    return lean, yaw, pitch, support, arms, 0.0


def _run(u):
    contact, reach = .385, 1.04
    yaw, lean = -5 * math.cos(2 * math.pi * u), 8 + 1.8 * math.sin(4 * math.pi * u)
    pitch, support = [], []
    for i in range(2):
        p = (u + i * .5) % 1
        if p < contact:
            lon = reach * (1 - 2 * p / contact)
            support.append(i)
        else:
            lon = sample([(0, -reach), (.19, -1.34), (.54, -.19), (.85, 1.24), (1, reach)], (p - contact) / (1 - contact))[0]
        pitch.append(math.degrees(math.asin(max(-1, min(1, lon / 1.98)))))
    arms = []
    for i in range(2):
        a = math.radians(-pitch[i] * 1.22 + 8)
        arms.append(Vector((-.11 if i == 0 else .11, -math.sin(a), -math.cos(a))).normalized())
    phase = u % .5
    hop = .13 * math.sin(math.pi * (phase - contact) / (.5 - contact)) if phase > contact else 0.0
    return lean, yaw, pitch, support, arms, hop


def _jump(t):
    flight = max(0.0, min(1.0, (t - .56) / .84))
    air = math.sin(math.pi * flight)
    dep = smooth((t - .08) / .32) * (1 - smooth((t - .40) / .16))
    dep += .91 * smooth((t - 1.4) / .15) * (1 - smooth((t - 1.59) / .50))
    pitch = [-9 * air, -6 * air]
    lean = 11 * dep + 2 * air
    sw = sample([(0, 5), (.35, -29), (.42, -31), (.60, 79), (.85, 144), (1.04, 147), (1.28, 88), (1.4, 38),
                 (1.56, 44), (1.89, 14), (2.16, 5)], t)[0]
    s = math.radians(sw)
    arms = [Vector((sg * (.07 + .82 * air * math.sin(s)), -(1 - .48 * air) * math.sin(s), -math.cos(s))).normalized()
            for sg in (-1, 1)]
    return lean, 0.0, pitch, [0, 1], arms, 0.0


def move_pose(rig, kind, x, base, with_arms):
    """x: cycle fraction (Walk/Run) or reference seconds (Jump). base: stance offsets of the class set."""
    lean, yaw, pitch, support, arms, hop = {"Walk": _walk, "Run": _run, "Jump": _jump}[kind](x)
    lean = lean + base.get("lean", 0.0)
    yaw = yaw + base.get("yaw", 0.0)
    root = chest(yaw, lean)
    head = chest(yaw * .27, lean * .18)
    legs = [_legrot(p) for p in pitch]
    contacts = [_ground(q) for q in legs]
    hipz = max([contacts[i] for i in support], default=min(contacts)) if support else max(contacts)
    ri = root.inverted()
    pose = {
        "RootJoint": {"rot": rig.local("RootJoint", root),
                      "pos": (0, 0, round(hipz - LEG_LENGTH + hop + base.get("z", 0.0), 4))},
        "Neck": rig.local("Neck", ri @ head),
        "Right Hip": rig.local("Right Hip", ri @ legs[0]),
        "Left Hip": rig.local("Left Hip", ri @ legs[1]),
    }
    if with_arms:
        pose["Right Shoulder"] = rig.local("Right Shoulder", ri @ arm_frame(arms[0], root))
        pose["Left Shoulder"] = rig.local("Left Shoulder", ri @ arm_frame(arms[1], root))
    return pose


def _stance(clip):
    """Mean RootJoint turn / lean / height of a class set's old clip (its stance under the Hold)."""
    rots = [(k[2], k[3]) for k in clip.keys if k[1] == "RootJoint"]
    if not rots:
        return {}
    n = len(rots)
    return {"lean_abs": sum(r[0][0] for r in rots) / n, "yaw": sum(r[0][2] for r in rots) / n,
            "z": sum((r[1] or (0, 0, 0))[2] for r in rots) / n}


def restyle_move(kit, names=("Walk", "Run"), with_arms=False, keep_stance=True, step=1 / 60):
    """Re-author Walk/Run (and Jump/Fall when named) of this set in the reference style.

    with_arms: also key both shoulders (unarmed Default set). Otherwise the clip's existing arm and
    grip keys are kept (a drawn weapon's carry pose). keep_stance: keep the set's mean torso turn, lean and
    height (the class stance under the Hold) and add the reference's motion on top."""
    rig = Rig(kit.arm)
    rig.B.update({n: kit.arm.data.bones[n].matrix_local.to_3x3() for n in ("Right Hip", "Left Hip")})
    ref_mean_lean = {"Walk": 6.0, "Run": 8.0}
    for clip in list(kit.clips):
        if clip.name not in names:
            continue
        base = {}
        if keep_stance and clip.name in ref_mean_lean:
            s = _stance(clip)
            if s:
                # height comes from the reference hip drop alone (a crouch offset would sink the support sole)
                base = {"yaw": s["yaw"], "lean": s["lean_abs"] - ref_mean_lean[clip.name]}
        drop = {"RootJoint", "Neck", "Right Hip", "Left Hip"} | ({"Right Shoulder", "Left Shoulder"} if with_arms else set())
        clip.keys = [k for k in clip.keys if k[1] not in drop]
        dur = clip.duration
        steps = max(2, round(dur / step))
        rig.prev.clear()
        for j in range(steps + 1):
            t = dur * j / steps
            if clip.name in ("Walk", "Run"):
                p = move_pose(rig, clip.name, (t / dur) % 1 if j < steps else 0.0, base, with_arms)
            elif clip.name == "Jump":            # takeoff: the reference's leave-the-ground moment
                p = move_pose(rig, "Jump", .45 + .35 * t / dur, base, with_arms)
            else:                                 # Fall: hang around the apex, ping-pong for the loop
                p = move_pose(rig, "Jump", .95 + .20 * (1 - math.cos(2 * math.pi * t / dur)) / 2, base, with_arms)
            if j == steps and clip.looped:
                rig.prev.clear()
                p = move_pose(rig, clip.name if clip.name != "Fall" else "Jump",
                              0.0 if clip.name in ("Walk", "Run") else .95, base, with_arms)
            clip.key(t, p, ease="Linear")
    return kit
