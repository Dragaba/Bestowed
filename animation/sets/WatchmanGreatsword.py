"""WatchmanGreatsword: the heaviest blade. Slow, wide, level sweeps driven by the whole torso with a
shoulder-check feel (the body surges forward and the blade lags behind it, then whips through).

Server timing: weapon Speed 1.05 makes M1 windup 0.399 / active 0.158 / recovery 0.231 (M1_3 recovery 0.630);
Critical (Slamdown) windup 0.945 / active 0.158 / recovery 0.630.  Hold: the blade rests on the right shoulder.
"""

import importlib.util
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Heavy.py")
_s = importlib.util.spec_from_file_location("heavy_engine", _p)
E = importlib.util.module_from_spec(_s)
_s.loader.exec_module(E)
P = E.P

SET = "WatchmanGreatsword"
WEAPON = "08_Watchman_Greatsword"
TWO_HANDED = True

S = 1 / 1.05    # server speed 1.05 stretches every segment (x1.05)
W, A, R, R3 = 0.38 / S, 0.15 / S, 0.22 / S, 0.60 / S
CW, CA, CR = 0.90 / S, 0.15 / S, 0.60 / S

STAND = {"Right Hip": (0, 0, 0), "Left Hip": (0, 0, 0)}
COIL_HIPS = {"Right Hip": (0, 0, -12), "Left Hip": (0, 0, 12)}
LUNGE = {"Right Hip": (0, 0, 56), "Left Hip": (0, 0, 0)}
SW_L = (0, 1, 0.1)
SW_R = (0, -1, -0.1)

# Blade resting on the right shoulder.
HOLD = P(root=E.STANCE_ROOT, d=(1.3, 0.75, -0.35), e=(1, 0, 0), h=(0.5, 0.4, 0.85), look=0.7)
R_COIL = P(root=(8, 0, -64), rpos=(0, 0.12, 0), d=(1.0, 0.22, -0.18), ax=SW_L, h=(0.3, 0.3, 0.85))
L_END = P(root=(6, 0, 62), rpos=(0, -0.28, 0), d=(-1.0, -0.05, 0.2), ax=SW_L, h=(-0.2, 0.2, 0.9))
L_READY = P(root=(8, 0, 54), rpos=(0, -0.10, 0), d=(-0.85, -0.12, 0.25), ax=SW_R, h=(-0.15, 0.15, 0.9))
L_COIL = P(root=(8, 0, 68), rpos=(0, 0.12, 0), d=(-1.0, 0.22, -0.18), ax=SW_R, h=(-0.3, 0.3, 0.85))
R_END = P(root=(6, 0, -62), rpos=(0, -0.28, 0), d=(1.0, -0.05, 0.2), ax=SW_R, h=(0.2, 0.2, 0.9))
R_READY = P(root=(8, 0, -48), rpos=(0, -0.10, 0), d=(0.85, 0.10, 0.1), ax=(-1, 0, 0), h=(0.2, 0.3, 0.85))
OVER = P(root=(-18, 0, 6), rpos=(0, 0.14, 0.04), d=(0.1, 1.0, 0.0), ax=(-1, 0, 0), h=(0.1, 0.85, 0.7))


def build(kit):
    # ------------------------------------------------------------------ Hold: blade rests on the shoulder
    c = kit.clip("Hold", duration=2.8, looped=True)
    E.bake(kit, c, [(0.0, HOLD, "Sine.InOut"),
                    (1.4, P(HOLD, d=(1.3, 0.78, -0.33), h=(0.5, 0.43, 0.85)), "Sine.InOut"),
                    (2.8, HOLD, "Linear")], drop=("RootJoint",))

    # ------------------------------------------------------------------ M1_1: wide level sweep, right -> left
    c = kit.clip("M1_1", duration=W + A + R)
    E.bake(kit, c, [
        (0.00, HOLD, "Cubic.InOut"),
        (W, P(R_COIL, dvia=(0.8, 0.5, 0.0)), "Quad.In"),
        (W + A, P(L_END, dvia=(0.1, 0.0, 1.0)), "Cubic.Out"),
        (W + A + 0.07, P(L_END, root=(6, 0, 70), rpos=(0, -0.2, 0), d=(-0.95, -0.05, -0.3)), "Sine.InOut"),
        (W + A + R, L_READY, "Linear"),
    ])
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_2: wide level sweep back, left -> right
    c = kit.clip("M1_2", duration=W + A + R)
    E.bake(kit, c, [
        (0.00, L_READY, "Cubic.InOut"),
        (W, P(L_COIL, dvia=(-0.8, 0.5, 0.0)), "Quad.In"),
        (W + A, P(R_END, dvia=(-0.1, 0.0, 1.0)), "Cubic.Out"),
        (W + A + 0.07, P(R_END, root=(6, 0, -70), rpos=(0, -0.2, 0), d=(0.95, -0.05, -0.3)), "Sine.InOut"),
        (W + A + R, R_READY, "Linear"),
    ])
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_3: heaving overhead
    c = kit.clip("M1_3", duration=W + A + R3)
    slam = P(root=(26, 0, 8), rpos=(0, -0.32, -0.28), d=(0.0, -0.40, 0.92), ax=(-1, 0, 0), h=(0.0, 0.0, 0.9),
             extra=LUNGE)
    E.bake(kit, c, [
        (0.00, P(R_READY, extra=STAND), "Cubic.InOut"),
        (W, P(OVER, extra=COIL_HIPS), "Quad.In"),
        (W + A, slam, "Cubic.Out"),
        (W + A + 0.14, P(slam, root=(30, 0, 12), rpos=(0, -0.36, -0.30), d=(0.0, -0.37, 0.93)), "Linear"),
        (W + A + 0.34, P(slam, root=(28, 0, 10), d=(0.0, -0.36, 0.93)), "Cubic.InOut"),
        (W + A + R3, P(HOLD, extra=STAND), "Linear"),
    ])
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ Critical: hoist the blade up the right side, crush
    c = kit.clip("Critical", duration=CW + CA + CR)
    load = P(root=(10, 0, -50), rpos=(0, 0.1, -0.05), d=(0.9, -0.1, 0.3), ax=(-1, 0, 0), h=(0.3, 0.2, 0.85),
             extra=STAND)
    rise = P(root=(-8, 0, -50), d=(0.95, 0.75, -0.2), ax=(-1, 0, 0), h=(0.4, 0.6, 0.75), extra=STAND)
    top = P(root=(-24, 0, -56), rpos=(0, 0.16, 0.05), d=(0.85, 0.62, -0.72), ax=(-1, 0, 0), h=(0.4, 0.8, 0.5),
            extra=COIL_HIPS)
    top2 = P(top, root=(-27, 0, -58), d=(0.88, 0.60, -0.76), h=(0.4, 0.85, 0.45))
    crush = P(root=(32, 0, 10), rpos=(0, -0.34, -0.30), d=(0.0, -0.40, 0.92), ax=(-1, 0, 0), h=(0.0, 0.0, 0.9),
              extra=LUNGE)
    E.bake(kit, c, [
        (0.00, P(HOLD, extra=STAND), "Cubic.InOut"),
        (0.26 / S, load, "Cubic.InOut"),
        (0.62 / S, rise, "Quad.Out"),
        (0.80 / S, top, "Sine.InOut"),
        (CW, top2, "Quint.In"),
        (CW + CA, P(crush, dvia=(0.2, 0.2, 0.95)), "Cubic.Out"),
        (CW + CA + 0.14, P(crush, root=(35, 0, 10), rpos=(0, -0.37, -0.32), d=(0.0, -0.37, 0.93)), "Linear"),
        (CW + CA + 0.36, P(crush, root=(34, 0, 9), d=(0.0, -0.36, 0.93)), "Cubic.InOut"),
        (CW + CA + CR, P(HOLD, extra=STAND), "Linear"),
    ])
    c.marker("WindupEnd", CW).marker("StrikeEnd", CW + CA)

    # ------------------------------------------------------------------ Equip / Unequip (heavy heave onto the shoulder)
    c = kit.clip("Equip", duration=1.1, looped=False)
    E.bake(kit, c, E.draw_waypoints(HOLD, T=1.1))
    c = kit.clip("Unequip", duration=1.0, looped=False)
    E.bake(kit, c, E.sheathe_waypoints(HOLD, T=1.0))


PREVIEW = {}
