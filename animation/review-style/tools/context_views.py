"""Selected-frame stills of two transitions and an overhead view of the critical."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).parent))
from sequence import *

directory=review/'context'/set_name
directory.mkdir(parents=True,exist_ok=True)
def draw(name,t,pose,tiles):
    arm.animation_data.action=None
    for joint in r6.JOINTS:
        arm.pose.bones[joint].matrix_basis=pose.get(joint,I)
    bpy.context.view_layer.update()
    path=directory/('%s-%02d.png'%(name,len(tiles)))
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    tile=np.zeros((282,256,3),dtype=np.float32)
    tile[:256]=pixels(path)
    label='%s f%g %.3fs'%(name,round(t*60,2),t)
    for col,char in enumerate(label):
        left=(ord(char)-32)*10
        tile[259:279,2+10*col:12+10*col]=atlas[:,left:left+10]
    save_image(path,tile)
    tiles.append(tile)

build_rig.set_pelvis_lock(arm,actions['M1_1'])
tiles=[]
duration=actions['Equip']['duration']
for t in [duration-.10,duration-.05,duration,duration+.05,duration+.10,duration+.20]:
    pose=sample('Idle',t) if 'Idle' in actions else {}
    blend(pose,sample('Hold',t),1)
    blend(pose,sample('Equip',min(t,duration)),max(0,1-max(0,t-duration)/.2))
    draw('Equip',t,pose,tiles)
for t in [0,1/60,2/60,3/60,.06,.1]:
    pose=sample('Idle',1+t) if 'Idle' in actions else {}
    blend(pose,sample('Hold',1+t),1)
    blend(pose,sample('M1_1',t),min(1,t/.06))
    draw('M1_1',t,pose,tiles)
sheet(directory,tiles,1)
tiles=[]
build_rig.set_pelvis_lock(arm,actions['Critical'])
if heavy:
    preview._aim(camera,(-15,-.3,3.4),(0,-.3,3.4),17.5)
else:
    preview._aim(camera,(0,-.3,16),(0,-.3,3),13.6)
for f in ([48,54,58,59,60,61,62,63,70,80,90,99] if heavy else [30,34,36,37,38,39,42,48,53,58,63]):
    draw('Critical',f/60,sample('Critical',f/60),tiles)
sheet(directory,tiles,2)
