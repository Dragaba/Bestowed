local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryService = require(script.Parent.InventoryService)

local CombatService = {}

local cooldowns = {}

local ELEMENT_COLORS = {
	Fire = Color3.fromRGB(255, 110, 35),
	Water = Color3.fromRGB(55, 150, 255),
	Wind = Color3.fromRGB(170, 255, 210),
}

local function now()
	return os.clock()
end

local function getCharacterParts(player)
	local character = player.Character
	if not character then
		return nil
	end

	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local root = character:FindFirstChild("HumanoidRootPart")
	local head = character:FindFirstChild("Head")

	if not humanoid or humanoid.Health <= 0 or not root or not head then
		return nil
	end

	return character, humanoid, root, head
end

local function isOnCooldown(player, itemId, cooldown)
	cooldowns[player] = cooldowns[player] or {}

	local readyAt = cooldowns[player][itemId] or 0
	if now() < readyAt then
		return true
	end

	cooldowns[player][itemId] = now() + cooldown
	return false
end

local function damageHumanoid(attacker, humanoid, amount)
	if not humanoid or humanoid.Health <= 0 then
		return
	end

	local targetCharacter = humanoid.Parent
	local targetPlayer = targetCharacter and Players:GetPlayerFromCharacter(targetCharacter)

	if targetPlayer == attacker then
		return
	end

	humanoid:TakeDamage(amount)
end

local function findHumanoidFromInstance(instance)
	if not instance then
		return nil
	end

	local model = instance:FindFirstAncestorOfClass("Model")
	if not model then
		return nil
	end

	return model:FindFirstChildOfClass("Humanoid")
end

function CombatService.UseWeapon(player, definition)
	local character, _, root = getCharacterParts(player)
	if not character then
		return
	end

	if isOnCooldown(player, definition.Id, definition.Cooldown) then
		return
	end

	local boxCFrame = root.CFrame * CFrame.new(0, 0, -(definition.Range * 0.5))
	local boxSize = Vector3.new(
		definition.Radius * 2,
		definition.Radius * 2,
		definition.Range
	)

	local overlap = OverlapParams.new()
	overlap.FilterType = Enum.RaycastFilterType.Exclude
	overlap.FilterDescendantsInstances = { character }

	local parts = workspace:GetPartBoundsInBox(boxCFrame, boxSize, overlap)
	local hitHumanoids = {}

	for _, part in parts do
		local humanoid = findHumanoidFromInstance(part)

		if humanoid and not hitHumanoids[humanoid] then
			hitHumanoids[humanoid] = true
			damageHumanoid(player, humanoid, definition.Damage)
		end
	end
end

function CombatService.UseBlessing(player, definition, aimDirection, fxRemote)
	local character, _, root, head = getCharacterParts(player)
	if not character then
		return
	end

	if typeof(aimDirection) ~= "Vector3" or aimDirection.Magnitude < 0.1 then
		return
	end

	if isOnCooldown(player, definition.Id, definition.Cooldown) then
		return
	end

	local direction = aimDirection.Unit
	local origin = head.Position + direction * 1.5

	-- Prevent obvious backwards spoofing.
	if direction:Dot(root.CFrame.LookVector) < -0.6 then
		return
	end

	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character }

	local result = workspace:Raycast(origin, direction * definition.Range, params)
	local endpoint = origin + direction * definition.Range

	if result then
		endpoint = result.Position

		local humanoid = findHumanoidFromInstance(result.Instance)
		if humanoid then
			damageHumanoid(player, humanoid, definition.Damage)
		end
	end

	if fxRemote then
		fxRemote:FireAllClients(
			"BlessingCast",
			definition.Element,
			origin,
			endpoint,
			ELEMENT_COLORS[definition.Element]
		)
	end
end

function CombatService.UseSlot(player, slot, aimDirection, fxRemote)
	local definition = InventoryService.GetItemDefinition(player, slot)
	if not definition then
		return
	end

	if definition.Type == "Weapon" then
		CombatService.UseWeapon(player, definition)
	elseif definition.Type == "Blessing" then
		CombatService.UseBlessing(player, definition, aimDirection, fxRemote)
	end
end

function CombatService.RemovePlayer(player)
	cooldowns[player] = nil
end

return CombatService
