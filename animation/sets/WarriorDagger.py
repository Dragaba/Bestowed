"""Dagger variation for the R6 warrior, with the approved combo's kick."""

import math
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import WarriorSlash as slash
import WarriorCombo as sword_combo

NAME = "WarriorDagger"
OUT = Path(slash.r6.PREVIEW_DIR)/NAME
JOIN = 116
KICK_SOURCE = 184
OFFSET = KICK_SOURCE-JOIN
END = sword_combo.END-OFFSET


def dagger(arm):
    handle = bpy.data.objects.new("Leaf-bladed dagger",None)
    bpy.context.scene.collection.objects.link(handle)
    slash.build_rig._parent_to_bone(handle,arm,"RightGrip",
        arm.data.bones["RightGrip"].matrix_local @ slash.r6.GLB_TO_ROBLOX.to_4x4())
    slash.box(handle,"Walnut grip",(.20,.19,.87),(0,0,-.015),slash.LEATHER,.07)
    for i in range(6):
        slash.box(handle,"Grip binding",(.212,.202,.033),(0,0,-.34+.12*i),slash.DARK,.05)
    slash.box(handle,"Disc pommel",(.30,.25,.15),(0,0,-.48),slash.BRASS,.06)
    for side in (-1,1):
        guard = slash.box(handle,"Quillon",(.36,.18,.12),(side*.15,0,.41),slash.STEEL,.055)
        guard.rotation_euler.y = -side*.26
    slash.box(handle,"Blade socket",(.28,.19,.17),(0,0,.46),slash.BRASS,.04)
    # Short leaf profile, flared shoulders and a raised centre ridge.
    rings = [(.49,.105,.070),(.61,.185,.076),(.85,.192,.069),(1.51,.105,.042)]
    vertices = [(x,y,z) for z,w,d in rings for x,y in [(-w,0),(0,-d),(w,0),(0,d)]]
    tip = len(vertices)
    vertices.append((0,0,1.86))
    faces = [(3,2,1,0)]
    for j in range(len(rings)-1):
        faces += [(4*j+i,4*j+(i+1)%4,4*j+4+(i+1)%4,4*j+4+i) for i in range(4)]
    faces += [(tip-4+i,tip-4+(i+1)%4,tip) for i in range(4)]
    mesh = bpy.data.meshes.new("Forged dagger blade")
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    blade = bpy.data.objects.new("Dagger blade",mesh)
    bpy.context.scene.collection.objects.link(blade)
    blade.parent = handle
    for material,color in [("Dagger silver",(.86,.91,.90,1)),("Dagger bevel",(.51,.65,.70,1))]:
        mesh.materials.append(slash.build_rig._material(material,color))
    for face in mesh.polygons:
        face.material_index = face.index%2


def body(arm):
    slash.keys(arm,"RootJoint",[(0,(6,-2,18)),(13,(4,2,37)),(19,(3,4,44)),
        (28,(4,-4,-18)),(36,(0,-5,-38)),(45,(-2,-5,-41)),(56,(16,1,16)),
        (61,(19,2,24)),(72,(6,-2,3)),(83,(7,-5,-27)),(90,(10,-5,-33)),
        (99,(5,2,12)),(106,(2,5,41)),(112,(7,6,44))])
    slash.keys(arm,"RootJoint",[(0,(0,0,-.08)),(18,(.12,-.05,-.14)),
        (33,(-.16,-.16,-.04)),(46,(-.20,-.11,-.04)),(58,(.10,-.63,-.18)),
        (63,(.16,-.65,-.18)),(75,(-.07,-.35,-.085)),(89,(-.20,-.34,-.17)),
        (105,(.22,-.55,-.09)),(112,(.27,-.59,-.16))],"location")
    slash.keys(arm,"Neck",[(0,(-2,0,-14)),(18,(-2,-2,-31)),(35,(1,3,27)),
        (45,(2,2,30)),(60,(-10,-1,-16)),(74,(-4,2,0)),(89,(-4,3,25)),
        (104,(-1,-4,-27)),(112,(-5,-4,-30))])
    slash.keys(arm,"Right Shoulder",[(0,(-16,-4,49)),(12,(-5,28,68)),
        (19,(7,39,76)),(25,(-10,3,87)),(32,(-40,-48,100)),(36,(-42,-53,105)),
        (44,(-28,-26,142)),(48,(-22,-19,149)),(54,(-11,-6,109)),
        (58,(-6,1,82)),(63,(-7,4,78)),(72,(-25,-26,57)),
        (81,(-32,-44,38)),(88,(-35,-52,33)),(94,(-27,-28,43)),
        (100,(-13,7,70)),(106,(3,35,98)),(112,(3,36,92)),
        (123,(-2,17,63)),(143,(-14,-9,49)),(158,(-17,-15,48)),
        (177,(-11,-3,47)),(END,(-11,0,44))])
    slash.keys(arm,"Left Shoulder",[(0,(-12,-16,-46)),(19,(-16,-7,-26)),
        (33,(-13,-18,-54)),(47,(-7,-23,-68)),(59,(-26,12,14)),
        (72,(-17,2,-20)),(88,(-9,-20,-55)),(103,(-27,10,5)),
        (113,(-23,5,-4)),(130,(-12,-7,-31)),(153,(-14,-14,-44)),
        (174,(-10,-13,-38)),(END,(-11,-11,-33))])


def approved_flourish(arm):
    path = Path(slash.r6.BLEND_DIR)/"WarriorCombo.blend"
    with bpy.data.libraries.load(str(path)) as (source,target):
        title = "Three cuts and a front kick"
        if title not in source.actions:
            raise ValueError("Missing approved rigid R6 flourish")
        target.actions = [title]
    source_action = target.actions[0]
    for curve in slash.channelbag(source_action).fcurves:
        joint = curve.data_path.split('"')[1]
        if joint not in ("RootJoint","Neck","Right Hip","Left Hip"):
            continue
        bone = arm.pose.bones[joint]
        prop = curve.data_path.rsplit(".",1)[-1]
        for frame in range(JOIN,END+1):
            getattr(bone,prop)[curve.array_index] = curve.evaluate(frame+OFFSET)
            bone.keyframe_insert(prop,index=curve.array_index,frame=frame,group=joint)
    bpy.data.actions.remove(source_action)


def footwork(arm,scene):
    rig = slash.r6.load_rig()
    root = arm.pose.bones["RootJoint"]
    parts = slash.r6.part_rest(rig)
    for f in range(JOIN):
        scene.frame_set(f)
        gather = sword_combo.ease(10,23,f)
        lunge = sword_combo.ease(42,55,f)
        close = sword_combo.ease(79,92,f)
        feet = [("Right",(-.72-.14*gather-.10*close,.37-.21*gather-.31*close,
                          .12*math.sin(math.pi*gather)**2+.10*math.sin(math.pi*close)**2),-13-12*close),
                ("Left",(.71+.195*lunge,-.30-.61*lunge,.19*math.sin(math.pi*lunge)**2),9)]
        for side,foot,yaw in feet:
            bone = arm.pose.bones[side+" Hip"]
            part = slash.r6.phi(parts[side+" Leg"],rig["rootHeight"])
            neutral = root.matrix @ root.bone.matrix_local.inverted() @ bone.bone.matrix_local
            world = slash.planted_leg(root,bone,part,foot,yaw)
            basis = neutral.inverted() @ world @ part.inverted() @ bone.bone.matrix_local
            bone.location = basis.to_translation()
            bone.rotation_euler = basis.to_euler("ZYX",bone.rotation_euler)
            for prop in ("location","rotation_euler"):
                bone.keyframe_insert(prop,frame=f,group=bone.name)


def knife_hand(arm,scene):
    guide = bpy.data.objects.new("Dagger hand guide",None)
    scene.collection.objects.link(guide)
    # Guide rotations describe the wrist. The independent grip turn reverses
    # the dagger about the hand centre during the recovery from the stab.
    wrist = [(0,(-10,12,-5)),(19,(10,5,-6)),(32,(-13,8,7)),(45,(-13,6,0)),
             (50,(-10,5,-9)),(58,(-7,5,-64)),(63,(-6,6,-67)),
             (72,(-18,16,-22)),(82,(-22,18,32)),(88,(-26,25,60)),
             (95,(-18,19,64)),(105,(8,4,52)),(114,(11,0,39)),
             (129,(4,8,12)),(153,(-7,14,8)),(END,(-8,10,2))]
    for frame,angles in wrist:
        guide.rotation_euler = tuple(map(math.radians,angles))
        guide.keyframe_insert("rotation_euler",frame=frame)
    for frame,angle in [(0,180),(65,180),(68,175),(73,103),(78,22),(81,0),(END,0)]:
        guide.location.x = math.radians(angle)
        guide.keyframe_insert("location",index=0,frame=frame)
    curves = guide.animation_data.action
    sword_combo.smooth_keys(curves)
    bone = arm.pose.bones["RightGrip"]
    mount = slash.r6.GLB_TO_ROBLOX
    prev = bone.rotation_euler.copy()
    for f in range(END+1):
        scene.frame_set(f)
        palm = Euler(tuple(guide.rotation_euler),"ZYX").to_matrix()
        flip = Matrix.Rotation(guide.location.x,3,"Y")
        pose = palm @ mount @ flip @ mount.inverted()
        prev = pose.to_euler("ZYX",prev)
        bone.rotation_euler = prev
        bone.keyframe_insert("rotation_euler",frame=f,group=bone.name)
    bpy.data.objects.remove(guide,do_unlink=True)
    bpy.data.actions.remove(curves)


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    scene = slash.build_rig.reset_scene()
    arm = slash.build_rig.build()
    slash.dress()
    dagger(arm)
    scene.frame_end = END
    body(arm)
    approved_flourish(arm)
    action = arm.animation_data.action
    sword_combo.smooth_keys(action)
    footwork(arm,scene)
    knife_hand(arm,scene)
    action.name = "Dagger - reverse cut, stab, rising slash and kick"
    action["duration"],action["looped"] = END/slash.r6.FPS,False
    for name,frame in [("Reverse slash",27),("Reverse stab",58),("Grip change",74),
                       ("Rising slash",99),("R6 front kick",226-OFFSET)]:
        scene.timeline_markers.new(name,frame=frame)
        action["marker_"+name] = frame/slash.r6.FPS
    slash.setup_camera(scene)
    target = Vector((-.18,-.76,2.85))
    scene.camera.location = target + Vector((-7.5,-14,4.0))
    scene.camera.rotation_euler = (target-scene.camera.location).to_track_quat("-Z","Y").to_euler()
    scene.camera.data.ortho_scale = 9.45
    scene.sync_mode = "FRAME_DROP"
    scene.frame_set(0)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    scene.render.image_settings.media_type = "VIDEO"
    scene.render.ffmpeg.format,scene.render.ffmpeg.codec = "MPEG4","H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.filepath = str(OUT/(NAME+".mp4"))
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(slash.r6.BLEND_DIR)/(NAME+".blend")))
    sword_combo.export_r6(arm,NAME,OUT)
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
