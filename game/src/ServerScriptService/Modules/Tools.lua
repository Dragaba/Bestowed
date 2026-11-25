--[[
	Tools (server)
	Builds placeholder weapon / blessing Tools from CombatShared data.
	Weapon Tools carry a "WeaponName" attribute, blessing Tools a "BlessingElement" attribute;
	the server reads those (never the tool name the client sends) to decide what a click does.
	Swap the generated parts for real meshes (e.g. the Cannon Greatsword) later.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = require(ReplicatedStorage:WaitForChild("CombatShared"))

local Tools = {}

local HILT = Color3.fromRGB(85, 55, 35)
local GOLD = Color3.fromRGB(170, 130, 55)

local function attach(handle: BasePart, p: BasePart, offset: CFrame, parent: Instance)
	p.Anchored = false
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.Massless = true
	p.CFrame = handle.CFrame * offset
	p.Parent = parent
	local w = Instance.new("WeldConstraint")
	w.Part0 = handle
	w.Part1 = p
	w.Parent = p
end

local function newPart(name: string, size: Vector3, color: Color3, material: Enum.Material): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.Color = color
	p.Material = material
	return p
end

function Tools.weapon(name: string): Tool
	local w = assert(Shared.Weapons[name], "unknown weapon " .. tostring(name))
	local t = Instance.new("Tool")
	t.Name = name
	t.ToolTip = name .. " (" .. w.Class .. ")"
	t.CanBeDropped = false
	t:SetAttribute("WeaponName", name)

	if not w.Size then
		-- Fists: nothing to hold.
		t.RequiresHandle = false
		return t
	end

	t.RequiresHandle = true
	local heavy = w.Class == "Heavy"
	local hiltLength = heavy and 1.8 or 1.2
	local bladeLength = w.Size.Z
	local bladeWidth = w.Size.Y

	local handle = newPart("Handle", Vector3.new(0.32, hiltLength, 0.32), HILT, Enum.Material.Wood)
	handle.CanCollide = false
	handle.Massless = true
	handle.Parent = t

	local guardY = hiltLength / 2 + 0.11
	attach(handle, newPart("Guard", Vector3.new(bladeWidth * 3 + 0.6, 0.22, 0.4), GOLD, Enum.Material.Metal),
		CFrame.new(0, guardY, 0), t)
	attach(handle, newPart("Blade", Vector3.new(w.Size.X, bladeLength, bladeWidth), w.Color, Enum.Material.Metal),
		CFrame.new(0, guardY + 0.11 + bladeLength / 2, 0), t)
	local pommel = newPart("Pommel", Vector3.new(0.45, 0.45, 0.45), GOLD, Enum.Material.Metal)
	pommel.Shape = Enum.PartType.Ball
	attach(handle, pommel, CFrame.new(0, -hiltLength / 2 - 0.15, 0), t)

	t.Grip = CFrame.new(0, -hiltLength / 2 + 0.3, 0) * CFrame.Angles(0, 0, math.rad(-8))
	return t
end

function Tools.blessing(element: string): Tool
	local t = Instance.new("Tool")
	t.Name = element
	t.ToolTip = element .. " blessing"
	t.RequiresHandle = false
	t.CanBeDropped = false
	t:SetAttribute("BlessingElement", element)
	return t
end

-- Anchored copy of a weapon for display stands.
function Tools.display(name: string): Model
	local m = Instance.new("Model")
	m.Name = name .. "Display"
	local tool = Tools.weapon(name)
	local parts = {}
	for _, child in ipairs(tool:GetChildren()) do
		if child:IsA("BasePart") then
			table.insert(parts, child)
		end
	end
	if #parts == 0 then
		local fist = newPart("Fist", Vector3.new(1.2, 1.2, 1.2), Shared.Weapons[name].Color, Enum.Material.SmoothPlastic)
		fist.Shape = Enum.PartType.Ball
		table.insert(parts, fist)
	end
	for _, p in ipairs(parts) do
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.Parent = m
	end
	m.PrimaryPart = parts[1]
	tool:Destroy()
	return m
end

return Tools
