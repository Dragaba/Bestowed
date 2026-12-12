import bpy
import json
from pathlib import Path

folder = Path(__file__).resolve().parent / 'videos'
manifest = json.loads((folder / 'manifest.json').read_text())
unique = {entry['file'].lower(): entry for entry in manifest}
scene = bpy.context.scene
scene.render.image_settings.media_type = 'IMAGE'
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 480
scene.render.resolution_y = 510
scene.render.resolution_percentage = 100
scene.render.use_sequencer = True
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
checked = []
for index, entry in enumerate(unique.values()):
    if scene.sequence_editor:
        scene.sequence_editor_clear()
    editor = scene.sequence_editor_create()
    strip = editor.strips.new_movie(entry['file'], str(folder / entry['file']), channel=1, frame_start=1)
    assert strip.frame_duration == entry['frames'], (entry, strip.frame_duration)
    assert abs(strip.fps - 60) < 0.01
    scene.frame_set(max(1, min(entry['frames']//entry['repeats']//2, strip.frame_duration)))
    scene.render.filepath = str(folder / ('check-%02d.png' % index))
    bpy.ops.render.render(write_still=True)
    checked.append(entry)
(folder / 'manifest.json').write_text(json.dumps(checked, indent=2))
assert len(checked) == 23
print('VERIFIED: 23 videos decoded, frame counts and 60 fps matched')
