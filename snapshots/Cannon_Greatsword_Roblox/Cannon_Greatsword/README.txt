HOLLOW CANNON GREATSWORD — Roblox 3D asset

CONTENTS
Cannon_Greatsword.gltf: recommended Studio import; embedded material data.
Cannon_Greatsword.glb: binary version for Blender / 3D viewers.
Cannon_Greatsword.obj + materials.mtl: fallback format, keep together.
Avatar_Chest_Pose.gltf / .glb / .obj: separate static scale-and-pose scene.
Model_Preview.png: actual mesh render beside its posed mannequin.
Side_Pose.png: additional view of the actual pose.
model_info.json: dimensions and geometry checks.
build_model.py: editable procedural source (Python + numpy, trimesh, Pillow).

ROBLOX STUDIO
1. Extract the ZIP first.
2. File > Import; select Cannon_Greatsword.gltf.
3. Set Scale Unit to Studs. The complete sword is 5.73 studs long.
4. Keep Merge Meshes disabled to retain separate named material pieces.
5. Enable Anchored for an initial display model; inspect the preview and import.
6. Import Avatar_Chest_Pose.gltf separately if you want the scale reference.
   Its custom mannequin is 5 studs tall. It is a static mesh, not a playable
   Roblox avatar, R6 rig, animation, or UGC body.

Official importer reference: https://create.roblox.com/docs/studio/importer
If an importer handles units differently, adjust the overall sword length to
5.73 studs. Do not individually scale its components. The standalone mesh is
Y-up, with origin at the middle of the leather grip.

BLENDER
File > Import > glTF 2.0; select either .glb file. The objects and materials
remain separate and editable. Save as .blend after import if desired.

DESIGN
Silver steel twin rails with an actually open center, simple gold S guard,
plain gold ring pommel, brown two-handed leather grip, black fictional cannon.
The pose has both hands on the leather grip; the back of the rear hand touches
the chest. Hands and arms are stylized block geometry for pose reference.
Weapon: 1,320 triangles, 22 named components, 5.73 x 2.02 x 0.482 studs.
Components use closed meshes with outward normals. Colors are embedded as
materials; no external textures are needed for glTF/GLB.

SCOPE AND CHECKS
Mesh data was checked for finite coordinates, positive volume and closed
component surfaces. GLB exports were reopened successfully for validation.
Actual meshes were rendered and visually checked. Roblox Studio import was
not run in this environment, so check scale/material appearance in its preview.
This delivery contains a model and static pose reference only. Three forward
stabs then a cannon shot are your intended moveset, not implemented animations
or combat scripts. Cannon geometry is a fictional visual prop only.
