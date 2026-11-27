-- Builds weapon Tools from WeaponData and hands out loadouts.
-- A weapon with a MeshId gets its real mesh (AssetService:CreateMeshPartAsync).
-- Without one, a placeholder blade Part of the same size is used, so everything
-- works before the meshes are imported.
local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local WeaponData = require(Shared.WeaponData)
local Loadouts = require(Shared.Loadouts)
local Rig = require(Shared.Rig)

local WeaponService = {}

local handleTemplates: { [string]: BasePart } = {}

local function loadMesh(meshId: string): MeshPart?
	local ok, result = pcall(function()
		return AssetService:CreateMeshPartAsync(Content.fromUri(meshId))
	end)
	if not ok then
		ok, result = pcall(function()
			return (AssetService :: any):CreateMeshPartAsync(meshId)
		end)
	end
	if ok then
		return result
	end
	warn("[WeaponService] could not load mesh", meshId, result)
	return nil
end

local function applyTextures(part: MeshPart)
	local tex = WeaponData.SharedTextures
	if tex.ColorMap == "" then
		return
	end
	-- Preferred: clone the authored SurfaceAppearance (SwordAppearance.rbxmx next to this script).
	local template = script.Parent:FindFirstChild("SwordAppearance")
	if template and template:IsA("SurfaceAppearance") then
		template:Clone().Parent = part
		return
	end
	local ok = pcall(function()
		local sa = Instance.new("SurfaceAppearance")
		sa.ColorMapContent = Content.fromUri(tex.ColorMap)
		if tex.MetalnessMap ~= "" then
			sa.MetalnessMapContent = Content.fromUri(tex.MetalnessMap)
		end
		if tex.RoughnessMap ~= "" then
			sa.RoughnessMapContent = Content.fromUri(tex.RoughnessMap)
		end
		sa.Parent = part
	end)
	if not ok then
		-- Fallback: base color only.
		pcall(function()
			part.TextureID = tex.ColorMap
		end)
	end
end

local function buildHandle(id: string, weapon): BasePart
	local handle: BasePart
	local mesh = weapon.MeshId ~= "" and loadMesh(weapon.MeshId) or nil
	if mesh then
		mesh.Size = weapon.Size
		applyTextures(mesh)
		handle = mesh
	else
		local part = Instance.new("Part")
		part.Size = Vector3.new(math.max(weapon.Size.X * 0.35, 0.2), weapon.Size.Y, math.max(weapon.Size.Z, 0.15))
		part.Color = weapon.PlaceholderColor
		part.Material = Enum.Material.Metal
		handle = part
	end

	handle.Name = "Handle"
	handle.CanCollide = false
	handle.CanQuery = false -- hitboxes must never "hit" someone's sword
	handle.CanTouch = false
	handle.Massless = true

	-- Attachments along the blade (mesh is centered on its bounds; +Y is the tip).
	local bottom = -weapon.Size.Y / 2
	local gripY = bottom + weapon.GripCenter
	local guardY = gripY + WeaponData.GuardDistance(weapon)
	local tipY = weapon.Size.Y / 2

	local function attach(name: string, y: number)
		local a = Instance.new("Attachment")
		a.Name = name
		a.Position = Vector3.new(0, y, 0)
		a.Parent = handle
	end
	attach("Grip", gripY)
	attach("BladeBase", guardY)
	for i = 1, 3 do
		attach("Hitbox" .. i, guardY + (tipY - guardY) * i / 4)
	end
	attach("BladeTip", tipY)

	handle:SetAttribute("GripY", gripY)
	return handle
end

local function getHandle(id: string, weapon): BasePart
	local template = handleTemplates[id]
	if not template then
		template = buildHandle(id, weapon)
		handleTemplates[id] = template
	end
	return template:Clone()
end

function WeaponService.CreateTool(id: string): Tool?
	local weapon = WeaponData.Get(id)
	if not weapon or weapon.Unarmed then
		warn("[WeaponService] unknown weapon", id)
		return nil
	end
	local tool = Instance.new("Tool")
	tool.Name = weapon.Name
	tool.ToolTip = string.format("%s %s · %d dmg", weapon.Rarity, weapon.Class, weapon.Stats.Damage)
	tool.CanBeDropped = false
	tool.RequiresHandle = true
	tool.ManualActivationOnly = true -- clicks go through the combat input, not Tool.Activated
	tool:SetAttribute("WeaponId", id)
	tool:SetAttribute("Class", weapon.Class)
	tool:SetAttribute("Rarity", weapon.Rarity)

	local handle = getHandle(id, weapon)
	handle.Parent = tool
	-- Grip center inside the R6 fist; with the arm hanging the blade points forward, edges up/down
	-- (see Rig.HandGrip). Clips can angle it further through the RightGrip "wrist".
	tool.Grip = Rig.ToolGrip(handle:GetAttribute("GripY") :: number)
	return tool
end

-- A purely visual copy of a weapon's handle (holsters, giver displays): no attachments,
-- no collisions, no queries, massless. Returns the part and its grip-center Y offset.
function WeaponService.CosmeticHandle(id: string): (BasePart?, number)
	local weapon = WeaponData.Get(id)
	if not weapon or weapon.Unarmed then
		return nil, 0
	end
	local handle = getHandle(id, weapon)
	for _, child in handle:GetChildren() do
		if child:IsA("Attachment") then
			child:Destroy()
		end
	end
	handle.Name = "Cosmetic_" .. id
	handle.CanCollide = false
	handle.CanQuery = false
	handle.CanTouch = false
	handle.Massless = true
	handle.CastShadow = true
	return handle, handle:GetAttribute("GripY") :: number
end

-- Replaces everything the player owns with the given loadout.
function WeaponService.GiveLoadout(player: Player, loadoutName: string?)
	local loadout = Loadouts.List[loadoutName or Loadouts.Default] or Loadouts.List[Loadouts.Default]
	local backpack = player:WaitForChild("Backpack")
	for _, container in { backpack, player.Character } do
		if container then
			for _, child in container:GetChildren() do
				if child:IsA("Tool") then
					child:Destroy()
				end
			end
		end
	end
	for _, id in loadout.Weapons do
		local tool = WeaponService.CreateTool(id)
		if tool then
			tool.Parent = backpack
		end
	end
end

-- Preload every handle so the first equip doesn't wait on mesh loading.
function WeaponService.Init()
	for _, id in WeaponData.Order do
		task.spawn(function()
			local weapon = WeaponData.Get(id)
			if weapon and not handleTemplates[id] then
				handleTemplates[id] = buildHandle(id, weapon)
			end
		end)
	end
end

return WeaponService
