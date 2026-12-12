"""Render the four-beat R6 combo from the approved WarriorSlash Blender file."""

import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import WarriorSlash as slash

JOIN = 58
END = 266
NAME = "WarriorCombo"


def approved_opening(arm, scene):
    original = arm.animation_data.action
    combo = bpy.data.actions.new("Three cuts and a front kick")
    samples = [(curve.data_path, curve.array_index,
                [curve.evaluate(f) for f in range(JOIN+1)])
               for curve in slash.channelbag(original).fcurves]
    arm.animation_data.action = combo
    for path, index, values in samples:
        bone = arm.pose.bones[path.split('"')[1]]
        prop = path.rsplit(".",1)[1]
        for frame,value in enumerate(values):
            getattr(bone,prop)[index] = value
            bone.keyframe_insert(prop,index=index,frame=frame,group=bone.name)
    scene.frame_set(JOIN)
    return combo


def smooth_keys(action):
    for curve in slash.channelbag(action).fcurves:
        for key in curve.keyframe_points:
            key.handle_left_type = key.handle_right_type = "AUTO_CLAMPED"


def body(arm,scene,action):
    slash.keys(arm,"RootJoint",[
        (66,(8,5,39)),(79,(4,6,51)),(84,(3,5,49)),
        (93,(5,0,3)),(102,(6,-4,-41)),(111,(4,-5,-54)),
        (123,(0,-5,-52)),(137,(-8,-6,-48)),(145,(-6,-5,-44)),
        (153,(2,-2,-20)),(164,(16,6,25)),(175,(19,8,38)),
        (184,(12,6,40)),(193,(5,2,43)),(204,(-4,-3,55)),
        (215,(-11,-5,59)),(222,(-9,-4,59)),(231,(-4,-2,54)),
        (243,(8,3,39)),(254,(3,0,20)),(END,(2,-1,15))])
    slash.keys(arm,"RootJoint",[
        (66,(.15,-.23,-.105)),(81,(.21,-.20,-.10)),(94,(.015,-.33,-.085)),
        (108,(-.24,-.37,-.075)),(122,(-.27,-.38,-.065)),(137,(-.21,-.37,.018)),
        (147,(-.14,-.40,.015)),(165,(.20,-.58,-.16)),(177,(.28,-.61,-.205)),
        (190,(.37,-.66,-.12)),(207,(.58,-.81,-.025)),(215,(.69,-.90,.035)),
        (222,(.79,-.96,.045)),(234,(.56,-.79,-.025)),(244,(.23,-.62,-.15)),
        (254,(.13,-.51,-.07)),(END,(.13,-.50,-.055))],"location")
    slash.keys(arm,"Neck",[
        (66,(-3,-4,-29)),(81,(-1,-4,-38)),(94,(-1,1,8)),(108,(-2,3,39)),
        (125,(1,3,36)),(141,(6,4,38)),(151,(0,1,22)),(169,(-9,-4,-22)),
        (181,(-7,-4,-27)),(195,(-2,0,-18)),(214,(6,2,-15)),(223,(5,2,-15)),
        (239,(-3,0,-30)),(252,(-1,0,-15)),(END,(-1,0,-12))])
    smooth_keys(action)
    # Positive heading points to the fighter's left. Raise the tip on that
    # side, traverse at belt/chest height, then lift it on the opposite side.
    blade = [(52,(53,-18,-29)),(58,(72,-28,-44)),(65,(84,-28,-46)),
             (77,(102,-2,-17)),(83,(106,0,-15)),(88,(82,0,-14)),
             (94,(8,-1,-16)),(100,(-70,-1,-17)),(107,(-102,1,-18)),
             (114,(-109,3,-17)),(122,(-113,21,1)),(134,(-137,61,43)),
             (142,(-145,71,57)),(148,(-138,73,55)),(154,(-81,66,39)),
             (160,(-18,39,8)),(166,(22,-9,-27)),(173,(39,-35,-44)),
             (179,(43,-40,-49)),(187,(44,-39,-50)),(198,(49,-23,-46)),
             (210,(56,5,-33)),(222,(62,23,-31)),(232,(55,32,-37)),
             (245,(34,39,-44)),(258,(1,43,-42)),(END,(-8,43,-40))]
    roll = [(58,20),(78,28),(109,30),(132,62),(147,76),(175,77),
            (190,67),(209,39),(244,24),(END,20)]
    slash.two_handed_arc(arm,scene,blade,JOIN+1,END,edge_roll=roll)


def ease(a,b,f):
    t = max(0,min(1,(f-a)/(b-a)))
    return t*t*(3-2*t)


def legs(arm,scene):
    guide = bpy.data.objects.new("Rigid leg kick guide",None)
    scene.collection.objects.link(guide)
    # Animate the top face of the R6 leg relative to its hip socket. Raise it
    # into the lower torso before tipping the entire block out on a fixed heading.
    # Each pose is (frame, height above socket, forward offset, tilt from vertical).
    kick = [(189,0,0,8),(198,.35,.06,10),(206,.79,.12,16),
            (211,.85,.17,21),(215,.80,.23,33),(219,.55,.36,57),
            (223,.31,.47,70),(226,.28,.48,72),(231,.53,.31,49),
            (237,.72,.14,20),(242,.33,.06,11),(249,0,0,8)]
    for f,rise,reach,angle in kick:
        guide.location = (rise,reach,math.radians(angle))
        guide.keyframe_insert("location",frame=f)
    guide_action = guide.animation_data.action
    smooth_keys(guide_action)
    root = arm.pose.bones["RootJoint"]
    rig = slash.r6.load_rig()
    parts = slash.r6.part_rest(rig)
    for f in range(JOIN+1,END+1):
        scene.frame_set(f)
        gather = ease(71,87,f)
        advance = ease(127,149,f)
        right_foot = (-.79-.17*gather,.35-.50*gather,
                      .16*math.sin(math.pi*gather)**2)
        left_foot = (.795+.11*advance,-.61-.30*advance,.17*math.sin(math.pi*advance)**2)
        pivot = ease(190,207,f)*(1-ease(232,251,f))
        for side,foot,yaw in [("Left",left_foot,9+24*pivot),
                              ("Right",right_foot,-13-12*gather)]:
            bone = arm.pose.bones[side+" Hip"]
            rest = bone.bone.matrix_local
            part = slash.r6.phi(parts[side+" Leg"],rig["rootHeight"])
            neutral = root.matrix @ root.bone.matrix_local.inverted() @ rest
            world = slash.planted_leg(root,bone,part,foot,yaw)
            if side=="Right" and 189 <= f <= 249:
                rise,reach,lift = guide.location
                weight = ease(189,202,f)*(1-ease(237,249,f))
                orient = (Matrix.Rotation(math.radians(60),4,"Z")
                          @ Matrix.Rotation(-lift,4,"X") @ part.to_3x3().to_4x4())
                top = neutral @ rest.inverted() @ part @ Vector((0,1+rise,-reach))
                airborne = Matrix.Translation(top-orient @ Vector((0,1,0))) @ orient
                world = world.lerp(airborne,weight)
            basis = neutral.inverted() @ world @ part.inverted() @ rest
            bone.location = basis.to_translation()
            bone.rotation_euler = basis.to_euler("ZYX",bone.rotation_euler)
            for prop in ("rotation_euler","location"):
                bone.keyframe_insert(prop,frame=f,group=bone.name)
    bpy.data.objects.remove(guide,do_unlink=True)
    bpy.data.actions.remove(guide_action)


def export_r6(arm, name=NAME, directory=slash.OUT):
    document = ET.Element("roblox",{"version":"4"})
    grip = slash.r6.load_rig()["rightGrip"]
    basis = slash.r6.cframe(grip["c0"]).inverted() @ slash.r6.cframe(grip["handGrip"])
    action = arm.animation_data.action
    slash.add_sequence(document,arm,name,slash.Motion(action),2,basis)
    ET.ElementTree(document).write(directory/(name+".rbxmx"),encoding="utf-8",xml_declaration=True)


def main():
    bpy.ops.wm.open_mainfile(filepath=str(Path(slash.r6.BLEND_DIR)/"WarriorSlash.blend"))
    scene = bpy.context.scene
    arm = bpy.data.objects["R6"]
    scene.frame_end = END
    action = approved_opening(arm,scene)
    body(arm,scene,action)
    legs(arm,scene)
    for label, frame in [("1 - Diagonal",46),("2 - Level backhand",94),
                         ("3 - Overhand",162),("R6 leg lift",211),("4 - Front kick",226)]:
        scene.timeline_markers.new(label,frame=frame)
    action["duration"] = END/scene.render.fps
    action["looped"] = False
    scene.frame_set(0)
    # Leave headroom for the third cut while preserving the original opening.
    camera = scene.camera
    camera.keyframe_insert("location",frame=110)
    camera.data.keyframe_insert("ortho_scale",frame=110)
    camera.location.z += .64
    camera.data.ortho_scale = 12.15
    camera.keyframe_insert("location",frame=138)
    camera.data.keyframe_insert("ortho_scale",frame=138)
    scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0
    scene.render.filepath = str(slash.OUT/(NAME+".mp4"))
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(slash.r6.BLEND_DIR)/(NAME+".blend")))
    export_r6(arm)
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
