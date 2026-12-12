"""Headless Blender approximation of an immediately buffered chain on a moving R6 rig.
Usage: blender -b animation/blend/RecruitMedium.blend --python .../sequence.py
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).parent))
from capture import *
from mathutils import Matrix, Euler
import clipkit
import re

with (review/'attacks.tsv').open() as stream:
    timing = {r['clip']:r for r in csv.DictReader(stream, delimiter='\t') if r['weapon']==set_name}
if 'Walk' not in bpy.data.actions:
    class_name = 'Heavy' if heavy else 'Medium'
    with bpy.data.libraries.load(str(review.parent/'blend'/(class_name+'.blend'))) as (available,load):
        load.actions = ['Walk','Run','Idle']
actions = {a.name:a for a in bpy.data.actions}
curves = {}
for name, action in actions.items():
    tracks = {}
    for fc in clipkit.channelbag(action).fcurves:
        match = re.fullmatch(r'pose\.bones\["([^"]+)"\]\.(rotation_euler|location)',fc.data_path)
        if match:
            tracks.setdefault(match[1],[]).append((match[2],fc.array_index,fc))
    curves[name] = tracks
import os
# pass 03: GAIT_SHIFT shifts the walk/run cycle (0.5 = other lead foot); SEQ_SUFFIX names the output; SEQ_ONLY picks combo/critical
GAIT_SHIFT = float(os.environ.get('GAIT_SHIFT', '0'))
SEQ_SUFFIX = os.environ.get('SEQ_SUFFIX', '')
SEQ_ONLY = os.environ.get('SEQ_ONLY', '')
I = Matrix.Identity(4)
def sample(name,t):
    a = actions[name]
    if a.get('looped'):
        t %= a['duration']
    pose = {}
    for joint, tracks in curves[name].items():
        rot,pos = [0.,0.,0.],[0.,0.,0.]
        for prop,axis,fc in tracks:
            (rot if prop=='rotation_euler' else pos)[axis]=fc.evaluate(t*r6.FPS)
        pose[joint] = Matrix.Translation(pos) @ Euler(rot,'ZYX').to_matrix().to_4x4()
    return pose

def blend(result,pose,w):
    if w<=0: return
    for joint,m in pose.items():
        result[joint] = m if w>=1 else result.get(joint,I).lerp(m,w)

def clip_time(clip,t):
    row=timing[clip]
    g=[float(row[k]) for k in ['game_windup_end_s','game_strike_end_s','game_end_s']]
    a=[actions[clip][k] for k in ['marker_WindupEnd','marker_StrikeEnd','duration']]
    g.insert(0,0); a.insert(0,0)
    for i in range(1,4):
        if t<=g[i]:
            return a[i-1]+(t-g[i-1])/(g[i]-g[i-1])*(a[i]-a[i-1])
    return a[-1]

def compose(events,t):
    # An illustrative sprint release coinciding with M1, then a 9 stud/s walk.
    start=events[0][0]
    since=t-start
    phase_at_start=(start/actions['Run']['duration']+GAIT_SHIFT)%1
    walk=sample('Walk',phase_at_start*actions['Walk']['duration']+max(0,since)*9/16)
    result={}
    blend(result,sample('Run',t+GAIT_SHIFT*actions['Run']['duration']),min(1,max(0,1-since/.2)))
    blend(result,walk,min(1,max(0,since/.2)))
    lower_root=result['RootJoint']
    hold_weight=min(1,max(0,since/.2))
    blend(result,sample('Hold',max(0,since)),hold_weight)
    locked=hold_weight>0 and 'RootJoint' in curves['Hold']
    active='Run' if since<0 else 'WalkHold'
    for i,(at,name,duration) in enumerate(events):
        age=t-at
        if age<0: continue
        fade=.25 if i==len(events)-1 else .06
        weight=max(0,min(1,age/.06,1-(age-duration)/fade))
        if weight<=0: continue
        pose=sample(name,clip_time(name,min(age,duration)))
        blend(result,pose,weight)
        if 'RootJoint' in pose and 'Right Hip' not in pose: locked=True
        if 'Right Hip' in pose: locked=False
        active=name
    if locked:
        root=arm.data.bones['RootJoint'].matrix_local
        for hip in ('Right Hip','Left Hip'):
            rel=root.inverted() @ arm.data.bones[hip].matrix_local
            correction=rel.inverted() @ result['RootJoint'].inverted() @ lower_root @ rel
            result[hip]=correction.to_quaternion().to_matrix().to_4x4() @ result.get(hip,I)
    return result,active

def run(title,clips):
    folder=review/'sequence'/set_name/(title+SEQ_SUFFIX)
    folder.mkdir(parents=True,exist_ok=True)
    start=.3
    events=[]
    for name in clips:
        duration=float(timing[name]['game_end_s'])
        events.append((start,name,duration))
        start+=duration
    arm.animation_data.action=None
    build_rig.set_pelvis_lock(arm,None)
    tiles=[]
    for frame in range(math.ceil((start+.30)*60)+1):
        t=frame/60
        pose,active=compose(events,t)
        for joint in r6.JOINTS:
            arm.pose.bones[joint].matrix_basis=pose.get(joint,I)
        bpy.context.view_layer.update()
        path=folder/('%03d.png'%frame)
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        tile=np.zeros((282,256,3),dtype=np.float32)
        tile[:256]=pixels(path)
        label='%s f%d %.3fs'%(active,frame,t)
        for col,char in enumerate(label):
            left=(ord(char)-32)*10
            tile[259:279,2+10*col:12+10*col]=atlas[:,left:left+10]
        save_image(path,tile)
        tiles.append(tile)
        if len(tiles)==36 or frame==math.ceil((start+.30)*60):
            sheet(folder,tiles,frame//36+1)
            tiles=[]
    (folder/'events.json').write_text(json.dumps(events,indent=2))
    (folder/'play.html').write_text('<title>'+set_name+' '+title+'</title><style>body{background:#222;color:white;font:16px system-ui} img{width:480px}</style><h2>'+set_name+' '+title+'</h2><img id="pic"><p>60 fps Blender reconstruction. Click the image to pause or resume.</p><script>let n=0,t=performance.now(),paused=false;pic.onclick=()=>{paused=!paused;t=performance.now()-n*1000/60};function draw(){if(!paused){n=Math.floor((performance.now()-t)*.06)%'+str(frame+1)+';pic.src=String(n).padStart(3,"0")+".png"}requestAnimationFrame(draw)}draw()</script>')

if __name__=='__main__':
    if SEQ_ONLY in ('', 'combo'): run('combo',[n for n in sorted(timing) if n.startswith('M1')])
    if SEQ_ONLY in ('', 'critical'): run('critical',['Critical'])
