"""WayfarerGreatsword: momentum spins. The swings never stop at the end of the cut: the whole body is dragged
on round (torso and legs turn together), the blade whips behind and that wound-up pose is the next swing's
windup. M1_3 swings the blade up and over in a big vertical circle; Critical is a full 360 degree
whirlwind that ends in the slamdown.

Server timing: speed 1.0 (same as Recruit): M1 windup 0.38 / active 0.15 / recovery 0.22 (M1_3 recovery 0.60);
Critical windup 0.90 / active 0.15 / recovery 0.60.  Hold: low guard, blade trailing low behind the right hip.
"""

import importlib.util
import math
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Heavy.py")
_s = importlib.util.spec_from_file_location("heavy_engine", _p)
E = importlib.util.module_from_spec(_s)
_s.loader.exec_module(E)
P = E.P

SET = "WayfarerGreatsword"
WEAPON = "09_Wayfarer_Greatsword"
TWO_HANDED = True

W, A, R, R3 = 0.38, 0.15, 0.22, 0.60
CW, CA, CR = 0.90, 0.15, 0.60

STAND = {"Right Hip": (0, 0, 0), "Left Hip": (0, 0, 0)}
LUNGE = {"Right Hip": (0, 0, 54), "Left Hip": (0, 0, 2)}
SW_L = (0, 1, 0.1)
SW_R = (0, -1, -0.1)

HOLD = P(root=E.STANCE_ROOT, d=(1.0, -0.16, 0.18), e=(1, 0, 0), h=(0.6, 0.1, 0.8), look=0.7)

R_COIL = P(root=(4, 0, -76), legturn=0.5, d=(1.0, 0.0, -0.35), ax=SW_L, h=(0.4, 0.2, 0.85), look=0.5)
L_END = P(root=(4, 0, 70), legturn=0.5, d=(-1.0, 0.05, 0.25), ax=SW_L, h=(-0.2, 0.2, 0.9), look=0.5)
L_WOUND = P(root=(4, 0, 104), legturn=0.5, d=(-0.60, -0.10, -0.80), ax=SW_R, h=(-0.3, 0.2, 0.85), look=0.5)
L_COIL = P(root=(4, 0, 118), legturn=0.5, d=(-0.80, 0.15, -0.60), ax=SW_R, h=(-0.4, 0.3, 0.85), look=0.5)
R_END = P(root=(4, 0, -70), legturn=0.5, d=(1.0, 0.05, 0.25), ax=SW_R, h=(0.2, 0.2, 0.9), look=0.5)
R_WOUND = P(root=(4, 0, -104), legturn=0.5, d=(0.60, -0.10, -0.80), ax=SW_L, h=(0.3, 0.2, 0.85), look=0.5)


def spin_pose(yaw, rise, base_yaw_rel=-90.0, lean=6.0):
    """Blade orbits with the torso: it trails at `base_yaw_rel` degrees from the torso front and climbs by `rise`."""
    a = math.radians(yaw + base_yaw_rel)          # world heading of the blade (positive = left)
    c = math.sqrt(max(0.0, 1.0 - rise * rise))
    d = (-math.sin(a) * c, rise, math.cos(a) * c)
    return P(root=(lean, 0, yaw), d=d, ax=(0, 1, 0), h=(0.2, 0.3, 0.85), look=0.0, extra=STAND)


def build(kit):
    # ------------------------------------------------------------------ Hold
    c = kit.clip("Hold", duration=2.4, looped=True)
    E.bake(kit, c, [(0.0, HOLD, "Sine.InOut"),
                    (1.2, P(HOLD, d=(1.0, -0.12, 0.14), h=(0.6, 0.14, 0.82)), "Sine.InOut"),
                    (2.4, HOLD, "Linear")], drop=("RootJoint",))

    # ------------------------------------------------------------------ M1_1: sweep right -> left, drags the body round
    c = kit.clip("M1_1", duration=W + A + R)
    E.bake(kit, c, [
        (0.00, HOLD, "Cubic.InOut"),
        (W, P(R_COIL, dvia=(0.9, 0.0, -0.1)), "Quad.In"),
        (W + A, P(L_END, dvia=(0.1, 0.0, 1.0)), "Cubic.Out"),
        (W + A + 0.08, P(L_WOUND, d=(-0.55, 0.0, -0.80), root=(4, 0, 112)), "Sine.InOut"),
        (W + A + R, L_WOUND, "Linear"),
    ])
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_2: wound up to the left, whip back across
    c = kit.clip("M1_2", duration=W + A + R)
    E.bake(kit, c, [
        (0.00, L_WOUND, "Quad.Out"),
        (W, P(L_COIL, dvia=(-0.95, 0.05, -0.3)), "Quad.In"),
        (W + A, P(R_END, dvia=(0.0, 0.0, 1.0)), "Cubic.Out"),
        (W + A + 0.08, P(R_WOUND, d=(0.55, 0.0, -0.80), root=(4, 0, -112)), "Sine.InOut"),
        (W + A + R, R_WOUND, "Linear"),
    ])
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_3: the blade circles up and over, slam
    c = kit.clip("M1_3", duration=W + A + R3)
    over = P(root=(-12, 0, -8), legturn=0.0, d=(0.0, 1.0, 0.06), ax=(-1, 0, 0), h=(0.0, 0.8, 0.75), look=0.7,
             extra=STAND)
    slam = P(root=(28, 0, 6), rpos=(0, -0.28, -0.24), d=(0.0, -0.40, 0.92), ax=(-1, 0, 0), h=(0.0, 0.0, 0.9),
             extra=LUNGE, look=0.7)
    E.bake(kit, c, [
        (0.00, R_WOUND, "Cubic.InOut"),
        (0.20, P(over, root=(2, 0, -50), legturn=0.3, d=(0.75, 0.55, -0.6), look=0.4), "Quad.InOut"),
        (W, over, "Quad.In"),
        (W + A, P(slam, dvia=(0.1, 0.2, 0.95)), "Cubic.Out"),
        (W + A + 0.14, P(slam, root=(30, 0, 10), d=(0.15, -0.36, 0.92)), "Cubic.InOut"),
        # momentum: the blade drags round to the right and comes up into the guard
        (W + A + 0.34, P(slam, root=(16, 0, -30), rpos=(0, -0.1, -0.1), d=(0.85, -0.25, 0.5), extra=STAND,
                         ax=SW_L, look=0.5), "Cubic.InOut"),
        (W + A + R3, P(HOLD, extra=STAND), "Linear"),
    ])
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ Critical: whirlwind, then slamdown
    c = kit.clip("Critical", duration=CW + CA + CR)
    crush = P(root=(30, 0, -352), rpos=(0, -0.32, -0.28), d=(0.0, -0.40, 0.92), ax=(-1, 0, 0), h=(0.0, 0.0, 0.9),
              extra=LUNGE, look=0.0)
    wps = [(0.00, P(HOLD, extra=STAND), "Cubic.InOut")]
    wps.append((0.16, P(spin_pose(-40, -0.15), root=(10, 0, -40), look=0.4), "Linear"))
    # one full turn to the right, the blade climbing from low to high
    steps = 6
    for i in range(1, steps + 1):
        k = i / steps
        yaw = -40 - 320 * k
        wps.append((0.16 + 0.60 * k, spin_pose(yaw, -0.15 + 1.05 * k ** 1.3, lean=10 - 22 * k),
                    "Linear" if i < steps else "Quad.Out"))
    # (this last spin pose is the high point: blade overhead, torso leaning back)
    top = P(spin_pose(-360, 0.97), root=(-24, 0, -360), d=(0.2, 1.0, -0.35), ax=(-1, 0, 0), h=(0.2, 0.9, 0.6),
            look=0.0, extra={"Right Hip": (0, 0, -22), "Left Hip": (0, 0, 22)})
    wps[-1] = (0.76, P(wps[-1][1], d=(0.55, 0.9, -0.2)), "Sine.InOut")
    wps.append((CW, top, "Quint.In"))
    wps.append((CW + CA, P(crush, root=(30, 0, -354), dvia=(0.1, 0.2, 0.95)), "Cubic.Out"))
    wps.append((CW + CA + 0.12, P(crush, root=(33, 0, -352), rpos=(0, -0.35, -0.31), d=(0.0, -0.38, 0.92)), "Linear"))
    wps.append((CW + CA + 0.34, P(crush, root=(32, 0, -350), d=(0.0, -0.36, 0.93)), "Cubic.InOut"))
    wps.append((CW + CA + CR, P(HOLD, root=(4, 0, -346), look=0.0, extra=STAND), "Linear"))
    E.bake(kit, c, wps)
    c.marker("WindupEnd", CW).marker("StrikeEnd", CW + CA)

    # ------------------------------------------------------------------ Equip: draw and flick the blade round
    c = kit.clip("Equip", duration=0.95, looped=False)
    flick = P(HOLD, root=(8, 0, 30), d=(-0.9, 0.2, 0.5), ax=SW_R, h=(-0.2, 0.3, 0.85), lw=0.0)
    E.bake(kit, c, E.draw_waypoints(HOLD, T=0.95, extra_mid=flick))
    c = kit.clip("Unequip", duration=0.8, looped=False)
    E.bake(kit, c, E.sheathe_waypoints(HOLD, T=0.8))


PREVIEW = {}
