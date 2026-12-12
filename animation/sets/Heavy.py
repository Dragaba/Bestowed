"""Heavy: the class set for every two-handed greatsword (also the shared pose engine for the four
greatsword sets: RecruitGreatsword, WatchmanGreatsword, WayfarerGreatsword, GildedRiftblade import it).

Owns: Idle, Walk, Run, Hold, Block.  (Per-weapon sets own their attacks, Hold, Equip and Unequip.)

----------------------------------------------------------------------------------------------------
Pose engine (so two hands stay on a 6.8-stud grip through every swing)
----------------------------------------------------------------------------------------------------
R6 arms are rigid boxes, so with both fists 0.55 studs apart on the grip the hands can only live on a
small patch in front of the chest. Hand-typing shoulder angles for that is hopeless, so a pose here is
described by what you see, and `solve()` turns it into joint angles:

    root   (x, y, z)   RootJoint rotation (lean fwd, side bend, turn left), degrees
    rpos   (x, y, z)   RootJoint position (X left, Y back, Z up), studs, or None
    d      (r, u, f)   blade direction in the WORLD frame (right, up, forward), any length
    e      (r, u, f)   which way the cutting edge faces (world, hint; made perpendicular to d)
    h      (r, u, f)   where the right fist wants to be, in the torso frame (centre of the torso = 0)
    g                  gap between the fists along the grip (studs), ~0.55
    neck   (x, y, z)   extra neck offset on top of "look" (the head counter-turns the torso by `look`)
    lw, ls             left hand free: weight 0..1 and explicit Left Shoulder angles
    extra              {joint: (x, y, z)} for hips etc.

`bake()` samples a list of waypoints (t, spec, ease) every 1/30 s with the easing applied to the spec
parameters, solves every sample (warm-started, so branches stay continuous) and writes plain keys.
"""

import importlib.util
import math
import os

import bpy
from mathutils import Euler, Matrix, Vector

SET = "Heavy"
WEAPON = "07_Recruit_Greatsword"
TWO_HANDED = True


# ----------------------------------------------------------------------------------- small maths
def V(r, u, f):
    """(right, up, forward) -> Blender armature-space vector."""
    return Vector((-r, -f, u))


def _rad(t):
    return tuple(math.radians(a) for a in t)


def _deg(t):
    return tuple(math.degrees(a) for a in t)


def Lm(e):
    """Roblox CFrame.Angles(x, y, z) (degrees) as a 3x3."""
    return Euler(_rad(e), "ZYX").to_matrix()


def _w(q):
    return math.atan2(math.sin(q), math.cos(q))


def lerp(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def slerp(a, b, k):
    a = Vector(a).normalized()
    b = Vector(b).normalized()
    dot = max(-1.0, min(1.0, a.dot(b)))
    if dot > 0.9995:
        return tuple((a + (b - a) * k).normalized())
    th = math.acos(dot)
    s = math.sin(th)
    return tuple((a * math.sin((1 - k) * th) + b * math.sin(k * th)) / s)


def _solve_lin(M, g):
    n = len(g)
    A = [row[:] + [g[i]] for i, row in enumerate(M)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(A[r][i]))
        A[i], A[p] = A[p], A[i]
        if abs(A[i][i]) < 1e-12:
            return [0.0] * n
        for r in range(i + 1, n):
            f = A[r][i] / A[i][i]
            for c in range(i, n + 1):
                A[r][c] -= f * A[i][c]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (A[i][n] - sum(A[i][c] * x[c] for c in range(i + 1, n))) / A[i][i]
    return x


def lm(f, x, iters=40, lam=1e-3):
    """Tiny Levenberg-Marquardt (numeric Jacobian)."""
    x = list(x)
    r = f(x)
    c = sum(v * v for v in r)
    n = len(x)
    for _ in range(iters):
        J = []
        for i in range(n):
            xp = list(x)
            xp[i] += 1e-5
            rp = f(xp)
            J.append([(a - b) / 1e-5 for a, b in zip(rp, r)])
        m = len(r)
        JTJ = [[sum(J[i][k] * J[j][k] for k in range(m)) for j in range(n)] for i in range(n)]
        g = [sum(J[i][k] * r[k] for k in range(m)) for i in range(n)]
        improved = False
        for _ in range(10):
            M = [[JTJ[i][j] + (lam * (JTJ[i][i] + 1e-9) if i == j else 0.0) for j in range(n)] for i in range(n)]
            dx = _solve_lin(M, g)
            xn = [x[i] - dx[i] for i in range(n)]
            rn = f(xn)
            cn = sum(v * v for v in rn)
            if cn < c:
                x, r, c = xn, rn, cn
                lam = max(lam * 0.3, 1e-9)
                improved = True
                break
            lam *= 5
        if not improved or c < 1e-14:
            break
    return x, c


# ------------------------------------------------------------------------------------ easing
def _ein(style, t):
    if style == "Sine":
        return 1 - math.cos(t * math.pi / 2)
    if style == "Quad":
        return t * t
    if style == "Cubic":
        return t ** 3
    if style == "Quart":
        return t ** 4
    if style == "Quint":
        return t ** 5
    if style == "Circular":
        return 1 - math.sqrt(max(0.0, 1 - t * t))
    if style == "Exponential":
        return 0.0 if t <= 0 else 2 ** (10 * t - 10)
    if style == "Back":
        c1 = 1.70158
        return (c1 + 1) * t ** 3 - c1 * t * t
    raise ValueError(style)


def ease(name, t):
    t = max(0.0, min(1.0, t))
    if name in (None, "Linear"):
        return t
    style, _, d = name.partition(".")
    if d == "In":
        return _ein(style, t)
    if d == "Out":
        return 1 - _ein(style, 1 - t)
    if t < 0.5:
        return _ein(style, 2 * t) / 2
    return 1 - _ein(style, 2 - 2 * t) / 2


# ------------------------------------------------------------------------------------ the solver
class Solver:
    def __init__(self, arm):
        bpy.context.view_layer.update()
        b = arm.data.bones
        self.RL = {n: b[n].matrix_local.to_3x3() for n in ("RootJoint", "Right Shoulder", "Left Shoulder", "RightGrip")}
        self.sR = b["Right Shoulder"].matrix_local.translation.copy()
        self.sL = b["Left Shoulder"].matrix_local.translation.copy()
        self.C = b["RootJoint"].matrix_local.translation.copy()
        gR = b["RightGrip"].matrix_local.translation.copy()
        sword = bpy.data.objects["Sword_Right"]
        self.S0 = sword.matrix_world.to_3x3()
        la = bpy.data.objects["Left Arm"]
        hL = la.matrix_world @ Vector((0, -0.75, 0))
        self.vR = gR - self.sR
        ra = bpy.data.objects["Right Arm"]
        self.armpts = {}
        for side, ob, piv in (("R", ra, self.sR), ("L", la, self.sL)):
            cen = ob.matrix_world.translation.copy()
            ydir = ob.matrix_world.to_3x3() @ Vector((0, 1, 0))
            self.armpts[side] = [cen + ydir * y - piv for y in (-0.2, -0.6, -1.0)]
        self.vL = hL - self.sL
        self.prev = {}      # warm start: rs (y, z), g, ls (y, z), grip euler
        self.last_err = 0.0

    def _pen(self, pts):
        """Penetration of arm-axis points into the torso box (x +-1, depth +-0.5, z 3 +-1), with margin."""
        out = []
        for p in pts:
            q = p - self.C
            ins = min(0.88 + 0.1 - abs(q.x), 0.38 + 0.1 - abs(q.y), 0.88 + 0.1 - abs(q.z))
            out.append(max(0.0, ins))
        return out

    def arot(self, joint, euler_rad):
        RL = self.RL[joint]
        return RL @ Euler(euler_rad, "ZYX").to_matrix() @ RL.inverted()

    def _dir_solve(self, joint, a_rest, x, target, guess, prior):
        """Find (y, z) so that A(x, y, z) a_rest points along `target`; among the branches take the one
        closest to `prior` (natural arm posture) or to the warm start `guess`."""
        t = target.normalized() * a_rest.length

        def f(p):
            v = self.arot(joint, (x, p[0], p[1])) @ a_rest - t
            return [v.x, v.y, v.z, 0.01 * (p[0] - guess[0]), 0.01 * (p[1] - guess[1])]

        def wrap(q):
            return math.atan2(math.sin(q), math.cos(q))

        sg = 1.0 if prior[1] > 0 else -1.0
        starts = [guess, prior] + [(py, sg * pz) for py in (-1.5, -0.75, 0.0, 0.75, 1.5) for pz in (0.4, 1.2, 2.0, 2.8)]
        best = None
        for gs in starts:
            p, _c = lm(f, gs)
            p = [wrap(q) for q in p]
            c = sum(vv * vv for vv in f(p)[:3])
            pen = sum(wrap(a - b) ** 2 for a, b in zip(p, guess))
            score = (c * 1e4 + pen) if c < 1e-6 else (1e9 + c)
            if best is None or score < best[2]:
                best = (p, c, score)
        return best[0], best[1]

    def solve(self, s):
        """spec -> pose dict of joint angles (degrees)."""
        root = s["root"]
        RLr = self.RL["RootJoint"]
        Rr = RLr @ Lm(root) @ RLr.inverted()
        Rinv = Rr.transposed()
        d = (Rinv @ V(*s["d"])).normalized()
        eh = Rinv @ V(*s["e"])
        if s.get("ax") is not None:
            eh = Rinv @ V(*s["ax"]).cross(V(*s["d"]))
        e = eh - d * eh.dot(d)
        if e.length < 1e-4:
            e = Vector((0, 0, 1)).cross(d)
        e = e.normalized()
        St = Matrix((e, d.cross(e), d)).transposed()

        rsx0 = math.radians(s.get("rsx", -8.0))
        lsx = math.radians(s.get("lsx", 0.0))
        H0 = self.C + V(*s["h"])
        g0 = s.get("g", 0.55)
        pv = self.prev
        RLg = self.RL["RightGrip"]
        S0i = self.S0.inverted()
        RLgi = RLg.inverted()
        flip = Matrix(((-1, 0, 0), (0, -1, 0), (0, 0, 1)))      # roll the sword 180 deg about its own axis
        hardw = 20.0 * (1.0 - s.get("lw", 0.0)) ** 2
        rsw = s.get("rsw", 1.0)

        def wrist(A, S):
            return RLgi @ A.transposed() @ S @ S0i @ RLg

        def core(p):
            A = self.arot("Right Shoulder", (p[3], p[0], p[1]))
            H = self.sR + A @ self.vR
            T = H - d * p[2]
            hard = (T - self.sL).length - self.vL.length
            pr = self._pen([self.sR + A @ q for q in self.armpts["R"]])
            tl = T - self.sL
            if tl.length > 1e-6:
                rm = self.vL.rotation_difference(tl).to_matrix()
                pl = self._pen([self.sL + rm @ q for q in self.armpts["L"]])
            else:
                pl = [0.0, 0.0, 0.0]
            ang = min(wrist(A, St).to_quaternion().angle, wrist(A, St @ flip).to_quaternion().angle)
            return ([hardw * hard, 1.5 * (p[2] - g0), 0.6 * (H.x - H0.x), 0.6 * (H.y - H0.y), 0.6 * (H.z - H0.z),
                     0.25 * ang, rsw * (p[3] - rsx0)] + [6.0 * v for v in pr + pl])

        def run(start):
            ref = list(start)
            wc = 0.3 if "rs" in pv else 0.04

            def f(p):
                return core(p) + [wc * _w(p[0] - ref[0]), wc * _w(p[1] - ref[1]), wc * _w(p[3] - ref[3])]
            p, _ = lm(f, start)
            cr = core(p)
            return p, sum(v * v for i, v in enumerate(cr) if i not in (5, 6))

        fresh_yz, _ = self._dir_solve("Right Shoulder", self.vR, rsx0, H0 - self.sR, (0.5, 1.2), (0.5, 1.2))
        cands = [run([fresh_yz[0], fresh_yz[1], g0, rsx0])]
        if "rs" in pv:
            cands.insert(0, run([pv["rs"][0], pv["rs"][1], pv.get("g", g0), pv.get("rsx", rsx0)]))
            if cands[0][1] > 0.06 and cands[1][1] < cands[0][1] - 0.08:
                cands = [cands[1]]
        p, _c = cands[0]
        p = [p[0], p[1], p[2], p[3]]
        pv["rs"] = (_w(p[0]), _w(p[1]))
        g = p[2]
        pv["g"] = g
        pv["rsx"] = p[3]
        rsx = p[3]
        A = self.arot("Right Shoulder", (rsx, p[0], p[1]))
        H = self.sR + A @ self.vR
        T = H - d * g
        # --- left shoulder onto the grip
        (lyz, _) = self._dir_solve("Left Shoulder", self.vL, lsx, T - self.sL, pv.get("ls", (-0.5, -1.2)), (-0.5, -1.2))
        pv["ls"] = lyz
        AL = self.arot("Left Shoulder", (lsx, lyz[0], lyz[1]))
        hand = self.sL + AL @ self.vL
        self.last_err = (hand - T).length if s.get("lw", 0.0) < 0.5 else 0.0
        self.last_h = (H - H0).length
        # --- wrist: orient the blade (pick the sword roll closest to the previous sample)
        pe = pv.get("grip")
        best = None
        for S in (St, St @ flip):
            Lg = wrist(A, S)
            cand = Lg.to_euler("ZYX", pe) if pe is not None else Lg.to_euler("ZYX")
            ang = [math.degrees(q) for q in cand]
            cost = 0.3 * sum(abs(q) for q in ang)
            if pe is not None:
                cost += sum(abs(math.degrees(a) - math.degrees(b)) for a, b in zip(cand, pe))
            if best is None or cost < best[0]:
                best = (cost, cand)
        eul = best[1]
        pv["grip"] = eul.copy()

        look = s.get("look", 0.7)
        nk = s.get("neck", (0, 0, 0))
        neck = (nk[0] - root[0] * look, nk[1] - root[1] * look, nk[2] - root[2] * look)
        left = _deg((lsx, _w(lyz[0]), _w(lyz[1])))
        lw = s.get("lw", 0.0)
        if lw > 0:
            left = lerp(left, s["ls"], lw)
        pose = {
            "RootJoint": ({"rot": tuple(root), "pos": tuple(s["rpos"])} if s.get("rpos") is not None else tuple(root)),
            "Neck": neck,
            "Right Shoulder": _deg((rsx, _w(p[0]), _w(p[1]))),
            "RightGrip": _deg((eul.x, eul.y, eul.z)),
            "Left Shoulder": left,
        }
        for j, v in s.get("extra", {}).items():
            pose[j] = v
        lt = s.get("legturn", 0.0)
        if lt > 0:
            for hip in ("Right Hip", "Left Hip"):
                b = pose.get(hip, (0, 0, 0))
                pose[hip] = (b[0], b[1] - lt * root[2], b[2])
        return pose


_SOLVERS = {}


def solver(kit):
    k = id(kit.arm)
    if k not in _SOLVERS:
        _SOLVERS[k] = Solver(kit.arm)
    return _SOLVERS[k]


# ---------------------------------------------------------------------------- spec / sequences
DEFAULT = {
    "ax": None, "dvia": None, "root": (0, 0, 0), "rpos": None, "d": (0, 1, 0.3), "e": (0, 0, 1), "h": (0.0, 0.5, 0.8), "g": 0.55,
    "neck": (0, 0, 0), "look": 0.7, "legturn": 0.0, "rsw": 1.0, "lw": 0.0, "ls": (0, 0, 0), "rsx": -8.0, "lsx": 0.0, "extra": {},
}


def P(base=None, **kw):
    s = dict(DEFAULT)
    if base:
        s.update(base)
    s.update(kw)
    s["dvia"] = kw.get("dvia")
    if "extra" in kw and base and base.get("extra"):
        s["extra"] = dict(base["extra"], **kw["extra"])
    return s


def _mix(a, b, k):
    out = dict(a)
    for key in ("root", "d", "e", "neck", "ls"):
        out[key] = slerp(a[key], b[key], k) if key in ("d",) else lerp(a[key], b[key], k)
    # the fist travels on the sphere around the shoulder (the arm is rigid), not through the shoulder
    sh = Vector((1.0, 0.5, 0.0))
    va, vb = Vector(a["h"]) - sh, Vector(b["h"]) - sh
    if va.length > 1e-4 and vb.length > 1e-4:
        dirv = Vector(slerp(tuple(va), tuple(vb), k))
        out["h"] = tuple(sh + dirv * (va.length + (vb.length - va.length) * k))
    else:
        out["h"] = lerp(a["h"], b["h"], k)
    out["e"] = tuple(Vector(lerp(a["e"], b["e"], k)).normalized())
    if a["ax"] is not None or b["ax"] is not None:
        ax0 = a["ax"] if a["ax"] is not None else b["ax"]
        ax1 = b["ax"] if b["ax"] is not None else a["ax"]
        out["ax"] = tuple(Vector(lerp(ax0, ax1, k)).normalized())
    if b.get("dvia") is not None:
        c0 = slerp(a["d"], b["dvia"], k)
        c1 = slerp(b["dvia"], b["d"], k)
        out["d"] = slerp(c0, c1, k)
    for key in ("g", "look", "lw", "rsx", "lsx", "legturn", "rsw"):
        out[key] = a[key] + (b[key] - a[key]) * k
    if a["rpos"] is not None or b["rpos"] is not None:
        out["rpos"] = lerp(a["rpos"] or (0, 0, 0), b["rpos"] or (0, 0, 0), k)
    ex = {}
    for j in set(a["extra"]) | set(b["extra"]):
        ex[j] = lerp(a["extra"].get(j, (0, 0, 0)), b["extra"].get(j, (0, 0, 0)), k)
    out["extra"] = ex
    return out


def _qdiff(a, b):
    qa = Euler(_rad(a), "ZYX").to_quaternion()
    qb = Euler(_rad(b), "ZYX").to_quaternion()
    return math.degrees(qa.rotation_difference(qb).angle)


def bake(kit, c, wps, step=1.0 / 30.0, drop=(), jump_limit=55.0):
    """wps: [(t, spec, ease_to_next), ...]. Writes the solved samples into clip `c`.

    Every sample is solved on its own (warm started).  Where an arm / wrist would turn more than
    `jump_limit` degrees between two samples (the arm passing over the top of the shoulder, where the
    Euler solution flips) the rotation is re-interpolated (slerp) across a few samples instead, so the
    exported keys stay continuous."""
    sv = solver(kit)
    sv.prev = {}
    samples = []
    for i in range(len(wps) - 1):
        t0, s0, ez = wps[i]
        t1, s1, _ = wps[i + 1]
        n = max(1, int(round((t1 - t0) / step)))
        for k in range(0 if i == 0 else 1, n + 1):
            u = ease(ez, k / n)
            samples.append((t0 + (t1 - t0) * k / n, _mix(s0, s1, u)))
    worst = 0.0
    poses = []
    last = None
    for t, s in samples:
        pose = sv.solve(s)
        if last is not None:
            for j in ("Right Shoulder", "Left Shoulder", "RightGrip"):
                m = Euler(_rad(pose[j]), "ZYX").to_matrix()
                pose[j] = _deg(tuple(m.to_euler("ZYX", Euler(_rad(last[j]), "ZYX"))))
            for j in ("Neck", "Right Hip", "Left Hip"):
                if j in pose and j in last and not isinstance(pose[j], dict):
                    pose[j] = tuple(a - 360.0 * round((a - b) / 360.0) for a, b in zip(pose[j], last[j]))
        last = pose
        if sv.last_h > 0.9:
            print("  [engine] %s t=%.3f right fist %.2f studs from the requested h" % (c.name, t, sv.last_h))
        poses.append(pose)
        worst = max(worst, sv.last_err)
    # smooth over flips
    for j in ("Right Shoulder", "Left Shoulder", "RightGrip"):
        i = 1
        while i < len(poses):
            if _qdiff(poses[i][j], poses[i - 1][j]) > jump_limit:
                a = max(0, i - 3)
                b = i
                while b < len(poses) - 1 and (b - a) < 6 and _qdiff(poses[min(b + 1, len(poses) - 1)][j], poses[b][j]) > 25:
                    b += 1
                b = min(len(poses) - 1, b + 2)
                qa = Euler(_rad(poses[a][j]), "ZYX").to_quaternion()
                qb = Euler(_rad(poses[b][j]), "ZYX").to_quaternion()
                prev_e = Euler(_rad(poses[a][j]), "ZYX")
                for m in range(a + 1, b):
                    q = qa.slerp(qb, (m - a) / (b - a))
                    e = q.to_euler("ZYX", prev_e)
                    prev_e = e
                    poses[m][j] = _deg(tuple(e))
                print("  [engine] %s t=%.3f %s flip smoothed over %d samples" % (c.name, samples[i][0], j, b - a))
                i = b
            i += 1
    for (t, s), pose in zip(samples, poses):
        c.key(t, {k: v for k, v in pose.items() if k not in drop}, ease="Linear")
    return worst


def solve_one(kit, spec):
    sv = solver(kit)
    sv.prev = {}
    pose = sv.solve(spec)
    sv.prev = {}
    return pose


def load_engine():
    """For the weapon sets: import this file as a module."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Heavy.py")
    spec = importlib.util.spec_from_file_location("heavy_engine", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ================================================================================= the Heavy clips
STANCE_ROOT = (4, 0, 14)       # shared torso stance of every greatsword Hold / Idle / Walk (turned left)

# Resting guard: low two-handed "plow": hands at the belt, blade rising forward-left at ~40 degrees.
GUARD = P(root=STANCE_ROOT, d=(0.25, 0.80, 0.85), e=(1, 0, 0), h=(0.0, 0.1, 0.85), neck=(0, 0, 0))


# Sheathed on the back (rig_r6.json holster "Back"): hilt over the right shoulder, blade slanting down-left
# behind the torso.  Equip starts here, Unequip ends here.  Left hand hangs free.
HOLSTER = P(root=(0, 0, 0), d=(-0.68, -0.73, 0.0), e=(-0.73, 0.68, 0.0), h=(1.0, 1.45, -0.72), lw=1.0,
            ls=(-6, 0, -4), rsx=-4.0, rsw=0.4)


HEAVY_WALK = 0.84      # seconds per step cycle (slower than the default 0.72)


def build(kit):
    # ---------------------------------------------------------------- Hold (class default: low plow guard)
    c = kit.clip("Hold", duration=2.6, looped=True)
    bake(kit, c, [(0.0, GUARD, "Sine.InOut"),
                  (1.3, P(GUARD, d=(0.25, 0.83, 0.82), h=(0.0, 0.15, 0.87)), "Sine.InOut"),
                  (2.6, GUARD, "Linear")], drop=("RootJoint",))

    # ---------------------------------------------------------------- Idle: planted wide stance, slow heavy breathing
    # (Hold covers the arms; this keys the legs and the torso stance.)
    c = kit.clip("Idle", duration=2.8, looped=True)
    for t, k in ((0.0, 0.0), (1.4, 1.0)):
        c.key(t, {
            "RootJoint": {"rot": (STANCE_ROOT[0] + 1.0 * k, 0, STANCE_ROOT[2]), "pos": (0, 0, -0.05 + 0.04 * k)},
            "Right Hip": (-2, 0, 12 + STANCE_ROOT[0] + 0.5 * k),
            "Left Hip": (-2, 0, 6 - STANCE_ROOT[0] - 0.5 * k),
        }, ease="Sine.InOut")

    # ---------------------------------------------------------------- Walk: short, heavy steps, the torso rolls
    # Hold covers the arms, so this keys the legs and the torso only.
    c = kit.clip("Walk", duration=HEAVY_WALK, looped=True)
    h = HEAVY_WALK
    for t, s in ((0.0, 1), (h / 2, -1)):
        c.key(t, {
            "Right Hip": (-2, 0, 24 * s + STANCE_ROOT[0] + 4),
            "Left Hip": (-2, 0, 24 * s - STANCE_ROOT[0] - 4),
            "RootJoint": {"rot": (STANCE_ROOT[0] + 4, 0, STANCE_ROOT[2] - 4 * s), "pos": (0.07 * s, 0, -0.12)},
        }, ease="Sine.InOut")
    for t in (h / 4, 3 * h / 4):
        c.key(t, {"RootJoint": {"rot": (STANCE_ROOT[0] + 4, 0, STANCE_ROOT[2]), "pos": (0, 0, 0.04)}},
              ease="Sine.InOut")

    # ---------------------------------------------------------------- Block: blade upright before the chest
    guard = P(root=(6, 0, 8), d=(0.55, 1.0, 0.30), e=(1, 0, 0), h=(0.05, 0.45, 0.88), look=0.8)
    c = kit.clip("Block", duration=1.6, looped=True)
    bake(kit, c, [(0.0, guard, "Sine.InOut"),
                  (0.8, P(guard, root=(8, 0, 8), d=(0.55, 1.0, 0.34), h=(0.05, 0.5, 0.9)), "Sine.InOut"),
                  (1.6, guard, "Linear")])


    # ---------------------------------------------------------------- Run: blade carried over the right shoulder
    # Hold is off while running: keys the whole body.  Both hands stay on the grip.  (Last clip: it keys
    # the hips, and the checker carries the last pose of a clip into the next.)
    carry = P(root=(16, 0, 0), d=(1.1, 0.8, -0.55), e=(1, 0, 0), h=(0.5, 0.45, 0.8), neck=(0, 0, 0), look=1.0)
    arms = solve_one(kit, carry)
    c = kit.clip("Run", duration=0.54, looped=True)
    lean = 16
    for t, s in ((0.0, 1), (0.27, -1)):
        pose = {
            "Right Hip": (0, 0, 40 * s + lean), "Left Hip": (0, 0, 40 * s - lean),
            "RootJoint": {"rot": (lean, 0, -6 * s), "pos": (0, 0, -0.16)},
            "Neck": (-lean + 2, 0, 5 * s),
        }
        pose.update({j: arms[j] for j in ("Right Shoulder", "Left Shoulder", "RightGrip")})
        c.key(t, pose, ease="Sine.InOut")
    for t in (0.135, 0.405):
        c.key(t, {"RootJoint": {"rot": (lean, 0, 0), "pos": (0, 0, 0.14)}, "Neck": (-lean + 2, 0, 0)},
              ease="Sine.InOut")


def _over():
    """The blade standing straight up over the shoulder: the arm passes over the top between back and front."""
    return P(HOLSTER, root=(-4, 0, -30), d=(0.6, 1.0, 0.1), e=(-1, 0, 0), h=(1.0, 1.85, 0.05), lw=1.0,
             ls=(-10, -20, -30), rsw=0.15)


# ------------------------------------------------------------------------- shared draw / sheathe helper
def draw_waypoints(end, T=0.95, up=None, pull=None, swing=None, extra_mid=None):
    """Waypoints (t, spec, ease) of an Equip from the back holster into `end` (the weapon's Hold spec).
    `extra_mid` replaces the landing waypoint (for flourishes)."""
    HOL = HOLSTER
    k = T / 0.95
    pull = pull or P(HOL, root=(-6, 0, -14), d=(-0.25, 0.75, -0.45), e=(-1, 0, 0.1), h=(0.95, 1.4, -0.6))
    up = up or P(HOL, root=(-6, 0, -45), d=(1.0, 1.0, -0.3), e=(-1, 0, 0), h=(1.88, 0.99, -0.88), lw=1.0)
    swing = swing or P(end, root=(2, 0, -30), d=(1.1, 0.3, 0.45), e=(0, 0, 1), h=(0.9, 0.4, 0.85), lw=1.0, ls=(-10, -35, -55), rsw=0.15)
    wps = [(0.00 * k, HOL, "Quad.Out"), (0.25 * k, pull, "Cubic.InOut"), (0.40 * k, up, "Sine.In"),
           (0.47 * k, _over(), "Sine.Out"), (0.57 * k, swing, "Quad.Out")]
    if extra_mid is not None:
        wps.append((0.68 * k, extra_mid, "Cubic.Out"))
    else:
        wps.append((0.68 * k, P(end, root=(8, 0, 0), d=(0.2, 0.55, 0.85), e=(1, 0, 0), h=(0.1, 0.6, 0.8), lw=0.0),
                    "Cubic.Out"))
    wps.append((0.80 * k, P(end, root=(6, 0, 10), lw=0.0), "Sine.InOut"))
    wps.append((T, end, "Linear"))
    return wps


def sheathe_waypoints(start, T=0.85, up=None, pull=None, swing=None):
    """Waypoints of an Unequip from `start` (the weapon's Hold spec) into the back holster."""
    HOL = HOLSTER
    pull = pull or P(HOL, root=(-6, 0, -14), d=(-0.25, 0.75, -0.45), e=(-1, 0, 0.1), h=(0.95, 1.4, -0.6))
    up = up or P(HOL, root=(-6, 0, -45), d=(1.0, 1.0, -0.3), e=(-1, 0, 0), h=(1.88, 0.99, -0.88), lw=1.0)
    swing = swing or P(start, root=(2, 0, -30), d=(1.1, 0.3, 0.45), e=(0, 0, 1), h=(0.9, 0.4, 0.85), lw=1.0, ls=(-10, -35, -55), rsw=0.15)
    k = T / 0.85
    return [(0.00 * k, start, "Quad.InOut"), (0.18 * k, swing, "Sine.In"), (0.30 * k, _over(), "Sine.Out"),
            (0.42 * k, P(up, lw=1.0, ls=(-6, 0, -4)), "Cubic.InOut"), (0.62 * k, pull, "Quad.In"),
            (T, HOL, "Linear")]


PREVIEW = {}


# ---------------------------------------------------------------------- reference style (Motion Reference revised)
# Walk legs and torso re-authored from the reference's movement shots (animation/refstyle.py). The class stance is kept.
import refstyle  # noqa: E402

_build_authored = build


def build(kit):
    _build_authored(kit)
    refstyle.restyle_move(kit, ("Walk", "Run"))
    # One set per weapon type: every Heavy weapon plays these attacks. They are authored in
    # RecruitGreatsword.py (the plain reference greatsword); that file is not built as a set of its own.
    import classsets
    classsets.adopt(kit, classsets.set_module("RecruitGreatsword"))
