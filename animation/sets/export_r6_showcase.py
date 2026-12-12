"""Export the showcase as Roblox KeyframeSequences in one .rbxmx model.

blender -b --python-exit-code 1 --python animation/sets/export_r6_showcase.py

The optional Handle poses assume a Right Arm -> Handle Motor6D with the usual
R6 RightGrip C0. Bestowed's Luau clips also animate its existing Tool weld.
"""

from pathlib import Path
import sys
import xml.etree.ElementTree as xml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_r6_showcase import (
    ATTACKS, IDENTITY, MOVEMENT, OUT, R6ShowcaseMovement, WEAPONS, build_rig, load_motions, r6,
)


def item(parent, class_name, name):
    obj = xml.SubElement(parent, "Item", {"class": class_name})
    properties = xml.SubElement(obj, "Properties")
    prop(properties, "string", "Name", name)
    return obj, properties


def prop(parent, kind, name, value):
    xml.SubElement(parent, kind, {"name": name}).text = str(value)


def add_pose(parent, name, transform, weight=1):
    node, properties = item(parent, "Pose", name)
    prop(properties, "float", "Weight", weight)
    cframe = xml.SubElement(properties, "CoordinateFrame", {"name": "CFrame"})
    for tag, value in zip("XYZ", transform.to_translation()):
        xml.SubElement(cframe, tag).text = format(value, ".8g")
    for row in range(3):
        for col in range(3):
            xml.SubElement(cframe, f"R{row}{col}").text = format(transform[row][col], ".8g")
    return node


def add_sequence(group, arm, name, motion, priority, grip_basis):
    sequence, properties = item(group, "KeyframeSequence", name)
    prop(properties, "bool", "Loop", str(motion.looped).lower())
    prop(properties, "token", "Priority", priority)

    markers = {round(time, 6): marker for marker, time in motion.markers.items()}
    times = {round(f / r6.FPS, 6) for f in range(int(motion.duration * r6.FPS) + 1)}
    times.update(markers)
    times.add(round(motion.duration, 6))
    for time in sorted(times):
        key, properties = item(sequence, "Keyframe", "Keyframe")
        prop(properties, "float", "Time", time)
        if time in markers:
            item(key, "KeyframeMarker", markers[time])
        sample = motion.sample(arm, time)
        root = add_pose(key, "HumanoidRootPart", IDENTITY, weight=0)
        torso = add_pose(root, "Torso", sample["RootJoint"])
        for part, joint in r6.PART_BONE.items():
            if part == "Torso":
                continue
            pose = add_pose(torso, part, sample[joint])
            if part == "Right Arm" and "RightGrip" in motion.tracks:
                grip = grip_basis @ sample["RightGrip"] @ grip_basis.inverted()
                add_pose(pose, "Handle", grip)


def main():
    build_rig.reset_scene()
    arm = build_rig.build()
    grip = r6.load_rig()["rightGrip"]
    grip_basis = r6.cframe(grip["c0"]).inverted() @ r6.cframe(grip["handGrip"])

    document = xml.Element("roblox", {"version": "4"})
    pack, _ = item(document, "Folder", "Bestowed R6 Animations")
    groups = [(title, module, ATTACKS, 2) for title, module, _, _ in WEAPONS]
    groups.append(("Movement", R6ShowcaseMovement, [move for move, _, _ in MOVEMENT], 1))
    for title, module, names, priority in groups:
        folder, _ = item(pack, "Folder", title)
        for name, motion in load_motions(module, names).items():
            add_sequence(folder, arm, name, motion, priority, grip_basis)

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "Bestowed-R6-Animations.rbxmx"
    xml.indent(document, space="  ")
    xml.ElementTree(document).write(path, encoding="utf-8", xml_declaration=True)
    print(f"Wrote {sum(len(group[2]) for group in groups)} R6 KeyframeSequences to {path}")


if __name__ == "__main__":
    main()
