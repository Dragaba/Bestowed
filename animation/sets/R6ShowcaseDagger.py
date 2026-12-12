"""Silver Scout's four-hit R6 combo and a new wrist flourish."""

from sets import SilverScout as dagger

WEAPON = dagger.WEAPON


def build(kit):
    dagger.build(kit)
    kit.clips[:] = [clip for clip in kit.clips if clip.name.startswith("M1_")]

    guard = kit.merge(dagger.HOLD, {"RootJoint": dagger.root(dagger.L.STANCE_ROOT)}, dagger.STANCE)
    c = kit.clip("Flourish", duration=0.65, looped=False)
    c.key(0, guard, ease="Sine.Out")
    c.key(0.15, kit.merge(dagger.STANCE, dagger.pose(
        rt=guard["RootJoint"], neck=(0, 0, 8), rs=(-21, -27, 75), grip=(-28, 0, 14), ls=(-16, 0, -8),
    )), ease="Sine.InOut")
    c.key(0.29, {"Right Shoulder": (-26, -18, 80), "RightGrip": (-95, 35, 48)}, ease="Sine.InOut")
    c.key(0.43, {"Right Shoulder": (-15, -11, 67), "RightGrip": (-24, -25, 78)}, ease="Cubic.Out")
    c.key(0.65, guard)
