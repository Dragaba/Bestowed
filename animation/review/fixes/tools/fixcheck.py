"""blender -b animation/blend/<Set>.blend --python fixcheck.py -- <mode> [norender]
modes: recruit (Critical top view + metrics), watchman (per-hit tip-path metrics + chain renders)."""
import sys, math
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from sequence import *

args = sys.argv[sys.argv.index('--') + 1:]
mode = args[0]
render = 'norender' not in args
out = review / 'fixes' / set_name
out.mkdir(parents=True, exist_ok=True)
FPS = r6.FPS

def tile_save(label, path, tiles):
    tile = np.zeros((282, 256, 3), dtype=np.float32)
    tile[:256] = pixels(path)
    for col, ch in enumerate(label):
        left = (ord(ch) - 32) * 10
        tile[259:279, 2 + 10 * col:12 + 10 * col] = atlas[:, left:left + 10]
    save_image(path, tile)
    tiles.append(tile)

def set_clip(name):
    action = bpy.data.actions[name]
    arm.animation_data.action = None
    for b in arm.pose.bones:
        b.matrix_basis.identity()
    arm.animation_data.action = action
    build_rig.set_pelvis_lock(arm, action)
    return action

def tip_wrist(frame):
    scene.frame_set(math.floor(frame), subframe=frame % 1)
    m = sword.matrix_world
    tip = m @ Vector((0, 0, sword['tip']))
    wr = (arm.matrix_world @ arm.pose.bones['RightGrip'].matrix).translation.copy()
    return tip, wr

def yaw(v):
    return math.degrees(math.atan2(v.x, -v.y))

def pathpct(name, probe):
    a = set_clip(name)
    w, s = a['marker_WindupEnd'] * FPS, a['marker_StrikeEnd'] * FPS
    fr = sorted({round(w, 5), round(s, 5)} | {f for f in range(math.ceil(w), math.floor(s) + 1)})
    pts = [(f, tip_wrist(f)[0]) for f in fr]
    d = [0]
    for i in range(1, len(pts)):
        d.append(d[-1] + (pts[i][1] - pts[i - 1][1]).length)
    res = {}
    for p in probe:
        i = min(range(len(pts)), key=lambda k: abs(pts[k][0] - p))
        res[p] = 100 * d[i] / d[-1]
    return res, d[-1], pts

def label_row(name, f, tiles, folder, tag):
    p = folder / ('%s_f%g.png' % (tag, f))
    scene.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
    tile_save('%s f%g' % (name, f), p, tiles)

if mode == 'recruit':
    a = set_clip('Critical')
    for f in (30, 34, 36, 39, 45):
        tip, wr = tip_wrist(f)
        print('BLENDER f%g tip=(%.2f,%.2f,%.2f) wrist=(%.2f,%.2f,%.2f) yaw=%.1f lateral_x=%.2f' % (
            f, *tip, *wr, yaw(tip - wr), tip.x))
    pc, L, pts = pathpct('Critical', [34, 36.5])
    print('BLENDER path%% at f34=%.1f  f~mid=%.1f total=%.2f' % (pc[34], pc[36.5], L))
    for f, p in pts:
        print('  f%g tip=(%.2f,%.2f,%.2f) x=%.2f yaw=%.1f' % (f, *p, p.x, yaw(p - tip_wrist(f)[1])))
    print('hand fwd travel f30->f34: %.2f' % (-(tip_wrist(34)[1].y - tip_wrist(30)[1].y)))
    low = [1e9, 1e9]
    set_clip('Critical')
    for f in range(0, 64):
        scene.frame_set(f)
        for i, n in enumerate(['Right Leg', 'Left Leg']):
            low[i] = min(low[i], bounds_z(bpy.data.objects[n]))
    print('min soles z', low)
    if render:
        preview._aim(camera, (0, -.3, 16), (0, -.3, 3), 13.6)
        set_clip('Critical')
        tiles = []
        for f in (30, 34, 39):
            scene.frame_set(f)
            label_row('Critical TOP', f, tiles, out, 'top')
        sheet(out, tiles, 1)
        preview._aim(camera, (-7, -10, 6.6), (0, -0.4, 3.2), 13.6)
        tiles = []
        set_clip('Critical')
        for f in (30, 34, 39):
            scene.frame_set(f)
            label_row('Critical SIDE', f, tiles, out, 'side')
        sheet(out, tiles, 2)

if mode == 'watchman':
    for n in ('M1_1', 'M1_2', 'M1_3', 'M1_4'):
        pc, L, pts = pathpct(n, [18, 21])
        print('BLENDER %s tip path at f18 = %.1f%% (f21 %.1f%%) path=%.2f studs' % (n, pc[18], pc[21], L))
        if 'detail' in args:
            for f, p in pts:
                print('   f%g (%.2f,%.2f,%.2f)' % (f, *p))
    if render:
        # per-hit f18 and full chain Hold -> hits -> Hold (stationary, Idle legs + Hold + actions)
        tiles = []
        for n in ('M1_1', 'M1_2', 'M1_3', 'M1_4'):
            set_clip(n)
            for f in (14, 16, 18, 20, 22, 26):
                scene.frame_set(f)
                label_row(n, f, tiles, out, n)
        sheet(out, tiles, 1)
        events = []
        start = .3
        for n in ('M1_1', 'M1_2', 'M1_3', 'M1_4'):
            d = float(timing[n]['game_end_s'])
            events.append((start, n, d))
            start += d
        arm.animation_data.action = None
        build_rig.set_pelvis_lock(arm, None)
        folder = out / 'chain'
        folder.mkdir(exist_ok=True)
        tiles = []
        end = start + .4
        for frame in range(0, math.ceil(end * 60) + 1, 3):
            t = frame / 60
            res = {}
            blend(res, sample('Idle', t) if 'Idle' in actions else {}, 1)
            blend(res, sample('Hold', t), 1)
            for i, (at, n, dur) in enumerate(events):
                age = t - at
                if age < 0: continue
                fade = .25 if i == len(events) - 1 else .06
                w = max(0, min(1, age / .06, 1 - (age - dur) / fade))
                if w > 0:
                    blend(res, sample(n, clip_time(n, min(age, dur))), w)
            for j in r6.JOINTS:
                arm.pose.bones[j].matrix_basis = res.get(j, I)
            bpy.context.view_layer.update()
            p = folder / ('%03d.png' % frame)
            scene.render.filepath = str(p)
            bpy.ops.render.render(write_still=True)
            act = next((n for at, n, d in events if at <= t < at + d), 'Hold')
            tile_save('%s f%d %.2fs' % (act, frame, t), p, tiles)
        for k in range(0, len(tiles), 36):
            sheet(folder, tiles[k:k + 36], k // 36 + 1)
