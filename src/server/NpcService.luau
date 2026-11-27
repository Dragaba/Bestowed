-- Test-place NPCs:
--   * 4 training NPCs that fight through the same CombatService as players:
--     Attacker (combos + criticals), Parrier (parries, then counters), Dodger (rolls away), Blocker (always blocks).
--   * 4 weapon givers. Interacting resets your character with only that loadout.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Animations = require(Shared.Animations)
local CombatConfig = require(Shared.CombatConfig)
local Loadouts = require(Shared.Loadouts)

local CombatService = require(script.Parent.CombatService)
local WeaponService = require(script.Parent.WeaponService)

local S = require(Shared.CombatStates).States
local WeaponClasses = require(Shared.WeaponClasses)

local NpcService = {}

local TRAINERS = {
	{ Name = "Attacker", Role = "Attack", Weapon = "RecruitMedium", Position = Vector3.new(-24, 3, 26), Color = Color3.fromRGB(190, 70, 60) },
	{ Name = "Parrier", Role = "Parry", Weapon = "WatchmanMedium", Position = Vector3.new(-8, 3, 26), Color = Color3.fromRGB(220, 180, 60) },
	{ Name = "Dodger", Role = "Dodge", Weapon = "SilverScout", Position = Vector3.new(8, 3, 26), Color = Color3.fromRGB(70, 170, 110) },
	{ Name = "Blocker", Role = "Block", Weapon = "RecruitGreatsword", Position = Vector3.new(24, 3, 26), Color = Color3.fromRGB(70, 110, 190) },
}

local GIVER_POSITIONS = {
	Vector3.new(-18, 3, -22),
	Vector3.new(-6, 3, -22),
	Vector3.new(6, 3, -22),
	Vector3.new(18, 3, -22),
}

local AGGRO_RANGE = 14
local RESPAWN_DELAY = 3

local npcFolder: Folder

---------------------------------------------------------------- helpers

local function buildRig(name: string, color: Color3, cframe: CFrame): Model
	local desc = Instance.new("HumanoidDescription")
	desc.HeadColor = color
	desc.TorsoColor = color
	desc.LeftArmColor = color
	desc.RightArmColor = color
	desc.LeftLegColor = Color3.fromRGB(50, 50, 55)
	desc.RightLegColor = Color3.fromRGB(50, 50, 55)
	local rig = Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R15)
	rig.Name = name
	local humanoid = rig:FindFirstChildOfClass("Humanoid") :: Humanoid
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	local animate = rig:FindFirstChild("Animate")
	if animate then
		animate:Destroy()
	end
	rig:PivotTo(cframe)
	return rig
end

local function facingSpawn(pos: Vector3): CFrame
	return CFrame.lookAt(pos, Vector3.new(pos.X, pos.Y, 0))
end

local function nearestPlayer(f, range: number)
	local best, bestDist = nil, range
	for _, player in Players:GetPlayers() do
		local target = CombatService.Get(player.Character)
		if target and not target.Dead then
			local d = (target.Root.Position - f.Root.Position).Magnitude
			if d <= bestDist then
				best, bestDist = target, d
			end
		end
	end
	return best, bestDist
end

local function face(f, target)
	if f.State == S.Rolling or f.State == S.Stunned or f.State == S.GuardBroken then
		return
	end
	local pos = f.Root.Position
	local look = Vector3.new(target.Root.Position.X, pos.Y, target.Root.Position.Z)
	if (look - pos).Magnitude > 0.1 then
		f.Root.CFrame = CFrame.lookAt(pos, look)
	end
end

local function waitUntilFree(f, timeout: number)
	local start = os.clock()
	while not f.Dead and f.State ~= S.Idle and f.State ~= S.Blocking and os.clock() - start < timeout do
		task.wait(0.05)
	end
end

-- Is `attacker`'s attack aimed at `f` and long enough to reach it?
local function threatened(f, attacker, attack): boolean
	if attacker == f or attacker.Dead or f.Dead then
		return false
	end
	local offset = f.Root.Position - attacker.Root.Position
	local flat = Vector3.new(offset.X, 0, offset.Z)
	if flat.Magnitude > attack.Reach + 2 then
		return false
	end
	return flat.Magnitude < 0.5 or attacker.Root.CFrame.LookVector:Dot(flat.Unit) > 0.2
end

---------------------------------------------------------------- NPC animation (real Ids only)
-- NPCs have no Animate script. When a slot has a real animation Id, the server plays it
-- (it replicates). Slots without an Id are drawn by every client as procedural poses.

local function playNpcAnim(f, id: string, duration: number?, looped: boolean?)
	local animator = f.Humanoid:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = f.Humanoid
	end
	f.NpcTracks = f.NpcTracks or {}
	local track = f.NpcTracks[id]
	if not track then
		local anim = Instance.new("Animation")
		anim.AnimationId = id
		track = (animator :: Animator):LoadAnimation(anim)
		track.Priority = looped and Enum.AnimationPriority.Idle or Enum.AnimationPriority.Action
		track.Looped = looped == true
		f.NpcTracks[id] = track
	end
	track:Play(0.05)
	if duration and duration > 0 then
		task.defer(function()
			if track.Length > 0 then
				track:AdjustSpeed(track.Length / duration)
			end
		end)
	end
	return track
end

-- Listen to every attack starting; disconnected when this NPC dies (respawns get fresh ones).
local function listenAttacks(f, callback)
	f.Connections = f.Connections or {}
	table.insert(f.Connections, CombatService.AttackStarted:Connect(callback))
end

local function hookNpcAnimations(f)
	local holdTrack
	local function updateHold()
		if holdTrack then
			holdTrack:Stop(0.1)
			holdTrack = nil
		end
		local id = Animations.IdOf(Animations.Slot(f.ClassName, "Hold", nil, f.WeaponId))
		if id then
			holdTrack = playNpcAnim(f, id, nil, true)
		end
	end
	f.Model:GetAttributeChangedSignal("Class"):Connect(updateHold)
	f.Model:GetAttributeChangedSignal("WeaponId"):Connect(updateHold)
	updateHold()

	listenAttacks(f, function(attacker, attack)
		if attacker ~= f then
			return
		end
		local id = Animations.IdOf(Animations.Slot(f.ClassName, attack.Kind, attack.Index, f.WeaponId))
		if id then
			playNpcAnim(f, id, attack.Windup + attack.Active + attack.Recovery)
		end
	end)

	f.Model:GetAttributeChangedSignal("State"):Connect(function()
		if f.State == S.Stunned and f.StunReason == "Parried" then
			local id = Animations.IdOf(Animations.Shared.Stagger)
			if id then
				playNpcAnim(f, id, CombatConfig.Parry.AttackerStagger)
			end
		end
		if f.State ~= S.Attacking and f.NpcTracks then
			for trackId, track in f.NpcTracks do
				if track ~= holdTrack and track.IsPlaying and f.State ~= S.Stunned then
					track:Stop(0.1)
				end
			end
		end
	end)
end

---------------------------------------------------------------- brains

local brains = {}

function brains.Attack(f)
	local cycle = 0
	while not f.Dead do
		local target, dist = nearestPlayer(f, AGGRO_RANGE)
		if target then
			face(f, target)
		end
		local reach = WeaponClasses.BuildAttack(f.WeaponId, "M1", 1).Reach
		if target and dist <= reach + 1 and f.State == S.Idle then
			cycle += 1
			local critReady = workspace:GetServerTimeNow() >= f.CritReadyAt
			if cycle % 3 == 0 and critReady then
				CombatService.Request(f, "Critical")
				waitUntilFree(f, 3)
			else
				local length = CombatConfig.GetClass(f.ClassName).M1.Length
				for _ = 1, length do
					if f.Dead then
						break
					end
					face(f, target)
					if not CombatService.Request(f, "M1") then
						break
					end
					task.wait(0.05)
					waitUntilFree(f, 2)
				end
			end
			task.wait(1.2)
		else
			task.wait(0.1)
		end
	end
end

function brains.Parry(f)
	listenAttacks(f, function(attacker, attack)
		if not threatened(f, attacker, attack) then
			return
		end
		-- Timed from the windup length (fired as the attack starts), not server-clock timestamps.
		local delay = math.max(0, attack.Windup - 0.06)
		task.delay(delay, function()
			if f.Dead then
				return
			end
			face(f, attacker)
			local accepted = CombatService.Request(f, "BlockStart")
			-- Always release, even if the parry was refused (otherwise block stays "held").
			task.delay(0.1, function()
				CombatService.Request(f, "BlockEnd")
			end)
			if accepted then
				-- Counterattack after a successful parry (you can parry it back while staggered).
				task.delay(CombatConfig.Parry.Window + 0.05, function()
					if f.ParrySucceeded and not f.Dead then
						face(f, attacker)
						CombatService.Request(f, "M1")
					end
				end)
			end
		end)
	end)
	while not f.Dead do
		local target = nearestPlayer(f, AGGRO_RANGE)
		if target and f.State == S.Idle then
			face(f, target)
		end
		task.wait(0.1)
	end
end

function brains.Dodge(f)
	listenAttacks(f, function(attacker, attack)
		if not threatened(f, attacker, attack) then
			return
		end
		local delay = math.max(0, attack.Windup - 0.12)
		task.delay(delay, function()
			if f.Dead then
				return
			end
			-- Roll sideways and a little back, away from the attacker.
			local away = f.Root.Position - attacker.Root.Position
			away = Vector3.new(away.X, 0, away.Z)
			away = away.Magnitude > 0.1 and away.Unit or -f.Root.CFrame.LookVector
			local side = away:Cross(Vector3.yAxis) * (math.random() < 0.5 and 1 or -1)
			CombatService.Request(f, "Dodge", { Dir = (side + away * 0.5).Unit })
		end)
	end)
	while not f.Dead do
		local target = nearestPlayer(f, AGGRO_RANGE)
		if target and f.State == S.Idle then
			face(f, target)
		end
		task.wait(0.1)
	end
end

function brains.Block(f)
	CombatService.HoldBlock(f)
	while not f.Dead do
		local target = nearestPlayer(f, AGGRO_RANGE)
		if target and (f.State == S.Blocking or f.State == S.Idle) then
			face(f, target)
		end
		if f.State == S.Idle then
			CombatService.HoldBlock(f)
		end
		task.wait(0.1)
	end
end

---------------------------------------------------------------- spawning

local function spawnTrainer(def)
	local home = facingSpawn(def.Position)
	local rig = buildRig(def.Name, def.Color, home)
	rig.Parent = npcFolder
	local root = rig:WaitForChild("HumanoidRootPart") :: BasePart
	root:SetNetworkOwner(nil)

	local f = CombatService.Register(rig, nil)
	rig:SetAttribute("Role", def.Role)

	local tool = WeaponService.CreateTool(def.Weapon)
	if tool then
		tool.Parent = rig
		f:SetWeapon(def.Weapon)
	end
	hookNpcAnimations(f)

	-- Walk back to the post when knocked away.
	task.spawn(function()
		local humanoid = f.Humanoid
		while not f.Dead do
			task.wait(0.5)
			local offset = Vector3.new(home.X - root.Position.X, 0, home.Z - root.Position.Z)
			if offset.Magnitude > 3 and (f.State == S.Idle or f.State == S.Blocking) then
				humanoid:MoveTo(Vector3.new(home.X, root.Position.Y, home.Z))
			end
		end
	end)

	task.spawn(brains[def.Role], f)

	f.Humanoid.Died:Connect(function()
		for _, connection in f.Connections or {} do
			connection:Disconnect()
		end
		task.delay(RESPAWN_DELAY, function()
			rig:Destroy()
			spawnTrainer(def)
		end)
	end)
end

local function label(parent: BasePart, text: string, offset: number)
	local gui = Instance.new("BillboardGui")
	gui.Name = "NameTag"
	gui.Size = UDim2.fromScale(6, 0.8) -- in studs, so tags shrink with distance and don't overlap
	gui.StudsOffset = Vector3.new(0, offset, 0)
	gui.AlwaysOnTop = false
	gui.MaxDistance = 60
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.Text = text
	t.TextColor3 = Color3.new(1, 1, 1)
	t.TextStrokeTransparency = 0.4
	t.Font = Enum.Font.GothamBold
	t.TextScaled = true
	t.Parent = gui
	gui.Parent = parent
end

local function spawnGiver(def, position: Vector3)
	local cf = CFrame.lookAt(position, Vector3.new(position.X, position.Y, 0))
	local rig = buildRig(def.Name, Color3.fromRGB(150, 140, 120), cf)
	for _, part in rig:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = true
		end
	end
	rig.Parent = npcFolder
	local root = rig:WaitForChild("HumanoidRootPart") :: BasePart
	local head = rig:WaitForChild("Head") :: BasePart
	label(head, def.Name .. " - " .. def.Loadout, 2.2)

	-- Show the weapon they hand out (decoration only, not a fighter).
	local loadout = Loadouts.List[def.Loadout]
	local first = loadout and loadout.Weapons[1]
	if first then
		local tool = WeaponService.CreateTool(first)
		if tool then
			local handle = tool:FindFirstChild("Handle") :: BasePart
			local hand = rig:FindFirstChild("RightHand") :: BasePart
			handle.Name = "DisplayWeapon"
			handle.Anchored = true
			handle.CFrame = hand.CFrame * CFrame.new(0, -0.2, 0) * CFrame.Angles(-math.pi / 2, 0, 0) * tool.Grip:Inverse()
			handle.Parent = rig
			tool:Destroy()
		end
	end

	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = def.Prompt
	prompt.ObjectText = def.Name
	prompt.HoldDuration = 0.3
	prompt.MaxActivationDistance = 10
	prompt.RequiresLineOfSight = false
	prompt.Parent = root
	prompt.Triggered:Connect(function(player)
		player:SetAttribute("Loadout", def.Loadout)
		player:LoadCharacter()
	end)
end

function NpcService.Init()
	npcFolder = Instance.new("Folder")
	npcFolder.Name = "NPCs"
	npcFolder.Parent = workspace

	for _, def in TRAINERS do
		task.spawn(spawnTrainer, def)
	end
	for i, def in Loadouts.Givers do
		task.spawn(spawnGiver, def, GIVER_POSITIONS[i])
	end
end

return NpcService
