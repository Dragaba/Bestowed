"""WatchmanMedium: disciplined guard style. Chops, rooted stance, hard stops.

Server timing (attack_timings.json, Speed 1.05):
    M1_1..M1_3  windup 0.231  active 0.126  recovery 0.158      paths: Sweep -70->70, 70->-70, -70->70
    M1_4        windup 0.231  active 0.126  recovery 0.473      path:  Vertical 80->-20 (overhead)
    Critical    windup 0.50   active 0.15   recovery 0.40       path:  Thrust

Style (against RecruitMedium's flowing flat slashes and WayfarerMedium's wide sweeps):
  * the torso squares up and the blade goes UP before it comes down: every windup stands the blade
    near-vertical (a "guard post"), elbow tucked,
  * three different chops: M1_1 flat torso-driven hew, M1_2 diagonal chop from high left down to low
    right, M1_3 diagonal chop from high right down to low left, M1_4 overhead chop with a lunge,
  * strikes end in a hard stop (Quart/Quint out, a tiny hold) instead of a loose overshoot,
  * Critical: crouch, high guard, then a rooted thrust with the off hand snapping back.
"""

SET = "WatchmanMedium"
WEAPON = "05_Watchman_Medium"
TWO_HANDED = False

W, A, R, R_FINAL = 0.231, 0.126, 0.158, 0.473
CW, CA, CR = 0.50, 0.15, 0.40


def pose(root=(0, 0, 0), neck=(0, 0, 0), rs=(0, 0, 0), grip=(0, 0, 0), ls=(0, 0, 0)):
    return {"RootJoint": root, "Neck": neck, "Right Shoulder": rs, "RightGrip": grip, "Left Shoulder": ls}


# Guard post: square to the target, blade nearly vertical (pitch ~80), off hand forward as a guard.
HOLD = pose(root=(4, 0, 8), neck=(0, 0, -8), rs=(-6, -4, 46), grip=(0, 0, -34), ls=(-8, 0, -34))

# Where each chop ends / the next one starts.
END_1 = pose(root=(10, 0, 30), neck=(2, 0, -20), rs=(-2, 40, 84), grip=(0, 0, 62), ls=(-10, 0, 20))
END_2 = pose(root=(10, 0, -24), neck=(2, 0, 16), rs=(-12, -44, 76), grip=(0, 0, 44), ls=(-6, 0, 10))
END_3 = pose(root=(12, 0, 22), neck=(4, 0, -16), rs=(6, 38, 58), grip=(0, 0, 42), ls=(-12, 0, 12))


def legs(fwd, back, lean):
    """Right leg forward by `fwd`, left leg back by `back` (world degrees); lean = RootJoint X."""
    return {"Right Hip": (0, 0, fwd + lean), "Left Hip": (0, 0, back - lean)}


def build(kit):
    # ------------------------------------------------------------------ Hold: guard post, steady breathing
    c = kit.clip("Hold", duration=2.4, looped=True)
    c.key(0.0, HOLD, ease="Sine.InOut")
    c.key(1.2, kit.merge(HOLD, {"RootJoint": (5, 0, 8), "Right Shoulder": (-6, -4, 48),
                                "RightGrip": (0, 0, -35), "Left Shoulder": (-8, 0, -36)}), ease="Sine.InOut")

    # ------------------------------------------------------------------ M1_1: flat hew, right -> left
    c = kit.clip("M1_1", duration=W + A + R)
    c.key(0.00, HOLD, ease="Sine.Out")
    c.key(0.10, pose(root=(2, 0, -16), neck=(0, 0, 12), rs=(-8, -26, 62), grip=(0, 0, 8), ls=(2, 0, -38)),
          ease="Quad.Out")
    # coiled: torso turned right, sword drawn back to the ribs, off arm forward
    c.key(W, pose(root=(0, 0, -42), neck=(0, 0, 30), rs=(-4, -54, 78), grip=(0, 0, 50), ls=(16, 0, -46)),
          ease="Quint.In")
    c.key(W + A, pose(root=(8, 0, 38), neck=(0, 0, -26), rs=(0, 48, 80), grip=(0, 0, 64), ls=(-14, 0, 28)),
          ease="Quart.Out")
    c.key(W + A + 0.05, pose(root=(8, 0, 39), neck=(0, 0, -26), rs=(0, 50, 79), grip=(0, 0, 64), ls=(-14, 0, 28)),
          ease="Cubic.InOut")
    c.key(W + A + R, END_1, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_2: chop from high left, down to low right
    c = kit.clip("M1_2", duration=W + A + R)
    c.key(0.00, END_1, ease="Sine.Out")
    c.key(0.10, pose(root=(0, 0, 36), neck=(-2, 0, -22), rs=(-10, 52, 100), grip=(0, 0, 22), ls=(-4, 0, 14)),
          ease="Quad.Out")
    # coiled: blade stood up beside the left shoulder, chest opened
    c.key(W, pose(root=(-6, 0, 46), neck=(-4, 0, -28), rs=(-16, 60, 112), grip=(0, 0, 16), ls=(-4, 0, 30)),
          ease="Quint.In")
    c.key(W + A, pose(root=(14, 0, -36), neck=(4, 0, 24), rs=(-8, -52, 62), grip=(0, 0, 54), ls=(-14, 0, 26)),
          ease="Quart.Out")
    c.key(W + A + 0.05, pose(root=(15, 0, -38), neck=(4, 0, 26), rs=(-8, -54, 60), grip=(0, 0, 54), ls=(-14, 0, 26)),
          ease="Cubic.InOut")
    c.key(W + A + R, END_2, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_3: chop from high right, down to low left
    c = kit.clip("M1_3", duration=W + A + R)
    c.key(0.00, END_2, ease="Sine.Out")
    c.key(0.10, pose(root=(-4, 0, -22), neck=(-2, 0, 16), rs=(-22, -24, 108), grip=(0, 0, 18), ls=(8, 0, -40)),
          ease="Quad.Out")
    # coiled: blade vertical over the right shoulder, leaning back
    c.key(W, pose(root=(-10, 0, -32), neck=(-6, 0, 24), rs=(-28, -14, 126), grip=(0, 0, 20), ls=(16, 0, -50)),
          ease="Quint.In")
    c.key(W + A, pose(root=(18, 0, 34), neck=(6, 0, -24), rs=(8, 50, 52), grip=(0, 0, 58), ls=(-16, 0, 28)),
          ease="Quart.Out")
    c.key(W + A + 0.05, pose(root=(19, 0, 36), neck=(6, 0, -25), rs=(9, 52, 50), grip=(0, 0, 58), ls=(-16, 0, 28)),
          ease="Cubic.InOut")
    c.key(W + A + R, END_3, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_4: overhead chop, planted lunge
    c = kit.clip("M1_4", duration=W + A + R_FINAL)
    stance = {"Right Hip": (0, 0, 0), "Left Hip": (0, 0, 0)}
    c.key(0.00, kit.merge(END_3, stance), ease="Sine.Out")
    c.key(0.12, kit.merge(pose(root={"rot": (-6, 0, -6), "pos": (0, 0.04, 0.05)}, neck=(-8, 0, 4),
                               rs=(2, 4, 142), grip=(0, 0, 40), ls=(14, 0, -110)),
                          legs(0, 0, -6)), ease="Quad.Out")
    # coiled: blade straight up, both arms stretched high, weight on the back foot
    c.key(W, kit.merge(pose(root={"rot": (-14, 0, -4), "pos": (0, 0.08, 0.08)}, neck=(-12, 0, 4),
                            rs=(4, 0, 168), grip=(0, 0, 70), ls=(20, 0, -150)),
                       legs(-4, 8, -14)), ease="Quint.In")
    # the chop: drop onto the front foot, blade swings down to point low
    c.key(W + A, kit.merge(pose(root={"rot": (30, 0, 2), "pos": (0, -0.3, -0.22)}, neck=(-14, 0, 0),
                                rs=(4, 0, 54), grip=(0, 0, 68), ls=(12, 0, -28)),
                           legs(28, 24, 30)), ease="Quart.Out")
    c.key(W + A + 0.10, kit.merge(pose(root={"rot": (31, 0, 2), "pos": (0, -0.31, -0.22)}, neck=(-15, 0, 0),
                                       rs=(3, 0, 52), grip=(0, 0, 68), ls=(12, 0, -28)),
                                  legs(28, 24, 31)), ease="Linear")
    c.key(W + A + 0.26, kit.merge(pose(root={"rot": (28, 0, 2), "pos": (0, -0.28, -0.2)}, neck=(-14, 0, 0),
                                       rs=(2, 0, 52), grip=(0, 0, 60), ls=(10, 0, -26)),
                                  legs(28, 24, 28)), ease="Cubic.InOut")
    c.key(W + A + R_FINAL, kit.merge(HOLD, {"RootJoint": {"rot": HOLD["RootJoint"], "pos": (0, 0, 0)}}, stance),
          ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ Critical: rooted piercing thrust
    c = kit.clip("Critical", duration=CW + CA + CR)
    stance = {"Right Hip": (0, 0, 0), "Left Hip": (0, 0, 0)}
    c.key(0.00, kit.merge(HOLD, {"RootJoint": {"rot": HOLD["RootJoint"], "pos": (0, 0, 0)}}, stance), ease="Sine.Out")
    # sword stands up in front of the face: the readable "I am about to thrust" beat
    c.key(0.16, kit.merge(pose(root={"rot": (0, 0, -6), "pos": (0, 0, 0.04)}, neck=(-4, 0, 6),
                               rs=(-8, -10, 100), grip=(0, 0, 10), ls=(-4, 0, -60)),
                          legs(4, 4, 0)), ease="Sine.InOut")
    # crouch and chamber: weight sinks, sword drawn back to the ribs, off hand points at the target
    c.key(0.36, kit.merge(pose(root={"rot": (4, 0, -20), "pos": (0, 0.06, -0.1)}, neck=(-2, 0, 18),
                               rs=(-10, -22, 18), grip=(0, 0, -4), ls=(-6, -6, -84)),
                          legs(22, 20, 4)), ease="Cubic.InOut")
    c.key(CW, kit.merge(pose(root={"rot": (6, 0, -26), "pos": (0, 0.1, -0.12)}, neck=(-2, 0, 22),
                             rs=(-14, -26, 6), grip=(0, 0, -8), ls=(-8, -8, -90)),
                        legs(24, 22, 6)), ease="Quint.In")
    # thrust: legs drive, torso uncoils, arm and blade become one line, off hand snaps back
    c.key(CW + CA, kit.merge(pose(root={"rot": (16, 0, 14), "pos": (0, -0.4, -0.14)}, neck=(-10, 0, -12),
                                  rs=(0, 24, 92), grip=(0, 0, 90), ls=(-6, 0, 50)),
                             legs(26, 24, 16)), ease="Quad.Out")
    c.key(CW + CA + 0.16, kit.merge(pose(root={"rot": (17, 0, 15), "pos": (0, -0.44, -0.14)}, neck=(-11, 0, -13),
                                         rs=(0, 24, 94), grip=(0, 0, 90), ls=(-6, 0, 52)),
                                    legs(26, 24, 17)), ease="Cubic.InOut")
    c.key(CW + CA + CR, kit.merge(HOLD, {"RootJoint": {"rot": HOLD["RootJoint"], "pos": (0, 0, 0)}}, stance),
          ease="Linear")
    c.marker("WindupEnd", CW).marker("StrikeEnd", CW + CA)

    # ------------------------------------------------------------------ Equip: draw from the left hip, straight up
    c = kit.clip("Equip", duration=0.6, looped=False)
    c.key(0.00, pose(root=(6, 0, 18), neck=(8, 0, 10), rs=(26, 0, 20), grip=(120, 0, 30), ls=(-4, 0, 6)),
          ease="Quad.Out")
    # the draw: blade pulled out in one line, up in front of the chest
    c.key(0.20, pose(root=(2, 0, -2), neck=(2, 0, 4), rs=(-6, -20, 84), grip=(70, 0, 20), ls=(-6, 0, -12)),
          ease="Quad.InOut")
    c.key(0.36, pose(root=(0, 0, 6), neck=(-2, 0, 0), rs=(-6, -6, 70), grip=(0, 0, -6), ls=(-8, 0, -30)),
          ease="Quint.Out")
    # a firm settle into the guard post
    c.key(0.60, HOLD, ease="Linear")

    # ------------------------------------------------------------------ Unequip: blade lowered, sheathed at the hip
    c = kit.clip("Unequip", duration=0.55, looped=False)
    c.key(0.00, HOLD, ease="Quad.InOut")
    c.key(0.14, pose(root=(0, 0, 6), neck=(-2, 0, 0), rs=(-6, -6, 72), grip=(0, 0, -6), ls=(-8, 0, -30)),
          ease="Quad.In")
    c.key(0.36, pose(root=(6, 0, 18), neck=(8, 0, 10), rs=(26, 0, 20), grip=(120, 0, 30), ls=(-4, 0, 6)),
          ease="Quad.Out")
    c.key(0.55, pose(root=(1, 0, 4), neck=(2, 0, 0), rs=(-3, 0, 0), grip=(0, 0, 0), ls=(-3, 0, 0)), ease="Linear")
