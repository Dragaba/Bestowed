"""Recruit greatsword's R6 combo, extended with a rising fourth hit and a two-handed flourish."""

from sets import RecruitGreatsword as heavy

WEAPON = heavy.WEAPON
TWO_HANDED = True


def build(kit):
    heavy.build(kit)
    kit.clips[:] = [clip for clip in kit.clips if clip.name.startswith("M1_")]

    P = heavy.P
    guard = P(heavy.GUARD, extra=heavy.STAND)
    load = P(guard, root=(9, 0, -28), d=(0.79, -0.29, 0.54), ax=(-0.8, 0, 0.55), h=(0.28, 0.15, 0.83))
    rise = P(guard, root=(-9, 0, 28), d=(-0.55, 0.82, 0.16), ax=(-0.8, 0, 0.55), h=(0.04, 0.65, 0.76))
    raised = P(guard, root=(-11, 0, 34), d=(-0.59, 0.80, -0.12), h=(0.01, 0.72, 0.73))

    c = kit.clip("M1_4", duration=0.86, looped=False)
    heavy.E.bake(kit, c, [
        (0.00, guard, "Sine.InOut"),
        (0.32, load, "Quad.In"),
        (0.50, P(rise, dvia=(0.06, 0.55, 0.83)), "Cubic.Out"),
        (0.60, raised, "Sine.InOut"),
        (0.86, P(guard, d=(0.17, 0.90, 0.40), h=(0.03, 0.44, 0.9)), "Linear"),
    ])
    c.marker("WindupEnd", 0.32).marker("StrikeEnd", 0.50)

    c = kit.clip("Flourish", duration=1.27, looped=False)
    heavy.E.bake(kit, c, [
        (0.00, P(guard, d=(0.17, 0.90, 0.40), h=(0.03, 0.44, 0.9)), "Sine.InOut"),
        (0.27, P(guard, root=(-9, 0, -20), d=(0.60, 0.78, -0.20), h=(0.32, 0.51, 0.78)), "Sine.InOut"),
        (0.56, P(guard, root=(-12, 0, 9), d=(0, 0.97, -0.24), h=(0.12, 0.78, 0.75)), "Sine.Out"),
        (0.87, P(guard, root=(-3, 0, 6), d=(-0.27, 0.88, 0.45), h=(-0.03, 0.48, 0.90)), "Cubic.InOut"),
        (1.27, guard, "Linear"),
    ])
