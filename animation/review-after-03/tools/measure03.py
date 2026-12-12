"""Pass-03 sampler (read-only). Same method as the director's check_blends.py.

Usage: blender -b --python measure03.py -- <before|after> [out.json]
  before = review-after-03/blend-before (pass 02), after = animation/blend (current).
Prints Recruit Critical tip/wrist steps f30-46 and Watchman M1_2/M1_3 flat-sole means f15-28.
"""
import bpy, math, sys, json
from pathlib import Path
from mathutils import Matrix, Vector

here = Path(__file__).resolve().parent
anim = here.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(anim))
import build_rig

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
version = argv[0] if argv else 'after'
folder = here.parent / 'blend-before' if version == 'before' else anim / 'blend'
out = {}


def load(setname, clip):
    bpy.ops.wm.open_mainfile(filepath=str(folder / (setname + '.blend')))
    arm = bpy.data.objects['R6']
    act = bpy.data.actions[clip]
    arm.animation_data.action = None
    for b in arm.pose.bones:
        b.matrix_basis = Matrix.Identity(4)
    arm.animation_data.action = act
    build_rig.set_pelvis_lock(arm, act)
    return bpy.context.scene, arm, bpy.data.objects['Sword_Right'], act


def sample(scene, arm, blade, f):
    scene.frame_set(math.floor(f), subframe=f % 1)
    tip = blade.matrix_world @ Vector((0, 0, blade['tip']))
    wrist = (arm.matrix_world @ arm.pose.bones['RightGrip'].matrix).translation
    torso = (arm.matrix_world @ arm.pose.bones['RootJoint'].matrix).translation
    soles = {}
    for side in ('Right', 'Left'):
        leg = bpy.data.objects[side + ' Leg']
        z = sorted((leg.matrix_world @ v.co).z for v in leg.data.vertices)
        soles[side] = sum(z[:4]) / 4
    return tip.copy(), wrist.copy(), torso.copy(), soles


# Recruit critical
scene, arm, blade, act = load('RecruitMedium', 'Critical')
rows = []
prev = None
for f in range(28, 50):
    tip, wrist, torso, soles = sample(scene, arm, blade, f)
    r = dict(f=f, tip_z=tip.z, tip_y=tip.y, tip_x=tip.x, wrist_y=wrist.y, wrist_torso=(wrist - torso).length,
             yaw=math.degrees(math.atan2(tip.x - wrist.x, wrist.y - tip.y)), sole_min=min(soles.values()))
    if prev:
        r['tip_step'] = (tip - prev[0]).length
        r['wrist_fwd'] = prev[1].y - wrist.y
    prev = (tip, wrist)
    rows.append(r)
out['Recruit/Critical'] = rows
print('RECRUIT Critical  f  tip_step  wrist_fwd  tip_z  tip_x  yaw  wrist_y  sole_min')
for r in rows:
    print('  f%02d %6.3f %6.3f %6.2f %6.2f %6.1f %6.2f %6.3f' % (
        r['f'], r.get('tip_step', 0), r.get('wrist_fwd', 0), r['tip_z'], r['tip_x'], r['yaw'], r['wrist_y'], r['sole_min']))

# Watchman M1_2 / M1_3
for clip in ('M1_2', 'M1_3'):
    scene, arm, blade, act = load('WatchmanMedium', clip)
    w, s = 60 * act['marker_WindupEnd'], 60 * act['marker_StrikeEnd']
    frames = sorted({*range(14, 29), round(s, 3)})
    rows = []
    for f in frames:
        tip, wrist, torso, soles = sample(scene, arm, blade, f)
        rows.append(dict(f=f, R=soles['Right'], L=soles['Left'], tip=list(tip)))
    act_frames = sorted({w, s, *[f for f in range(math.ceil(w), math.floor(s) + 1)]})
    pts = [sample(scene, arm, blade, f)[0] for f in act_frames]
    seg = [(b - a).length for a, b in zip(pts, pts[1:])]
    done18 = sum(d for f, d in zip(act_frames[1:], seg) if f <= 18)
    pct18 = 100 * done18 / sum(seg)
    out['Watchman/' + clip] = dict(rows=rows, path18=pct18)
    print('WATCHMAN %s  path by f18 %.1f%%   f  Right  Left  (lower)' % (clip, pct18))
    for r in rows:
        print('  f%-6s %7.3f %7.3f   %7.3f' % (round(r['f'], 2), r['R'], r['L'], min(r['R'], r['L'])))

if len(argv) > 1:
    Path(argv[1]).write_text(json.dumps(out, indent=1))
