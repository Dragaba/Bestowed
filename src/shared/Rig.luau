-- R6 rig facts shared by the server (tools, holsters, NPCs), the client (clip player) and the
-- Blender pipeline (animation/dump_rig.luau writes these into animation/rig_r6.json).
--
-- Joints the clip player drives. Names are the real Roblox joint names, and the Blender bones
-- use the same names. "RightGrip" is the weld Roblox creates between "Right Arm" and a Tool's
-- Handle; the clip player treats it as a wrist so clips can angle the blade.
--
-- Every joint has a frame (in Part0 space) that clip rotations are expressed in:
--   Motor6D joints: the frame is the joint's C0, so a clip value T gives C0 = C0rest * T
--   (exactly what Motor6D.Transform does).
--   RightGrip: the frame is Rig.HandGrip (grip center inside the fist), so a clip value T gives
--   C0 = HandGrip * T * HandGrip:Inverse() * C0rest, which pivots the blade around the fist.
-- Axis meanings per joint are listed in animation/AUTHORING.md.

local Rig = {}

Rig.Joints = { "RootJoint", "Neck", "Right Shoulder", "Left Shoulder", "Right Hip", "Left Hip", "RightGrip" }

-- Part0 / Part1 of every Motor6D in an R6 character, and where it lives.
Rig.Motors = {
	RootJoint = { Part0 = "HumanoidRootPart", Part1 = "Torso" },
	Neck = { Part0 = "Torso", Part1 = "Head" },
	["Right Shoulder"] = { Part0 = "Torso", Part1 = "Right Arm" },
	["Left Shoulder"] = { Part0 = "Torso", Part1 = "Left Arm" },
	["Right Hip"] = { Part0 = "Torso", Part1 = "Right Leg" },
	["Left Hip"] = { Part0 = "Torso", Part1 = "Left Leg" },
}

Rig.Hips = { "Right Hip", "Left Hip" }

-- Rest C0 of every R6 Motor6D (what Roblox builds; the clip player reads the live values, these
-- are for code that has no rig at hand, e.g. converting the placeholder Poses).
Rig.RestC0 = {
	RootJoint = CFrame.new(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0),
	Neck = CFrame.new(0, 1, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0),
	["Right Shoulder"] = CFrame.new(1, 0.5, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0),
	["Left Shoulder"] = CFrame.new(-1, 0.5, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0),
	["Right Hip"] = CFrame.new(1, -1, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0),
	["Left Hip"] = CFrame.new(-1, -1, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0),
}

-- The R6 weld C0 Roblox uses for RightGrip (RightGripAttachment: bottom of the arm, rotated so
-- the Tool's Grip "up" points forward when the arm hangs down).
Rig.RightGripC0 = CFrame.new(0, -1, 0) * CFrame.Angles(-math.pi / 2, 0, 0)

-- Where the sword's grip center sits in the right arm, and how it is turned (Right Arm space):
--   origin 0.25 studs up from the bottom of the arm (inside the fist),
--   X (blade width / edges) along the arm, Y (blade, pommel -> tip) pointing forward when the
--   arm hangs down, Z (blade flat normal) toward the body (-X of the arm).
-- So with the arm hanging, the blade points straight ahead with its edges up and down, like a
-- real hammer grip.
Rig.HandGrip = CFrame.fromMatrix(Vector3.new(0, -0.75, 0), Vector3.new(0, 1, 0), Vector3.new(0, 0, -1), Vector3.new(-1, 0, 0))

-- Tool.Grip for a handle whose grip center is at local (0, gripY, 0) and whose blade runs along +Y.
-- (Roblox welds Arm * RightGripC0 == Handle * Tool.Grip.)
function Rig.ToolGrip(gripY: number): CFrame
	return CFrame.new(0, gripY, 0) * Rig.HandGrip:Inverse() * Rig.RightGripC0
end

-- Sheathed weapons, in Torso space. The frame is where the grip center goes; its Y axis is the
-- blade direction (pommel -> tip) and Z the blade flat normal.
local function frame(pos: Vector3, bladeDir: Vector3, flatNormal: Vector3): CFrame
	local y = bladeDir.Unit
	local z = (flatNormal - y * flatNormal:Dot(y)).Unit
	return CFrame.fromMatrix(pos, y:Cross(z), y, z)
end
Rig.Holsters = {
	-- Left hip, hilt forward, blade slanting back and down along the left leg.
	Hip = frame(Vector3.new(-1.15, -0.55, -0.6), Vector3.new(0, -0.62, 0.78), Vector3.new(-1, 0, 0)),
	-- Across the back, hilt over the right shoulder, blade down to the left.
	Back = frame(Vector3.new(1.0, 1.45, 0.72), Vector3.new(-0.68, -0.73, 0), Vector3.new(0, 0, 1)),
}
-- Extra weapons on the same spot are shifted by this much each (Torso space).
Rig.HolsterStep = Vector3.new(0, 0, 0.25)
Rig.HolsterByClass = { Light = "Hip", Medium = "Hip", Heavy = "Back" }

return Rig
