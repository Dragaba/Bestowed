local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Services = script.Parent:WaitForChild("Services")
local InventoryService = require(Services:WaitForChild("InventoryService"))
local CombatService = require(Services:WaitForChild("CombatService"))

local remotes = ReplicatedStorage:FindFirstChild("BestowedRemotes")
if not remotes then
	remotes = Instance.new("Folder")
	remotes.Name = "BestowedRemotes"
	remotes.Parent = ReplicatedStorage
end

local function getOrCreateRemote(className, name)
	local existing = remotes:FindFirstChild(name)
	if existing then
		return existing
	end

	local remote = Instance.new(className)
	remote.Name = name
	remote.Parent = remotes
	return remote
end

local useSlotRemote = getOrCreateRemote("RemoteEvent", "UseSlot")
local inventoryStateRemote = getOrCreateRemote("RemoteFunction", "GetInventoryState")
local fxRemote = getOrCreateRemote("RemoteEvent", "CombatFX")

local function playerAdded(player)
	InventoryService.CreateInventory(player)
end

local function playerRemoving(player)
	InventoryService.RemoveInventory(player)
	CombatService.RemovePlayer(player)
end

for _, player in Players:GetPlayers() do
	playerAdded(player)
end

Players.PlayerAdded:Connect(playerAdded)
Players.PlayerRemoving:Connect(playerRemoving)

inventoryStateRemote.OnServerInvoke = function(player)
	return InventoryService.GetClientState(player)
end

useSlotRemote.OnServerEvent:Connect(function(player, slot, aimDirection)
	CombatService.UseSlot(player, slot, aimDirection, fxRemote)
end)
