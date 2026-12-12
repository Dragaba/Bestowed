"""Run inside headless Blender with the intended set .blend open. Arguments after -- are clip names."""
import csv
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
import OpenImageIO as oiio
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

review = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(review.parent))
import build_rig
import render_preview as preview
import r6

scene, camera = preview._setup_scene()
arm = bpy.data.objects["R6"]
set_name = Path(bpy.data.filepath).stem
scene.render.resolution_x = scene.render.resolution_y = 256
scene.display.render_aa = 'FXAA'
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.compression = 10
heavy = set_name == 'Heavy' or set_name.endswith('Greatsword') or set_name == 'GildedRiftblade'
preview._aim(camera, (-7, -10, 6.6), (0, -0.4, 3.2), 17.5 if heavy else 13.6)
atlas = oiio.ImageBuf(str(review/'tools'/'ascii.png')).get_pixels(oiio.FLOAT)[:,:,:3]
objects = [o for o in scene.objects if o.type == 'MESH' and o.name != 'Ground']
sword = bpy.data.objects.get("Sword_Right")
arm.animation_data_create()
stats = {}

def pixels(path):
    return oiio.ImageBuf(str(path)).get_pixels(oiio.FLOAT)[:, :, :3]

def save_image(path, data):
    buf = oiio.ImageBuf(np.ascontiguousarray(data, dtype=np.float32))
    buf.set_write_format(oiio.UINT8)
    if not buf.write(str(path)):
        raise RuntimeError(buf.geterror())

def sheet(directory, tiles, index):
    page = np.zeros((math.ceil(len(tiles) / 6) * 185, 6 * 168, 3), np.float32)
    for i, tile in enumerate(tiles):
        small = oiio.ImageBufAlgo.resize(oiio.ImageBuf(tile), roi=oiio.ROI(0,168,0,185,0,1,0,3))
        y, x = divmod(i, 6)
        page[y*185:(y+1)*185,x*168:(x+1)*168,:] = small.get_pixels(oiio.FLOAT)
    save_image(directory / ('sheet-%02d.png' % index), page)

def bounds_z(obj):
    return min((obj.matrix_world @ v.co).z for v in obj.data.vertices)

def capture(name):
    action = bpy.data.actions[name]
    assert action['set'] == set_name
    directory = review / 'capture' / set_name / name
    directory.mkdir(parents=True, exist_ok=True)
    arm.animation_data.action = None
    for bone in arm.pose.bones:
        bone.matrix_basis.identity()
        bone.location = (0,0,0)
        if bone.rotation_mode == 'ZYX':
            bone.rotation_euler = (0,0,0)
    arm.animation_data.action = action
    build_rig.set_pelvis_lock(arm, action)
    end = round(float(action["duration"]) * r6.FPS, 5)
    frames = set(range(math.floor(end) + 1)) | {end}
    for marker in ['WindupEnd', 'StrikeEnd']:
        if 'marker_' + marker in action:
            frames.add(round(action['marker_' + marker] * r6.FPS, 5))
    frames = sorted(frames)
    tiles, manifest, motion = [], [], []
    previous = {}
    lowest = [float('inf'), float('inf')]
    min_border = 1
    for index, frame in enumerate(frames):
        scene.frame_set(math.floor(frame), subframe=frame % 1)
        t = frame / r6.FPS
        for o in objects:
            for vertex in o.bound_box:
                p = world_to_camera_view(scene, camera, o.matrix_world @ Vector(vertex))
                min_border = min(min_border, p.x, 1-p.x, p.y, 1-p.y)
        for side, leg in enumerate(['Right Leg','Left Leg']):
            lowest[side] = min(lowest[side], bounds_z(bpy.data.objects[leg]))
        matrices = {n: arm.matrix_world @ arm.pose.bones[n].matrix for n in r6.JOINTS}
        if sword:
            m = sword.matrix_world.copy()
            m.translation = m @ Vector((0,0,sword['tip']))
            matrices['BladeTip'] = m
        feet = [bounds_z(bpy.data.objects[n]) for n in ['Right Leg','Left Leg']]
        grip_error = ''
        if heavy and sword:
            target = sword.matrix_world @ Vector((0,0,-0.55))
            left_hand = bpy.data.objects['Left Arm'].matrix_world @ Vector((0,-0.75,0))
            grip_error = (target-left_hand).length
        for joint, m in matrices.items():
            p, q = m.translation.copy(), m.to_quaternion()
            v = omega = acceleration = None
            if joint in previous:
                t0, p0, q0, v0, dt0 = previous[joint]
                dt = t-t0
                v = (p-p0)/dt
                omega = math.degrees(2*math.acos(min(1,abs(q.normalized().dot(q0.normalized())))))/dt
                if v0 is not None:
                    acceleration = ((v-v0)/((dt+dt0)/2)).length
            previous[joint] = (t,p,q,v,t-t0 if index else None)
            motion.append([frame,t,joint,*p,*q,*((v.x,v.y,v.z,v.length) if v is not None else ('',)*4),
                           omega,acceleration,*feet,grip_error])
        path = directory / ('%03d.png' % index)
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        tile = np.zeros((282,256,3), dtype=np.float32)
        tile[:256] = pixels(path)
        label = '%s f%g %.4fs' % (name,frame,t)
        for col, char in enumerate(label):
            left = (ord(char)-32)*10
            tile[259:279,2+10*col:12+10*col] = atlas[:,left:left+10]
        save_image(path,tile)
        tiles.append(tile)
        manifest.append([path.name,frame,t,index//36+1])
        if len(tiles)==36 or index==len(frames)-1:
            sheet(directory,tiles,index//36+1)
            tiles = []
    for file, header, rows in [
        ('frames.csv',['file','frame','time_s','sheet'],manifest),
        ('motion.csv',['frame','time_s','joint','x','y','z','qw','qx','qy','qz','vx','vy','vz','speed','deg_s','accel','right_sole_z','left_sole_z','left_grip_error'],motion)]:
        with (directory/file).open('w',newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(header)
            writer.writerows(rows)
    meta = dict(set=set_name,clip=name,samples=len(frames),min_bbox_border=min_border,
                min_sole_z=lowest,rig=arm.name,sword_parent=sword.parent_bone if sword else None,
                constraints={b.name:[(c.type,c.influence) for c in b.constraints] for b in arm.pose.bones if b.constraints})
    (directory/'capture.json').write_text(json.dumps(meta,indent=2))
    if min_border < 0:
        print('CHECK FRAMING',name,min_border)

if __name__ == '__main__':
    for name in sys.argv[sys.argv.index('--')+1:]:
        capture(name)
