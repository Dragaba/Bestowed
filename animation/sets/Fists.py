"""Fists: unarmed combat (Light class timing). No Hold / Equip: nothing is drawn when unarmed.

Server timing (attack_timings.json, "Fists"):
    M1_1..M1_3  windup 0.128  active 0.085  recovery 0.102   path Thrust
    M1_4        windup 0.128  active 0.085  recovery 0.298   path Sweep 50 -> -40 (left to right)
    Critical    windup 0.35   active 0.12   recovery 0.35    path Vertical -30 -> 70 (uppercut)

Combo: left jab -> right cross -> left hook -> right spinning backfist (finisher, hips keyed).
Orthodox stance: left shoulder forward (torso turned a little right).
Joint conventions used here: Right Shoulder Z = elevation (90 = forward horizontal, 180 = up),
Y = yaw (+ = to the left); Left Shoulder Z = -elevation, Y + = out to the left. World yaw of an
arm = RootJoint Z + shoulder Y.
"""

SET = "Fists"
WEAPON = None
TWO_HANDED = False

W, A, R, RF = 0.128, 0.085, 0.102, 0.298
CW, CA, CR = 0.35, 0.12, 0.35


def pose(root, neck, rs, ls, hips=None):
    p = {"RootJoint": root, "Neck": neck, "Right Shoulder": rs, "Left Shoulder": ls}
    if hips:
        p.update(hips)
    return p


def hips(lean=0.0, right=0.0, left=0.0, yaw=0.0):
    """World leg angles: right / left leg forward by `right` / `left` degrees; lean cancels a torso
    lean (RootJoint X); yaw cancels a torso turn (RootJoint Z)."""
    return {"Right Hip": (0, yaw, right + lean), "Left Hip": (0, yaw, -left - lean)}


# Ready stance (orthodox)
G = pose((6, 0, -14), (4, 0, 12), (0, 38, 96), (0, -8, -100))


def build(kit):
    # ------------------------------------------------------------------ M1_1: lead jab (left)
    c = kit.clip("M1_1", duration=W + A + R)
    c.key(0.00, G, ease="Quad.Out")
    c.key(0.07, pose((7, 0, -4), (4, 0, 4), (0, 42, 98), (0, -6, -80)), ease="Quad.Out")
    # chamber: left fist drawn back to the chest, torso coils a touch to the left
    c.key(W, pose((8, 0, 6), (4, 0, -2), (0, 44, 100), (0, -6, -64)), ease="Quad.In")
    # the jab: shoulder snaps forward, arm straight, fist at head height
    c.key(W + A, pose((8, 0, -28), (2, 0, 24), (0, 44, 100), (0, 2, -92)), ease="Quad.Out")
    c.key(W + A + 0.03, pose((9, 0, -32), (2, 0, 26), (0, 44, 100), (0, 2, -97)), ease="Quad.InOut")
    c.key(W + A + R, pose((6, 0, -18), (4, 0, 14), (0, 38, 96), (0, -8, -102)), ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_2: rear cross (right)
    c = kit.clip("M1_2", duration=W + A + R)
    c.key(0.00, pose((6, 0, -18), (4, 0, 14), (0, 38, 96), (0, -8, -102)), ease="Quad.Out")
    # chamber: torso wound to the right, right fist drawn back to the ribs, left guard up
    c.key(W, pose((11, 0, -38), (4, 0, 30), (0, 14, 46), (0, 14, -112)), ease="Quad.In")
    # the cross: hips and shoulder rotate through, right arm straight
    c.key(W + A, pose((9, 0, 36), (2, 0, -32), (0, 2, 92), (0, -38, -112)), ease="Quad.Out")
    c.key(W + A + 0.03, pose((9, 0, 40), (2, 0, -36), (0, 2, 97), (0, -40, -112)), ease="Quad.InOut")
    c.key(W + A + R, pose((6, 0, 12), (4, 0, -8), (0, 38, 98), (0, -26, -108)), ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_3: lead hook (left)
    c = kit.clip("M1_3", duration=W + A + R)
    c.key(0.00, pose((6, 0, 12), (4, 0, -8), (0, 38, 98), (0, -26, -108)), ease="Quad.Out")
    # chamber: left arm cocked out to the side at shoulder height, body leaning left
    c.key(W, pose((9, 5, 20), (3, -5, -14), (0, 42, 98), (0, 34, -98)), ease="Quad.In")
    # the hook: torso whips right, the fist sweeps in through the front
    c.key(W + A, pose((10, -4, -34), (2, 0, 28), (0, 44, 100), (0, -2, -96)), ease="Quad.Out")
    c.key(W + A + 0.03, pose((10, -5, -38), (2, 0, 32), (0, 44, 100), (0, -6, -98)), ease="Quad.InOut")
    c.key(W + A + R, pose((8, 0, -22), (3, 0, 18), (0, 38, 98), (0, -14, -100)), ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ M1_4: spinning backfist (right)
    c = kit.clip("M1_4", duration=W + A + RF)
    c.key(0.00, kit.merge(pose((8, 0, -22), (3, 0, 18), (0, 38, 98), (0, -14, -100)),
                          hips(lean=8, yaw=14)), ease="Quad.Out")
    c.key(0.07, kit.merge(pose((12, 0, 14), (4, 0, -14), (0, 30, 100), (0, 4, -60)),
                          hips(lean=12, yaw=-6)), ease="Quad.Out")
    # coiled: torso wound left, right arm folded across the chest, left arm thrown back
    c.key(W, kit.merge(pose((14, 0, 46), (6, 0, -44), (0, 14, 96), (10, 12, 26)),
                       hips(lean=14, right=-12, left=14, yaw=-26)), ease="Quad.In")
    # the spin: body unwinds clockwise, a step in, the right arm sweeps left -> right
    c.key(W + A, kit.merge(pose({"rot": (16, 0, -36), "pos": (0, -0.22, 0)}, (6, 0, 34), (0, -8, 92), (-8, -14, -70)),
                           hips(lean=16, right=-26, left=34, yaw=22)), ease="Quad.Out")
    c.key(W + A + 0.05, kit.merge(pose({"rot": (18, 0, -44), "pos": (0, -0.26, 0)}, (6, 0, 42), (0, -16, 92), (-8, -18, -66)),
                                  hips(lean=18, right=-26, left=34, yaw=30)), ease="Cubic.InOut")
    c.key(W + A + 0.16, kit.merge(pose({"rot": (14, 0, -30), "pos": (0, -0.2, 0)}, (5, 0, 28), (0, 10, 98), (-4, -10, -86)),
                                  hips(lean=14, right=-18, left=24, yaw=18)), ease="Cubic.InOut")
    c.key(W + A + RF, kit.merge(pose({"rot": (6, 0, -14), "pos": (0, 0, 0)}, (4, 0, 12), (0, 38, 96), (0, -8, -100)),
                                hips(lean=6, yaw=6)), ease="Linear")
    c.marker("WindupEnd", W).marker("StrikeEnd", W + A)

    # ------------------------------------------------------------------ Critical: uppercut (right)
    c = kit.clip("Critical", duration=CW + CA + CR)
    # crouch: legs spread front/back so the feet stay on the floor
    def crouch(depth_pos, lean, turn, left_fwd, right_back):
        return hips(lean=lean, right=-right_back, left=left_fwd, yaw=-turn * 0.5)
    c.key(0.00, kit.merge(G, hips(lean=6, yaw=7)), ease="Quad.Out")
    c.key(0.14, kit.merge(pose({"rot": (16, 0, -20), "pos": (0, 0.05, -0.28)}, (-4, 0, 20), (0, 24, 70), (0, -6, -108)),
                          crouch(0, 16, -20, 26, 26)), ease="Sine.InOut")
    # wind down: deep crouch, torso wound right, right fist hanging low behind the hip
    c.key(CW, kit.merge(pose({"rot": (24, 0, -34), "pos": (0, 0.1, -0.56)}, (-16, 0, 32), (8, -6, 22), (0, -10, -116)),
                        crouch(0, 24, -34, 40, 42)), ease="Quint.In")
    # explosive rise: legs drive, torso unwinds, fist sweeps from the hip up past the chin
    c.key(CW + CA, kit.merge(pose({"rot": (-8, 0, 30), "pos": (0, -0.22, 0.22)}, (12, 0, -26), (0, 8, 166), (-10, -30, -118)),
                             hips(lean=-8, right=8, left=-4, yaw=-14)), ease="Quad.Out")
    c.key(CW + CA + 0.07, kit.merge(pose({"rot": (-14, 0, 34), "pos": (0, -0.2, 0.3)}, (14, 0, -30), (0, 8, 174), (-12, -30, -112)),
                                    hips(lean=-14, right=10, left=-6, yaw=-16)), ease="Quad.InOut")
    c.key(CW + CA + 0.2, kit.merge(pose({"rot": (6, 0, 14), "pos": (0, -0.08, -0.04)}, (4, 0, -10), (0, 22, 140), (0, -12, -108)),
                                   hips(lean=6, right=-4, left=10, yaw=-8)), ease="Cubic.InOut")
    c.key(CW + CA + CR, kit.merge(G, hips(lean=6, yaw=7)), ease="Linear")
    c.marker("WindupEnd", CW).marker("StrikeEnd", CW + CA)

    # ------------------------------------------------------------------ Block: both forearms up (peekaboo)
    c = kit.clip("Block", duration=1.6, looped=True)
    guard = pose((12, 0, -6), (16, 0, 6), (0, 38, 128), (0, -38, -128))
    c.key(0.0, guard, ease="Sine.InOut")
    c.key(0.8, kit.merge(guard, {"RootJoint": (13, 0, -6), "Right Shoulder": (0, 40, 130),
                                 "Left Shoulder": (0, -40, -130), "Neck": (17, 0, 6)}), ease="Sine.InOut")


PREVIEW = {}
