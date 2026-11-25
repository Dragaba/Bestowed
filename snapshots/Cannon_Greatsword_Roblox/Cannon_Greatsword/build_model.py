from pathlib import Path
import numpy as np, trimesh, json, base64, struct, zipfile
from PIL import Image, ImageDraw, ImageFont
P=Path(__file__).resolve().parent
COL={'Steel':(173,185,199),'Gold':(201,149,47),'Leather':(85,48,30),'Wrap':(51,29,20),'Cannon':(30,35,43),'Bore':(9,12,17),'Avatar':(144,151,160),'Hands':(164,171,179),'Eyes':(30,36,44)}
MET={'Steel':.75,'Gold':.72,'Cannon':.55}
weapon=[]
def add(name,m,mat,arr=weapon):
 m.fix_normals(); m.visual=trimesh.visual.ColorVisuals(mesh=m,face_colors=(*COL[mat],255));arr.append((name,m,mat)); return m

def prism(poly,t):
 # Ear-clipped polygon, x/y face, extruded along z.
 p=np.array(poly,float)
 if sum(p[i,0]*p[(i+1)%len(p),1]-p[(i+1)%len(p),0]*p[i,1] for i in range(len(p)))<0:p=p[::-1]
 ids=list(range(len(p))); tri=[]
 def cross(a,b,c):return np.cross(b-a,c-a).item()
 while len(ids)>3:
  for j,i in enumerate(ids):
   a,b,c=ids[j-1],i,ids[(j+1)%len(ids)]
   if cross(p[a],p[b],p[c])<=1e-9:continue
   if any(all(cross(p[u],p[v],p[k])>=-1e-9 for u,v in [(a,b),(b,c),(c,a)]) for k in ids if k not in (a,b,c)):continue
   tri.append((a,b,c));ids.pop(j);break
  else:raise ValueError('polygon')
 tri.append(tuple(ids));n=len(p)
 vs=np.array([[x,y,z] for z in [-t/2,t/2] for x,y in p]);fs=[]
 for a,b,c in tri:fs.extend([(c,b,a),(a+n,b+n,c+n)])
 for i in range(n):j=(i+1)%n;fs.extend([(i,j,j+n),(i,j+n,i+n)])
 return trimesh.Trimesh(vs,fs,process=True)

def cylinder(radius,height,center,sections=12):
 m=trimesh.creation.cylinder(radius,height,sections=sections)
 m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]));m.apply_translation(center);return m

def tube(ro,ri,y0,y1,sections=16):
 verts=[]
 for y,r in [(y0,ro),(y1,ro),(y0,ri),(y1,ri)]:
  for a in np.arange(sections)*2*np.pi/sections:verts.append([r*np.cos(a),y,r*np.sin(a)])
 fs=[];n=sections
 for i in range(n):
  j=(i+1)%n
  for a,b,c,d in [(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)]:fs.extend([(a,b,c),(a,c,d)])
 return trimesh.Trimesh(verts,fs,process=True)

# Blade rails: beveled edges and independent pointed tips; real empty slot.
for side in [-1,1]:
 vs=[]
 for y,lo,hi in [(.06,.26,.53),(3.13,.27,.60)]:
  mid=(lo+hi)/2
  vs.extend([[side*lo,y,0],[side*mid,y,.095],[side*hi,y,0],[side*mid,y,-.095]])
 vs.append([side*.405,3.64,0]);fs=[(0,2,1),(0,3,2)]
 for i in range(4):
  j=(i+1)%4;fs.extend([(i,j,j+4),(i,j+4,i+4),(i+4,j+4,8)])
 add('Blade_Left' if side<0 else 'Blade_Right',trimesh.Trimesh(vs,fs,process=True),'Steel')
add('Steel_Base',trimesh.creation.box([1.06,.16,.16],transform=trimesh.transformations.translation_matrix([0,.05,0])),'Steel')
# S guard, plain sweep.
guard=[(-1.0,.32),(-.93,.35),(-.90,.16),(-.76,.02),(-.53,-.04),(-.16,-.04),(.26,-.10),(.66,-.24),(.91,-.41),(1.02,-.62),(.89,-.57),(.78,-.43),(.51,-.29),(.12,-.20),(-.26,-.19),(-.62,-.20),(-.84,-.13),(-.97,.03)]
add('Gold_Guard',prism(guard,.23),'Gold')
add('Leather_Grip',cylinder(.145,1.23,[0,-.815,0]),'Leather')
for i in range(9):add('Leather_Seam_%02d'%i,cylinder(.150,.022,[0,-.27-i*.137,0]),'Wrap')
for y in [-.225,-1.415]:add('Gold_Collar',cylinder(.174,.07,[0,y,0]),'Gold')
# Ring pommel, hole through thickness.
m=trimesh.creation.annulus(r_min=.235,r_max=.35,height=.15,sections=24);m.apply_translation([0,-1.74,0]);add('Gold_Ring',m,'Gold')
add('Ring_Neck',trimesh.creation.box([.22,.17,.14],transform=trimesh.transformations.translation_matrix([0,-1.46,0])),'Gold')
# Purely visual fictional cannon: hollow visible muzzle, no mechanical internals.
add('Cannon_Barrel',tube(.213,.153,.14,.87),'Cannon')
for lo,hi in [(.14,.23),(.77,.88)]:add('Cannon_Band',tube(.241,.153,lo,hi),'Cannon')
add('Cannon_Dark_Bore',cylinder(.154,.012,[0,.29,0]),'Bore')
# Grip-centered origin, all objects kept editable by name.
for _,m,_ in weapon:m.apply_translation([0,.82,0])

avatar=[]
def box(name,size,center,mat='Avatar'):
 return add(name,trimesh.creation.box(size,transform=trimesh.transformations.translation_matrix(center)),mat,avatar)
def limb(name,a,b,width,depth):
 a,b=np.array(a),np.array(b);d=b-a
 m=trimesh.creation.box([width,depth,np.linalg.norm(d)])
 T=trimesh.geometry.align_vectors([0,0,1],d);T[:3,3]=(a+b)/2;m.apply_transform(T);return add(name,m,'Avatar',avatar)
box('Torso',[2,2,1],[0,3,0]);box('Head',[1.25,1,.95],[0,4.5,0])
limb('Left_Leg',[-.52,2,0],[-.72,.35,-.25],.86,.88)
limb('Right_Leg',[.52,2,0],[.85,.35,.3],.86,.88)
box('Left_Foot',[.9,.35,1.15],[-.72,.175,-.40]);box('Right_Foot',[.9,.35,1.15],[.85,.175,.16])
# Chest contact reference: fist's rear face at z=-0.50 (torso front).
rear=np.array([-.60,3.65,-.74]);direction=np.array([.94,0,-.341174]);direction/=np.linalg.norm(direction)
front=rear+direction*.64
limb('Rear_UpperArm',[-1.15,3.68,0],[-1.45,2.9,-.56],.64,.68)
limb('Rear_Forearm',[-1.45,2.9,-.56],rear,.60,.60)
limb('Front_UpperArm',[1.15,3.68,0],[1.31,2.86,-.8],.64,.68)
limb('Front_Forearm',[1.31,2.86,-.8],front,.60,.60)
# Thumb indicates the reversed orientation toward the ring end.
for n,c in [('Rear',rear),('Front',front)]:
 box(n+'_Backhand',[.46,.46,.48],c,'Hands')
 box(n+'_Thumb',[.17,.24,.19],c+np.array([-.23,.16,-.15]),'Hands')
for x in [-.22,.22]:box('Eye',[.075,.13,.02],[x,4.57,-.486],'Eyes')
box('Mouth',[.24,.04,.02],[0,4.29,-.486],'Eyes')
# Local sword y -> thrust direction; x -> upward, slot shown from side.
R=np.column_stack(([0,1,0],direction,np.cross([0,1,0],direction)))
T=np.eye(4);T[:3,:3]=R
# rear hand aligned with local grip coordinate -0.40; ring outside torso side.
T[:3,3]=rear-direction*(-.40)
held=[]
for name,m,mat in weapon:
 c=m.copy();c.apply_transform(T);held.append(('Held_'+name,c,mat))
pose=avatar+held
for _,mesh,_ in pose:
 mesh.apply_transform(np.diag([1,1,-1,1]))
 mesh.fix_normals()

# Export glTF: embedded buffers, no external dependencies, names + PBR material colors.
def export_gltf(items,name):
 data=bytearray();views=[];access=[];meshes=[];nodes=[]
 mats=[{'name':k,'pbrMetallicRoughness':{'baseColorFactor':[c/255 for c in COL[k]]+[1], 'metallicFactor':MET.get(k,0),'roughnessFactor':.48 if k in MET else .85},'doubleSided':False} for k in COL]
 def acc(a,typ,component):
  while len(data)%4:data.append(0)
  off=len(data);data.extend(a.tobytes());views.append({'buffer':0,'byteOffset':off,'byteLength':a.nbytes})
  d={'bufferView':len(views)-1,'componentType':component,'count':len(a),'type':typ}
  if typ=='VEC3':d.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
  access.append(d);return len(access)-1
 for title,m,mat in items:
  # Per-face split normals: hard low-poly facets, consistent across importers.
  v=np.asarray(m.triangles.reshape(-1,3),dtype='<f4');n=np.repeat(m.face_normals,3,axis=0).astype('<f4');idx=np.arange(len(v),dtype='<u4')
  pi,ni,ii=acc(v,'VEC3',5126),acc(n,'VEC3',5126),acc(idx,'SCALAR',5125)
  meshes.append({'name':title,'primitives':[{'attributes':{'POSITION':pi,'NORMAL':ni},'indices':ii,'material':list(COL).index(mat)}]});nodes.append({'name':title,'mesh':len(meshes)-1})
 g={'asset':{'version':'2.0','generator':'Custom low-poly model; coordinates in studs; Y up'},'scene':0,'scenes':[{'name':name,'nodes':list(range(len(nodes)))}],'nodes':nodes,'meshes':meshes,'materials':mats,'buffers':[{'byteLength':len(data),'uri':'data:application/octet-stream;base64,'+base64.b64encode(data).decode()}],'bufferViews':views,'accessors':access}
 (P/(name+'.gltf')).write_text(json.dumps(g,separators=(',',':')))
 # Binary copy for Blender and common viewers.
 g['buffers']=[{'byteLength':len(data)}];j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4);data+=b'\0'*((-len(data))%4)
 total=12+8+len(j)+8+len(data)
 (P/(name+'.glb')).write_bytes(struct.pack('<III',0x46546c67,2,total)+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(data),0x004e4942)+data)
export_gltf(weapon,'Cannon_Greatsword');export_gltf(pose,'Avatar_Chest_Pose')
# OBJ + MTL fallback.
mtl=[]
for k,c in COL.items():mtl.extend(['newmtl '+k,'Kd '+' '.join(str(x/255) for x in c),'Ks 0.25 0.25 0.25','Ns 35',''])
(P/'materials.mtl').write_text('\n'.join(mtl))
for items,name in [(weapon,'Cannon_Greatsword'),(pose,'Avatar_Chest_Pose')]:
 lines=['mtllib materials.mtl'];offset=1
 for title,m,mat in items:
  lines+=['o '+title,'usemtl '+mat]
  lines+=['v %.6f %.6f %.6f'%tuple(v) for v in m.vertices]
  lines+=['f '+' '.join(str(int(i)+offset) for i in f) for f in m.faces];offset+=len(m.vertices)
 (P/(name+'.obj')).write_text('\n'.join(lines))
# Validation of actual exported objects.
checks=[]
for name,m,mat in weapon:
 assert np.isfinite(m.vertices).all() and m.is_watertight and m.volume>0,(name,m.is_watertight,m.volume)
 checks.append({'name':name,'triangles':len(m.faces),'watertight':bool(m.is_watertight)})
for name in ['Cannon_Greatsword','Avatar_Chest_Pose']:
 loaded=trimesh.load(P/(name+'.glb'),force='scene');assert len(loaded.geometry)>0
bounds=np.vstack([m.bounds for _,m,_ in weapon]);dims=(bounds.max(0)-bounds.min(0)).tolist()
(P/'model_info.json').write_text(json.dumps({'units':'studs','weapon_dimensions_xyz':dims,'weapon_triangles':sum(len(m.faces) for _,m,_ in weapon),'avatar_height':5,'grip_length':1.23,'rear_hand_chest_contact':True,'weapon_components':checks,'avatar':'Static custom block mannequin, not a Roblox rig','animations':None},indent=2))
print('BUILT',len(weapon),'parts',sum(len(m.faces) for _,m,_ in weapon),'triangles',dims)

# Orthographic software rendering of actual exported geometry, using a z buffer.
def render(items,eye,target,w,h,scale):
 eye=np.array(eye,float);target=np.array(target,float);back=eye-target;back/=np.linalg.norm(back);right=np.cross([0,1,0],back);right/=np.linalg.norm(right);up=np.cross(back,right)
 B=np.array([right,up,back]);img=np.zeros((h,w,3),np.uint8);img[:]=[237,234,226];depth=np.full((h,w),-np.inf)
 light=np.array([-1,2,3],float);light/=np.linalg.norm(light)
 for _,m,mat in items:
  v=(m.vertices-target)@B.T;v[:,0]=v[:,0]*scale+w/2;v[:,1]=h/2-v[:,1]*scale
  for f,n in zip(m.faces,m.face_normals):
   p=v[f];x0=max(0,int(np.floor(p[:,0].min())));x1=min(w-1,int(np.ceil(p[:,0].max())));y0=max(0,int(np.floor(p[:,1].min())));y1=min(h-1,int(np.ceil(p[:,1].max())))
   if x1<x0 or y1<y0:continue
   a,b,c=p;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
   if abs(den)<1e-8:continue
   xs,ys=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
   u=((b[1]-c[1])*(xs-c[0])+(c[0]-b[0])*(ys-c[1]))/den;vv=((c[1]-a[1])*(xs-c[0])+(a[0]-c[0])*(ys-c[1]))/den;ww=1-u-vv
   z=u*a[2]+vv*b[2]+ww*c[2];patch=depth[y0:y1+1,x0:x1+1];mask=(u>=-1e-7)&(vv>=-1e-7)&(ww>=-1e-7)&(z>patch)
   shade=.60+.40*max(0,np.dot(n@B.T,light));color=np.clip(np.array(COL[mat])*shade,0,255).astype(np.uint8)
   img[y0:y1+1,x0:x1+1][mask]=color;patch[mask]=z[mask]
 return Image.fromarray(img)
# A broad-face view plus avatar in a three-quarter view; both actual meshes.
a=render(weapon,[.7,1.7,14],[0,1.55,0],550,1050,164)
b=render(pose,[-7,6,17],[1.55,2.55,.65],1250,1050,156)
canvas=Image.new('RGB',(1800,1180),(237,234,226));canvas.paste(a,(0,100));canvas.paste(b,(550,100));d=ImageDraw.Draw(canvas)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
d.text((52,25),'HOLLOW CANNON GREATSWORD',font=ImageFont.truetype(bold,35),fill=(36,43,52))
d.text((54,74),'ACTUAL 3D MODEL  /  STEEL · GOLD · LEATHER',font=ImageFont.truetype(font,18),fill=(88,91,95))
d.line((550,110,550,1080),fill=(204,200,190),width=2)
d.text((54,1130),'WEAPON / 5.73 STUDS',font=ImageFont.truetype(bold,18),fill=(50,55,61))
d.text((630,1130),'5-STUD MANNEQUIN / TWO-HAND CHEST POSE',font=ImageFont.truetype(bold,18),fill=(50,55,61))
canvas.save(P/'Model_Preview.png')
side=render(pose,[-2,4,20],[1.5,2.5,.3],1400,1000,165);side.save(P/'Side_Pose.png')
