--[[
	BestowedServer
	Entry point: remotes, player loadouts, input handling. Combat rules live in
	Modules/Combat, the arena / dummies / weapon stands in Modules/World.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = require(ReplicatedStorage:WaitForChild("CombatShared"))
local Combat = require(script.Parent.Modules.Combat)
local Tools = require(script.Parent.Modules.Tools)
local World = require(script.Parent.Modules.World)

-- ------------------------------------------------------------------ remotes
local remotes = ReplicatedStorage:FindFirstChild("BestowedRemotes") or Instance.new("Folder")
remotes.Name = "BestowedRemotes"
remotes.Parent = ReplicatedStorage

local function remote(name: string): RemoteEvent
	local r = remotes:FindFirstChild(name) or Instance.new("RemoteEvent")
	r.Name = name
	r.Parent = remotes
	return r
end
local UseTool = remote("UseTool") -- client -> server: (aimDirection)
local CombatRemote = remote("Combat") -- client -> server: ("BlockStart" | "BlockEnd" | "Dodge", dir?)
local FX = remote("FX") -- server -> client: (kind, ...)

Combat.init(FX)

-- ------------------------------------------------------------------ loadouts
local function clearWeapons(container: Instance?)
	if not container then
		return
	end
	for _, x in ipairs(container:GetChildren()) do
		if x:IsA("Tool") and x:GetAttribute("WeaponName") then
			x:Destroy()
		end
	end
end

local function chosenWeapon(player: Player): string
	local name = player:GetAttribute("Weapon")
	return (type(name) == "string" and Shared.Weapons[name]) and name or Shared.DefaultWeapon
end

local function giveLoadout(player: Player)
	local backpack = player:WaitForChild("Backpack")
	for _, x in ipairs(backpack:GetChildren()) do
		if x:IsA("Tool") then
			x:Destroy()
		end
	end
	Tools.weapon(chosenWeapon(player)).Parent = backpack
	for _, element in ipairs(Shared.ElementOrder) do
		Tools.blessing(element).Parent = backpack
	end
end

local function setWeapon(player: Player, name: string)
	if not Shared.Weapons[name] then
		return
	end
	local c = player.Character
	local hum = c and c:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 then
		return
	end
	local equipped = c:FindFirstChildOfClass("Tool")
	local hadEquipped = equipped ~= nil and equipped:GetAttribute("WeaponName") ~= nil

	player:SetAttribute("Weapon", name) -- kept for the session, re-given on respawn
	local backpack = player:FindFirstChildOfClass("Backpack")
	clearWeapons(backpack)
	clearWeapons(c)

	local tool = Tools.weapon(name)
	tool.Parent = backpack
	-- Re-add the blessings after it so the weapon stays in hotbar slot 1.
	for _, x in ipairs(backpack:GetChildren()) do
		if x:IsA("Tool") and x:GetAttribute("BlessingElement") then
			x.Parent = nil
			x.Parent = backpack
		end
	end
	if hadEquipped then
		hum:EquipTool(tool)
	end
	FX:FireClient(player, "WeaponChosen", name)
end

-- ------------------------------------------------------------------ blessings
local castCooldowns = {} -- [Player] = { [element] = readyAt }

local function castBlessing(player: Player, character: Model, element: string, aim: any)
	local s = Combat.get(character)
	if not s or not Combat.canAct(s) then
		return
	end
	if typeof(aim) ~= "Vector3" or aim.Magnitude < 0.1 or aim.Magnitude ~= aim.Magnitude then
		return
	end
	local root = character:FindFirstChild("HumanoidRootPart")
	local head = character:FindFirstChild("Head")
	if not root or not head then
		return
	end
	aim = aim.Unit
	if aim:Dot(root.CFrame.LookVector) < -0.7 then
		return
	end

	local b = Shared.Blessing
	castCooldowns[player] = castCooldowns[player] or {}
	local t = os.clock()
	if (castCooldowns[player][element] or 0) > t then
		return
	end
	castCooldowns[player][element] = t + b.Cooldown

	local origin = head.Position + aim * 1.5
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	rp.FilterDescendantsInstances = { character }
	local result = workspace:Raycast(origin, aim * b.Range, rp)
	local endpoint = origin + aim * b.Range
	if result then
		endpoint = result.Position
		local m = result.Instance:FindFirstAncestorOfClass("Model")
		if m and Combat.get(m) then
			Combat.resolveHit(character, m, {
				Damage = b.Damage,
				Posture = b.Posture,
				HitStun = b.HitStun,
				Melee = false,
				From = origin,
				Position = result.Position,
			})
		end
	end
	FX:FireAllClients("Blessing", element, origin, endpoint, Shared.ElementColors[element])
end

-- ------------------------------------------------------------------ input
UseTool.OnServerEvent:Connect(function(player, aim)
	local c = player.Character
	local tool = c and c:FindFirstChildOfClass("Tool")
	if not tool then
		return
	end
	local weaponName = tool:GetAttribute("WeaponName")
	if weaponName then
		Combat.swing(c, weaponName)
		return
	end
	local element = tool:GetAttribute("BlessingElement")
	if element and Shared.ElementColors[element] then
		castBlessing(player, c, element, aim)
	end
end)

CombatRemote.OnServerEvent:Connect(function(player, action, arg)
	local c = player.Character
	local root = c and c:FindFirstChild("HumanoidRootPart")
	if not root or not Combat.get(c) then
		return
	end
	if action == "BlockStart" then
		Combat.blockStart(c)
	elseif action == "BlockEnd" then
		Combat.blockEnd(c)
	elseif action == "Dodge" then
		local dir = typeof(arg) == "Vector3" and Vector3.new(arg.X, 0, arg.Z) or Vector3.zero
		if dir.Magnitude < 0.1 or dir.Magnitude ~= dir.Magnitude then
			local look = root.CFrame.LookVector
			dir = Vector3.new(look.X, 0, look.Z)
		end
		if Combat.dodge(c) then
			FX:FireClient(player, "DodgeSelf", dir.Unit)
			FX:FireAllClients("Dodge", root.Position)
		end
	end
end)

-- ------------------------------------------------------------------ players
World.build(setWeapon)

local function onCharacter(player: Player, character: Model)
	local hum = character:WaitForChild("Humanoid", 10)
	if not hum then
		return
	end
	character:WaitForChild("HumanoidRootPart", 10)
	hum.MaxHealth = Shared.Combat.PlayerMaxHealth
	hum.Health = hum.MaxHealth
	hum.WalkSpeed = Shared.Combat.BaseWalkSpeed
	Combat.register(character)
	task.wait(0.5) -- let the fresh Backpack settle (same as v04)
	if player.Character == character then
		giveLoadout(player)
	end
end

local function onPlayer(player: Player)
	player.CharacterAdded:Connect(function(c)
		onCharacter(player, c)
	end)
	if player.Character then
		task.spawn(onCharacter, player, player.Character)
	end
end

Players.PlayerAdded:Connect(onPlayer)
Players.PlayerRemoving:Connect(function(p)
	castCooldowns[p] = nil
end)
for _, p in ipairs(Players:GetPlayers()) do
	onPlayer(p)
end
