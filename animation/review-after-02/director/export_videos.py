import bpy
import json
import math
from pathlib import Path

here = Path(__file__).resolve().parent
review = here.parent
out = here / 'videos'
out.mkdir(exist_ok=True)
manifest = []

def encode(name, frames, repeats=1):
    scene = bpy.context.scene
    if scene.sequence_editor:
        scene.sequence_editor_clear()
    editor = scene.sequence_editor_create()
    image = bpy.data.images.load(str(frames[0]), check_existing=False)
    width, height = image.size
    bpy.data.images.remove(image)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = 60
    scene.render.image_settings.media_type = 'VIDEO'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec = 'H264'
    scene.render.ffmpeg.constant_rate_factor = 'HIGH'
    scene.render.ffmpeg.audio_codec = 'NONE'
    scene.render.use_sequencer = True
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    cursor = 1
    for repeat in range(repeats):
        strip = editor.strips.new_image(name, str(frames[0]), channel=1, frame_start=cursor)
        for frame in frames[1:]:
            strip.elements.append(frame.name)
        cursor += len(frames)
    scene.frame_start = 1
    scene.frame_end = cursor - 1
    scene.render.filepath = str(out / (name + '.mp4'))
    bpy.ops.render.render(animation=True)
    manifest.append(dict(file=name+'.mp4', frames=cursor-1, fps=60, source=str(frames[0].parent), repeats=repeats))
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2))

for folder in sorted((review / 'sequence').glob('*/*')):
    if not folder.is_dir():
        continue
    frames = sorted(folder.glob('[0-9][0-9][0-9].png'))
    if not frames:
        continue
    set_name, group = folder.parent.name, folder.name
    if group == 'combo':
        encode(set_name+'-'+group, frames, repeats=2)
    events = json.loads((folder / 'events.json').read_text())
    for start, clip, duration in events:
        first = round(start*60)
        last = min(len(frames), math.ceil((start+duration)*60))
        portion = frames[first:last]
        encode(set_name+'-'+clip, portion, repeats=3)
