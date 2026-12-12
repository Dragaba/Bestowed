# Source of the Medium class attacks, not a set of its own: build Medium (make_set.py -- Medium), which adopts
# these clips. Building this file directly would add a per-weapon folder that overrides the class set.
"""RecruitMedium: the reference weapon set (one-handed medium sword).

Copy this file's structure for other sets. Server timing for this weapon (attack_timings.json):
    M1_1..M1_3  windup 0.22  active 0.12  recovery 0.15      paths: Sweep -70->70, 70->-70, -70->70
    M1_4        windup 0.22  active 0.12  recovery 0.45      path:  Vertical 80->-20 (overhead)
    Critical    windup 0.50  active 0.15  recovery 0.40      path:  Thrust ("Piercing Thrust")
so every attack clip is authored with WindupEnd / StrikeEnd at those times (stretch x1.0).

Style rules used here (see AUTHORING.md):
  * every attack starts from HOLD (or from where the previous combo hit ends) and gets a visible
    anticipation (pull back, torso coils) that peaks at WindupEnd,
  * the strike (WindupEnd -> StrikeEnd) is short and accelerates (".In" eases),
  * a follow-through overshoots past StrikeEnd and decelerates (".Out" eases),
  * the end pose of M1_n is close to the start of M1_n+1's windup so the combo flows,
  * attacks key the upper body (RootJoint, Neck, arms, RightGrip); the walking legs stay (pelvis
    lock). Only the finisher and the critical key the hips for a lunge.
"""

import refstyle

SET = "RecruitMedium"
WEAPON = "04_Recruit_Medium"
TWO_HANDED = False

# Hitbox timing for this weapon (seconds).
W, A, R, R_FINAL = 0.22, 0.12, 0.15, 0.45
CW, CA, CR = 0.50, 0.15, 0.40
PASS1 = 0.280   # M1_1 / M1_2 passing key: the cut crosses the front mid-active

# Stance while the sword is out. Blade pitch = Right Shoulder Z - RightGrip Z (here ~46 deg up).
HOLD = {
    "RootJoint": (2, 0, 10),          # turned a little left: sword shoulder forward
    "Neck": (0, 0, -10),              # eyes stay on the target
    "Right Shoulder": (-6, 0, 28),    # sword arm forward and slightly out
    "RightGrip": (0, 0, -18),         # blade tipped up
    "Left Shoulder": (-8, 0, -16),    # off hand a little forward
}
UPPER = ("RootJoint", "Neck", "Right Shoulder", "RightGrip", "Left Shoulder")


def pose(root=(0, 0, 0), neck=(0, 0, 0), rs=(0, 0, 0), grip=(0, 0, 0), ls=(0, 0, 0)):
    return {"RootJoint": root, "Neck": neck, "Right Shoulder": rs, "RightGrip": grip, "Left Shoulder": ls}


# Ready pose a slash ends in, and where the next one starts from.
LOW_LEFT = pose(root=(4, 0, 24), neck=(0, 0, -20), rs=(4, 40, 50), grip=(0, 0, 30), ls=(-10, 0, 12))
HIGH_RIGHT = pose(root=(-2, 0, -22), neck=(0, 0, 18), rs=(-30, -10, 100), grip=(0, 0, 15), ls=(-6, 0, -28))


def build(kit):
    # ------------------------------------------------------------------ Hold (looped breathing)
    c = kit.clip("Hold", duration=2.0, looped=True)
    c.key(0.0, HOLD, ease="Sine.InOut")
    c.key(1.0, kit.merge(HOLD, {
        "RootJoint": (3, 0, 10),
        "Right Shoulder": (-6, 0, 31),
        "RightGrip": (0, 0, -20),
        "Left Shoulder": (-9, 0, -18),
    }), ease="Sine.InOut")

    # ------------------------------------------------------------------ M1_1: forehand, right -> left
    c = kit.clip("M1_1", duration=W + A + R)
    c.key(0.00, HOLD, ease="Sine.Out")
    c.key(0.10, pose(root=(0, 0, -20), neck=(0, 0, 14), rs=(-12, -45, 70), grip=(0, 0, 40), ls=(-4, 0, -30)),
          ease="Quad.Out")
    # coiled: torso turned right, sword drawn back past the right shoulder
    c.key(W, pose(root=(-3, 0, -36), neck=(0, 0, 26), rs=(-8, -66, 88), grip=(0, 0, 62), ls=(18, 0, -42)),
          ease="Quad.In")
    # passing pose (~0.28 s): hand in front of the sternum, point forward; wrist trails and finishes the sweep
    c.key(PASS1, pose(root=(2, 0, -4), neck=(0, 0, 4), rs=(-4, -8, 86), grip=(0, 0, 58), ls=(2, 0, -10)),
          ease="Quad.Out")
    # the cut: torso unwinds, the blade sweeps flat across the front
    c.key(W + A, pose(root=(6, 0, 34), neck=(0, 0, -22), rs=(0, 52, 84), grip=(0, 0, 72), ls=(-14, 0, 24)),
          ease="Quart.Out")
    c.key(W + A + 0.07, pose(root=(7, 0, 40), neck=(0, 0, -26), rs=(4, 74, 70), grip=(0, 0, 55), ls=(-14, 0, 22)),
          ease="Quad.InOut")
    c.key(W + A + R, LOW_LEFT, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_2: backhand, left -> right
    c = kit.clip("M1_2", duration=W + A + R)
    c.key(0.00, LOW_LEFT, ease="Sine.Out")
    c.key(0.10, pose(root=(0, 0, 30), neck=(0, 0, -22), rs=(-2, 60, 80), grip=(30, 0, 55), ls=(-10, 0, 10)),
          ease="Quad.Out")
    # coiled: sword cocked across the chest to the left, blade pointing back-left
    c.key(W, pose(root=(-4, 0, 40), neck=(0, 0, -28), rs=(4, 66, 92), grip=(55, 0, 60), ls=(-20, 0, 18)),
          ease="Quad.In")
    # passing pose (~0.28 s): backhand crosses the front, point forward
    c.key(PASS1, pose(root=(2, 0, 4), neck=(0, 0, -4), rs=(-4, 8, 86), grip=(30, 0, 62), ls=(-4, 0, 8)),
          ease="Quad.Out")
    c.key(W + A, pose(root=(6, 0, -32), neck=(0, 0, 22), rs=(-12, -50, 86), grip=(10, 0, 72), ls=(14, 0, -30)),
          ease="Quart.Out")
    # the late wrist lift now starts here: shoulder already lifting, wrist rotation trails
    c.key(W + A + 0.07, pose(root=(6, 0, -38), neck=(0, 0, 26), rs=(-26, -52, 94), grip=(0, 0, 40), ls=(14, 0, -30)),
          ease="Quad.InOut")
    c.key(W + A + R, HIGH_RIGHT, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_3: rising-high diagonal, right -> left
    c = kit.clip("M1_3", duration=W + A + R)
    c.key(0.00, HIGH_RIGHT, ease="Sine.Out")
    c.key(0.10, pose(root=(-6, 0, -28), neck=(-4, 0, 22), rs=(-36, 0, 110), grip=(-35, 0, 6), ls=(10, 0, -40)),
          ease="Quad.Out")
    # coiled: blade high over the right shoulder, leaning back
    c.key(W, pose(root=(-10, 0, -34), neck=(-6, 0, 26), rs=(-42, 0, 128), grip=(-50, 0, 0), ls=(16, 0, -48)),
          ease="Quad.In")
    # diagonal cut down across to the left hip
    c.key(W + A, pose(root=(1, 0, 32), neck=(6, 0, -24), rs=(8, 58, 50), grip=(0, 0, 62), ls=(-16, 0, 30)),
          ease="Quart.Out")
    c.key(W + A + 0.07, pose(root=(3, 0, 36), neck=(8, 0, -26), rs=(12, 66, 36), grip=(0, 0, 48), ls=(-16, 0, 30)),
          ease="Quad.InOut")
    c.key(W + A + R, pose(root=(8, 0, 20), neck=(2, 0, -14), rs=(6, 40, 44), grip=(0, 0, 30), ls=(-12, 0, 10)),
          ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_4: overhead finisher with a lunge
    c = kit.clip("M1_4", duration=W + A + R_FINAL)
    stance = {"Right Hip": (0, 0, 0), "Left Hip": (0, 0, 0)}
    # right leg forward, left leg back; +24 / -24 cancels the torso lean (RootJoint X 24) so the
    # legs end up about 30 deg apart in the world
    lunge = {"Right Hip": (0, 0, 54), "Left Hip": (0, 0, 2)}
    # leaning back in the windup: legs rotated back the same amount so they stay vertical
    coil = {"Right Hip": (0, 0, -12), "Left Hip": (0, 0, 12)}
    c.key(0.00, kit.merge(pose(root=(8, 0, 20), neck=(2, 0, -14), rs=(6, 40, 44), grip=(0, 0, 30), ls=(-12, 0, 10)),
                          stance), ease="Sine.Out")
    c.key(0.12, kit.merge(pose(root={"rot": (-8, 0, -6), "pos": (0, 0, 0.05)}, neck=(-8, 0, 4),
                               rs=(6, 0, 150), grip=(0, 0, -5), ls=(16, 0, -130)), coil), ease="Quad.Out")
    # coiled: sword raised high behind the head, both arms up, leaning back
    c.key(W, kit.merge(pose(root={"rot": (-14, 0, -8), "pos": (0, 0, 0.08)}, neck=(-12, 0, 6),
                            rs=(8, 0, 172), grip=(0, 0, -12), ls=(22, 0, -150)), coil), ease="Quad.In")
    # chop: step in, fold forward, blade comes down in front
    c.key(W + A, kit.merge(pose(root={"rot": (24, 0, 4), "pos": (0, -0.25, -0.1)}, neck=(-14, 0, 0),
                                rs=(4, 0, 66), grip=(0, 0, 60), ls=(10, 0, -30)), lunge), ease="Quart.Out")
    # short impact accent, then the chest starts back over the support leg (~0.47 s) while the point stays low
    c.key(W + A + 0.1, kit.merge(pose(root={"rot": (27, 0, 4), "pos": (0, -0.27, -0.1)}, neck=(-16, 0, 0),
                                      rs=(2, 0, 58), grip=(0, 0, 58), ls=(8, 0, -24)), lunge), ease="Cubic.InOut")
    # recovery (~0.51 s, neck first rises near f29): torso and head start back over the support leg while a partial
    # shoulder/grip pose cancels the chest lift, so the point stays low (off hand keeps its accent pose)
    c.key(0.51, {"RootJoint": {"rot": (19, 0, 4), "pos": (0, -0.19, -0.045)}, "Neck": (-10.5, 0, 0),
                 "Right Shoulder": (2, 0, 50), "RightGrip": (0, 0, 58), "Right Hip": (0, 0, 47), "Left Hip": (0, 0, -5)},
          ease="Cubic.InOut")
    # partial release (~0.535 s): arm angle backs off the counter, so the point climbs 2-3 frames after the neck
    c.key(0.535, {"Right Shoulder": (2, 0, 48), "RightGrip": (0, 0, 56)}, ease="Cubic.InOut")
    # 0.59 s: chest clearly higher and rolled back, sword arm and point still low (wrist trails the rise);
    # hips follow the lean so the legs keep their world angle
    c.key(W + A + 0.25, kit.merge(pose(root={"rot": (10, 0, 4), "pos": (0, -0.1, 0.03)}, neck=(-4, 0, 0),
                                       rs=(2, 0, 32), grip=(0, 0, 36), ls=(8, 0, -24)),
                                  {"Right Hip": (0, 0, 40), "Left Hip": (0, 0, -12)}), ease="Cubic.InOut")
    c.key(W + A + R_FINAL, kit.merge({k: v for k, v in HOLD.items()},
                                     {"RootJoint": {"rot": HOLD["RootJoint"], "pos": (0, 0, 0)}}, stance), ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ Critical: Piercing Thrust
    c = kit.clip("Critical", duration=CW + CA + CR)
    stance = {"Right Hip": (0, 0, 0), "Left Hip": (0, 0, 0)}
    c.key(0.00, kit.merge(HOLD, {"RootJoint": {"rot": HOLD["RootJoint"], "pos": (0, 0, 0)}}, stance), ease="Sine.Out")
    # chamber: sword drawn back low at the hip, blade level and aimed down the thrust lane (counter-yaw in the
    # shoulder cancels the torso coil), off hand points at the target
    c.key(0.22, kit.merge(pose(root={"rot": (-2, 0, -32), "pos": (0, 0.1, 0.04)}, neck=(0, 0, 28),
                               rs=(-14, 40, -18), grip=(0, 0, -6), ls=(-6, -10, -78)),
                          {"Right Hip": (0, 0, -8), "Left Hip": (0, 0, -14)}), ease="Sine.InOut")
    c.key(CW, kit.merge(pose(root={"rot": (-4, 0, -40), "pos": (0, 0.16, 0.06)}, neck=(-2, 0, 34),
                             rs=(-18, 52, -26), grip=(0, 0, -10), ls=(-6, -14, -86)),
                        {"Right Hip": (0, 0, -10), "Left Hip": (0, 0, -18)}), ease="Quad.In")
    # passing pose (f34): torso already unwinding, hand travelling forward. Placed ~60% of the old passing
    # pose's distance from W, and eased Linear into contact, so the drive keeps its speed through f34-35
    # (a ".In" ease here restarted the hand from rest and read as two pushes).
    c.key(0.567, kit.merge(pose(root={"rot": (0, 0, -29), "pos": (0, 0.1, 0.04)}, neck=(-3, 0, 23),
                                rs=(-14, 41, 10), grip=(0, 0, 16), ls=(-6, -12, -70)),
                           {"Right Hip": (0, 0, 0), "Left Hip": (0, 0, -13)}), ease="Linear")
    # drive (f37): the turn channels (root/neck Z, shoulder Y) sit on their straight line (60%) so the point
    # stays in the lane; the extension channels are only ~40% of the way to contact, so f37-39 are the fastest
    # frames and the accent lands on contact
    c.key(0.617, kit.merge(pose(root={"rot": (6, 0, 2), "pos": (0.08, -0.12, 0.02)}, neck=(-7, 0, -2),
                                rs=(-8, 7, 43), grip=(0, 0, 46), ls=(-8, -5, -26)),
                           {"Right Hip": (0, 0, 18), "Left Hip": (0, 0, -2)}), ease="Linear")
    # thrust: lunge forward, arm and blade in one straight line along the lane
    c.key(CW + CA, kit.merge(pose(root={"rot": (16, 0, 22), "pos": (0.2, -0.45, 0.0)}, neck=(-12, 0, -18),
                                  rs=(0, -16, 92), grip=(0, 0, 90), ls=(-10, 0, 40)),
                             {"Right Hip": (0, 0, 46), "Left Hip": (0, 0, 14)}), ease="Quad.Out")
    # partial hand-back (f45): the hand draws toward the chest while RootJoint still leans into the lunge (no repeat of f39)
    c.key(CW + CA + 0.10, {"Right Shoulder": (0, -10, 66), "RightGrip": (0, 0, 58), "Left Shoulder": (-10, 0, 42)},
          ease="Cubic.InOut")
    c.key(CW + CA + 0.15, {"RootJoint": {"rot": (18, 0, 24), "pos": (0.2, -0.5, 0.0)}, "Neck": (-13, 0, -20),
                           "Right Hip": (0, 0, 46), "Left Hip": (0, 0, 14)}, ease="Cubic.InOut")
    # recovery: keep the hips up while the legs come back under the body (stops the front foot sinking)
    c.key(0.90, {"RootJoint": {"rot": (10, 0, 17), "pos": (0.1, -0.25, 0.07)}}, ease="Cubic.InOut")
    c.key(CW + CA + CR, kit.merge(HOLD, {"RootJoint": {"rot": HOLD["RootJoint"], "pos": (0, 0, 0)}}, stance),
          ease="Linear")
    c.marker("WindupEnd", CW).marker("StrikeEnd", CW + CA)

    # ------------------------------------------------------------------ Block (held guard, looped)
    c = kit.clip("Block", duration=1.6, looped=True)
    guard = pose(root=(8, 0, 12), neck=(4, 0, -10), rs=(-4, 34, 96), grip=(88, 0, 4), ls=(16, -24, -82))
    c.key(0.0, guard, ease="Sine.InOut")
    c.key(0.8, kit.merge(guard, {"RootJoint": (9, 0, 12), "Right Shoulder": (-4, 34, 98)}), ease="Sine.InOut")

    # ------------------------------------------------------------------ Equip: draw from the left hip
    c = kit.clip("Equip", duration=0.55, looped=False)
    c.key(0.00, pose(root=(6, 0, 16), neck=(8, 0, 10), rs=(26, 0, 20), grip=(120, 0, 30), ls=(-6, 0, 6)),
          ease="Quad.Out")
    c.key(0.18, pose(root=(2, 0, -8), neck=(0, 0, 4), rs=(-10, -30, 78), grip=(60, 0, 20), ls=(-6, 0, -10)),
          ease="Quad.InOut")
    c.key(0.34, pose(root=(0, 0, -4), neck=(-4, 0, 0), rs=(-12, -16, 120), grip=(0, 0, -10), ls=(-8, 0, -14)),
          ease="Back.Out")
    c.key(0.55, HOLD, ease="Linear")

    # ------------------------------------------------------------------ Unequip: sheathe at the left hip
    c = kit.clip("Unequip", duration=0.5, looped=False)
    c.key(0.00, HOLD, ease="Quad.InOut")
    c.key(0.16, pose(root=(0, 0, -6), neck=(-4, 0, 0), rs=(-12, -10, 115), grip=(0, 0, -10), ls=(-8, 0, -10)),
          ease="Quad.In")
    c.key(0.34, pose(root=(6, 0, 16), neck=(8, 0, 10), rs=(26, 0, 20), grip=(120, 0, 30), ls=(-6, 0, 6)),
          ease="Quad.Out")
    c.key(0.50, pose(root=(1, 0, 4), neck=(2, 0, 0), rs=(-3, 0, 0), grip=(0, 0, 0), ls=(-3, 0, 0)), ease="Linear")

    # ------------------------------------------------------------------ Walk (weapon out): legs + torso only
    # Hold covers the arms, so this only keys the legs and the torso bob.
    c = kit.clip("Walk", duration=0.72, looped=True)
    for t, s in ((0.0, 1), (0.36, -1)):
        c.key(t, {
            "Right Hip": (-2, 0, 28 * s), "Left Hip": (-2, 0, 28 * s),
            "RootJoint": {"rot": (3, 0, 10 - 2 * s), "pos": (0, 0, -0.05)},
        }, ease="Sine.InOut")
    for t in (0.18, 0.54):
        c.key(t, {"RootJoint": {"rot": (3, 0, 10), "pos": (0, 0, 0.05)}}, ease="Sine.InOut")

    # ------------------------------------------------------------------ Run (weapon out): sword trails low behind
    # Hold is off while running, so this keys the whole body.
    c = kit.clip("Run", duration=0.5, looped=True)
    lean = 18
    for t, s in ((0.0, 1), (0.25, -1)):
        c.key(t, {
            "Right Hip": (0, 0, 46 * s + lean), "Left Hip": (0, 0, 46 * s - lean),
            "RootJoint": {"rot": (lean, 0, -5 * s), "pos": (0, 0, -0.14)},
            "Neck": (-lean + 4, 0, 4 * s),
            "Right Shoulder": (-14, 0, -34 - 8 * s),   # sword arm back, swings a little
            "RightGrip": (0, 0, 115),                   # blade trails back, past the arm line
            "Left Shoulder": (-6, 0, -60 * s),          # off arm pumps
        }, ease="Sine.InOut")
    for t in (0.125, 0.375):
        c.key(t, {"RootJoint": {"rot": (lean, 0, 0), "pos": (0, 0, 0.12)}, "Neck": (-lean + 4, 0, 0)},
              ease="Sine.InOut")

    # ------------------------------------------------------------------ reference style (Motion Reference revised)
    # Hold and the M1 chain come from the revised motion reference (animation/refstyle.py, "Sword" table),
    # retimed onto this weapon's server phases.
    refstyle.restyle(kit, "Sword", [(W, A, R)] * 3 + [(W, A, R_FINAL)], STYLE)
    refstyle.restyle_move(kit, ("Walk", "Run"))


STYLE = {}   # the reference sword as authored


# Preview times per clip (default: start, mid-windup, WindupEnd, mid-strike, StrikeEnd, mid-recovery, end).
PREVIEW = {}
