"""Recruit sword's four-hit R6 combo and a new blade salute."""

from sets import RecruitMedium as sword

WEAPON = sword.WEAPON


def build(kit):
    sword.build(kit)
    kit.clips[:] = [clip for clip in kit.clips if clip.name.startswith("M1_")]

    guard = kit.merge(sword.HOLD, {"Right Hip": (0, 0, 0), "Left Hip": (0, 0, 0)})
    c = kit.clip("Flourish", duration=1.02, looped=False)
    c.key(0, guard, ease="Cubic.Out")
    c.key(0.24, sword.pose(root=(-4, 0, -10), neck=(0, 0, 8), rs=(-22, -38, 66), grip=(-50, 0, 46),
                           ls=(-12, 0, 12)), ease="Sine.InOut")
    c.key(0.48, sword.pose(root=(-3, 0, 6), neck=(-4, 0, -6), rs=(-16, -10, 76), grip=(-12, 25, -12),
                           ls=(-9, 0, -4)), ease="Sine.Out")
    c.key(0.67, sword.pose(root=(-1, 0, 9), neck=(-2, 0, -9), rs=(-12, -10, 70), grip=(2, 8, -9),
                           ls=(-9, 0, -8)), ease="Cubic.InOut")
    c.key(1.02, guard)
