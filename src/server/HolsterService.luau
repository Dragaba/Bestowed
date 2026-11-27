-- Sheathed weapons (cosmetic, server-side so everyone sees them): while a weapon Tool sits in a
-- player's Backpack, a copy of its handle is welded to the body (Light / Medium on the left hip,
-- Heavy across the back, see Rig.Holsters). It is hidden while the Tool is equipped.
-- The copies never collide, never block queries or touches, and are massless.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Rig = require(Shared.Rig)
local WeaponData = require(Shared.WeaponData)

local WeaponService = require(script.Parent.WeaponService)

local HolsterService = {}

local function spotFor(weaponId: string): string
	local weapon = WeaponData.Get(weaponId)
	return Rig.HolsterByClass[weapon and weapon.Class or "Light"] or "Hip"
end

-- Welds a cosmetic copy of a weapon to `torso` at a holster spot. index 0 = first weapon there.
function HolsterService.Attach(torso: BasePart, weaponId: string, index: number?): BasePart?
	local part, gripY = WeaponService.CosmeticHandle(weaponId)
	if not part then
		return nil
	end
	local spot = Rig.Holsters[spotFor(weaponId)]
	local offset = CFrame.new(Rig.HolsterStep * (index or 0))
	local weld = Instance.new("Weld")
	weld.Name = "HolsterWeld"
	weld.Part0 = torso
	weld.Part1 = part
	weld.C0 = offset * spot * CFrame.new(0, -gripY, 0)
	weld.Parent = part
	part.CFrame = torso.CFrame * weld.C0
	part.Parent = torso.Parent
	return part
end

local function orderOf(id: string): number
	return table.find(WeaponData.Order, id) or 999
end

-- Keeps a player's holsters in sync with their Backpack for the life of this character.
function HolsterService.Track(player: Player, character: Model)
	local torso = character:WaitForChild("Torso", 10) :: BasePart?
	local backpack = player:WaitForChild("Backpack", 10)
	if not torso or not backpack then
		return
	end
	local holsters: { [Tool]: BasePart } = {}

	local function refresh()
		if not character.Parent then
			return
		end
		-- Forget tools that are gone (dropped, destroyed, new loadout).
		for tool, part in holsters do
			if tool.Parent ~= backpack and tool.Parent ~= character then
				part:Destroy()
				holsters[tool] = nil
			end
		end
		local tools = {}
		for _, container in { backpack, character } do
			for _, child in container:GetChildren() do
				if child:IsA("Tool") and child:GetAttribute("WeaponId") then
					table.insert(tools, child)
				end
			end
		end
		table.sort(tools, function(a, b)
			return orderOf(a:GetAttribute("WeaponId")) < orderOf(b:GetAttribute("WeaponId"))
		end)
		local perSpot = {}
		for _, tool in tools do
			local id = tool:GetAttribute("WeaponId") :: string
			local spot = spotFor(id)
			local index = perSpot[spot] or 0
			perSpot[spot] = index + 1
			local part = holsters[tool]
			if not part or not part.Parent then
				part = HolsterService.Attach(torso :: BasePart, id, index)
				if not part then
					continue
				end
				holsters[tool] = part
			end
			local weld = part:FindFirstChild("HolsterWeld") :: Weld?
			if weld then
				weld.C0 = CFrame.new(Rig.HolsterStep * index) * Rig.Holsters[spot] * CFrame.new(0, -(part:GetAttribute("GripY") or 0), 0)
			end
			-- Shown while sheathed (in the Backpack), hidden while in the hand.
			part.Transparency = tool.Parent == backpack and 0 or 1
		end
	end

	local function changed(child: Instance)
		if child:IsA("Tool") then
			task.defer(refresh)
		end
	end
	local connections = {
		backpack.ChildAdded:Connect(changed),
		backpack.ChildRemoved:Connect(changed),
		character.ChildAdded:Connect(changed),
		character.ChildRemoved:Connect(changed),
	}
	character.AncestryChanged:Connect(function()
		if not character.Parent then
			for _, c in connections do
				c:Disconnect()
			end
		end
	end)
	refresh()
end

return HolsterService
