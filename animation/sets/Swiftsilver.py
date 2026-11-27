"""Swiftsilver: curved blade. Flowing arcs, backhand slashes and a lot of spin.

Server timing (attack_timings.json, weapon Speed 1.05):
    M1_1..M1_3  windup 0.158  active 0.105  recovery 0.126    paths: Sweep -60->60, 60->-60, Thrust
    M1_4        windup 0.158  active 0.105  recovery 0.368    path:  Sweep -70->70
    Critical    windup 0.300  active 0.100  recovery 0.300    path:  Thrust ("Quick Stab")
Flow: M1_1 a diagonal downward cut that ends low on the left -> M1_2 a rising backhand from there that
carries the torso round to the right -> M1_3 keeps that spin and unwinds it into a thrust -> M1_4 coils
back to the right and spins a full-body cut across. The torso turn does most of the sweep; blade yaw is
measured with BESTOWED_YAW=1 (see Light.py).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import Light as L  # noqa: E402
from Light import pose, root, merge, CROUCH, STANCE_ROOT  # noqa: E402

SET = "Swiftsilver"
WEAPON = "03_Swiftsilver"
TWO_HANDED = False

W, A, R, RF = 0.158, 0.105, 0.126, 0.368
CW, CA, CR = 0.30, 0.10, 0.30

STANCE = L.STANCE_HIPS
DRAW_GRIP = (70, 0, 65)      # RightGrip with the blade holstered on the left hip

# Loose, low guard: sabre out to the side and a little forward, off arm trailing out wide.
HOLD_ARMS = {
    "Neck": (0, 0, -L.TURN),
    "Right Shoulder": (-12, -14, 38),
    "RightGrip": (0, 0, -4),
    "Left Shoulder": (-34, 0, 12),
}
HOLD_ARMS_B = {      # the blade tip rolls a little, the off hand drifts
    "Neck": (1, 0, -L.TURN),
    "Right Shoulder": (-13, -16, 42),
    "RightGrip": (6, 0, -2),
    "Left Shoulder": (-36, 0, 16),
}
HOLD = dict(HOLD_ARMS, RootJoint=root(STANCE_ROOT))

LOW_LEFT = pose(rt=(4, 0, 26), neck=(0, 0, -18), rs=(4, 40, 52), grip=(30, 0, 46), ls=(-24, 0, 30))
HIGH_RIGHT = pose(rt=(0, 0, -34), neck=(0, 0, 24), rs=(-18, -56, 112), grip=(-14, 0, 58), ls=(-6, 0, -14))


def build(kit):
    # ------------------------------------------------------------------ Hold
    L.hold_clip(kit, HOLD_ARMS, HOLD_ARMS_B, duration=1.8)

    # ------------------------------------------------------------------ M1_1: diagonal downward cut, right -> left
    c = kit.clip("M1_1", duration=W + A + R)
    c.key(0.00, HOLD, ease="Sine.Out")
    c.key(0.08, pose(rt=(0, 0, -12), neck=(0, 0, 10), rs=(-16, -30, 90), grip=(0, 0, 40), ls=(-18, 0, -10)),
          ease="Quad.Out")
    # coiled: blade lifted high over the right shoulder, torso turned and leaning back
    c.key(W, pose(rt=(-5, 0, -26), neck=(-2, 0, 22), rs=(-20, -42, 128), grip=(-4, 0, 52), ls=(-6, 0, -26)),
          ease="Sine.In")
    # the cut: down and across the body, ending low on the left; the wrist rolls through
    c.key(W + A, pose(rt=root((6, 0, 30), dz=0.03), neck=(4, 0, -22), rs=(6, 44, 62), grip=(40, 0, 70), ls=(-30, 0, 34)),
          ease="Quart.Out")
    c.key(W + A + 0.06, pose(rt=root((6, 0, 36), dz=0.04), neck=(4, 0, -26), rs=(8, 54, 54), grip=(60, 0, 62), ls=(-32, 0, 38)),
          ease="Quad.InOut")
    c.key(W + A + R, LOW_LEFT, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_2: rising backhand, left -> right
    c = kit.clip("M1_2", duration=W + A + R)
    c.key(0.00, LOW_LEFT, ease="Sine.Out")
    c.key(0.08, pose(rt=(5, 0, 28), neck=(0, 0, -22), rs=(8, 46, 46), grip=(54, 0, 44), ls=(-26, 0, 34)),
          ease="Quad.Out")
    # coiled: low and far across to the left, blade trailing behind the hand, edge turned
    c.key(W, pose(rt=(5, 0, 30), neck=(2, 0, -24), rs=(14, 50, 36), grip=(64, 0, 30), ls=(-28, 0, 38)),
          ease="Sine.In")
    # the cut: sweeps up and across to the high right, torso and hips already turning for the next hit
    c.key(W + A, pose(rt=(0, 0, -26), neck=(0, 0, 24), rs=(-18, -42, 108), grip=(-10, 0, 62), ls=(-8, 0, -20)),
          ease="Quart.Out")
    c.key(W + A + 0.06, pose(rt=(-2, 0, -38), neck=(0, 0, 30), rs=(-22, -52, 118), grip=(-16, 0, 52), ls=(-6, 0, -30)),
          ease="Quad.InOut")
    c.key(W + A + R, pose(rt=(2, 0, -50), neck=(0, 0, 36), rs=(-12, -40, 70), grip=(0, 0, 40), ls=(-4, 0, -34)),
          ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_3: spinning thrust
    c = kit.clip("M1_3", duration=W + A + R)
    c.key(0.00, pose(rt=(2, 0, -50), neck=(0, 0, 36), rs=(-12, -40, 70), grip=(0, 0, 40), ls=(-4, 0, -34), hips=STANCE),
          ease="Sine.Out")
    # coiled: back to the target, blade tucked under the arm, pointing back-right
    c.key(W, pose(rt={"rot": (6, 0, -66), "pos": (0, 0.08, CROUCH - 0.06)}, neck=(0, 0, 50),
                  rs=(-10, -24, 36), grip=(0, 0, 26), ls=(-30, 0, -50), stride=(12, 26)), ease="Quad.In")
    # unwinds in one fast spin and the arm drives straight out
    c.key(W + A, pose(rt={"rot": (12, 0, 14), "pos": (0, -0.4, CROUCH - 0.12)}, neck=(-6, 0, -14),
                      rs=(-2, -4, 98), grip=(0, 0, 90), ls=(-24, 0, 64), stride=(30, 26)), ease="Quad.Out")
    c.key(W + A + 0.05, pose(rt={"rot": (13, 0, 20), "pos": (0, -0.44, CROUCH - 0.14)}, neck=(-7, 0, -18),
                             rs=(-2, -2, 100), grip=(0, 0, 90), ls=(-26, 0, 66), stride=(30, 26)),
          ease="Cubic.InOut")
    c.key(W + A + R, pose(rt={"rot": (10, 0, 8), "pos": (0, -0.3, CROUCH - 0.1)}, neck=(-4, 0, -8),
                          rs=(-8, -30, 76), grip=(0, 0, 60), ls=(-30, 0, 50), stride=(26, 22)), ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_4: full-body spinning cut, right -> left
    c = kit.clip("M1_4", duration=W + A + RF)
    c.key(0.00, pose(rt={"rot": (10, 0, 8), "pos": (0, -0.3, CROUCH - 0.1)}, neck=(-4, 0, -8),
                     rs=(-8, -30, 76), grip=(0, 0, 60), ls=(-30, 0, 50), stride=(26, 22)), ease="Sine.Out")
    c.key(0.08, pose(rt={"rot": (6, 0, -34), "pos": (0, 0.06, CROUCH - 0.08)}, neck=(0, 0, 24),
                     rs=(-20, -56, 92), grip=(10, 0, 70), ls=(-20, 0, -30), stride=(16, 24)), ease="Quad.Out")
    # wound up to the right, low, blade swung out wide behind the back
    c.key(W, pose(rt={"rot": (8, 0, -46), "pos": (0, 0.12, CROUCH - 0.14)}, neck=(0, 0, 40),
                  rs=(-26, -48, 90), grip=(16, 0, 78), ls=(-12, 0, -40), stride=(12, 30)), ease="Sine.In")
    # the spin: a flat cut all the way across (tip yaw ~ +70), body turned left and stepping in
    c.key(W + A, pose(rt={"rot": (14, 0, 46), "pos": (0, -0.34, CROUCH - 0.2)}, neck=(-4, 0, -34),
                      rs=(-4, 42, 84), grip=(0, 0, 76), ls=(-30, 0, 20), stride=(34, 30)), ease="Quart.Out")
    # keeps spinning past the target, blade trailing, then unwinds
    c.key(W + A + 0.12, pose(rt={"rot": (16, 0, 78), "pos": (0, -0.4, CROUCH - 0.22)}, neck=(-4, 0, -50),
                             rs=(2, 66, 74), grip=(0, 0, 58), ls=(-36, 0, 30), stride=(34, 30)), ease="Cubic.InOut")
    c.key(W + A + 0.26, pose(rt={"rot": (10, 0, 40), "pos": (0, -0.2, CROUCH - 0.1)}, neck=(-2, 0, -24),
                             rs=(-4, 30, 56), grip=(10, 0, 20), ls=(-30, 0, 20), stride=(28, 24)), ease="Cubic.InOut")
    c.key(W + A + RF, merge(HOLD, STANCE), ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ Critical: Quick Stab, a whirl into a spiral lunge
    c = kit.clip("Critical", duration=CW + CA + CR)
    c.key(0.00, merge(HOLD, STANCE), ease="Sine.Out")
    # flourish: the blade whirls up over the head...
    c.key(0.09, pose(rt={"rot": (-2, 0, -14), "pos": (0, 0.02, CROUCH - 0.04)}, neck=(0, 0, 12),
                     rs=(-14, -28, 150), grip=(0, 0, 30), ls=(-20, 0, -10), stride=(16, 20)), ease="Sine.InOut")
    # ...and round behind the back as the body winds up to the right
    c.key(0.20, pose(rt={"rot": (4, 0, -52), "pos": (0, 0.1, CROUCH - 0.08)}, neck=(0, 0, 36),
                     rs=(-18, -50, 96), grip=(10, 0, 72), ls=(-14, 0, -34), stride=(12, 26)), ease="Sine.InOut")
    # the draw: crouched, back half to the target, blade tucked for the stab
    c.key(CW, pose(rt={"rot": (8, 0, -74), "pos": (0, 0.14, CROUCH - 0.1)}, neck=(0, 0, 48),
                   rs=(-12, -22, 30), grip=(0, 0, 22), ls=(-26, 0, -52), stride=(10, 28)), ease="Quad.In")
    # spiral lunge: the whole body unwinds into a straight thrust
    c.key(CW + CA, pose(rt={"rot": (16, 0, 18), "pos": (0, -0.62, CROUCH - 0.22)}, neck=(-10, 0, -18),
                        rs=(-2, -4, 98), grip=(0, 0, 90), ls=(-34, 0, 72), stride=(40, 34)), ease="Quad.Out")
    c.key(CW + CA + 0.14, pose(rt={"rot": (18, 0, 24), "pos": (0, -0.66, CROUCH - 0.24)}, neck=(-12, 0, -22),
                               rs=(-2, -2, 100), grip=(0, 0, 90), ls=(-36, 0, 74), stride=(40, 34)),
          ease="Cubic.InOut")
    c.key(CW + CA + CR, merge(HOLD, STANCE), ease="Linear")
    c.marker("WindupEnd", CW).marker("StrikeEnd", CW + CA)

    # ------------------------------------------------------------------ Equip: draw from the left hip with a twirl
    c = kit.clip("Equip", duration=0.5, looped=False)
    c.key(0.00, pose(rt=(6, 0, 16), neck=(8, 0, 10), rs=(26, 0, 20), grip=DRAW_GRIP, ls=(-6, 0, 6)),
          ease="Quad.Out")
    # sweeps the blade out and up, rolling the wrist over
    c.key(0.16, pose(rt=(2, 0, -14), neck=(0, 0, 8), rs=(-12, -34, 100), grip=(150, 0, 40), ls=(-20, 0, -6)),
          ease="Quad.InOut")
    c.key(0.32, pose(rt=(2, 0, -6), neck=(0, 0, -2), rs=(-14, -22, 64), grip=(-20, 0, 6), ls=(-34, 0, 20)),
          ease="Back.Out")
    c.key(0.50, merge(HOLD, {"RootJoint": root(STANCE_ROOT)}), ease="Linear")

    # ------------------------------------------------------------------ Unequip: a flourish, then sheathe at the left hip
    c = kit.clip("Unequip", duration=0.48, looped=False)
    c.key(0.00, merge(HOLD, {"RootJoint": root(STANCE_ROOT)}), ease="Quad.InOut")
    c.key(0.15, pose(rt=(1, 0, -10), neck=(0, 0, 6), rs=(-12, -30, 100), grip=(120, 0, 36), ls=(-24, 0, -4)),
          ease="Quad.In")
    c.key(0.33, pose(rt=(6, 0, 16), neck=(8, 0, 10), rs=(26, 0, 20), grip=DRAW_GRIP, ls=(-6, 0, 6)),
          ease="Quad.Out")
    c.key(0.48, pose(rt=(1, 0, 4), neck=(2, 0, 0), rs=(-3, 0, 0), grip=(0, 0, 0), ls=(-3, 0, 0)), ease="Linear")


PREVIEW = {}
