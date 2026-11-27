"""Medium: class set shared by every one-handed sword (balanced swordsman).

Fallback for any Medium weapon without its own clip (WatchmanMedium / WayfarerMedium / RecruitMedium
define their own attacks, Hold, Equip, Unequip). It supplies the stance and the moving parts:

  Hold   middle guard: blade up and angled at the target, sword elbow bent, off hand back for balance
  Idle   (weapon out) staggered, grounded stance: sword foot forward, legs only; Hold owns the arms
  Walk   composed stalking step, torso counter-twisting against the stride (legs + torso only)
  Run    sword carried high at the side with blade up, pumping with the stride (whole body)
  Block  parry guard: blade near-vertical in front of the face, off hand braced out front
"""

SET = "Medium"
WEAPON = "05_Watchman_Medium"
TWO_HANDED = False

# Middle guard. Blade pitch = Right Shoulder Z - RightGrip Z = 38 + 20 = ~58 deg up.
HOLD = {
    "RootJoint": (2, 0, 14),
    "Neck": (0, 0, -12),
    "Right Shoulder": (-8, 14, 38),
    "RightGrip": (0, 0, -20),
    "Left Shoulder": (-4, 0, 22),
}


def build(kit):
    # ------------------------------------------------------------------ Hold
    c = kit.clip("Hold", duration=2.2, looped=True)
    c.key(0.0, HOLD, ease="Sine.InOut")
    c.key(1.1, kit.merge(HOLD, {
        "RootJoint": (3, 0, 13),
        "Right Shoulder": (-8, 13, 40),
        "RightGrip": (0, 0, -21),
        "Left Shoulder": (-4, 0, 24),
    }), ease="Sine.InOut")

    # ------------------------------------------------------------------ Idle (weapon out): stance legs
    # sword foot forward, weight settled; the torso breathes. Hold covers the arms.
    c = kit.clip("Idle", duration=2.2, looped=True)
    stance = {"Right Hip": (0, 0, 9), "Left Hip": (0, 0, 7)}
    c.key(0.0, kit.merge(stance, {"RootJoint": {"rot": (2, 0, 14), "pos": (0, 0, 0)}}), ease="Sine.InOut")
    c.key(1.1, kit.merge(stance, {"RootJoint": {"rot": (3, 0, 13), "pos": (0, 0, 0.03)}}), ease="Sine.InOut")

    # ------------------------------------------------------------------ Walk: legs + torso only
    c = kit.clip("Walk", duration=0.72, looped=True)
    for t, s in ((0.0, 1), (0.36, -1)):
        c.key(t, {
            "Right Hip": (0, 0, 30 * s + 3), "Left Hip": (0, 0, 30 * s - 3),
            "RootJoint": {"rot": (3, 3 * s, 14 - 5 * s), "pos": (0, 0, -0.06)},
        }, ease="Sine.InOut")
    for t in (0.18, 0.54):
        c.key(t, {"RootJoint": {"rot": (3, 0, 14), "pos": (0, 0, 0.06)}}, ease="Sine.InOut")

    # ------------------------------------------------------------------ Run: sword carried up, blade forward
    c = kit.clip("Run", duration=0.5, looped=True)
    lean = 16
    for t, s in ((0.0, 1), (0.25, -1)):
        c.key(t, {
            "Right Hip": (0, 0, 48 * s + lean), "Left Hip": (0, 0, 48 * s - lean),
            "RootJoint": {"rot": (lean, 3 * s, -6 * s + 6), "pos": (0, 0, -0.14)},
            "Neck": (-lean + 4, 0, 4 * s - 6),
            "Right Shoulder": (-10, 10, 18 - 12 * s),
            "RightGrip": (0, 0, -52),
            "Left Shoulder": (-6, 0, -56 * s),
        }, ease="Sine.InOut")
    for t in (0.125, 0.375):
        c.key(t, {"RootJoint": {"rot": (lean, 0, 6), "pos": (0, 0, 0.12)}, "Neck": (-lean + 4, 0, -6)},
              ease="Sine.InOut")

    # ------------------------------------------------------------------ Block: vertical parry guard
    c = kit.clip("Block", duration=1.6, looped=True)
    guard = {
        "RootJoint": (6, 0, 8),
        "Neck": (4, 0, -6),
        "Right Shoulder": (-4, 38, 96),
        "RightGrip": (10, 0, 12),
        "Left Shoulder": (-14, -20, -72),
    }
    c.key(0.0, guard, ease="Sine.InOut")
    c.key(0.8, kit.merge(guard, {"RootJoint": (7, 0, 8), "Right Shoulder": (-4, 38, 98)}), ease="Sine.InOut")
