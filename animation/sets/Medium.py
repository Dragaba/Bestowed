"""Medium: the one clip set every Medium sword plays (weapons differ only in stats and windup length).

  M1_1..M1_4  the WarriorCombo reference frame for frame (two hands): diagonal cut, level backhand,
              overhand, front kick (see build() at the end)
  Critical / Equip / Unequip  authored in RecruitMedium.py
  Hold   the WarriorCombo guard (frame 0): two hands, blade raised on the right
  (The HOLD below is the old one-handed guard; build() replaces the clip.)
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
    "Right Shoulder": (-8, 4, 38),
    "RightGrip": (0, 0, -20),
    "Left Shoulder": (-4, 0, 22),
}


def build(kit):
    # ------------------------------------------------------------------ Hold
    c = kit.clip("Hold", duration=2.2, looped=True)
    c.key(0.0, HOLD, ease="Sine.InOut")
    c.key(1.1, kit.merge(HOLD, {
        "RootJoint": (3, 0, 13),
        "Right Shoulder": (-8, 3, 40),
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
            "Right Shoulder": (-10, 4, 18 - 12 * s),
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


# ---------------------------------------------------------------------- reference style (Motion Reference revised)
# Walk and Run legs and torso re-authored from the reference's movement shots (animation/refstyle.py). The class stance and the carried-sword arms are kept.
import refstyle  # noqa: E402

_build_authored = build


def build(kit):
    _build_authored(kit)
    refstyle.restyle_move(kit, ("Walk", "Run"))
    # One set per weapon type: every Medium weapon plays these clips.
    import classsets
    # Critical, Equip and Unequip are authored in RecruitMedium.py (not built as a set of its own).
    classsets.adopt(kit, classsets.set_module("RecruitMedium"), ("Critical", "Equip", "Unequip"))
    # Hold and the M1 chain are the approved WarriorCombo, frame for frame
    # (animation/sets/WarriorCombo.py, preview in animation/previews/WarriorSlash/).
    combo = classsets.load_action(COMBO_BLEND, COMBO_ACTION)
    for name, first, last, windup_end, strike_end in COMBO:
        classsets.bake_action(kit, combo, name, first, last,
                              {"WindupEnd": windup_end, "StrikeEnd": strike_end})
    # Hold is the guard the combo starts and ends in (frame 0); the legs stay with Idle / Walk.
    refstyle._drop(kit, {"Hold"})
    kit.clip("Hold", 2.0, True).key(0.0, classsets.sample(combo, 0, HOLD_JOINTS), ease="Linear")
    bpy.data.actions.remove(combo)


# WarriorCombo at 60 fps: 1 diagonal cut, 2 level backhand, 3 overhand, 4 front kick.
# (clip, first frame, last frame, WindupEnd frame, StrikeEnd frame). Each clip starts where the
# previous one ends, so a chained combo plays the reference without a seam.
COMBO_BLEND, COMBO_ACTION = "WarriorCombo", "Three cuts and a front kick"
COMBO = [
    ("M1_1", 0, 66, 37, 52),
    ("M1_2", 66, 122, 88, 107),
    ("M1_3", 122, 179, 148, 173),
    ("M1_4", 179, 266, 213, 228),
]
HOLD_JOINTS = ("RootJoint", "Neck", "Right Shoulder", "Left Shoulder", "RightGrip")
import bpy  # noqa: E402
