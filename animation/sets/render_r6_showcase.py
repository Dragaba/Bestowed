"""Render the R6 showcase after generating its four sets with make_set.py.

blender -b --python-exit-code 1 --python animation/sets/render_r6_showcase.py
Add `-- --still` for a seven-shot review without encoding the video.
"""

import math
from pathlib import Path
import re
import sys

import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_rig
from clipkit import channelbag
import r6
from sets import R6ShowcaseDagger, R6ShowcaseHeavy, R6ShowcaseMovement, R6ShowcaseSword


FPS = 30
WIDTH, HEIGHT = 960, 540
OUT = Path(r6.PREVIEW_DIR) / "R6Showcase"
ATTACKS = ["M1_1", "M1_2", "M1_3", "M1_4", "Flourish"]
WEAPONS = [
    ("Dagger", R6ShowcaseDagger, (0.24, 0.84, 0.77, 1), 12.2),
    ("Sword", R6ShowcaseSword, (0.44, 0.65, 1.0, 1), 16.7),
    ("Greatsword", R6ShowcaseHeavy, (1.0, 0.64, 0.32, 1), 24.0),
]
MOVEMENT = [
    ("Walk", "Loop", 2.16), ("Run", "Loop", 2.0),
    ("Crouch", "Held stance", 2.1), ("Jump", "Takeoff / apex / landing", 1.8),
]
CURVE = re.compile(r'pose\.bones\["([^"]+)"\]\.(rotation_euler|location)')
IDENTITY = Matrix.Identity(4)


class Motion:
    def __init__(self, action):
        self.duration = float(action["duration"])
        self.looped = bool(action["looped"])
        self.markers = {key.removeprefix("marker_"): action[key] for key in action.keys() if key.startswith("marker_")}
        self.strike = self.markers.get("WindupEnd")
        self.tracks = {}
        for curve in channelbag(action).fcurves:
            match = CURVE.fullmatch(curve.data_path)
            if match:
                joint, prop = match.groups()
                self.tracks.setdefault(joint, []).append((prop, curve))

    def sample(self, arm, t):
        frame = (t % self.duration if self.looped else min(t, self.duration)) * r6.FPS
        pose = {}
        for joint in r6.JOINTS:
            rotation, translation = [0, 0, 0], [0, 0, 0]
            for prop, curve in self.tracks.get(joint, []):
                values = rotation if prop == "rotation_euler" else translation
                values[curve.array_index] = curve.evaluate(frame)
            pose[joint] = Matrix.Translation(translation) @ Euler(rotation, "ZYX").to_matrix().to_4x4()

        root = arm.data.bones["RootJoint"].matrix_local
        for hip in ("Right Hip", "Left Hip"):
            if "RootJoint" in self.tracks and hip not in self.tracks:
                rest = root.inverted() @ arm.data.bones[hip].matrix_local
                correction = rest.inverted() @ pose["RootJoint"].inverted() @ rest
                pose[hip] = correction.to_quaternion().to_matrix().to_4x4()
        return pose


def load_motions(module, names):
    path = Path(r6.BLEND_DIR) / (module.__name__.split(".")[-1] + ".blend")
    with bpy.data.libraries.load(str(path)) as (available, chosen):
        if missing := set(names) - set(available.actions):
            raise ValueError(f"{path.name} is missing {sorted(missing)}")
        chosen.actions = list(names)
    return {name: Motion(action) for name, action in zip(names, chosen.actions)}


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def mix(a, b, w):
    return {joint: a[joint].lerp(b[joint], w) for joint in r6.JOINTS}


def combat(arm, motions):
    # Each hit starts as the previous recovery ends. Blend only the boundary mismatch.
    initial = motions["M1_1"].sample(arm, 0)
    phases = [(initial, 0, math.ceil(0.27 * FPS))]
    strikes = []
    cursor = phases[0][2]
    for name in ATTACKS:
        motion = motions[name]
        length = math.ceil(motion.duration * FPS)
        if motion.strike is not None:
            strikes.append(cursor + round(motion.strike * FPS))
        else:
            flourish = cursor
        for index in range(length):
            pose = motion.sample(arm, index / FPS)
            if index < 3:
                pose = mix(initial, pose, smooth((index + 1) / 3))
            phases.append((pose, 0, 1))
        initial = motion.sample(arm, motion.duration)
        cursor += length
    phases.append((initial, 0, math.ceil(0.42 * FPS)))
    frames = [(pose, rise) for pose, rise, repeats in phases for _ in range(repeats)]
    return frames, strikes, flourish


def locomotion(arm, motions, name, duration):
    motion = motions[name]
    rest = dict.fromkeys(r6.JOINTS, IDENTITY)
    for f in range(round(duration * FPS)):
        t = f / FPS
        height = 0
        pose = motion.sample(arm, t)
        if name == "Crouch":
            depth = smooth((t - 0.15) / 0.30) * smooth((duration - 0.12 - t) / 0.30)
            pose = mix(rest, pose, depth)
        elif name == "Jump":
            flight = min(1, max(0, (t - 0.28) / 0.83))
            height = 2.05 * 4 * flight * (1 - flight)
            pose = motion.sample(arm, 0.35 * smooth(flight / 0.38))
            pose = mix(pose, rest, smooth((flight - 0.60) / 0.40))
            if t < 0.28:
                dip = smooth((t - 0.07) / 0.11) * smooth((0.28 - t) / 0.10)
            else:
                dip = 0.77 * smooth((t - 1.11) / 0.08) * smooth((1.47 - t) / 0.28)
            pose = mix(pose, motions["Crouch"].sample(arm, 0), 0.57 * dip)
        yield pose, height


def set_color(name, color):
    bpy.data.objects[name].data.materials[0].diffuse_color = color


def stage():
    floor = bpy.data.objects["Ground"]
    floor.scale = (9, 9, 1)
    set_color("Ground", (0.031, 0.045, 0.062, 1))
    set_color("Torso", (0.055, 0.19, 0.24, 1))
    set_color("Head", (0.82, 0.67, 0.49, 1))
    set_color("Chest", (0.28, 0.78, 0.72, 1))
    bpy.data.objects.remove(bpy.data.objects["Nose"], do_unlink=True)
    head = bpy.data.objects["Head"]
    face = [("Left Eye", -0.24, 0.11, 0.13, 0.16), ("Right Eye", 0.24, 0.11, 0.13, 0.16),
            ("Mouth", 0.0, -0.22, 0.24, 0.065)]
    for name, x, y, width, height in face:
        part = build_rig._box(name, (width, height, 0.015), (0.055, 0.046, 0.039, 1))
        part.parent = head
        part.location = (x, y, -0.629)
    for side in ("Right", "Left"):
        set_color(f"{side} Arm", (0.16, 0.34, 0.38, 1))
        set_color(f"{side} Leg", (0.075, 0.115, 0.16, 1))
    for axis in (0, 1):
        for i in range(-15, 16):
            pos = [0.0, 0.0, 0.003]
            pos[axis] = i * 1.5
            size = [48, 48, 0.004]
            size[axis] = 0.022 if i else 0.040
            line = build_rig._box(f"Grid {axis} {i}", size, (0.067, 0.106, 0.139, 1))
            line.location = pos


def show_between(obj, first, last):
    for frame, hidden in ((first - 1, True), (first, False), (last, False), (last + 1, True)):
        for prop in ("hide_render", "hide_viewport"):
            setattr(obj, prop, hidden)
            obj.keyframe_insert(prop, frame=frame)


def overlay(camera, size, body, x, y, color):
    font = bpy.data.curves.new(body, "FONT")
    font.body = body
    font.size = size
    font.materials.append(build_rig._material(f"Text {color}", color))
    obj = bpy.data.objects.new(body, font)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = camera
    obj.location = (x, y, -1)
    return obj


def shot(scene, title, detail, color, width, first, last, strikes=(), flourish=None):
    camera = bpy.data.objects.new(title + " Camera", bpy.data.cameras.new(title + " Camera"))
    scene.collection.objects.link(camera)
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = width
    travel = not strikes
    target_height = {"Sword": 3.15, "Greatsword": 3.45, "Jump": 3.68}.get(title, 2.75)
    target = Vector((0, -0.65, target_height))
    camera.location = target + Vector((-11 if travel else -8, -7 if travel else -11, 4.0))
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = scene.camera or camera
    scene.timeline_markers.new(title, frame=first).camera = camera

    left, top = -width * 0.458, width * (HEIGHT / WIDTH) * 0.5
    labels = [
        overlay(camera, width * 0.0125, "BESTOWED  /  R6 MOTION", left, top - width * 0.034, color),
        overlay(camera, width * 0.036, title, left, top - width * 0.078, (0.92, 0.94, 0.99, 1)),
        overlay(camera, width * 0.013, detail, left, top - width * 0.102, (0.64, 0.73, 0.80, 1)),
    ]
    for label in labels:
        show_between(label, first, last)
    for i, strike in enumerate(strikes):
        x = left + width * i * 0.032
        label = overlay(camera, width * 0.018, str(i + 1), x, -top + width * 0.038, (0.48, 0.57, 0.65, 1))
        show_between(label, first, first + strike - 1)
        label = overlay(camera, width * 0.018, str(i + 1), x, -top + width * 0.038, color)
        show_between(label, first + strike, last)
    if flourish is not None:
        label = overlay(camera, width * 0.016, "FLOURISH", left + width * 0.149, -top + width * 0.038, color)
        show_between(label, first + flourish, last)


def key_sequence(arm, frames, first):
    for frame, (pose, height) in enumerate(frames, first):
        arm.location.z = height
        arm.keyframe_insert("location", frame=frame, index=2)
        for joint, basis in pose.items():
            bone = arm.pose.bones[joint]
            bone.location = basis.to_translation()
            bone.rotation_euler = basis.to_euler("ZYX", bone.rotation_euler)
            bone.keyframe_insert("location", frame=frame)
            bone.keyframe_insert("rotation_euler", frame=frame)
    return frame


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    scene = build_rig.reset_scene()
    arm = build_rig.build()
    stage()
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x, scene.render.resolution_y = WIDTH, HEIGHT
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.65
    scene.display.render_aa = "FXAA"
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "MATERIAL"
    shading.show_shadows = True
    shading.show_cavity = True
    shading.cavity_type = "BOTH"
    shading.show_object_outline = False

    cursor = 1
    review = []
    for title, module, color, width in WEAPONS:
        weapon, _ = build_rig.attach_sword(arm, module.WEAPON)
        weapon.name = title + " prop"
        frames, strikes, flourish = combat(arm, load_motions(module, ATTACKS))
        last = key_sequence(arm, frames, cursor)
        show_between(weapon, cursor, last)
        shot(scene, title, "Four-hit combo", color, width, cursor, last, strikes, flourish)
        review.append((title, cursor + flourish + round(0.28 * FPS)))
        cursor = last + 1

    moves = load_motions(R6ShowcaseMovement, [name for name, _, _ in MOVEMENT])
    for name, detail, duration in MOVEMENT:
        last = key_sequence(arm, locomotion(arm, moves, name, duration), cursor)
        shot(scene, name, detail, (0.65, 0.86, 0.92, 1), 15.0 if name == "Jump" else 12.1, cursor, last)
        review.append((name, cursor + round((0.69 if name == "Jump" else 0.60) * FPS)))
        cursor = last + 1

    arm.animation_data.action.name = "Bestowed R6 Showcase"
    scene.frame_start, scene.frame_end = 1, cursor - 1
    scene.frame_set(1)
    if "--still" in sys.argv:
        scene.render.image_settings.file_format = "PNG"
        for name, frame in review:
            scene.frame_set(frame)
            scene.render.filepath = str(OUT / (name + ".png"))
            bpy.ops.render.render(write_still=True)
        return

    scene.render.image_settings.media_type = "VIDEO"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.filepath = str(OUT / "Bestowed-R6-Animations.mp4")
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(r6.BLEND_DIR) / "R6Showcase.blend"))
    bpy.ops.render.render(animation=True)
    print(f"Showcase rendered: {scene.frame_end} frames at {FPS} fps")


if __name__ == "__main__":
    main()
