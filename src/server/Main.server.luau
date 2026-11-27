-- Server entry point.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Loadouts = require(ReplicatedStorage:WaitForChild("Shared").Loadouts)

local CombatService = require(script.Parent.CombatService)
local WeaponService = require(script.Parent.WeaponService)
local NpcService = require(script.Parent.NpcService)

CombatService.Init()
WeaponService.Init()
NpcService.Init()

local function onCharacter(player: Player, character: Model)
	character:WaitForChild("HumanoidRootPart")
	CombatService.Register(character, player)
	WeaponService.GiveLoadout(player, player:GetAttribute("Loadout") or Loadouts.Default)
end

local function onPlayer(player: Player)
	if player:GetAttribute("Loadout") == nil then
		player:SetAttribute("Loadout", Loadouts.Default)
	end
	player.CharacterAdded:Connect(function(character)
		onCharacter(player, character)
	end)
	if player.Character then
		task.spawn(onCharacter, player, player.Character)
	end
end

Players.PlayerAdded:Connect(onPlayer)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayer, player)
end

-- Studio-only hook so automated tests (command bar / MCP) can drive the live combat service.
if game:GetService("RunService"):IsStudio() then
	local hook = Instance.new("BindableFunction")
	hook.Name = "CombatTestHook"
	hook.OnInvoke = function(command: string, model: Model?, action: string?, payload)
		local f = CombatService.Get(model)
		if command == "Request" then
			return f ~= nil and CombatService.Request(f, action :: string, payload)
		elseif command == "Fighter" and f then
			return {
				State = f.State,
				Phase = f.Phase,
				StunReason = f.StunReason,
				Posture = f.Posture,
				Health = f.Humanoid.Health,
				Class = f.ClassName,
				Combo = f.Combo,
				ParryLockUntil = f.ParryLockUntil - workspace:GetServerTimeNow(),
				BlockHeld = f.BlockHeld,
			}
		end
		return nil
	end
	hook.Parent = game:GetService("ServerStorage")
end
