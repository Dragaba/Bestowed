"""Light: class set shared by every dagger / short sword (one-handed, fast, agile).

Clips here: Idle, Walk, Run, Block (+ a class Hold used by any Light weapon without its own).
The per-weapon sets (SilverScout, Needle, Swiftsilver) import the helpers below.

Stance philosophy (see AUTHORING.md section 5):
  * A drawn weapon's Hold clip sits ABOVE locomotion and overrides whole joints, so Hold must not key
    RootJoint (it would erase the walk bob). The low, angled fencer's stance (torso turned left so the
    sword shoulder leads, torso dropped CROUCH studs, right foot forward / left foot back) therefore
    lives in Idle and Walk. Every attack clip keys RootJoint with the same CROUCH drop so the
    torso does not pop up when an attack starts (the legs keep the locomotion pose through the pelvis lock).
  * R6 legs are rigid, so "knees bent" = a wide staggered stance + a lowered torso: a leg rotated by
    t degrees lifts its foot 2*(1-cos t) studs, and the torso drop brings it back to the floor.
  * Light weapon: dagger low and forward, off hand up as a guard / counterbalance.

Server timing for the Light class (per weapon in attack_timings.json, scaled by weapon Speed):
    M1_1..M1_3 windup 0.15  active 0.10  recovery 0.12   paths: Sweep -60->60, 60->-60, Thrust
    M1_4       windup 0.15  active 0.10  recovery 0.35   path:  Sweep -70->70
    Critical   windup 0.30  active 0.10  recovery 0.30   path:  Thrust ("Quick Stab")
"""

import math

import bpy

SET = "Light"
WEAPON = "01_Silver_Scout"
TWO_HANDED = False

CROUCH = -0.10          # torso height offset of the stance (studs)
LEAN = 3                # stance torso lean (deg)
TURN = 12               # stance torso turn to the left (deg): sword shoulder leads


# --------------------------------------------------------------------------- pipeline workaround
def _reset_pose_before_frame(*_):
    """make_set's check pass leaves the last evaluated pose on every joint a clip does not key, so
    previews and clipping checks of upper-body clips would show the previous clip's legs. Zero every
    pose bone before each frame evaluation (keyed channels are then written by the action)."""
    for ob in bpy.data.objects:
        if ob.type == "ARMATURE" and ob.pose:
            for pb in ob.pose.bones:
                pb.rotation_euler = (0.0, 0.0, 0.0)
                pb.location = (0.0, 0.0, 0.0)


_reset_pose_before_frame.__name__ = "bestowed_reset_pose_before_frame"
bpy.app.handlers.frame_change_pre[:] = [h for h in bpy.app.handlers.frame_change_pre
                                        if getattr(h, "__name__", "") != _reset_pose_before_frame.__name__]
bpy.app.handlers.frame_change_pre.append(_reset_pose_before_frame)


# --------------------------------------------------------------------------- helpers
def root(rot, dz=0.0, dy=0.0, dx=0.0):
    """RootJoint value: rotation + the stance crouch (plus an extra offset). pos: X left, Y back, Z up."""
    return {"rot": rot, "pos": (dx, dy, CROUCH + dz)}


def pose(rt=None, neck=None, rs=None, grip=None, ls=None, hips=None):
    """Build a pose. rt may be a rotation tuple (the crouch is added) or a full RootJoint dict."""
    p = {}
    if rt is not None:
        p["RootJoint"] = root(rt) if isinstance(rt, tuple) else rt
    if neck is not None:
        p["Neck"] = neck
    if rs is not None:
        p["Right Shoulder"] = rs
    if grip is not None:
        p["RightGrip"] = grip
    if ls is not None:
        p["Left Shoulder"] = ls
    if hips is not None:
        p.update(hips)
    return p


def hips(right_fwd, left_back, lean=0.0):
    """Legs: right leg forward by right_fwd, left leg back by left_back (deg); lean = torso lean to cancel."""
    return {"Right Hip": (0, 0, right_fwd + lean), "Left Hip": (0, 0, left_back - lean)}


STANCE_HIPS = hips(18, 14, LEAN)
STANCE_ROOT = (LEAN, 0, TURN)

# Upper-body stance: dagger low and forward (blade ~35 deg up), off hand up as a guard.
HOLD_ARMS = {
    "Neck": (0, 0, -TURN),
    "Right Shoulder": (-8, -8, 40),
    "RightGrip": (0, 0, 6),
    "Left Shoulder": (-18, 0, -34),
}
HOLD_ARMS_B = {      # breathing: the guard rises a little, the blade tip dips
    "Neck": (1, 0, -TURN),
    "Right Shoulder": (-8, -8, 43),
    "RightGrip": (0, 0, 8),
    "Left Shoulder": (-19, 0, -38),
}
HOLD = dict(HOLD_ARMS, RootJoint=root(STANCE_ROOT))   # what an attack starts from (stance torso + arms)


def merge(*ps):
    out = {}
    for p in ps:
        out.update(p)
    return out


def hold_clip(kit, arms=HOLD_ARMS, arms_b=HOLD_ARMS_B, duration=1.6):
    """Looped Hold (arms + grip + neck only: see the module docstring)."""
    c = kit.clip("Hold", duration=duration, looped=True)
    c.key(0.0, arms, ease="Sine.InOut")
    c.key(duration / 2, arms_b, ease="Sine.InOut")
    return c


# --------------------------------------------------------------------------- build
def build(kit):
    hold_clip(kit)

    # ------------------------------------------------------------------ Idle: weight shifts in a low stance
    c = kit.clip("Idle", duration=1.6, looped=True)
    c.key(0.0, merge(pose(rt={"rot": STANCE_ROOT, "pos": (0, 0, CROUCH)}, neck=(0, 0, -TURN)), STANCE_HIPS),
          ease="Sine.InOut")
    c.key(0.8, merge(pose(rt={"rot": (LEAN + 1, 0, TURN + 1), "pos": (0, 0, CROUCH - 0.035)},
                          neck=(1, 0, -TURN - 1)), hips(19, 15, LEAN + 1)), ease="Sine.InOut")

    # ------------------------------------------------------------------ Walk: quick, springy, low
    # Hold covers the arms; Walk keys the legs, the torso bob / sway and the head.
    c = kit.clip("Walk", duration=0.64, looped=True)
    swing = 27
    for t, s in ((0.0, 1), (0.32, -1)):
        c.key(t, {
            "Right Hip": (0, 0, swing * s + LEAN), "Left Hip": (0, 0, swing * s - LEAN),
            "RootJoint": {"rot": (LEAN + 1, 0, TURN - 4 * s), "pos": (0, 0, CROUCH - 0.18)},
            "Neck": (0, 0, -TURN + 4 * s),
        }, ease="Sine.InOut")
    for t in (0.16, 0.48):   # passing: legs under the body, torso up
        c.key(t, {
            "RootJoint": {"rot": (LEAN + 2, 0, TURN), "pos": (0, 0, CROUCH + 0.04)},
            "Neck": (0, 0, -TURN),
        }, ease="Sine.InOut")

    # ------------------------------------------------------------------ Run: low sprint, dagger trailing back, off arm pumping
    # Hold is off while running, so Run keys the whole body.
    c = kit.clip("Run", duration=0.48, looped=True)
    lean = 20
    for t, s in ((0.0, 1), (0.24, -1)):
        c.key(t, {
            "Right Hip": (0, 0, 48 * s + lean), "Left Hip": (0, 0, 48 * s - lean),
            "RootJoint": {"rot": (lean, 0, 7 * s + 4), "pos": (0, 0, -0.34)},
            "Neck": (-lean + 4, 0, -4 * s),
            "Right Shoulder": (-8, 0, -22 - 14 * s),
            "RightGrip": (0, 0, 104 + 8 * s),
            "Left Shoulder": (-8, 0, -64 * s),
        }, ease="Sine.InOut")
    for t in (0.12, 0.36):
        c.key(t, {"RootJoint": {"rot": (lean + 1, 0, 4), "pos": (0, 0, -0.10)}, "Neck": (-lean + 4, 0, 0)},
              ease="Sine.InOut")

    # ------------------------------------------------------------------ Block: crouched, dagger up and across, edge out
    c = kit.clip("Block", duration=1.4, looped=True)
    guard = pose(rt=root((9, 0, 16), dz=-0.08), neck=(5, 0, -16),
                 rs=(-2, 28, 80), grip=(32, 0, -16), ls=(-26, 0, 28))
    guard_b = pose(rt=root((10, 0, 16), dz=-0.11), neck=(5, 0, -16),
                   rs=(-2, 29, 82), grip=(32, 0, -14), ls=(-27, 0, 30))
    c.key(0.0, guard, ease="Sine.InOut")
    c.key(0.7, guard_b, ease="Sine.InOut")


PREVIEW = {}
