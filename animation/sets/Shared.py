"""Shared: reaction and defense clips used by every fighter, armed or not.

Parry (upper body only, legs keep moving), Roll (full body tuck), Hitstun, Stagger (the
"you got parried" recoil), GuardBroken (dazed, guard smashed open, ~1.5 s hold).

Previewed with a medium sword in the right hand, so every clip keys RightGrip sensibly
(it is ignored when fighting unarmed). Reactions are full body: they key hips too.
"""

SET = "Shared"
WEAPON = "04_Recruit_Medium"
TWO_HANDED = False


def legs(lean=0.0, right=0.0, left=0.0):
    """Hips for world leg angles (right / left leg forward, degrees); lean cancels RootJoint X."""
    return {"Right Hip": (0, 0, right + lean), "Left Hip": (0, 0, -left - lean)}


def build(kit):
    # ------------------------------------------------------------------ Parry: quick flick across the body
    c = kit.clip("Parry", duration=0.34, looped=False)
    c.key(0.00, {"RootJoint": (3, 0, 4), "Neck": (0, 0, -4), "Right Shoulder": (-6, -10, 56),
                 "RightGrip": (0, 0, 10), "Left Shoulder": (-8, 0, -14)}, ease="Quad.Out")
    # cock out to the right, blade low (anticipation)
    c.key(0.05, {"RootJoint": (4, 0, -12), "Neck": (0, 0, 10), "Right Shoulder": (-8, -42, 78),
                 "RightGrip": (0, 0, 44), "Left Shoulder": (-4, 6, -4)}, ease="Quint.In")
    # snap across: the blade flicks up and over to the left, torso turns into it
    c.key(0.10, {"RootJoint": (2, 0, 22), "Neck": (0, 0, -20), "Right Shoulder": (-4, 44, 98),
                 "RightGrip": (0, 0, -10), "Left Shoulder": (-14, -10, 14)}, ease="Quad.Out")
    # recoil from the impact, then settle in a held guard
    c.key(0.17, {"RootJoint": (-2, 0, 18), "Neck": (0, 0, -16), "Right Shoulder": (-2, 38, 104),
                 "RightGrip": (0, 0, -22), "Left Shoulder": (-12, -8, 10)}, ease="Cubic.Out")
    c.key(0.34, {"RootJoint": (3, 0, 14), "Neck": (0, 0, -12), "Right Shoulder": (-4, 34, 100),
                 "RightGrip": (0, 0, -16), "Left Shoulder": (-10, -6, 6)}, ease="Linear")

    # ------------------------------------------------------------------ Roll: low forward tuck, 0.4 s
    c = kit.clip("Roll", duration=0.4, looped=False)
    tuck_arms = {"Right Shoulder": (-10, 22, 76), "Left Shoulder": (-10, -22, -76), "RightGrip": (90, 0, 0)}
    c.key(0.00, {"RootJoint": {"rot": (6, 0, 0), "pos": (0, 0, 0)}, "Neck": (0, 0, 0),
                 "Right Shoulder": (-6, 0, 20), "Left Shoulder": (-6, 0, 20), "RightGrip": (0, 0, 0),
                 **legs(6)}, ease="Quad.Out")
    # dive in: drop, arms reach for the floor
    c.key(0.07, kit.merge({"RootJoint": {"rot": (40, 0, 0), "pos": (0, -0.3, -0.3)}, "Neck": (30, 0, 0)},
                          tuck_arms, {"Right Hip": (0, 0, 70), "Left Hip": (0, 0, -10)}), ease="Sine.InOut")
    # over the shoulders: body rolls through a tight ball, head tucked, knees up
    c.key(0.15, kit.merge({"RootJoint": {"rot": (120, 0, 0), "pos": (0, -0.4, -0.85)}, "Neck": (50, 0, 0)},
                          tuck_arms, {"Right Hip": (0, 0, 78), "Left Hip": (0, 0, -78)}), ease="Linear")
    c.key(0.23, kit.merge({"RootJoint": {"rot": (210, 0, 0), "pos": (0, -0.45, -0.9)}, "Neck": (50, 0, 0)},
                          tuck_arms, {"Right Hip": (0, 0, 80), "Left Hip": (0, 0, -80)}), ease="Linear")
    c.key(0.31, kit.merge({"RootJoint": {"rot": (300, 0, 0), "pos": (0, -0.35, -0.12)}, "Neck": (40, 0, 0)},
                          tuck_arms, {"Right Hip": (0, 0, 56), "Left Hip": (0, 0, -34)}), ease="Linear")
    # land in a low crouch and come up running
    c.key(0.36, kit.merge({"RootJoint": {"rot": (360 + 28, 0, 0), "pos": (0, -0.2, -0.3)}, "Neck": (-14, 0, 0),
                           "Right Shoulder": (-8, 10, 40), "Left Shoulder": (-8, -10, -40), "RightGrip": (0, 0, 0)},
                          {"Right Hip": (0, 0, 64), "Left Hip": (0, 0, 8)}), ease="Cubic.Out")
    c.key(0.40, {"RootJoint": {"rot": (360 + 12, 0, 0), "pos": (0, -0.1, -0.2)}, "Neck": (-4, 0, 0),
                 "Right Shoulder": (-8, 0, 30), "Left Shoulder": (-8, 0, -30), "RightGrip": (0, 0, 0),
                 "Right Hip": (0, 0, 36), "Left Hip": (0, 0, 12)}, ease="Linear")

    # ------------------------------------------------------------------ Hitstun: flinch back
    c = kit.clip("Hitstun", duration=0.4, looped=False)
    c.key(0.00, {"RootJoint": {"rot": (2, 0, 0), "pos": (0, 0, 0)}, "Neck": (0, 0, 0),
                 "Right Shoulder": (-6, 0, 12), "Left Shoulder": (-6, 0, 12), "RightGrip": (0, 0, 0),
                 **legs(2)}, ease="Quad.Out")
    # the hit: torso whips back and to the side, head snaps, arms fly out
    c.key(0.07, {"RootJoint": {"rot": (-17, 4, 16), "pos": (0, 0.24, 0)}, "Neck": (-24, 0, -18),
                 "Right Shoulder": (-34, 0, 38), "Left Shoulder": (-26, 0, 22), "RightGrip": (0, 0, 30),
                 **legs(-17, right=-6, left=8)}, ease="Cubic.Out")
    # rocks forward again, off balance
    c.key(0.20, {"RootJoint": {"rot": (-10, 2, 10), "pos": (0, 0.16, 0)}, "Neck": (-12, 0, -10),
                 "Right Shoulder": (-24, 0, 26), "Left Shoulder": (-20, 0, 16), "RightGrip": (0, 0, 24),
                 **legs(-10, right=-4, left=6)}, ease="Sine.InOut")
    # held: hunched and braced
    c.key(0.40, {"RootJoint": {"rot": (-6, 0, 8), "pos": (0, 0.12, 0)}, "Neck": (-6, 0, -6),
                 "Right Shoulder": (-18, 0, 20), "Left Shoulder": (-16, 0, 12), "RightGrip": (0, 0, 20),
                 **legs(-6, right=-3, left=5)}, ease="Linear")

    # ------------------------------------------------------------------ Stagger: knocked off balance by a parry
    c = kit.clip("Stagger", duration=0.8, looped=False)
    c.key(0.00, {"RootJoint": {"rot": (4, 0, -6), "pos": (0, 0, 0)}, "Neck": (0, 0, 0),
                 "Right Shoulder": (-6, 0, 80), "Left Shoulder": (-6, 0, -20), "RightGrip": (0, 0, 20),
                 **legs(4)}, ease="Quint.Out")
    # the attacking arm is slapped wide and up, the torso is twisted away and thrown back
    c.key(0.09, {"RootJoint": {"rot": (-20, 0, 38), "pos": (0, 0.32, 0)}, "Neck": (-18, 0, -34),
                 "Right Shoulder": (0, -108, 104), "Left Shoulder": (-30, 0, 36), "RightGrip": (0, 0, 40),
                 **legs(-20, right=-14, left=22)}, ease="Cubic.Out")
    # stumbling: arms windmill, a hop back
    c.key(0.28, {"RootJoint": {"rot": (-26, 6, 30), "pos": (0, 0.42, 0)}, "Neck": (-22, 0, -26),
                 "Right Shoulder": (0, -100, 100), "Left Shoulder": (-56, 0, 30), "RightGrip": (0, 0, 40),
                 **legs(-26, right=-24, left=14)}, ease="Sine.InOut")
    # held: leaning back, one arm still flung up, tottering
    c.key(0.55, {"RootJoint": {"rot": (-22, -4, 24), "pos": (0, 0.4, 0)}, "Neck": (-18, 0, -22),
                 "Right Shoulder": (0, -96, 98), "Left Shoulder": (-44, 0, 24), "RightGrip": (0, 0, 40),
                 **legs(-22, right=-18, left=12)}, ease="Sine.InOut")
    c.key(0.8, {"RootJoint": {"rot": (-24, 2, 26), "pos": (0, 0.42, 0)}, "Neck": (-20, 0, -24),
                "Right Shoulder": (0, -98, 100), "Left Shoulder": (-48, 0, 26), "RightGrip": (0, 0, 40),
                **legs(-24, right=-20, left=14)}, ease="Linear")

    # ------------------------------------------------------------------ GuardBroken: guard smashed open, dazed
    c = kit.clip("GuardBroken", duration=1.5, looped=False)
    guard = {"RootJoint": (10, 0, -4), "Neck": (12, 0, 4), "Right Shoulder": (0, 36, 120), "Left Shoulder": (0, -36, -120),
             "RightGrip": (0, 0, 10), **legs(10)}
    c.key(0.00, guard, ease="Quad.Out")
    # arms blown wide, chest thrown open, head back
    c.key(0.10, {"RootJoint": {"rot": (-20, 0, 6), "pos": (0, 0.28, 0)}, "Neck": (-22, 0, 8),
                 "Right Shoulder": (-60, 0, 138), "Left Shoulder": (-60, 0, -138), "RightGrip": (0, 0, 85),
                 **legs(-20, right=-8, left=6)}, ease="Cubic.Out")
    c.key(0.32, {"RootJoint": {"rot": (-14, 0, 4), "pos": (0, 0.24, 0)}, "Neck": (-10, 0, 8),
                 "Right Shoulder": (-34, 0, 70), "Left Shoulder": (-34, 0, -50), "RightGrip": (0, 0, 20),
                 **legs(-14, right=-6, left=6)}, ease="Quad.InOut")
    # arms go slack, shoulders slump, knees soft, the head lolls
    c.key(0.62, {"RootJoint": {"rot": (16, 0, -8), "pos": (0, 0.1, -0.2)}, "Neck": (30, 0, -18),
                 "Right Shoulder": (-12, 0, 14), "Left Shoulder": (-12, 0, 14), "RightGrip": (0, 0, 30),
                 **legs(16, right=-18, left=22)}, ease="Sine.InOut")
    # dazed sway
    c.key(0.95, {"RootJoint": {"rot": (12, 6, 9), "pos": (0, 0.1, -0.2)}, "Neck": (26, 0, 18),
                 "Right Shoulder": (-16, 0, 10), "Left Shoulder": (-8, 0, 18), "RightGrip": (0, 0, 30),
                 **legs(12, right=-18, left=22)}, ease="Sine.InOut")
    c.key(1.25, {"RootJoint": {"rot": (14, -5, -6), "pos": (0, 0.1, -0.2)}, "Neck": (28, 0, -14),
                 "Right Shoulder": (-8, 0, 16), "Left Shoulder": (-16, 0, 10), "RightGrip": (0, 0, 30),
                 **legs(14, right=-18, left=22)}, ease="Sine.InOut")
    c.key(1.5, {"RootJoint": {"rot": (13, 2, 2), "pos": (0, 0.1, -0.2)}, "Neck": (28, 0, 2),
                "Right Shoulder": (-12, 0, 13), "Left Shoulder": (-12, 0, 13), "RightGrip": (0, 0, 30),
                **legs(13, right=-18, left=22)}, ease="Linear")
