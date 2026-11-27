"""Needle: thin rapier-like piercer. Fencing: an extended sword arm, wrist flicks, a lunging thrust and a
moulinet finisher; the off arm stays raised behind for balance like a fencer's.

Server timing (attack_timings.json, weapon Speed 0.9):
    M1_1..M1_3  windup 0.135  active 0.090  recovery 0.108    paths: Sweep -60->60, 60->-60, Thrust
    M1_4        windup 0.135  active 0.090  recovery 0.315    path:  Sweep -70->70
    Critical    windup 0.300  active 0.100  recovery 0.300    path:  Thrust ("Quick Stab")
The sweeps are done with the blade pointing along the arm (tip leads): the arm Y and the torso turn
carry the point across the +-60 arc. Blade yaw is measured with BESTOWED_YAW=1 (see Light.py).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import Light as L  # noqa: E402
from Light import pose, root, merge, CROUCH, STANCE_ROOT  # noqa: E402

SET = "Needle"
WEAPON = "02_Needle"
TWO_HANDED = False

W, A, R, RF = 0.135, 0.09, 0.108, 0.315
CW, CA, CR = 0.30, 0.10, 0.30

STANCE = L.STANCE_HIPS
DRAW_GRIP = (70, 0, 65)      # RightGrip with the blade holstered on the left hip

# En garde: sword arm extended forward at chest height, point aimed at the target; off arm raised behind.
HOLD_ARMS = {
    "Neck": (0, 0, -L.TURN),
    "Right Shoulder": (-4, -6, 70),
    "RightGrip": (0, 0, 62),
    "Left Shoulder": (-34, 0, 62),
}
HOLD_ARMS_B = {      # the point drifts in a small circle
    "Neck": (1, 0, -L.TURN),
    "Right Shoulder": (-5, -9, 73),
    "RightGrip": (0, 0, 64),
    "Left Shoulder": (-36, 0, 66),
}
HOLD = dict(HOLD_ARMS, RootJoint=root(STANCE_ROOT))

LEFT_FLICK = pose(rt=(4, 0, 24), neck=(0, 0, -16), rs=(2, 40, 74), grip=(0, 0, 64), ls=(-30, 0, 56))
RIGHT_RETRACT = pose(rt=(3, 0, -14), neck=(0, 0, 10), rs=(-8, -20, 54), grip=(0, 0, 48), ls=(-30, 0, 58))


def build(kit):
    # ------------------------------------------------------------------ Hold
    L.hold_clip(kit, HOLD_ARMS, HOLD_ARMS_B, duration=1.4)

    # ------------------------------------------------------------------ M1_1: rising flick, right -> left
    c = kit.clip("M1_1", duration=W + A + R)
    c.key(0.00, HOLD, ease="Sine.Out")
    # draw the point in and out to the right (a small feint)
    c.key(0.06, pose(rt=(3, 0, -8), neck=(0, 0, 8), rs=(-6, -30, 58), grip=(0, 0, 52), ls=(-30, 0, 58)),
          ease="Quad.Out")
    # cocked: arm out wide on the right, point aimed forward-right, wrist rolled
    c.key(W, pose(rt=(3, 0, -20), neck=(0, 0, 18), rs=(-6, -46, 82), grip=(-8, 0, 82), ls=(-34, 0, 62)),
          ease="Sine.In")
    # the flick: the whole arm whips across, torso follows, point travels the sweep
    c.key(W + A, pose(rt=(5, 0, 26), neck=(0, 0, -20), rs=(-2, 50, 88), grip=(10, 0, 90), ls=(-40, 0, 70)),
          ease="Quart.Out")
    c.key(W + A + 0.045, pose(rt=(6, 0, 32), neck=(0, 0, -24), rs=(2, 60, 82), grip=(16, 0, 80), ls=(-40, 0, 70)),
          ease="Quad.InOut")
    c.key(W + A + R, LEFT_FLICK, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_2: backhand flick, left -> right, dipping
    c = kit.clip("M1_2", duration=W + A + R)
    c.key(0.00, LEFT_FLICK, ease="Sine.Out")
    c.key(0.06, pose(rt=(3, 0, 30), neck=(0, 0, -20), rs=(4, 56, 70), grip=(24, 0, 56), ls=(-32, 0, 56)),
          ease="Quad.Out")
    # cocked: arm across to the left, blade point high, wrist turned over
    c.key(W, pose(rt=(3, 0, 26), neck=(0, 0, -20), rs=(6, 44, 92), grip=(50, 0, 84), ls=(-34, 0, 60)),
          ease="Sine.In")
    c.key(W + A, pose(rt=(5, 0, -22), neck=(0, 0, 16), rs=(-12, -46, 80), grip=(-6, 0, 80), ls=(-40, 0, 70)),
          ease="Quart.Out")
    c.key(W + A + 0.045, pose(rt=(6, 0, -28), neck=(0, 0, 20), rs=(-16, -56, 70), grip=(-10, 0, 66), ls=(-40, 0, 70)),
          ease="Quad.InOut")
    c.key(W + A + R, RIGHT_RETRACT, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_3: lunge (fente)
    c = kit.clip("M1_3", duration=W + A + R)
    c.key(0.00, merge(RIGHT_RETRACT, STANCE), ease="Sine.Out")
    c.key(0.06, pose(rt={"rot": (3, 0, -22), "pos": (0, 0.04, CROUCH)}, neck=(0, 0, 16),
                     rs=(-10, -14, 40), grip=(0, 0, 34), ls=(-40, 0, 72), stride=(16, 18)), ease="Quad.Out")
    # chambered: sword hand back at the hip, point level at the target, off arm flung up and back
    c.key(W, pose(rt={"rot": (4, 0, -26), "pos": (0, 0.1, CROUCH - 0.04)}, neck=(0, 0, 22),
                  rs=(-12, -12, 34), grip=(0, 0, 30), ls=(-52, 0, 88), stride=(12, 24)), ease="Quad.In")
    # fente: the arm shoots out, the front leg lunges, the torso drops in behind the point
    c.key(W + A, pose(rt={"rot": (13, 0, 16), "pos": (0, -0.5, CROUCH - 0.2)}, neck=(-8, 0, -14),
                      rs=(-2, -4, 98), grip=(0, 0, 90), ls=(-64, 0, 112), stride=(36, 30)), ease="Quad.Out")
    c.key(W + A + 0.05, pose(rt={"rot": (14, 0, 18), "pos": (0, -0.54, CROUCH - 0.22)}, neck=(-9, 0, -16),
                             rs=(-2, -2, 100), grip=(0, 0, 90), ls=(-66, 0, 114), stride=(36, 30)),
          ease="Cubic.InOut")
    c.key(W + A + R, pose(rt={"rot": (8, 0, 6), "pos": (0, -0.34, CROUCH - 0.12)}, neck=(-4, 0, -6),
                          rs=(-6, -22, 78), grip=(0, 0, 64), ls=(-46, 0, 88), stride=(28, 22)), ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_4: moulinet, then a sweeping cut right -> left
    c = kit.clip("M1_4", duration=W + A + RF)
    c.key(0.00, pose(rt={"rot": (8, 0, 6), "pos": (0, -0.34, CROUCH - 0.12)}, neck=(-4, 0, -6),
                     rs=(-6, -22, 78), grip=(0, 0, 64), ls=(-46, 0, 88), stride=(28, 22)), ease="Sine.Out")
    c.key(0.06, pose(rt={"rot": (0, 0, -16), "pos": (0, -0.1, CROUCH - 0.04)}, neck=(0, 0, 14),
                     rs=(-14, -40, 112), grip=(0, 0, 60), ls=(-40, 0, 76), stride=(18, 20)), ease="Quad.Out")
    # moulinet peak: the blade is whipped up and back over the right shoulder, torso coiled
    c.key(W, pose(rt={"rot": (-2, 0, -26), "pos": (0, 0.06, CROUCH - 0.02)}, neck=(-4, 0, 22),
                  rs=(-16, -50, 128), grip=(0, 0, 62), ls=(-36, 0, 66), stride=(12, 22)), ease="Sine.In")
    # the cut: down and across, a step in behind it (tip yaw ~ +70)
    c.key(W + A, pose(rt={"rot": (16, 0, 40), "pos": (0, -0.38, CROUCH - 0.18)}, neck=(-4, 0, -26),
                      rs=(-6, 50, 80), grip=(0, 0, 80), ls=(-44, 0, 80), stride=(34, 30)), ease="Quart.Out")
    c.key(W + A + 0.10, pose(rt={"rot": (18, 0, 50), "pos": (0, -0.4, CROUCH - 0.2)}, neck=(-4, 0, -34),
                             rs=(2, 64, 68), grip=(0, 0, 56), ls=(-44, 0, 80), stride=(34, 30)), ease="Cubic.InOut")
    c.key(W + A + 0.22, pose(rt={"rot": (12, 0, 34), "pos": (0, -0.24, CROUCH - 0.12)}, neck=(-2, 0, -22),
                             rs=(0, 50, 62), grip=(0, 0, 44), ls=(-38, 0, 70), stride=(28, 24)), ease="Cubic.InOut")
    c.key(W + A + RF, merge(HOLD, STANCE), ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ Critical: Quick Stab, a deep fente with a feint
    c = kit.clip("Critical", duration=CW + CA + CR)
    c.key(0.00, merge(HOLD, STANCE), ease="Sine.Out")
    # feint: the point lifts and circles while the weight settles back
    c.key(0.09, pose(rt={"rot": (3, 0, 4), "pos": (0, 0.02, CROUCH - 0.04)}, neck=(0, 0, -16),
                     rs=(-6, -2, 84), grip=(0, 0, 40), ls=(-40, 0, 70), stride=(16, 20)), ease="Sine.InOut")
    c.key(0.19, pose(rt={"rot": (4, 0, -8), "pos": (0, 0.06, CROUCH - 0.06)}, neck=(0, 0, 4),
                     rs=(-8, -18, 54), grip=(0, 0, 72), ls=(-44, 0, 78), stride=(12, 24)), ease="Sine.InOut")
    # the draw: sword hand back at the hip, point level, off arm high behind, hips loaded
    c.key(CW, pose(rt={"rot": (6, 0, -30), "pos": (0, 0.12, CROUCH - 0.08)}, neck=(0, 0, 26),
                   rs=(-14, -12, 30), grip=(0, 0, 26), ls=(-56, 0, 96), stride=(10, 28)), ease="Quad.In")
    # the stab: full extension, long deep lunge
    c.key(CW + CA, pose(rt={"rot": (14, 0, 18), "pos": (0, -0.62, CROUCH - 0.22)}, neck=(-10, 0, -16),
                        rs=(-2, -4, 98), grip=(0, 0, 90), ls=(-68, 0, 118), stride=(40, 34)), ease="Quad.Out")
    c.key(CW + CA + 0.14, pose(rt={"rot": (16, 0, 20), "pos": (0, -0.66, CROUCH - 0.24)}, neck=(-12, 0, -18),
                               rs=(-2, -2, 100), grip=(0, 0, 90), ls=(-70, 0, 120), stride=(40, 34)),
          ease="Cubic.InOut")
    c.key(CW + CA + CR, merge(HOLD, STANCE), ease="Linear")
    c.marker("WindupEnd", CW).marker("StrikeEnd", CW + CA)

    # ------------------------------------------------------------------ Equip: draw from the left hip, whip, point to guard
    c = kit.clip("Equip", duration=0.46, looped=False)
    c.key(0.00, pose(rt=(6, 0, 16), neck=(8, 0, 10), rs=(26, 0, 20), grip=DRAW_GRIP, ls=(-6, 0, 6)),
          ease="Quad.Out")
    c.key(0.15, pose(rt=(2, 0, -10), neck=(0, 0, 6), rs=(-10, -36, 70), grip=(50, 0, 30), ls=(-18, 0, 20)),
          ease="Quad.InOut")
    # the whip: the point snaps out and overshoots
    c.key(0.29, pose(rt=(3, 0, -4), neck=(0, 0, -6), rs=(-6, -10, 92), grip=(0, 0, 80), ls=(-40, 0, 66)),
          ease="Back.Out")
    c.key(0.46, merge(HOLD, {"RootJoint": root(STANCE_ROOT)}), ease="Linear")

    # ------------------------------------------------------------------ Unequip: point up, sheathe at the left hip
    c = kit.clip("Unequip", duration=0.44, looped=False)
    c.key(0.00, merge(HOLD, {"RootJoint": root(STANCE_ROOT)}), ease="Quad.InOut")
    c.key(0.14, pose(rt=(1, 0, -4), neck=(-2, 0, 0), rs=(-12, -14, 96), grip=(0, 0, 60), ls=(-30, 0, 40)),
          ease="Quad.In")
    c.key(0.31, pose(rt=(6, 0, 16), neck=(8, 0, 10), rs=(26, 0, 20), grip=DRAW_GRIP, ls=(-6, 0, 6)),
          ease="Quad.Out")
    c.key(0.44, pose(rt=(1, 0, 4), neck=(2, 0, 0), rs=(-3, 0, 0), grip=(0, 0, 0), ls=(-3, 0, 0)), ease="Linear")


PREVIEW = {}
