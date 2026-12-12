# Source of the Heavy class attacks, not a set of its own: build Heavy (make_set.py -- Heavy), which adopts
# these clips. Building this file directly would add a per-weapon folder that overrides the class set.
"""RecruitGreatsword: straightforward, brutal chops (two-handed, 6.8-stud blade).

Server timing (attack_timings.json): M1_1..M1_3 windup 0.38 active 0.15 recovery 0.22 (M1_3 recovery 0.60),
paths Sweep -80 -> 80, Sweep 80 -> -80, Vertical 85 -> -25.  Critical (Slamdown) windup 0.90 active 0.15
recovery 0.60, Vertical 85 -> -35.  The pose engine and the shared Heavy stance live in Heavy.py.

Combo: M1_1 high-right to low-left diagonal chop, M1_2 backhand cut back across to the right,
M1_3 overhead chop into the ground.  Critical: the Slamdown, the blade raised high behind the head.
"""

import importlib.util
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Heavy.py")
_s = importlib.util.spec_from_file_location("heavy_engine", _p)
E = importlib.util.module_from_spec(_s)
_s.loader.exec_module(E)
P = E.P

SET = "RecruitGreatsword"
WEAPON = "07_Recruit_Greatsword"
TWO_HANDED = True

W, A, R, R3 = 0.38, 0.15, 0.22, 0.60
CW, CA, CR = 0.90, 0.15, 0.60

GUARD = E.GUARD
SWEEP_L = (0, 1, 0.4)      # swing axes (world) for the horizontal-ish chops
SWEEP_R = (0, -1, -0.4)

# Anchor poses: each swing ends in the pose the next one starts from.
R_COIL = P(root=(5, 0, -52), d=(0.75, 0.70, -0.15), ax=SWEEP_L, h=(0.2, 0.3, 0.8))
L_END = P(root=(8, 0, 48), d=(-0.95, -0.35, 0.20), ax=SWEEP_L, h=(-0.1, 0.1, 0.85))
L_READY = P(root=(8, 0, 40), d=(-0.85, -0.30, 0.35), ax=SWEEP_R, h=(-0.1, 0.0, 0.85))
L_COIL = P(root=(5, 0, 52), d=(-0.85, 0.35, -0.35), ax=SWEEP_R, h=(-0.2, 0.3, 0.8))
R_END = P(root=(8, 0, -50), d=(0.95, -0.05, 0.25), ax=SWEEP_R, h=(0.1, 0.2, 0.85))
R_READY = P(root=(6, 0, -44), d=(0.75, 0.50, -0.05), ax=(-1, 0, 0), h=(0.2, 0.3, 0.8))
OVER = P(root=(-14, 0, 4), d=(0.0, 1.0, 0.10), ax=(-1, 0, 0), h=(0.0, 0.8, 0.75))
LUNGE = {"Right Hip": (0, 0, 54), "Left Hip": (0, 0, 2)}
COIL_HIPS = {"Right Hip": (0, 0, -12), "Left Hip": (0, 0, 12)}
STAND = {"Right Hip": (0, 0, 0), "Left Hip": (0, 0, 0)}


def build(kit):
    # ------------------------------------------------------------------ Hold
    c = kit.clip("Hold", duration=2.4, looped=True)
    e = E.bake(kit, c, [(0.0, GUARD, "Sine.InOut"),
                        (1.2, P(GUARD, d=(0.25, 0.82, 0.83), h=(0.0, 0.14, 0.86)), "Sine.InOut"),
                        (2.4, GUARD, "Linear")], drop=("RootJoint",))
    print("Hold err %.4f" % e)

    # ------------------------------------------------------------------ M1_1: chop right high -> left low
    c = kit.clip("M1_1", duration=W + A + R)
    e = E.bake(kit, c, [
        (0.00, GUARD, "Quad.InOut"),
        (W, R_COIL, "Quad.In"),
        (W + A, P(L_END, dvia=(-0.05, 0.1, 1.0)), "Cubic.Out"),
        (W + A + 0.07, P(L_END, root=(8, 0, 56), d=(-0.88, -0.38, -0.05)), "Sine.InOut"),
        (W + A + R, L_READY, "Linear"),
    ])
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)
    print("M1_1 err %.4f" % e)

    # ------------------------------------------------------------------ M1_2: backhand, left -> right
    c = kit.clip("M1_2", duration=W + A + R)
    e = E.bake(kit, c, [
        (0.00, L_READY, "Quad.InOut"),
        (W, P(L_COIL, dvia=(-0.95, 0.15, 0.1)), "Quad.In"),
        (W + A, P(R_END, dvia=(0.0, -0.05, 1.0)), "Cubic.Out"),
        (W + A + 0.07, P(R_END, root=(8, 0, -58), d=(0.85, 0.05, -0.30)), "Sine.InOut"),
        (W + A + R, R_READY, "Linear"),
    ])
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)
    print("M1_2 err %.4f" % e)

    # ------------------------------------------------------------------ M1_3: overhead chop into the ground
    c = kit.clip("M1_3", duration=W + A + R3)
    slam = P(root=(24, 0, 0), rpos=(0, -0.25, -0.22), d=(0.0, -0.45, 0.89), ax=(-1, 0, 0), h=(0.0, 0.0, 0.9),
             extra=LUNGE)
    e = E.bake(kit, c, [
        (0.00, P(R_READY, extra=STAND), "Quad.InOut"),
        (W, P(OVER, extra=COIL_HIPS), "Quad.In"),
        (W + A, slam, "Cubic.Out"),
        (W + A + 0.12, P(slam, root=(28, 0, 0), rpos=(0, -0.28, -0.24), d=(0.0, -0.40, 0.92)), "Linear"),
        (W + A + 0.32, P(slam, root=(26, 0, 0), d=(0.0, -0.38, 0.92)), "Cubic.InOut"),
        (W + A + R3, P(GUARD, extra=STAND), "Linear"),
    ])
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)
    print("M1_3 err %.4f" % e)

    # ------------------------------------------------------------------ Critical: Slamdown
    c = kit.clip("Critical", duration=CW + CA + CR)
    load = P(root=(12, 0, -22), d=(0.45, 0.05, 0.9), ax=(-1, 0, 0), h=(0.1, 0.1, 0.9), extra=STAND)
    rise = P(root=(-8, 0, -26), d=(0.45, 0.95, 0.2), ax=(-1, 0, 0), h=(0.2, 0.6, 0.75), extra=STAND)
    top = P(root=(-20, 0, -30), d=(0.50, 0.85, -0.50), ax=(-1, 0, 0), h=(0.3, 0.85, 0.55), extra=COIL_HIPS)
    top2 = P(top, root=(-22, 0, -32), d=(0.52, 0.84, -0.54), h=(0.3, 0.9, 0.5))
    slam = P(root=(30, 0, 4), rpos=(0, -0.3, -0.26), d=(0.0, -0.40, 0.92), ax=(-1, 0, 0), h=(0.0, 0.0, 0.9),
             extra=LUNGE)
    e = E.bake(kit, c, [
        (0.00, P(GUARD, extra=STAND), "Cubic.InOut"),
        (0.24, load, "Cubic.InOut"),
        (0.62, rise, "Quad.Out"),
        (0.80, top, "Sine.InOut"),
        (CW, top2, "Quint.In"),
        (CW + CA, P(slam, dvia=(0.1, 0.2, 0.95)), "Cubic.Out"),
        (CW + CA + 0.12, P(slam, root=(33, 0, 4), rpos=(0, -0.33, -0.33), d=(0.0, -0.38, 0.92)), "Linear"),
        (CW + CA + 0.34, P(slam, root=(32, 0, 3), d=(0.0, -0.36, 0.93)), "Cubic.InOut"),
        (CW + CA + CR, P(GUARD, extra=STAND), "Linear"),
    ])
    c.marker("WindupEnd", CW).marker("StrikeEnd", CW + CA)
    print("Critical err %.4f" % e)

    # ------------------------------------------------------------------ Equip / Unequip: draw from and sheathe to the back
    c = kit.clip("Equip", duration=0.95, looped=False)
    E.bake(kit, c, E.draw_waypoints(GUARD, T=0.95))
    c = kit.clip("Unequip", duration=0.85, looped=False)
    E.bake(kit, c, E.sheathe_waypoints(GUARD, T=0.85))

PREVIEW = {}


# ---------------------------------------------------------------------- reference style (Motion Reference revised)
# Hold and the M1 chain come from the revised motion reference (animation/refstyle.py, "Greatsword3" table),
# retimed onto this weapon's server phases. Two hands through the Heavy pose engine.
import refstyle  # noqa: E402

STYLE = {}
_build_authored = build


def build(kit):
    _build_authored(kit)
    refstyle.restyle(kit, "Greatsword3", [(W, A, R), (W, A, R), (W, A, R3)], STYLE, E=E)
