-- Server entry point.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterPlayer = game:GetService("StarterPlayer")

local Loadouts = require(ReplicatedStorage:WaitForChild("Shared").Loadouts)

local CombatService = require(script.Parent.CombatService)
local WeaponService = require(script.Parent.WeaponService)
local NpcService = require(script.Parent.NpcService)
local HolsterService = require(script.Parent.HolsterService)

---------------------------------------------------------------- R6 for everyone
-- default.project.json sets StarterPlayer.GameSettingsAvatar = R6, but scripts and the Rojo
-- plugin can't write that property (RobloxScript-only) and this Studio build doesn't apply it to
-- a play test, so R6 is forced here: a plain R6 rig becomes the StarterCharacter, and each
-- player's own avatar (clothes, accessories, colors) is applied onto it after spawning.
-- Roblox's default Animate script is replaced by the empty one in src/character (our clip
-- player animates everything).
local function makeStarterCharacter()
	local old = StarterPlayer:FindFirstChild("StarterCharacter")
	if old then
		old:Destroy()
	end
	local rig = Players:CreateHumanoidModelFromDescription(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R6)
	rig.Name = "StarterCharacter"
	local animate = rig:FindFirstChild("Animate")
	if animate then
		animate:Destroy()
	end
	rig.Parent = StarterPlayer
end
makeStarterCharacter()

local descriptions: { [number]: HumanoidDescription } = {}
local function applyAppearance(player: Player, character: Model)
	if player.UserId <= 0 then
		return -- Studio test players (Player1, Player2...) have no avatar
	end
	local desc = descriptions[player.UserId]
	if not desc then
		local ok, result = pcall(function()
			return Players:GetHumanoidDescriptionFromUserId(player.UserId)
		end)
		if not ok then
			return
		end
		desc = result
		descriptions[player.UserId] = desc
	end
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if humanoid and character.Parent then
		pcall(function()
			humanoid:ApplyDescription(desc)
		end)
	end
end

CombatService.Init()
WeaponService.Init()
NpcService.Init()

local function onCharacter(player: Player, character: Model)
	character:WaitForChild("HumanoidRootPart")
	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	if humanoid.RigType ~= Enum.HumanoidRigType.R6 then
		-- Spawned before the StarterCharacter existed: respawn once as R6.
		warn("[Main] non-R6 character for", player.Name, "- respawning")
		makeStarterCharacter()
		task.defer(function()
			player:LoadCharacter()
		end)
		return
	end
	CombatService.Register(character, player)
	WeaponService.GiveLoadout(player, player:GetAttribute("Loadout") or Loadouts.Default)
	task.spawn(HolsterService.Track, player, character)
	task.spawn(applyAppearance, player, character)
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
