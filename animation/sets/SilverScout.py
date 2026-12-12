# Source of the Light class attacks, not a set of its own: build Light (make_set.py -- Light), which adopts
# these clips. Building this file directly would add a per-weapon folder that overrides the class set.
"""SilverScout: classic dagger. Quick, tight slashes at chest height, a stabbing third hit, a lunging finisher.

Server timing (attack_timings.json, weapon Speed 1.0):
    M1_1..M1_3  windup 0.15  active 0.10  recovery 0.12     paths: Sweep -60->60, 60->-60, Thrust
    M1_4        windup 0.15  active 0.10  recovery 0.35     path:  Sweep -70->70
    Critical    windup 0.30  active 0.10  recovery 0.30     path:  Thrust ("Quick Stab")
Blade yaw is about  RootJoint Z + Right Shoulder Y  (arm horizontal): the windup ends near -75 / +72 and
the cut ends near +62 / -62, so the blade sweeps the server's +-60 arc during the strike segment.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import Light as L  # noqa: E402
from Light import pose, root, hips, merge, CROUCH, LEAN  # noqa: E402,F401

SET = "SilverScout"
WEAPON = "01_Silver_Scout"
TWO_HANDED = False

W, A, R, RF = 0.15, 0.10, 0.12, 0.35
CW, CA, CR = 0.30, 0.10, 0.30
DRAW_GRIP = (70, 0, 65)     # RightGrip with the dagger holstered on the left hip

HOLD = L.HOLD
STANCE = L.STANCE_HIPS

# Where each cut leaves the dagger (and where the next one starts).
LOW_LEFT = pose(rt=(4, 0, 26), neck=(0, 0, -18), rs=(4, 38, 56), grip=(0, 0, 32), ls=(-10, 0, 10))
RIGHT_CHAMBER = pose(rt=(3, 0, -14), neck=(0, 0, 10), rs=(-8, -30, 60), grip=(0, 0, 30), ls=(-14, 0, -10))
FINISH_START = pose(rt=(6, 0, -6), neck=(0, 0, 4), rs=(-6, -18, 66), grip=(0, 0, 44), ls=(-12, 0, -16))


def build(kit):
    # ------------------------------------------------------------------ Hold
    L.hold_clip(kit)

    # ------------------------------------------------------------------ M1_1: forehand, right -> left, chest height
    c = kit.clip("M1_1", duration=W + A + R)
    c.key(0.00, HOLD, ease="Sine.Out")
    c.key(0.07, pose(rt=(2, 0, -6), neck=(0, 0, 6), rs=(-8, -30, 66), grip=(0, 0, 44), ls=(-8, 0, -28)),
          ease="Quad.Out")
    # coiled: torso turned right, dagger cocked back beside the right shoulder, off arm swings in
    c.key(W, pose(rt=(2, 0, -22), neck=(0, 0, 18), rs=(-12, -46, 86), grip=(8, 0, 60), ls=(14, 0, -34)),
          ease="Sine.In")
    # the cut: torso unwinds, the blade whips flat across the front (tip yaw ~ +60)
    c.key(W + A, pose(rt=(5, 0, 28), neck=(0, 0, -18), rs=(-2, 50, 84), grip=(0, 0, 72), ls=(-16, 0, 20)),
          ease="Quart.Out")
    c.key(W + A + 0.05, pose(rt=(6, 0, 32), neck=(0, 0, -22), rs=(2, 58, 76), grip=(0, 0, 58), ls=(-16, 0, 20)),
          ease="Quad.InOut")
    c.key(W + A + R, LOW_LEFT, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_2: backhand, left -> right, rising
    c = kit.clip("M1_2", duration=W + A + R)
    c.key(0.00, LOW_LEFT, ease="Sine.Out")
    c.key(0.07, pose(rt=(2, 0, 28), neck=(0, 0, -20), rs=(0, 52, 72), grip=(20, 0, 52), ls=(-10, 0, 8)),
          ease="Quad.Out")
    # coiled: dagger drawn across to the left, edge turned out for the backhand
    c.key(W, pose(rt=(2, 0, 28), neck=(0, 0, -22), rs=(4, 40, 86), grip=(44, 0, 58), ls=(-18, 0, 14)),
          ease="Sine.In")
    c.key(W + A, pose(rt=(6, 0, -20), neck=(0, 0, 16), rs=(-14, -40, 90), grip=(8, 0, 70), ls=(14, 0, -30)),
          ease="Quart.Out")
    c.key(W + A + 0.05, pose(rt=(6, 0, -26), neck=(0, 0, 20), rs=(-18, -50, 84), grip=(0, 0, 56), ls=(14, 0, -30)),
          ease="Quad.InOut")
    c.key(W + A + R, RIGHT_CHAMBER, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_3: quick stab straight ahead
    c = kit.clip("M1_3", duration=W + A + R)
    c.key(0.00, RIGHT_CHAMBER, ease="Sine.Out")
    c.key(0.07, pose(rt=(3, 0, -22), neck=(0, 0, 16), rs=(-12, -16, 26), grip=(0, 0, 20), ls=(-8, 0, -44)),
          ease="Quad.Out")
    # chambered: dagger pulled back to the hip, level, off hand pointing at the target
    c.key(W, pose(rt={"rot": (3, 0, -28), "pos": (0, 0.06, CROUCH)}, neck=(0, 0, 22),
                  rs=(-14, -14, 12), grip=(0, 0, 8), ls=(-8, -6, -62)), ease="Quad.In")
    # thrust: shoulders square up, arm and blade in one line
    c.key(W + A, pose(rt={"rot": (6, 0, 16), "pos": (0, -0.22, CROUCH)}, neck=(-6, 0, -14),
                      rs=(-2, -4, 98), grip=(0, 0, 90), ls=(-6, 0, 30)), ease="Quad.Out")
    c.key(W + A + 0.05, pose(rt={"rot": (7, 0, 18), "pos": (0, -0.26, CROUCH)}, neck=(-7, 0, -16),
                             rs=(-2, -2, 100), grip=(0, 0, 90), ls=(-6, 0, 32)), ease="Cubic.InOut")
    c.key(W + A + R, FINISH_START, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_4: lunging finisher, big slash right -> left
    c = kit.clip("M1_4", duration=W + A + RF)
    c.key(0.00, merge(FINISH_START, STANCE), ease="Sine.Out")
    c.key(0.07, pose(rt={"rot": (4, 0, -20), "pos": (0, 0.04, CROUCH - 0.02)}, neck=(0, 0, 12),
                     rs=(-10, -40, 78), grip=(6, 0, 52), ls=(6, 0, -30), stride=(18, 14)), ease="Quad.Out")
    # coiled low: torso turned right, dagger drawn far back, off arm across
    c.key(W, pose(rt={"rot": (6, 0, -30), "pos": (0, 0.08, CROUCH - 0.04)}, neck=(0, 0, 26),
                  rs=(-14, -38, 88), grip=(14, 0, 62), ls=(18, 0, -44), stride=(16, 22)), ease="Sine.In")
    # step in and cut: tip yaw ~ +70, whole body behind it
    c.key(W + A, pose(rt={"rot": (16, 0, 42), "pos": (0, -0.34, CROUCH - 0.18)}, neck=(-4, 0, -28),
                      rs=(-4, 46, 84), grip=(0, 0, 76), ls=(-18, 0, 24), stride=(34, 30)), ease="Quart.Out")
    c.key(W + A + 0.10, pose(rt={"rot": (18, 0, 52), "pos": (0, -0.38, CROUCH - 0.20)}, neck=(-4, 0, -34),
                             rs=(4, 58, 70), grip=(0, 0, 50), ls=(-18, 0, 24), stride=(34, 30)), ease="Cubic.InOut")
    c.key(W + A + 0.22, pose(rt={"rot": (14, 0, 36), "pos": (0, -0.30, CROUCH - 0.14)}, neck=(-2, 0, -24),
                             rs=(2, 50, 64), grip=(0, 0, 40), ls=(-14, 0, 14), stride=(30, 26)), ease="Cubic.InOut")
    c.key(W + A + RF, merge(HOLD, {"RootJoint": root(L.STANCE_ROOT)}, STANCE), ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ Critical: Quick Stab, a darting lunge
    c = kit.clip("Critical", duration=CW + CA + CR)
    c.key(0.00, merge(HOLD, {"RootJoint": root(L.STANCE_ROOT)}, STANCE), ease="Sine.Out")
    # drop low and draw back: weight on the back leg, dagger to the hip, off hand points at the target
    c.key(0.14, pose(rt={"rot": (6, 0, -20), "pos": (0, 0.06, CROUCH - 0.04)}, neck=(0, 0, 16),
                     rs=(-12, -12, 22), grip=(0, 0, 14), ls=(-6, -6, -50), stride=(14, 22)),
          ease="Sine.InOut")
    c.key(CW, pose(rt={"rot": (8, 0, -34), "pos": (0, 0.12, CROUCH - 0.06)}, neck=(0, 0, 28),
                   rs=(-16, -14, 8), grip=(0, 0, 4), ls=(-8, -8, -70), stride=(10, 26)),
          ease="Cubic.In")
    # the stab: explosive lunge, arm and blade level and straight
    c.key(CW + CA, pose(rt={"rot": (14, 0, 18), "pos": (0, -0.5, CROUCH - 0.2)}, neck=(-10, 0, -16),
                        rs=(-2, -4, 98), grip=(0, 0, 90), ls=(-10, 0, 44), stride=(36, 30)), ease="Quad.Out")
    c.key(CW + CA + 0.12, pose(rt={"rot": (16, 0, 20), "pos": (0, -0.54, CROUCH - 0.22)}, neck=(-12, 0, -18),
                               rs=(-2, -2, 100), grip=(0, 0, 90), ls=(-10, 0, 46), stride=(36, 30)),
          ease="Cubic.InOut")
    c.key(CW + CA + CR, merge(HOLD, {"RootJoint": root(L.STANCE_ROOT)}, STANCE), ease="Linear")
    c.marker("WindupEnd", CW).marker("StrikeEnd", CW + CA)

    # ------------------------------------------------------------------ Equip: draw from the left hip, flick, settle
    c = kit.clip("Equip", duration=0.45, looped=False)
    c.key(0.00, pose(rt=(6, 0, 16), neck=(8, 0, 10), rs=(26, 0, 20), grip=DRAW_GRIP, ls=(-6, 0, 6)),
          ease="Quad.Out")
    c.key(0.14, pose(rt=(2, 0, -8), neck=(0, 0, 4), rs=(-10, -30, 78), grip=(60, 0, 20), ls=(-6, 0, -10)),
          ease="Quad.InOut")
    c.key(0.27, pose(rt=(1, 0, -2), neck=(-2, 0, 0), rs=(-12, -18, 100), grip=(0, 0, -6), ls=(-14, 0, -22)),
          ease="Back.Out")
    c.key(0.45, merge(HOLD, {"RootJoint": root(L.STANCE_ROOT)}), ease="Linear")

    # ------------------------------------------------------------------ Unequip: reverse, sheathe at the left hip
    c = kit.clip("Unequip", duration=0.42, looped=False)
    c.key(0.00, merge(HOLD, {"RootJoint": root(L.STANCE_ROOT)}), ease="Quad.InOut")
    c.key(0.13, pose(rt=(1, 0, -4), neck=(-2, 0, 0), rs=(-12, -14, 100), grip=(0, 0, -6), ls=(-12, 0, -18)),
          ease="Quad.In")
    c.key(0.30, pose(rt=(6, 0, 16), neck=(8, 0, 10), rs=(26, 0, 20), grip=DRAW_GRIP, ls=(-6, 0, 6)),
          ease="Quad.Out")
    c.key(0.42, pose(rt=(1, 0, 4), neck=(2, 0, 0), rs=(-3, 0, 0), grip=(0, 0, 0), ls=(-3, 0, 0)), ease="Linear")


PREVIEW = {}


# ---------------------------------------------------------------------- reference style (Motion Reference revised)
# Hold and the M1 chain come from the revised motion reference (animation/refstyle.py, "Dagger" table),
# retimed onto this weapon's server phases. The reference dagger as authored.
import refstyle  # noqa: E402

STYLE = {}
_build_authored = build


def build(kit):
    _build_authored(kit)
    refstyle.restyle(kit, "Dagger", [(W, A, R)] * 3 + [(W, A, RF)], STYLE)
