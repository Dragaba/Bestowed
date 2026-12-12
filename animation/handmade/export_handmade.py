"""Exports the hand-animated actions of a rig file to the game's clip modules.

    blender -b animation/handmade/Rig_Light.blend --python-exit-code 1 --python animation/handmade/export_handmade.py -- [--only M1_1,M1_2] [--out DIR] [--include-drafts]

Writes  src/shared/AnimationClips/<Set>/<Clip>.luau  for every action in the file that has keys
(empty placeholder actions are skipped, so unfinished clips keep the old generated version).
Actions with the custom property draft = True (made by draft_style.py) are skipped too, unless
--include-drafts is passed: delete the property once a draft is finished.
Uses export_clips.collect, so timing, easing and Bezier baking match make_set exactly.
Clip length = the action's Manual Frame Range end; markers = the action's pose markers.

Hand-made clips get their own header, so make_set never prunes them. But if the set script
(animation/sets/<Set>.py) still defines a clip with the same name, running make_set for that set
rewrites it: remove the clip from the script once you animate it by hand.
"""

import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import r6  # noqa: E402
import export_clips  # noqa: E402
from clipkit import channelbag  # noqa: E402

HEADER = "-- Hand-animated in animation/handmade/%s. Do not edit by hand:\n-- change it in Blender and run animation/handmade/export_handmade.py\n"


def _args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = {"only": None, "out": r6.CLIPS_DIR, "drafts": False}
    i = 0
    while i < len(argv):
        if argv[i] == "--include-drafts":
            out["drafts"] = True
        elif argv[i] == "--only":
            out["only"] = set(argv[i + 1].split(","))
            i += 1
        elif argv[i] == "--out":
            out["out"] = argv[i + 1]
            i += 1
        i += 1
    return out


def main():
    a = _args()
    arm = bpy.data.objects.get("R6")
    if arm is None:
        raise SystemExit("no R6 armature: open a Rig_*.blend file")
    source = os.path.basename(bpy.data.filepath)
    errors = 0
    done = 0
    for act in bpy.data.actions:
        clip_name = act.get("clip")
        set_name = act.get("set")
        if not clip_name or not set_name:
            continue
        if a["only"] and clip_name not in a["only"]:
            continue
        bag = channelbag(act)
        if bag is None or not any(fc.data_path.startswith('pose.bones["') for fc in bag.fcurves):
            print("skip  %-8s %-10s (no keys yet)" % (set_name, clip_name))
            continue
        if act.get("draft") and not a["drafts"]:
            print("skip  %-8s %-10s (draft: delete the action's 'draft' property when it's done, "
                  "or pass --include-drafts)" % (set_name, clip_name))
            continue
        clip = export_clips.collect(arm, act)
        clip["name"] = clip_name
        if clip_name in r6.ATTACK_CLIPS:
            m = clip["markers"]
            w, s = m.get("WindupEnd"), m.get("StrikeEnd")
            if w is None or s is None or not (0 < w < s <= clip["duration"] + 1e-6):
                print("ERROR %-8s %-10s needs markers 0 < WindupEnd < StrikeEnd <= length (got %s)"
                      % (set_name, clip_name, m))
                errors += 1
                continue
        text = export_clips.to_luau(clip, set_name, source)
        body = text.split("\n", 2)[2]  # drop the make_set header
        folder = os.path.join(a["out"], set_name)
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, clip_name + ".luau")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(HEADER % source + body)
        done += 1
        print("wrote %-8s %-10s %.3fs  joints: %s  markers: %s" % (
            set_name, clip_name, clip["duration"], ", ".join(clip["joints"]), clip["markers"]))
    if arm.animation_data:
        arm.animation_data.action = None
    print("RESULT: %s (%d exported, %d errors)" % ("FAILED" if errors else "OK", done, errors))
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
