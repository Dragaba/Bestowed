"""One command per clip set:

    blender -b --python-exit-code 1 --python animation/make_set.py -- <SetName> [options]

  1. builds the R6 rig (build_rig.py) and attaches the set's preview sword,
  2. runs animation/sets/<SetName>.py  (its build(kit) defines the clips, see clipkit.py),
  3. checks every clip (markers, timing, joints, blade / arm clipping, feet, two-handed grip),
  4. exports  src/shared/AnimationClips/<SET>/<Clip>.luau  (export_clips.py),
  5. renders  animation/previews/<SET>/<Clip>.png  contact sheets (render_preview.py),
  6. saves    animation/blend/<SET>.blend  (open it in Blender to scrub the actions).

Options:
  --no-render        skip the preview renders (fast check + export)
  --check            check only: no export, no renders, no .blend
  --only A,B         only render these clips (all clips are still checked and exported)

A set script may define (module-level):
  SET = "RecruitMedium"         folder name under AnimationClips (default: the script's name)
  WEAPON = "04_Recruit_Medium"   sword GLB (file name without .glb) shown in the right hand; None = no sword
  TWO_HANDED = False             also check the left hand stays on the grip in attacks / Hold / Block
  PREVIEW = {"M1_1": [0, "WindupEnd", 0.3, "StrikeEnd", "end"]}   optional preview times per clip
  def build(kit): ...            required

Prints "RESULT: OK" or "RESULT: FAILED" (errors) at the end; with --python-exit-code 1 a
failure also makes Blender exit with code 1.
"""

import importlib.util
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6  # noqa: E402
import build_rig  # noqa: E402
import export_clips  # noqa: E402
import render_preview  # noqa: E402
from clipkit import Kit  # noqa: E402


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not argv:
        raise SystemExit(__doc__)
    opts = {"set": argv[0], "render": True, "check": False, "only": None}
    i = 1
    while i < len(argv):
        a = argv[i]
        if a == "--no-render":
            opts["render"] = False
        elif a == "--check":
            opts["check"] = True
            opts["render"] = False
        elif a == "--only":
            opts["only"] = set(argv[i + 1].split(","))
            i += 1
        else:
            raise SystemExit("unknown option " + a)
        i += 1
    return opts


def load_set(name):
    path = os.path.join(r6.SETS_DIR, name + ".py")
    if not os.path.exists(path):
        raise SystemExit("no set script " + path)
    spec = importlib.util.spec_from_file_location("set_" + name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, path




class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, clip, msg):
        self.errors.append("%s: %s" % (clip, msg))

    def warn(self, clip, msg):
        self.warnings.append("%s: %s" % (clip, msg))


def _box_contains(m_world_inv, half, p, shrink):
    q = m_world_inv @ p
    return all(abs(q[i]) < half[i] - shrink for i in range(3))


def _part_boxes(arm):
    """Posed world matrix inverse + half extents of the body boxes."""
    out = {}
    for name in ("Torso", "Head", "Right Leg", "Left Leg"):
        obj = bpy.data.objects.get(name)
        if obj:
            half = [d / 2 for d in obj.dimensions]
            out[name] = (obj.matrix_world.inverted(), half)
    return out


def _local_points(obj, axis, a, b, n):
    m = obj.matrix_world
    pts = []
    for i in range(n + 1):
        v = [0.0, 0.0, 0.0]
        v[axis] = a + (b - a) * i / n
        pts.append(m @ Vector(v))
    return pts


def check_clip(arm, clip, kit_clip, sword, two_handed, report):
    name = clip["name"]
    d = clip["duration"]
    m = clip["markers"]
    if name not in r6.KNOWN_CLIPS:
        report.warn(name, "not a clip name the game looks for (%s)" % ", ".join(sorted(r6.KNOWN_CLIPS)))
    if not clip["joints"]:
        report.error(name, "keys no joints")
    if name in r6.ATTACK_CLIPS:
        w, s = m.get("WindupEnd"), m.get("StrikeEnd")
        if w is None or s is None:
            report.error(name, "attack clips need markers WindupEnd and StrikeEnd")
        elif not (0 < w < s <= d):
            report.error(name, "markers must satisfy 0 < WindupEnd (%.3f) < StrikeEnd (%.3f) <= Duration (%.3f)" % (w, s, d))
        if clip["looped"]:
            report.error(name, "attack clips must not be looped")
    if name in ("Walk", "Run", "Idle") and not clip["looped"]:
        report.warn(name, "locomotion clips should be looped")
    for joint, keys in clip["tracks"].items():
        if any(k[2] is not None and any(abs(v) > 1e-4 for v in k[2]) for k in keys) and joint != "RootJoint":
            report.warn(name, "%s has a translation (Pos); only RootJoint should move" % joint)
        if joint == "RightGrip" and sword is None:
            report.warn(name, "keys RightGrip but the set has no WEAPON (it only matters with a Tool)")
    if name in r6.ATTACK_CLIPS and "RootJoint" in clip["joints"] and not any(h in clip["joints"] for h in ("Right Hip", "Left Hip")):
        pass  # fine: pelvis lock keeps the walking legs

    # Geometry checks, sampled at 30 fps in clip time.
    arm.animation_data.action = kit_clip.action
    build_rig.set_pelvis_lock(arm, kit_clip.action)
    scene = bpy.context.scene
    n = max(2, int(d * 30))
    hits = {}
    torso = bpy.data.objects.get("Torso")
    rarm = bpy.data.objects.get("Right Arm")
    larm = bpy.data.objects.get("Left Arm")
    legs = [bpy.data.objects.get("Right Leg"), bpy.data.objects.get("Left Leg")]
    for i in range(n + 1):
        t = d * i / n
        f = t * r6.FPS
        scene.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
        boxes = _part_boxes(arm)

        def flag(kind, t=t):
            if kind not in hits:
                hits[kind] = [t, t, 0]
            hits[kind][1] = t
            hits[kind][2] += 1

        if sword is not None:
            # Blade samples from the guard to the tip (sword local +Z in the pack's space).
            tip = float(sword.get("tip", 3.0))
            for p in _local_points(sword, 2, 0.45, tip, 10):
                if p.z < -0.05:
                    flag("blade goes below the floor")
                for part in ("Torso", "Head", "Right Leg", "Left Leg"):
                    if part in boxes and _box_contains(boxes[part][0], boxes[part][1], p, 0.08):
                        flag("blade passes through " + part)
        # Arms through the torso (upper half of the arm is allowed to touch at the shoulder).
        for limb in (rarm, larm):
            if limb is None or "Torso" not in boxes:
                continue
            for p in _local_points(limb, 1, -0.2, -1.0, 4):
                if _box_contains(boxes["Torso"][0], boxes["Torso"][1], p, 0.12):
                    flag(limb.name + " passes through the Torso")
        # Feet below the floor (not for airborne clips).
        for leg in (legs if name not in ("Jump", "Fall") else []):
            if leg is None:
                continue
            foot = leg.matrix_world @ Vector((0, -1.0, 0))
            if foot.z < -0.15:
                flag(leg.name + " goes below the floor")
        if two_handed and sword is not None and name in (r6.ATTACK_CLIPS | {"Hold", "Block"}):
            left_hand = (larm.matrix_world @ Vector((0, -0.75, 0))) if larm else None
            target = sword.matrix_world @ Vector((0, 0, -0.55))  # below the right hand on the grip
            if left_hand is not None and (left_hand - target).length > 0.5:
                flag("left hand off the grip (> 0.5 studs)")
    for kind, (t0, t1, count) in hits.items():
        report.warn(name, "%s at %.2f-%.2f s (%d samples)" % (kind, t0, t1, count))
    arm.animation_data.action = None


def timing_table(set_name, clips, report):
    """How the attack clips get stretched for every weapon that uses this set."""
    timings = r6.load_timings()
    lines = []
    for weapon_id, t in sorted(timings.items()):
        cls = t["Class"]
        unarmed = weapon_id == "Fists"
        chain = ["Fists", "Shared", "Default"] if unarmed else [weapon_id, cls, "Fists", "Shared", "Default"]
        if set_name not in chain:
            continue
        for clip in clips:
            name = clip["name"]
            if name not in r6.ATTACK_CLIPS:
                continue
            m = clip["markers"]
            if "WindupEnd" not in m or "StrikeEnd" not in m:
                continue
            if name == "Critical":
                a = t["Critical"]
            else:
                idx = int(name.split("_")[1])
                if idx > len(t["M1"]):
                    continue
                a = t["M1"][idx - 1]
            w, s, d = m["WindupEnd"], m["StrikeEnd"], clip["duration"]
            fw = a["Windup"] / w
            fa = a["Active"] / (s - w)
            fr = a["Recovery"] / max(d - s, 1e-3)
            lines.append("  %-19s %-8s windup %.2fs x%.2f  strike %.2fs x%.2f  recovery %.2fs x%.2f  path %s"
                         % (weapon_id, name, a["Windup"], fw, a["Active"], fa, a["Recovery"], fr, _path(a["Path"])))
            for label, f in (("windup", fw), ("strike", fa), ("recovery", fr)):
                if f > 3 or f < 0.33:
                    report.warn(name, "%s %s is stretched x%.2f for %s; author it closer to %.2f s"
                                % (label, "segment", f, weapon_id, {"windup": a["Windup"], "strike": a["Active"], "recovery": a["Recovery"]}[label]))
    return lines


def _path(p):
    if p["Type"] == "Thrust":
        return "Thrust"
    return "%s %s -> %s" % (p["Type"], p["From"], p["To"])


def main():
    opts = parse_args()
    mod, path = load_set(opts["set"])
    set_name = getattr(mod, "SET", opts["set"])
    weapon = getattr(mod, "WEAPON", None)
    two_handed = bool(getattr(mod, "TWO_HANDED", False))
    preview = getattr(mod, "PREVIEW", {})

    build_rig.reset_scene()
    arm = build_rig.build()
    sword = None
    if weapon:
        sword, _ = build_rig.attach_sword(arm, weapon, "Right")
    kit = Kit(arm, set_name)
    mod.build(kit)
    kit.finalize()

    report = Report()
    actions = [c.action for c in kit.clips]
    clips = [export_clips.collect(arm, a) for a in actions]
    for clip, kc in zip(clips, kit.clips):
        check_clip(arm, clip, kc, sword, two_handed, report)
    table = timing_table(set_name, clips, report)

    source = "animation/sets/" + os.path.basename(path)
    if not opts["check"]:
        export_clips.export_set(arm, set_name, actions, source)
        if opts["render"]:
            out_dir = os.path.join(r6.PREVIEW_DIR, set_name)
            render_preview.render_rest(arm, os.path.join(out_dir, "_rest.png"))
            for c in kit.clips:
                if opts["only"] and c.name not in opts["only"]:
                    continue
                render_preview.render_clip(arm, c.action, os.path.join(out_dir, c.name + ".png"), preview.get(c.name))
        os.makedirs(r6.BLEND_DIR, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(r6.BLEND_DIR, set_name + ".blend"))

    print("")
    print("==== set %s (%s): %d clips" % (set_name, source, len(clips)))
    for c in clips:
        marks = ", ".join("%s=%.3f" % (k, v) for k, v in sorted(c["markers"].items(), key=lambda kv: kv[1])) or "-"
        print("  %-12s %.3fs %-7s markers %s  joints %s" % (
            c["name"], c["duration"], "looped" if c["looped"] else "", marks, ", ".join(c["joints"])))
    if table:
        print("  in game (server timing -> stretch factor of each clip segment):")
        for line in table:
            print(line)
    for w in report.warnings:
        print("WARNING " + w)
    for e in report.errors:
        print("ERROR " + e)
    if not opts["check"]:
        print("exported to " + os.path.join(r6.CLIPS_DIR, set_name))
        if opts["render"]:
            print("previews in " + os.path.join(r6.PREVIEW_DIR, set_name))
    print("RESULT: " + ("FAILED" if report.errors else "OK"))
    if report.errors:
        raise SystemExit(1)


main()
