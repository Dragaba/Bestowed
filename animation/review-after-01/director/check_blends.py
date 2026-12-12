"""Read-only inspection of evaluated before/after rigs in background Blender."""
import bpy
import math
import sys
import json
from pathlib import Path
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parent
anim = here.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(anim))
import build_rig

results = {}
for version, folder in [('before', here.parent/'blend-before'), ('after', anim/'blend')]:
    results[version] = {}
    for source in sorted((here.parent/'blend-before').glob('*.blend')):
        bpy.ops.wm.open_mainfile(filepath=str(folder/source.name))
        scene = bpy.context.scene
        arm = bpy.data.objects['R6']
        blade = bpy.data.objects['Sword_Right']
        for action in bpy.data.actions:
            if action.name != 'Critical' and not action.name.startswith('M1_'):
                continue
            arm.animation_data.action = None
            for bone in arm.pose.bones:
                bone.matrix_basis = Matrix.Identity(4)
            arm.animation_data.action = action
            build_rig.set_pelvis_lock(arm,action)
            w,s,end = [round(60*action[key],5) for key in ('marker_WindupEnd','marker_StrikeEnd','duration')]
            frames = sorted({*range(math.floor(end)+1), w, s, end})
            rows = []
            for f in frames:
                scene.frame_set(math.floor(f),subframe=f%1)
                tip = blade.matrix_world @ Vector((0,0,blade['tip']))
                wrist = (arm.matrix_world @ arm.pose.bones['RightGrip'].matrix).translation
                neck = (arm.matrix_world @ arm.pose.bones['Neck'].matrix).translation
                soles = []
                for side in ('Right','Left'):
                    leg = bpy.data.objects[side+' Leg']
                    z = sorted((leg.matrix_world @ v.co).z for v in leg.data.vertices)
                    soles.append([round(min(z),4),round(sum(z[:4])/4,4)])
                rows.append(dict(f=f,tip=list(tip),wrist=list(wrist),neck=list(neck),
                                 bladeYaw=math.degrees(math.atan2(tip.x-wrist.x,wrist.y-tip.y)),soles=soles))
            active = [r for r in rows if w <= r['f'] <= s]
            path=[0]
            for a,b in zip(active,active[1:]):
                path.append(path[-1]+(Vector(b['tip'])-Vector(a['tip'])).length)
            for r,d in zip(active,path):
                r['path_pct']=100*d/path[-1]
            results[version][source.stem+'/'+action.name]=rows
(here/'blender-checks.json').write_text(json.dumps(results,separators=(',',':')))
