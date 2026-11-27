"""WayfarerMedium: travelling duelist. Wide sweeping arcs, a loose side-on stance, flourishes.

Server timing (attack_timings.json, Speed 1.0):
    M1_1..M1_3  windup 0.22  active 0.12  recovery 0.15      paths: Sweep -70->70, 70->-70, -70->70
    M1_4        windup 0.22  active 0.12  recovery 0.45      path:  Vertical 80->-20 (overhead)
    Critical    windup 0.50  active 0.15  recovery 0.40      path:  Thrust

Style (against RecruitMedium's tight flat slashes and WatchmanMedium's rooted chops):
  * side-on duelist stance, sword hand forward and low, off arm raised and trailing behind,
  * the torso does the travelling: windups wind the whole upper body 55 deg away, strikes unwind
    55 deg past centre, the off arm is flung wide for balance,
  * every swing ends in a flourish (the blade whips up over the shoulder, the wrist rolls) that
    is also the windup of the next swing: a figure-eight / moulinet flow,
  * M1_4 arches back in a hop and lands in a deep lunge,
  * Critical: sword circles out wide, then a fencer's lunge with the off arm thrown back.
"""

SET = "WayfarerMedium"
WEAPON = "06_Wayfarer_Medium"
TWO_HANDED = False

W, A, R, R_FINAL = 0.22, 0.12, 0.15, 0.45
CW, CA, CR = 0.50, 0.15, 0.40


def pose(root=(0, 0, 0), neck=(0, 0, 0), rs=(0, 0, 0), grip=(0, 0, 0), ls=(0, 0, 0)):
    return {"RootJoint": root, "Neck": neck, "Right Shoulder": rs, "RightGrip": grip, "Left Shoulder": ls}


# Side-on stance, point forward and low (blade pitch ~28), off arm up and back.
HOLD = pose(root=(2, 0, 26), neck=(0, 0, -22), rs=(-4, -8, 40), grip=(0, 0, 12), ls=(-64, 0, 14))

# Flourish poses: where each swing ends = where the next windup starts.
END_1 = pose(root=(2, 0, 26), neck=(0, 0, -22), rs=(-22, 56, 100), grip=(30, 0, 14), ls=(-50, 0, 20))
END_2 = pose(root=(-4, 0, -30), neck=(0, 0, 26), rs=(-30, -24, 150), grip=(-20, 0, -10), ls=(-50, 0, -10))
END_3 = pose(root=(8, 0, 32), neck=(3, 0, -24), rs=(10, 56, 60), grip=(20, 0, 40), ls=(-60, 0, 24))


def legs(fwd, back, lean):
    """Right leg forward by `fwd`, left leg back by `back` (world degrees); lean = RootJoint X."""
    return {"Right Hip": (0, 0, fwd + lean), "Left Hip": (0, 0, back - lean)}


def build(kit):
    # ------------------------------------------------------------------ Hold: loose, the point drifts
    c = kit.clip("Hold", duration=2.0, looped=True)
    c.key(0.0, HOLD, ease="Sine.InOut")
    c.key(0.7, kit.merge(HOLD, {"RootJoint": (3, 0, 27), "Right Shoulder": (-5, -12, 43),
                                "RightGrip": (3, 0, 8), "Left Shoulder": (-68, 0, 12)}), ease="Sine.InOut")
    c.key(1.4, kit.merge(HOLD, {"RootJoint": (2, 0, 25), "Right Shoulder": (-3, -5, 38),
                                "RightGrip": (-3, 0, 15), "Left Shoulder": (-60, 0, 16)}), ease="Sine.InOut")

    # ------------------------------------------------------------------ M1_1: wide flat sweep, right -> left
    c = kit.clip("M1_1", duration=W + A + R)
    c.key(0.00, HOLD, ease="Sine.Out")
    c.key(0.09, pose(root=(0, 0, -8), neck=(0, 0, 8), rs=(-4, -44, 62), grip=(0, 0, 22), ls=(-50, 0, -4)),
          ease="Quad.Out")
    # coiled wide: whole upper body wound away, sword arm flung out and back, off arm reaching forward
    c.key(W, pose(root=(-4, 0, -46), neck=(0, 0, 32), rs=(0, -80, 86), grip=(0, 0, 66), ls=(-36, 0, -34)),
          ease="Quad.In")
    c.key(W + A, pose(root=(6, 0, 40), neck=(0, 0, -30), rs=(-6, 56, 80), grip=(0, 0, 76), ls=(-62, 0, 30)),
          ease="Quart.Out")
    # flourish: the blade whips up over the left shoulder, wrist rolls
    c.key(W + A + 0.06, pose(root=(4, 0, 40), neck=(0, 0, -30), rs=(-22, 74, 104), grip=(-20, 0, 14), ls=(-66, 0, 30)),
          ease="Quad.InOut")
    c.key(W + A + R, END_1, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_2: wide rising backhand, left -> right
    c = kit.clip("M1_2", duration=W + A + R)
    c.key(0.00, END_1, ease="Sine.Out")
    c.key(0.09, pose(root=(2, 0, 36), neck=(0, 0, -26), rs=(-4, 64, 84), grip=(30, 0, 30), ls=(-40, 0, 6)),
          ease="Quad.Out")
    # coiled low on the left: blade trailing behind the hip, chest turned away
    c.key(W, pose(root=(6, 0, 44), neck=(0, 0, -32), rs=(12, 70, 62), grip=(40, 0, 36), ls=(-24, 0, -30)),
          ease="Quad.In")
    # sweep up and across to the high right
    c.key(W + A, pose(root=(2, 0, -42), neck=(0, 0, 32), rs=(-26, -68, 98), grip=(0, 0, 70), ls=(-64, 0, 30)),
          ease="Quart.Out")
    # flourish: blade loops up overhead
    c.key(W + A + 0.06, pose(root=(-2, 0, -36), neck=(0, 0, 28), rs=(-32, -46, 140), grip=(-14, 0, 0), ls=(-56, 0, 6)),
          ease="Quad.InOut")
    c.key(W + A + R, END_2, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_3: wide diagonal, high right -> low left
    c = kit.clip("M1_3", duration=W + A + R)
    c.key(0.00, END_2, ease="Sine.Out")
    c.key(0.09, pose(root=(-8, 0, -40), neck=(-4, 0, 30), rs=(-34, -12, 170), grip=(-26, 0, -12), ls=(-54, 0, -20)),
          ease="Quad.Out")
    # coiled: blade circled behind the head, back arched, torso wound right
    c.key(W, pose(root=(-12, 0, -48), neck=(-8, 0, 34), rs=(-36, -34, 164), grip=(-20, 0, -10), ls=(-64, 0, -32)),
          ease="Quad.In")
    c.key(W + A, pose(root=(12, 0, 40), neck=(6, 0, -32), rs=(12, 60, 60), grip=(0, 0, 62), ls=(-70, 0, 40)),
          ease="Quart.Out")
    c.key(W + A + 0.06, pose(root=(14, 0, 44), neck=(6, 0, -34), rs=(16, 70, 48), grip=(26, 0, 44), ls=(-72, 0, 44)),
          ease="Quad.InOut")
    c.key(W + A + R, END_3, ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_4: arched hop, overhead slash into a lunge
    c = kit.clip("M1_4", duration=W + A + R_FINAL)
    stance = {"Right Hip": (0, 0, 0), "Left Hip": (0, 0, 0)}
    c.key(0.00, kit.merge(END_3, stance), ease="Sine.Out")
    c.key(0.10, kit.merge(pose(root={"rot": (-6, 0, 12), "pos": (0, 0.04, 0.1)}, neck=(-8, 0, -4),
                               rs=(-8, 22, 140), grip=(0, 0, 50), ls=(-76, 0, -6)),
                          legs(0, 0, -6)), ease="Quad.Out")
    # coiled: bent back in a little hop, blade straight up behind the head, off arm flung wide
    c.key(W, kit.merge(pose(root={"rot": (-20, 0, -10), "pos": (0, 0.1, 0.16)}, neck=(-14, 0, 6),
                            rs=(6, 0, 172), grip=(0, 0, 78), ls=(-92, 0, -14)),
                       legs(-8, 12, -20)), ease="Quint.In")
    # land in a deep lunge, blade chops down and forward
    c.key(W + A, kit.merge(pose(root={"rot": (24, 0, -6), "pos": (0, -0.34, -0.22)}, neck=(-13, 0, 2),
                                rs=(4, 0, 68), grip=(0, 0, 62), ls=(-72, 0, 50)),
                           legs(38, 32, 24)), ease="Quart.Out")
    # flourish: the blade whips out to the left and rises
    c.key(W + A + 0.12, kit.merge(pose(root={"rot": (20, 0, 6), "pos": (0, -0.3, -0.2)}, neck=(-10, 0, 0),
                                       rs=(-6, 44, 62), grip=(44, 0, 20), ls=(-70, 0, 46)),
                                  legs(36, 30, 20)), ease="Cubic.InOut")
    c.key(W + A + 0.28, kit.merge(pose(root={"rot": (12, 0, 16), "pos": (0, -0.14, -0.1)}, neck=(-4, 0, -10),
                                       rs=(-6, 14, 56), grip=(10, 0, 18), ls=(-66, 0, 26)),
                                  legs(18, 14, 12)), ease="Cubic.InOut")
    c.key(W + A + R_FINAL, kit.merge(HOLD, {"RootJoint": {"rot": HOLD["RootJoint"], "pos": (0, 0, 0)}}, stance),
          ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ Critical: fencer's lunge
    c = kit.clip("Critical", duration=CW + CA + CR)
    stance = {"Right Hip": (0, 0, 0), "Left Hip": (0, 0, 0)}
    c.key(0.00, kit.merge(HOLD, {"RootJoint": {"rot": HOLD["RootJoint"], "pos": (0, 0, 0)}}, stance), ease="Sine.Out")
    # the sword swings wide out to the right and up: a flourish that announces the thrust
    c.key(0.15, kit.merge(pose(root={"rot": (0, 0, 6), "pos": (0, 0, 0.04)}, neck=(0, 0, -6),
                               rs=(-10, -64, 124), grip=(0, 0, 20), ls=(-86, 0, -4)),
                          legs(2, 2, 0)), ease="Sine.InOut")
    # ... circles down behind the hip
    c.key(0.34, kit.merge(pose(root={"rot": (2, 0, 40), "pos": (0, 0.06, -0.06)}, neck=(0, 0, -36),
                               rs=(-8, -16, 6), grip=(0, 0, -14), ls=(-96, 0, 24)),
                          legs(6, 14, 2)), ease="Cubic.InOut")
    # chambered side-on, blade level and aimed, off arm high behind
    c.key(CW, kit.merge(pose(root={"rot": (4, 0, 48), "pos": (0, 0.12, -0.1)}, neck=(0, 0, -42),
                             rs=(-12, -22, -10), grip=(0, 0, -10), ls=(-104, 0, 30)),
                        legs(10, 18, 4)), ease="Quint.In")
    # lunge: the whole body flows down the blade, off arm thrown back
    c.key(CW + CA, kit.merge(pose(root={"rot": (14, 0, 30), "pos": (0, -0.5, -0.2)}, neck=(-10, 0, -26),
                                  rs=(0, -30, 92), grip=(0, 0, 90), ls=(-100, 0, 58)),
                             legs(42, 34, 14)), ease="Quad.Out")
    c.key(CW + CA + 0.16, kit.merge(pose(root={"rot": (15, 0, 31), "pos": (0, -0.54, -0.2)}, neck=(-11, 0, -27),
                                         rs=(0, -30, 94), grip=(0, 0, 90), ls=(-104, 0, 62)),
                                    legs(42, 34, 15)), ease="Cubic.InOut")
    c.key(CW + CA + CR, kit.merge(HOLD, {"RootJoint": {"rot": HOLD["RootJoint"], "pos": (0, 0, 0)}}, stance),
          ease="Linear")
    c.marker("WindupEnd", CW).marker("StrikeEnd", CW + CA)

    # ------------------------------------------------------------------ Equip: draw with a flourish
    c = kit.clip("Equip", duration=0.62, looped=False)
    c.key(0.00, pose(root=(6, 0, 16), neck=(8, 0, 10), rs=(26, 0, 20), grip=(120, 0, 30), ls=(-6, 0, 6)),
          ease="Quad.Out")
    # the draw: sword sweeps out wide to the right
    c.key(0.17, pose(root=(0, 0, -14), neck=(0, 0, 10), rs=(-8, -56, 84), grip=(70, 0, 14), ls=(-40, 0, -6)),
          ease="Quad.InOut")
    # a wrist roll and a toss up over the shoulder
    c.key(0.32, pose(root=(-2, 0, 6), neck=(0, 0, -4), rs=(-24, -24, 138), grip=(-20, 0, -16), ls=(-70, 0, 10)),
          ease="Back.Out")
    c.key(0.62, HOLD, ease="Linear")

    # ------------------------------------------------------------------ Unequip: a flick, then sheathe
    c = kit.clip("Unequip", duration=0.55, looped=False)
    c.key(0.00, HOLD, ease="Quad.InOut")
    c.key(0.14, pose(root=(0, 0, 0), neck=(0, 0, 0), rs=(-24, -24, 136), grip=(-14, 0, -14), ls=(-60, 0, 8)),
          ease="Quad.In")
    c.key(0.36, pose(root=(6, 0, 16), neck=(8, 0, 10), rs=(26, 0, 20), grip=(120, 0, 30), ls=(-6, 0, 6)),
          ease="Quad.Out")
    c.key(0.55, pose(root=(1, 0, 4), neck=(2, 0, 0), rs=(-3, 0, 0), grip=(0, 0, 0), ls=(-3, 0, 0)), ease="Linear")
