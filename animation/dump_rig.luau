-- Dumps the R6 rig at rest to JSON for the Blender pipeline (animation/rig_r6.json).
-- Run with MCP execute_luau (Edit or Server datamodel) or paste into the command bar:
--   it builds a stock R6 rig with Players:CreateHumanoidModelFromDescription(desc, R6) and, if a
--   player character holding a Tool exists (Server datamodel during a play test), also reads the
--   live RightGrip weld. Save the returned string as animation/rig_r6.json.
--
-- Everything is in Roblox space (X right, Y up, Z back; the character faces -Z), studs.
-- CFrames are 12 numbers: x, y, z, R00, R01, R02, R10, R11, R12, R20, R21, R22.
--   parts[name].cframe   rest CFrame relative to HumanoidRootPart
--   joints[name]         part0, part1, c0, c1 (Motor6D), frame (the frame clip rotations use, in part0 space)
--                        rest: part1 = part0 * c0 * c1:Inverse();  posed: part0 * c0 * T * c1:Inverse()
--   rightGrip            the RightGrip weld C0 in Right Arm space, and handGrip (Rig.HandGrip):
--                        where the sword's grip center sits in the fist (sword +Y = blade)
--   holsters             Rig.Holsters (Torso space)
--   rootHeight           HumanoidRootPart center above the floor
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local Rig = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Rig"))

local function comps(cf: CFrame)
	local t = { cf:GetComponents() }
	for i, v in t do
		t[i] = math.floor(v * 1e5 + 0.5) / 1e5
	end
	return t
end

local rig = Players:CreateHumanoidModelFromDescription(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R6)
local hrp = rig:WaitForChild("HumanoidRootPart") :: BasePart

local out = {
	rig = "R6",
	parts = {},
	joints = {},
	holsters = {},
	jointOrder = Rig.Joints,
}

local lowest = math.huge
for _, part in rig:GetChildren() do
	if part:IsA("BasePart") then
		local rel = hrp.CFrame:ToObjectSpace(part.CFrame)
		out.parts[part.Name] = { size = { part.Size.X, part.Size.Y, part.Size.Z }, cframe = comps(rel) }
		lowest = math.min(lowest, rel.Position.Y - part.Size.Y / 2)
	end
end
out.rootHeight = -lowest

for _, d in rig:GetDescendants() do
	if d:IsA("Motor6D") and d.Part0 and d.Part1 then
		out.joints[d.Name] = {
			part0 = d.Part0.Name,
			part1 = d.Part1.Name,
			c0 = comps(d.C0),
			c1 = comps(d.C1),
			frame = comps(d.C0),
		}
	end
end

-- RightGrip: the engine's weld C0 (read live when a character holds a Tool), and our hand frame.
local gripC0 = Rig.RightGripC0
local liveGrip = false
for _, player in Players:GetPlayers() do
	local arm = player.Character and player.Character:FindFirstChild("Right Arm")
	local weld = arm and arm:FindFirstChild("RightGrip")
	if weld and weld:IsA("JointInstance") then
		gripC0 = (weld :: any).C0
		liveGrip = true
		break
	end
end
out.joints.RightGrip = {
	part0 = "Right Arm",
	part1 = "Handle",
	c0 = comps(gripC0),
	frame = comps(Rig.HandGrip),
}
out.rightGrip = { c0 = comps(gripC0), handGrip = comps(Rig.HandGrip), live = liveGrip }

for name, cf in Rig.Holsters do
	out.holsters[name] = comps(cf)
end
out.holsterByClass = Rig.HolsterByClass

rig:Destroy()
return HttpService:JSONEncode(out)
