local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local InventoryConfig = require(Shared:WaitForChild("InventoryConfig"))
local AbilityDefinitions = require(Shared:WaitForChild("AbilityDefinitions"))
local CombatConstants = require(Shared:WaitForChild("CombatConstants"))

local InventoryService = {}

local inventories = {}

local function cloneDefaultLoadout()
	local result = table.create(CombatConstants.MAX_SLOTS)

	for slot = 1, CombatConstants.MAX_SLOTS do
		result[slot] = InventoryConfig.DefaultLoadout[slot]
	end

	return result
end

function InventoryService.CreateInventory(player)
	inventories[player] = cloneDefaultLoadout()
end

function InventoryService.RemoveInventory(player)
	inventories[player] = nil
end

function InventoryService.GetInventory(player)
	return inventories[player]
end

function InventoryService.GetItemId(player, slot)
	local inventory = inventories[player]
	if not inventory then
		return nil
	end

	if typeof(slot) ~= "number" then
		return nil
	end

	slot = math.floor(slot)

	if slot < 1 or slot > CombatConstants.MAX_SLOTS then
		return nil
	end

	return inventory[slot]
end

function InventoryService.GetItemDefinition(player, slot)
	local itemId = InventoryService.GetItemId(player, slot)
	if not itemId then
		return nil
	end

	return AbilityDefinitions[itemId]
end

function InventoryService.GetClientState(player)
	local inventory = inventories[player]
	local state = table.create(CombatConstants.MAX_SLOTS)

	for slot = 1, CombatConstants.MAX_SLOTS do
		local itemId = inventory and inventory[slot] or nil
		local definition = itemId and AbilityDefinitions[itemId] or nil

		state[slot] = {
			ItemId = itemId,
			DisplayName = definition and definition.DisplayName or "",
			Type = definition and definition.Type or nil,
			Element = definition and definition.Element or nil,
		}
	end

	return state
end

return InventoryService
