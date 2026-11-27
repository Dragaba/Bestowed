"""GildedRiftblade: the legendary greatsword (7.36 studs). Elegant and precise: the blade is carried upright
on the centreline, cuts follow long clean crescents (rising, then falling) with the torso upright and
controlled, and every strike ends in a poised flourish instead of a crash.  Still a two-handed heavy
weapon: slow readable windups, both hands on the grip.

Server timing: speed 1.0: M1 windup 0.38 / active 0.15 / recovery 0.22 (M1_3 recovery 0.60);
Critical windup 0.90 / active 0.15 / recovery 0.60.
"""

import importlib.util
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Heavy.py")
_s = importlib.util.spec_from_file_location("heavy_engine", _p)
E = importlib.util.module_from_spec(_s)
_s.loader.exec_module(E)
P = E.P

SET = "GildedRiftblade"
WEAPON = "10_Gilded_Riftblade"
TWO_HANDED = True

W, A, R, R3 = 0.38, 0.15, 0.22, 0.60
CW, CA, CR = 0.90, 0.15, 0.60

STAND = {"Right Hip": (0, 0, 0), "Left Hip": (0, 0, 0)}
COIL_HIPS = {"Right Hip": (0, 0, -10), "Left Hip": (0, 0, 10)}
LUNGE = {"Right Hip": (0, 0, 46), "Left Hip": (0, 0, -4)}
SW_L = (0, 1, 0.3)
SW_R = (0, -1, -0.3)

# Upright guard on the centreline, tip a little to the right of the face.
HOLD = P(root=E.STANCE_ROOT, d=(0.50, 1.0, 0.25), e=(1, 0, 0), h=(0.1, 0.45, 0.85), look=0.8)

# Crescents
LOW_R = P(root=(5, 0, -56), d=(0.95, -0.30, -0.15), ax=SW_L, h=(0.35, 0.1, 0.85), look=0.7)
HIGH_L = P(root=(6, 0, 44), d=(-0.80, 0.50, 0.40), ax=SW_L, h=(-0.2, 0.35, 0.85), look=0.7)
HIGH_L_END = P(root=(5, 0, 36), d=(-0.45, 0.85, 0.30), ax=SW_R, h=(-0.1, 0.4, 0.85), look=0.7)
HIGH_L_COIL = P(root=(4, 0, 54), d=(-0.85, 0.55, -0.15), ax=SW_R, h=(-0.25, 0.4, 0.8), look=0.7)
LOW_R_END = P(root=(6, 0, -46), d=(0.95, -0.28, 0.30), ax=SW_R, h=(0.3, 0.1, 0.9), look=0.7)
R_READY = P(root=(5, 0, -34), d=(0.80, 0.10, 0.50), ax=(-1, 0, 0), h=(0.25, 0.2, 0.88), look=0.7)
OVER = P(root=(-14, 0, -6), d=(0.18, 1.0, 0.06), ax=(-1, 0, 0), h=(0.1, 0.75, 0.75), look=0.8)


def build(kit):
    # ------------------------------------------------------------------ Hold: the blade stands on the centreline
    c = kit.clip("Hold", duration=3.0, looped=True)
    E.bake(kit, c, [(0.0, HOLD, "Sine.InOut"),
                    (1.5, P(HOLD, d=(0.46, 1.0, 0.29), h=(0.1, 0.5, 0.86)), "Sine.InOut"),
                    (3.0, HOLD, "Linear")], drop=("RootJoint",))

    # ------------------------------------------------------------------ M1_1: rising crescent, low right -> high left
    c = kit.clip("M1_1", duration=W + A + R)
    E.bake(kit, c, [
        (0.00, HOLD, "Sine.InOut"),
        (0.12, P(HOLD, root=(8, 0, -14), d=(0.55, 0.3, 0.75), h=(0.2, 0.3, 0.88)), "Cubic.InOut"),   # the point dips
        (W, P(LOW_R, dvia=(0.9, 0.1, 0.1)), "Quad.In"),
        (W + A, P(HIGH_L, dvia=(0.0, 0.0, 1.0)), "Cubic.Out"),
        (W + A + 0.08, P(HIGH_L, root=(4, 0, 40), d=(-0.55, 0.80, 0.15)), "Sine.InOut"),
        (W + A + R, HIGH_L_END, "Linear"),
    ])
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_2: falling crescent, high left -> low right
    c = kit.clip("M1_2", duration=W + A + R)
    E.bake(kit, c, [
        (0.00, HIGH_L_END, "Cubic.InOut"),
        (W, P(HIGH_L_COIL, dvia=(-0.8, 0.9, 0.1)), "Quad.In"),
        (W + A, P(LOW_R_END, dvia=(0.0, 0.1, 1.0)), "Cubic.Out"),
        (W + A + 0.08, P(LOW_R_END, root=(5, 0, -52), d=(0.85, 0.15, -0.05)), "Sine.InOut"),
        (W + A + R, R_READY, "Linear"),
    ])
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_3: poised overhead, precise cut
    c = kit.clip("M1_3", duration=W + A + R3)
    cut = P(root=(22, 0, 4), rpos=(0, -0.22, -0.18), d=(0.0, -0.40, 0.92), ax=(-1, 0, 0), h=(0.0, 0.0, 0.9),
            extra=LUNGE, look=0.8)
    E.bake(kit, c, [
        (0.00, P(R_READY, extra=STAND), "Cubic.InOut"),
        (0.20, P(R_READY, root=(-4, 0, -26), d=(0.7, 0.65, -0.05), extra=STAND, h=(0.25, 0.5, 0.8)), "Cubic.InOut"),
        (W, P(OVER, extra=COIL_HIPS), "Quad.In"),
        (W + A, P(cut, dvia=(0.05, 0.2, 0.95)), "Cubic.Out"),
        (W + A + 0.14, P(cut, root=(24, 0, 4), d=(0.0, -0.36, 0.93)), "Cubic.InOut"),
        # lift out of the cut with a turn of the wrist and bring the point up into the guard
        (W + A + 0.34, P(cut, root=(10, 0, -8), rpos=(0, -0.08, -0.06), d=(0.35, 0.35, 0.85), extra=STAND,
                         ax=SW_L), "Cubic.InOut"),
        (W + A + R3, P(HOLD, extra=STAND), "Linear"),
    ])
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ Critical: rising circle, poise, slamdown
    c = kit.clip("Critical", duration=CW + CA + CR)
    back = P(root=(8, 0, -40), d=(0.9, -0.35, -0.45), ax=SW_L, h=(0.35, 0.1, 0.85), extra=STAND, look=0.7)
    side = P(root=(-2, 0, -50), d=(1.0, 0.45, -0.20), ax=(-1, 0, 0.2), h=(0.35, 0.4, 0.8), extra=STAND, look=0.7)
    top = P(root=(-22, 0, -18), d=(0.30, 1.0, -0.22), ax=(-1, 0, 0), h=(0.2, 0.85, 0.65), extra=COIL_HIPS, look=0.8)
    top2 = P(top, root=(-24, 0, -16), d=(0.28, 1.0, -0.30), h=(0.2, 0.9, 0.6))
    slam = P(root=(28, 0, 2), rpos=(0, -0.30, -0.26), d=(0.0, -0.40, 0.92), ax=(-1, 0, 0), h=(0.0, 0.0, 0.9),
             extra=LUNGE, look=0.8)
    E.bake(kit, c, [
        (0.00, P(HOLD, extra=STAND), "Cubic.InOut"),
        (0.30, back, "Cubic.InOut"),
        (0.62, P(side, dvia=(0.95, 0.0, -0.4)), "Sine.InOut"),
        (0.80, top, "Sine.Out"),
        (CW, top2, "Quint.In"),
        (CW + CA, P(slam, dvia=(0.1, 0.2, 0.95)), "Cubic.Out"),
        (CW + CA + 0.12, P(slam, root=(30, 0, 2), rpos=(0, -0.32, -0.28), d=(0.0, -0.37, 0.93)), "Linear"),
        (CW + CA + 0.32, P(slam, root=(29, 0, 2), d=(0.0, -0.36, 0.93)), "Cubic.InOut"),
        (CW + CA + 0.50, P(HOLD, root=(12, 0, 0), d=(0.35, 0.75, 0.55), extra=STAND), "Cubic.InOut"),
        (CW + CA + CR, P(HOLD, extra=STAND), "Linear"),
    ])
    c.marker("WindupEnd", CW).marker("StrikeEnd", CW + CA)

    # ------------------------------------------------------------------ Equip: draw, one clean circle, salute
    c = kit.clip("Equip", duration=1.05, looped=False)
    circle = P(HOLD, root=(2, 0, -12), d=(-0.3, 1.0, 0.45), ax=(0, 1, 0), h=(0.0, 0.5, 0.88), lw=0.0)
    E.bake(kit, c, E.draw_waypoints(HOLD, T=1.05, extra_mid=circle))
    c = kit.clip("Unequip", duration=0.95, looped=False)
    E.bake(kit, c, E.sheathe_waypoints(HOLD, T=0.95))


PREVIEW = {}
