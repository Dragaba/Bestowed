"""Default set: what everyone uses with no weapon drawn (sheathed or fists).

Idle, Walk, Run, Jump, Fall. Locomotion clips key the legs, the torso (RootJoint, for bob and
lean) and the arms; a drawn weapon's Hold clip covers the arms on top of these.
Walk is authored for 16 studs/s and Run for 24 studs/s (playback speed follows the real speed).
"""

SET = "Default"
WEAPON = None


def legs(right_forward, lean=0.0):
    """Right leg forward by `right_forward` degrees, left leg opposite. lean = extra forward lean
    of both legs, to cancel a torso lean (RootJoint X) so the legs stay under the body."""
    return {
        "Right Hip": (0, 0, right_forward + lean),
        "Left Hip": (0, 0, right_forward - lean),  # Left Hip: -Z is forward, so +right_forward = back
    }


def arms(right_forward, out=4.0):
    """Arms swing opposite to the legs: right arm forward by `right_forward` (back when negative)."""
    return {
        "Right Shoulder": (-out, 0, right_forward),
        "Left Shoulder": (-out, 0, right_forward),  # Left Shoulder: +Z is back
    }


def build(kit):
    # ------------------------------------------------------------------ Idle: slow breathing
    c = kit.clip("Idle", duration=2.4, looped=True)
    for t, breath in ((0.0, 0.0), (1.2, 1.0)):
        c.key(t, {
            "RootJoint": {"rot": (1.0 * breath, 0, 0), "pos": (0, 0, 0.03 * breath)},
            "Neck": (-1.5 * breath, 0, 0),
            "Right Shoulder": (-3 - 2 * breath, 0, 2 * breath),
            "Left Shoulder": (-3 - 2 * breath, 0, -2 * breath),
            "Right Hip": (-3, 0, 0),
            "Left Hip": (-3, 0, 0),
        }, ease="Sine.InOut")

    # ------------------------------------------------------------------ Walk: 0.72 s per cycle
    c = kit.clip("Walk", duration=0.72, looped=True)
    swing, arm = 32, 26
    for t, s in ((0.0, 1), (0.36, -1)):
        pose = {}
        pose.update(legs(swing * s))
        pose.update(arms(-arm * s))
        pose["RootJoint"] = {"rot": (2, 0, -3 * s), "pos": (0, 0, -0.06)}
        pose["Neck"] = (-2, 0, 3 * s)
        c.key(t, pose, ease="Sine.InOut")
    # passing positions: body highest
    for t in (0.18, 0.54):
        c.key(t, {"RootJoint": {"rot": (2, 0, 0), "pos": (0, 0, 0.06)}, "Neck": (-2, 0, 0)}, ease="Sine.InOut")

    # ------------------------------------------------------------------ Run: 0.5 s per cycle, leaning in
    c = kit.clip("Run", duration=0.5, looped=True)
    lean = 14
    for t, s in ((0.0, 1), (0.25, -1)):
        pose = {}
        pose.update(legs(48 * s, lean=lean))
        pose.update(arms(-62 * s, out=8))
        pose["RootJoint"] = {"rot": (lean, 0, -6 * s), "pos": (0, 0, -0.14)}
        pose["Neck"] = (-lean + 2, 0, 5 * s)
        c.key(t, pose, ease="Sine.InOut")
    for t in (0.125, 0.375):
        c.key(t, {"RootJoint": {"rot": (lean, 0, 0), "pos": (0, 0, 0.12)}, "Neck": (-lean + 2, 0, 0)}, ease="Sine.InOut")

    # ------------------------------------------------------------------ Jump: tuck and spread the arms
    c = kit.clip("Jump", duration=0.35, looped=False)
    c.key(0.0, {
        "Right Hip": (0, 0, 0), "Left Hip": (0, 0, 0),
        "Right Shoulder": (0, 0, 0), "Left Shoulder": (0, 0, 0),
        "RootJoint": (0, 0, 0), "Neck": (0, 0, 0),
    }, ease="Quad.Out")
    c.key(0.35, {
        "Right Hip": (-4, 0, 38), "Left Hip": (-4, 0, 8),
        "Right Shoulder": (-28, 0, 22), "Left Shoulder": (-28, 0, -22),
        "RootJoint": (6, 0, 0), "Neck": (-6, 0, 0),
    }, ease="Linear")

    # ------------------------------------------------------------------ Fall: arms up and out, legs apart
    c = kit.clip("Fall", duration=0.8, looped=True)
    for t, k in ((0.0, 0.0), (0.4, 1.0)):
        c.key(t, {
            "Right Shoulder": (-55 - 8 * k, 0, 18 + 6 * k), "Left Shoulder": (-55 - 8 * k, 0, -18 - 6 * k),
            "Right Hip": (-6, 0, 18 + 6 * k), "Left Hip": (-6, 0, 10 - 6 * k),
            "RootJoint": (-4, 0, 0), "Neck": (-10, 0, 0),
        }, ease="Sine.InOut")


# ---------------------------------------------------------------------- reference style (Motion Reference revised)
# Walk, Run, Jump and Fall re-authored from the reference's movement shots (animation/refstyle.py). Unarmed: legs, torso and both arms.
import refstyle  # noqa: E402

_build_authored = build


def build(kit):
    _build_authored(kit)
    refstyle.restyle_move(kit, ("Walk", "Run", "Jump", "Fall"), with_arms=True, keep_stance=False)
