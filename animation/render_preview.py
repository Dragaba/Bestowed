"""Small Workbench renders of chosen clip times, as one contact sheet per clip:

    animation/previews/<Set>/<Clip>.png    (+ <Clip>.txt listing the times of the columns)

Columns are the chosen times, left to right. Rows (all orthographic, same scale for every clip):
    1. three-quarter view from the character's front-right (the sword arm side)
    2. side view from the character's right
    3. top view (front of the character at the bottom of the tile)
Colors: torso blue with a yellow chest stripe (front), right arm red, left arm blue, nose on the face.

Default times: attacks  start, mid-windup, WindupEnd, mid-strike, StrikeEnd, mid-recovery, end;
other clips 6 evenly spaced (loops leave out the end, which equals the start).
The times are CLIP times; in game the attack segments are stretched to the server timing.

Run alone on a saved .blend:
    blender -b animation/blend/<Set>.blend --python animation/render_preview.py -- <Set> [Clip ...]
"""

import math
import os
import sys
import tempfile

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r6  # noqa: E402

TILE = 240
VIEWS = [
    # (camera location, look-at, ortho scale)
    ((-7.0, -9.0, 5.5), (0.0, -0.8, 2.6), 9.5),
    ((-12.0, -0.8, 3.0), (0.0, -0.8, 2.6), 9.5),
    ((0.0, -1.5, 14.0), (0.0, -1.5, 2.0), 11.5),
]


def default_times(action):
    d = float(action.get("duration", 1.0))
    looped = bool(action.get("looped", False))
    w = action.get("marker_WindupEnd")
    s = action.get("marker_StrikeEnd")
    if w is not None and s is not None:
        return [0.0, w * 0.5, w, (w + s) / 2, s, s + (d - s) * 0.5, d]
    n = 6
    if looped:
        return [d * i / n for i in range(n)]
    return [d * i / (n - 1) for i in range(n)]


def resolve_times(action, times):
    """times may mix seconds and labels: "start", "end", marker names."""
    if not times:
        return default_times(action)
    d = float(action.get("duration", 1.0))
    out = []
    for t in times:
        if isinstance(t, str):
            if t == "start":
                out.append(0.0)
            elif t == "end":
                out.append(d)
            elif ("marker_" + t) in action:
                out.append(float(action["marker_" + t]))
            else:
                raise ValueError("unknown preview time %r for %s" % (t, action.name))
        else:
            out.append(float(t))
    return out


def _setup_scene():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = TILE
    scene.render.resolution_y = TILE
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "MATERIAL"
    shading.show_shadows = True
    shading.show_object_outline = True
    shading.background_type = "VIEWPORT"
    shading.background_color = (0.82, 0.84, 0.88)
    cam = bpy.data.objects.get("PreviewCam")
    if cam is None:
        cam = bpy.data.objects.new("PreviewCam", bpy.data.cameras.new("PreviewCam"))
        scene.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    scene.camera = cam
    return scene, cam


def _aim(cam, loc, target, scale):
    cam.location = loc
    direction = Vector(target) - Vector(loc)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = direction.to_track_quat("-Z", "Y")
    cam.data.ortho_scale = scale


def _set_time(scene, t):
    frame = t * r6.FPS
    scene.frame_set(int(math.floor(frame)), subframe=frame - math.floor(frame))


def render_clip(arm, action, out_png, times=None):
    import numpy as np

    scene, cam = _setup_scene()
    arm.animation_data_create()
    arm.animation_data.action = action
    import build_rig
    build_rig.set_pelvis_lock(arm, action)
    times = resolve_times(action, times)
    tmp = tempfile.mkdtemp(prefix="bestowed_preview_")
    rows = []
    for vi, (loc, target, scale) in enumerate(VIEWS):
        _aim(cam, loc, target, scale)
        tiles = []
        for ti, t in enumerate(times):
            _set_time(scene, t)
            path = os.path.join(tmp, "v%d_%d.png" % (vi, ti))
            scene.render.filepath = path
            bpy.ops.render.render(write_still=True)
            img = bpy.data.images.load(path)
            px = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)
            bpy.data.images.remove(img)
            # 2 px dark border on the right of each tile
            px[:, -2:, :3] = 0.25
            tiles.append(px)
        rows.append(np.concatenate(tiles, axis=1))
    # Blender images are bottom-up: the first view goes at the top.
    sheet = np.concatenate(list(reversed(rows)), axis=0)
    h, w = sheet.shape[0], sheet.shape[1]
    out = bpy.data.images.new("sheet", width=w, height=h, alpha=True)
    out.pixels = sheet.ravel().tolist()
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    out.filepath_raw = out_png
    out.file_format = "PNG"
    out.save()
    bpy.data.images.remove(out)
    with open(os.path.splitext(out_png)[0] + ".txt", "w", encoding="utf-8") as f:
        f.write("columns (clip seconds): " + ", ".join("%.3f" % t for t in times) + "\n")
        f.write("rows: 3/4 front-right, right side, top\n")
    arm.animation_data.action = None
    _set_time(scene, 0)
    return out_png


def render_rest(arm, out_png):
    """The rest pose with whatever is attached (grip check)."""
    act = bpy.data.actions.new("_rest")
    act["duration"] = 0.0
    try:
        return render_clip(arm, act, out_png, [0.0])
    finally:
        bpy.data.actions.remove(act)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not argv:
        raise SystemExit("usage: blender -b <file.blend> --python render_preview.py -- <Set> [Clip ...]")
    set_name, only = argv[0], set(argv[1:])
    armature = bpy.data.objects["R6"]
    for a in bpy.data.actions:
        if a.get("set") == set_name and (not only or a.get("clip") in only):
            print(render_clip(armature, a, os.path.join(r6.PREVIEW_DIR, set_name, a["clip"] + ".png")))
