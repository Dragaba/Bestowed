"""One two-handed R6 cut. Run with Blender's --python option."""

from pathlib import Path
import math
import sys
import xml.etree.ElementTree as ET

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import build_rig
import r6
from clipkit import channelbag
from export_r6_showcase import add_sequence
from render_r6_showcase import Motion

OUT = Path(r6.PREVIEW_DIR) / "WarriorSlash"
END = 88
HAND_SPACING = .74
STEEL = (0.33, 0.43, 0.47, 1)
SILVER = (0.73, 0.82, 0.85, 1)
LEATHER = (0.13, 0.059, 0.033, 1)
BRASS = (0.65, 0.37, 0.12, 1)
CLOTH = (0.065, 0.22, 0.22, 1)
DARK = (0.045, 0.068, 0.073, 1)
RUST = (0.55, 0.14, 0.062, 1)


def bevel(obj, width):
    mod = obj.modifiers.new("Soft edges", "BEVEL")
    mod.width, mod.segments = width, 3
    obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return obj


def box(parent, name, size, loc, color, radius=0.025):
    obj = build_rig._box(name, size, color)
    obj.parent, obj.location = parent, loc
    return bevel(obj, radius)


def lathe(parent, name, profile, color, segments=20):
    # Elliptical rings in the head part's XZ plane, rising along local Y.
    verts = [(rx * math.cos(i*math.tau/segments), y, rz * math.sin(i*math.tau/segments))
             for y, rx, rz in profile for i in range(segments)]
    faces = [tuple(range(segments))]
    for j in range(len(profile)-1):
        for i in range(segments):
            k = (i+1) % segments
            faces.append((j*segments+i, (j+1)*segments+i, (j+1)*segments+k, j*segments+k))
    faces.append(tuple(reversed(range(len(verts)-segments, len(verts)))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(build_rig._material(name, color))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


def dress():
    objects = bpy.data.objects
    for name in ("Chest", "Nose"):
        bpy.data.objects.remove(objects[name], do_unlink=True)
    for name, color in [("Head", (0.69,0.40,0.23,1)), ("Torso", CLOTH),
                        ("Right Arm", CLOTH), ("Left Arm", CLOTH),
                        ("Left Leg", DARK), ("Right Leg", DARK)]:
        obj = objects[name]
        obj.data.materials[0].diffuse_color = color
        bevel(obj, 0.10 if name == "Head" else 0.065)
    h, t = objects["Head"], objects["Torso"]
    # Round the head under the helmet rim so its square corners stay inside.
    head_bevel = next(m for m in h.modifiers if m.type == "BEVEL")
    head_bevel.width = .24
    for side in (-1,1):
        box(h, "Eye", (.095,.105,.035), (side*.238,.038,-.625), DARK)
        brow = box(h, "Brow", (.21,.055,.04), (side*.24,.16,-.629), LEATHER)
        brow.rotation_euler.z = side*.09
        box(h, "Cheek plate", (.10,.38,.46), (side*.621,-.04,-.22), STEEL, .043)
    box(h,"Mouth",(.19,.035,.026),(.015,-.255,-.627),LEATHER)
    lathe(h,"Helmet crown",[(.27,.81,.85),(.42,.78,.82),(.69,.62,.66),(.84,.35,.38),(.89,.06,.07)],STEEL)
    lathe(h,"Helmet brim",[(.23,.92,.94),(.29,.93,.95),(.39,.77,.80)],DARK)
    lathe(h,"Bronze helmet band",[(.35,.79,.83),(.405,.78,.82)],BRASS)
    box(t,"Belt",(2.036,.22,1.034),(0,-.65,0),LEATHER,.04)
    box(t,"Buckle",(.29,.20,.055),(.12,-.65,-.53),BRASS)
    box(t,"Sash",(.30,2.19,.067),(-.03,.08,-.52),RUST).rotation_euler.z = -.60
    box(t,"Collar",(1.2,.16,1.03),(0,.89,0),DARK,.06)
    for side in ("Right","Left"):
        arm, leg = objects[side+" Arm"], objects[side+" Leg"]
        # End the sleeve at the bracer so a separate fist reads on the handle.
        for v in arm.data.vertices:
            if v.co.y < 0:
                v.co.y = -.30
                v.co.x *= .91
                v.co.z *= .91
        box(arm,side+" shoulder plate",(1.08,.36,1.09),(0,.74,0),STEEL,.12)
        box(arm,side+" cuff",(.90,.43,.88),(0,-.465,0),LEATHER,.065)
        box(arm,side+" glove",(.70,.42,.75),(0,-.80,0),DARK,.10)
        box(arm,side+" cuff binding",(.92,.067,.90),(0,-.30,0),BRASS)
        box(leg,side+" boot",(1.015,.72,1.03),(0,-.61,-.008),LEATHER,.075)
        box(leg,side+" boot top",(1.04,.12,1.055),(0,-.29,0),DARK,.045)


def sword(arm):
    anchor = bpy.data.objects.new("Hand-and-a-half sword", None)
    bpy.context.scene.collection.objects.link(anchor)
    build_rig._parent_to_bone(anchor, arm, "RightGrip",
        arm.data.bones["RightGrip"].matrix_local @ r6.GLB_TO_ROBLOX.to_4x4())
    box(anchor,"Leather grip",(.17,.17,1.63),(0,0,-.33),LEATHER,.068)
    for i in range(14):
        box(anchor,"Wrap",(.181,.181,.036),(0,0,-1.07+i*.112),DARK,.045)
    box(anchor,"Pommel",(.29,.24,.235),(0,0,-1.20),STEEL,.085)
    box(anchor,"Crossguard",(.91,.15,.135),(0,0,.49),STEEL,.055)
    box(anchor,"Guard collar",(.255,.20,.18),(0,0,.50),BRASS,.032)
    rings = [(.55,.132,.050),(.79,.127,.046),(2.70,.085,.032)]
    verts = [(x,y,z) for z,w,d in rings for x,y in [(-w,0),(0,-d),(w,0),(0,d)]]
    verts.append((0,0,3.06))
    faces = [(3,2,1,0)] + [(4*j+i,4*j+(i+1)%4,4*j+4+(i+1)%4,4*j+4+i)
                            for j in range(2) for i in range(4)]
    faces += [(8+i,8+(i+1)%4,12) for i in range(4)]
    mesh = bpy.data.meshes.new("Diamond section")
    mesh.from_pydata(verts,[],faces)
    blade = bpy.data.objects.new("Steel blade",mesh)
    bpy.context.scene.collection.objects.link(blade)
    blade.parent = anchor
    for name,color in [("Honed steel",SILVER),("Steel bevel",(.43,.54,.60,1))]:
        mesh.materials.append(build_rig._material(name,color))
    for face in mesh.polygons:
        face.material_index = face.index % 2


def keys(arm, joint, values, prop="rotation_euler"):
    bone = arm.pose.bones[joint]
    for frame, value in values:
        setattr(bone,prop,tuple(map(math.radians,value)) if prop=="rotation_euler" else value)
        bone.keyframe_insert(prop,frame=frame,group=joint)


def two_handed_arc(arm, scene, path=None, first=0, last=END, edge_roll=None):
    # Heading and elevation describe the tip arc independently of body yaw.
    # The third angle lifts the joined hands around the shoulder line.
    if path is None:
        path = [(0,(-8,43,-40)),(10,(-20,46,-35)),(22,(-69,59,-9)),
            (32,(-111,59,11)),(36,(-117,55,14)),(40,(-93,44,10)),
            (46,(-12,14,-4)),(52,(53,-18,-29)),(58,(72,-28,-44)),
            (64,(74,-29,-50)),(74,(51,7,-53)),(82,(13,37,-45)),(END,(-8,43,-40))]
    # Temporary authoring curves supply continuous, clamped cubic tangents.
    guide = bpy.data.objects.new("Sword arc guide", None)
    scene.collection.objects.link(guide)
    for frame, angles in path:
        guide.location = tuple(map(math.radians,angles))
        guide.keyframe_insert("location",frame=frame)
    for frame, angle in edge_roll or []:
        guide.rotation_euler.y = math.radians(angle)
        guide.keyframe_insert("rotation_euler",index=1,frame=frame)
    guide_action = guide.animation_data.action
    for curve in channelbag(guide_action).fcurves:
        for k in curve.keyframe_points:
            k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"

    root = arm.pose.bones["RootJoint"]
    shoulders = [arm.pose.bones[side+" Shoulder"] for side in ("Right","Left")]
    wrist = arm.pose.bones["RightGrip"]
    grip_rests = [wrist.bone.matrix_local,arm.data.bones["LeftGripPreview"].matrix_local]
    offsets = [g.translation-s.bone.matrix_local.translation for s,g in zip(shoulders,grip_rests)]
    sword_rest = wrist.bone.matrix_local.to_3x3() @ r6.GLB_TO_ROBLOX
    previous = {}

    def key_rotation(bone, matrix, frame):
        rot = matrix.to_euler("ZYX",previous.get(bone.name,bone.rotation_euler))
        previous[bone.name] = rot.copy()
        bone.rotation_euler = rot
        bone.keyframe_insert("rotation_euler",frame=frame,group=bone.name)

    for frame in range(first,last+1):
        scene.frame_set(frame)
        heading,pitch,lift = guide.location
        torso = (root.matrix @ root.bone.matrix_local.inverted()).to_3x3()
        horizontal = Vector((math.sin(heading),-math.cos(heading),0))
        axis = horizontal*math.cos(pitch) + Vector((0,0,math.sin(pitch)))
        direction = torso.transposed() @ axis
        # The upper hand must lie on both arm reach spheres. Move the rear
        # sphere by the grip separation, then choose its forward intersection.
        shoulder_r,shoulder_l = [s.bone.matrix_local.translation for s in shoulders]
        span = shoulder_l + HAND_SPACING*direction - shoulder_r
        unit = span.normalized()
        reach_r,reach_l = [v.length for v in offsets]
        along = (reach_r**2-reach_l**2+span.length_squared)/(2*span.length)
        radius_sq = reach_r**2-along**2
        if radius_sq <= 0:
            raise ValueError(f"Unreachable grip at frame {frame}")
        pole = Vector((0,-math.cos(lift),math.sin(lift)))
        hand_r = shoulder_r + along*unit + math.sqrt(radius_sq)*(pole-unit*pole.dot(unit)).normalized()
        hand_l = hand_r - direction*HAND_SPACING
        arm_rotations = []
        for joint,origin,target,offset in zip(shoulders,(shoulder_r,shoulder_l),(hand_r,hand_l),offsets):
            delta = offset.rotation_difference((target-origin).normalized()).to_matrix()
            rest = joint.bone.matrix_local.to_3x3()
            key_rotation(joint,rest.transposed() @ delta @ rest,frame)
            arm_rotations.append(delta)
        # Align the flat's width across the swept arc, with a descending edge.
        tangent = Vector((math.cos(heading),math.sin(heading),0))
        vertical = axis.cross(tangent)
        roll = guide.rotation_euler.y if edge_roll else .35
        edge = tangent*math.cos(roll)-vertical*math.sin(roll)
        weapon = Matrix((edge,axis.cross(edge),axis)).transposed()
        rest = wrist.bone.matrix_local.to_3x3()
        key_rotation(wrist,rest.transposed() @ arm_rotations[0].transposed()
                     @ torso.transposed() @ weapon @ sword_rest.transposed() @ rest,frame)
    bpy.data.objects.remove(guide,do_unlink=True)
    bpy.data.actions.remove(guide_action)


def planted_leg(root, bone, part_rest, foot, yaw):
    rest = bone.bone.matrix_local
    neutral = root.matrix @ root.bone.matrix_local.inverted() @ rest
    upper = part_rest @ Vector((0,1,0))
    socket = (neutral @ rest.inverted()) @ upper
    down = (Vector(foot)-socket).normalized()
    tilt = Vector((0,0,-1)).rotation_difference(down).to_matrix().to_4x4()
    turn = Matrix.Rotation(math.radians(yaw),4,"Z")
    orient = tilt @ turn @ part_rest.to_3x3().to_4x4()
    lowest = min((orient @ Vector((x,-1,z))).z for x in (-.5,.5) for z in (-.5,.5))
    center = Vector(foot) - orient @ Vector((0,-1,0))
    center.z = foot[2]-lowest
    return Matrix.Translation(center) @ orient


def movement(arm, scene):
    keys(arm,"RootJoint",[(0,(2,-1,5)),(12,(1,-3,-6)),(25,(-3,-6,-25)),
         (31,(-2,-5,-29)),(40,(5,1,0)),(49,(10,5,29)),(56,(9,5,34)),
         (69,(4,1,19)),(82,(2,-1,6)),(END,(2,-1,5))])
    keys(arm,"RootJoint",[(0,(0,0,-.045)),(23,(-.14,.065,-.095)),
         (32,(-.13,.053,-.115)),(48,(.115,-.19,-.12)),(56,(.14,-.21,-.09)),
         (72,(.043,-.078,-.065)),(END,(0,0,-.045))],"location")
    keys(arm,"Neck",[(0,(-1,0,-4)),(28,(1,4,23)),(35,(1,4,24)),
         (48,(-4,-2,-19)),(57,(-4,-4,-27)),(72,(-2,0,-13)),(END,(-1,0,-4))])
    action = arm.animation_data.action
    for curve in channelbag(action).fcurves:
        for k in curve.keyframe_points:
            k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
    two_handed_arc(arm,scene)
    # Solve each rigid R6 leg against a fixed sole position. At the rear foot,
    # let the heel turn slightly with the transfer while the toe bears weight.
    root = arm.pose.bones["RootJoint"]
    for frame in range(END+1):
        scene.frame_set(frame)
        step = min(1,max(0,(frame-16)/20))
        land = step*step*(3-2*step)
        rise = .13*math.sin(math.pi*step)**2
        for side, foot in [("Right",(-.79,.35,0)),("Left",(.72+.075*land,-.32-.29*land,rise))]:
            bone = arm.pose.bones[side+" Hip"]
            rest = bone.bone.matrix_local
            neutral = root.matrix @ root.bone.matrix_local.inverted() @ rest
            part_rest = r6.phi(r6.part_rest(r6.load_rig())[side+" Leg"],3)
            world = planted_leg(root,bone,part_rest,foot,9 if side=="Left" else -13)
            basis = neutral.inverted() @ world @ part_rest.inverted() @ rest
            bone.location = basis.to_translation()
            bone.rotation_euler = basis.to_euler("ZYX",bone.rotation_euler)
            for prop in ("location","rotation_euler"):
                bone.keyframe_insert(prop,frame=frame,group=bone.name)
    action.name = "Warrior Slash - Two Hands"
    action["duration"], action["looped"] = END/r6.FPS, False
    for name,f in [("WindupEnd",37),("StrikeEnd",52)]:
        action["marker_"+name] = f/r6.FPS
        scene.timeline_markers.new(name,frame=f)
    return action


def setup_camera(scene):
    camera = bpy.data.objects.new("Slash camera",bpy.data.cameras.new("Slash camera"))
    scene.collection.objects.link(camera)
    target = Vector((-.05,-.65,3.05))
    camera.location = target + Vector((3.5,-15,4.4))
    camera.rotation_euler = (target-camera.location).to_track_quat("-Z","Y").to_euler()
    camera.data.type, camera.data.ortho_scale = "ORTHO", 10.8
    scene.camera = camera
    rear = camera.copy()
    rear.name = "Player view"
    scene.collection.objects.link(rear)
    rear.location = target + Vector((3.5,13,7))
    rear.rotation_euler = (target-rear.location).to_track_quat("-Z","Y").to_euler()
    floor = bpy.data.objects["Ground"]
    floor.scale = (12,12,1)
    floor.data.materials[0].diffuse_color = (.27,.30,.29,1)
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = .85
    scene.display.render_aa = "8"
    shade = scene.display.shading
    shade.color_type, shade.light = "MATERIAL","STUDIO"
    shade.show_shadows, shade.show_cavity = True,True
    shade.shadow_intensity = .30
    shade.cavity_type, shade.cavity_ridge_factor = "WORLD",1.1
    scene.render.resolution_x,scene.render.resolution_y = 960,720
    scene.render.resolution_percentage = 100
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
                area.spaces.active.shading.color_type = "MATERIAL"


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    scene = build_rig.reset_scene()
    arm = build_rig.build()
    dress()
    sword(arm)
    action = movement(arm,scene)
    setup_camera(scene)
    scene.frame_start,scene.frame_end = 0,END
    scene.frame_set(0)
    scene.sync_mode = "FRAME_DROP"
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.context.preferences.filepaths.save_version = 0
    scene.render.image_settings.media_type = "VIDEO"
    scene.render.ffmpeg.format,scene.render.ffmpeg.codec = "MPEG4","H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.filepath = str(OUT / "WarriorSlash.mp4")
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(r6.BLEND_DIR)/"WarriorSlash.blend"))
    document = ET.Element("roblox",{"version":"4"})
    grip = r6.load_rig()["rightGrip"]
    basis = r6.cframe(grip["c0"]).inverted() @ r6.cframe(grip["handGrip"])
    add_sequence(document,arm,action.name,Motion(action),2,basis)
    ET.ElementTree(document).write(OUT/"WarriorSlash.rbxmx",encoding="utf-8",xml_declaration=True)
    bpy.ops.render.render(animation=True)
    scene.camera = bpy.data.objects["Player view"]
    scene.render.filepath = str(OUT / "WarriorSlash-PlayerView.mp4")
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
