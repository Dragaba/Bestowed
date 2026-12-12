"""Bestowed's R6 walk, run and jump plus a new held crouch."""

from sets import Default as movement


def crouch_pose(depth, sway=0):
    return {
        "RootJoint": {"rot": (25 * depth, 0, 4 * depth), "pos": (0, 0.12 * depth, -0.48 * depth + sway)},
        "Neck": (-23 * depth, 0, -4 * depth),
        "Right Shoulder": (-16 * depth, -12 * depth, 32 * depth),
        "Left Shoulder": (-15 * depth, 12 * depth, -27 * depth),
        "Right Hip": (-24 * depth, 0, 65 * depth),
        "Left Hip": (-24 * depth, 0, 12 * depth),
    }


def build(kit):
    movement.build(kit)
    kit.clips[:] = [clip for clip in kit.clips if clip.name in {"Walk", "Run", "Jump"}]

    c = kit.clip("Crouch", duration=0.9, looped=True)
    c.key(0, crouch_pose(1), ease="Sine.InOut")
    c.key(0.45, crouch_pose(1, 0.02), ease="Sine.InOut")
