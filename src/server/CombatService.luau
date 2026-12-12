-- Server authority for combat. Clients (and NPC brains) send inputs through Request;
-- this validates them against the state machine, cooldowns and the equipped weapon,
-- then runs the action and tells every client what happened (FX remote).
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CombatConfig = require(Shared.CombatConfig)
local CombatStates = require(Shared.CombatStates)
local WeaponClasses = require(Shared.WeaponClasses)
local Net = require(Shared.Net)

local Fighter = require(script.Parent.StateMachine)
local Hitbox = require(script.Parent.Hitbox)
local DamageResolver = require(script.Parent.DamageResolver)
local Physics = require(script.Parent.Physics)

local S = CombatStates.States
local G = CombatConfig.Global
local now = Fighter.Now

local CombatService = {}

local fighters: { [Model]: any } = {}
CombatService.Fighters = fighters

-- Fired as an attack starts: (fighter, attack, strikeAt). NPC brains use it to react.
-- A plain Lua signal, not a BindableEvent: Roblox defers BindableEvent handlers, sometimes by
-- more than 0.1 s, which made NPC parries/dodges land too late. Listeners run immediately.
local attackListeners: { (any, any, number) -> () } = {}
CombatService.AttackStarted = {
	Connect = function(_, callback)
		table.insert(attackListeners, callback)
		return {
			Disconnect = function()
				local i = table.find(attackListeners, callback)
				if i then
					table.remove(attackListeners, i)
				end
			end,
		}
	end,
}
local attackStarted = {
	Fire = function(_, ...)
		for _, callback in table.clone(attackListeners) do
			task.spawn(callback, ...)
		end
	end,
}

local inputRemote: RemoteEvent
local fxRemote: RemoteEvent

function CombatService.FX(...)
	fxRemote:FireAllClients(...)
end

local function hitFx(kind: string, victim: Model, attacker: Model, position: Vector3)
	CombatService.FX("Hit", victim, attacker, kind, position)
end

function CombatService.Get(model: Model?)
	return model and fighters[model]
end

local function ctxOf(f)
	return { StunReason = f.StunReason, Phase = f.Phase, AttackKind = f.AttackKind }
end

---------------------------------------------------------------- actions

function CombatService.Attack(f, kind: string, seq: number?)
	local t = now()
	local index = 1
	if kind == "M1" then
		if t - f.LastM1 > G.ComboResetTime then
			f.Combo = 1
		end
		index = f.Combo
	end

	local attack = WeaponClasses.BuildAttack(f.WeaponId, kind, index)
	local token = f:SetState(S.Attacking)
	f.AttackKind = kind
	if kind == "Critical" then
		f.CritReadyAt = t + attack.Cooldown
	end
	f:SetPhase("Windup")

	CombatService.FX("Action", f.Model, {
		Kind = kind,
		Index = index,
		Class = f.ClassName,
		WeaponId = f.WeaponId or "",
		Windup = attack.Windup,
		Active = attack.Active,
		Recovery = attack.Recovery,
		Seq = seq,
	})
	attackStarted:Fire(f, attack, t + attack.Windup)

	task.wait(attack.Windup)
	if f.Token ~= token then
		return
	end

	-- The combo only advances once the swing really comes out (a dodge-cancelled windup doesn't count).
	if kind == "M1" then
		f.Combo = attack.IsFinal and 1 or index + 1
		f.LastM1 = now()
	end
	f:SetPhase("Active")
	Hitbox.Sweep(f, attack, token, CombatService.Get, function(victim, position)
		return DamageResolver.Resolve(f, victim, attack, position, hitFx)
	end)
	if f.Token ~= token then
		return
	end

	f:SetPhase("Recovery")
	task.wait(attack.Recovery)
	if f.Token ~= token then
		return
	end

	if kind == "M1" then
		f.LastM1 = now()
	end
	local queued = f.Queued
	f:Settle()
	if queued then
		CombatService.Request(f, queued[1], queued[2])
	end
end

-- F pressed: parry window first, then block if F is still held.
function CombatService.StartBlock(f): boolean
	if not CombatStates.Can(f.State, "Block", ctxOf(f)) then
		return false
	end
	local t = now()
	local staggered = f.State == S.Stunned and f.StunReason == "Parried"

	if t < f.ParryLockUntil then
		-- Parry is on cooldown: plain block (not possible while staggered).
		if staggered then
			return false
		end
		f:SetState(S.Blocking)
		return true
	end

	local window = staggered and CombatConfig.Parry.StaggeredWindow or CombatConfig.Parry.Window
	local stunUntil = staggered and f.StunUntil or 0
	local token = f:SetState(S.Parrying)
	f.ParrySucceeded = false

	task.delay(window, function()
		if f.Token ~= token or f.Dead then
			return
		end
		if not f.ParrySucceeded then
			f.ParryLockUntil = now() + CombatConfig.Parry.WhiffCooldown
			if stunUntil > now() then
				-- Missed the parry while staggered: the stagger continues.
				f:Stun(stunUntil - now(), "Parried")
				return
			end
		end
		f:Settle()
	end)
	return true
end

-- NPCs that should simply hold a block.
function CombatService.HoldBlock(f)
	f.BlockHeld = true
	if f.State == S.Idle then
		f:SetState(S.Blocking)
	end
end

function CombatService.Dodge(f, dir: Vector3)
	local D = CombatConfig.Dodge
	local t = now()
	f.DodgeReadyAt = t + D.Cooldown
	local token = f:SetState(S.Rolling)
	f.IFrameStart = t + D.IFrameStart
	f.IFrameEnd = t + D.IFrameEnd
	CombatService.FX("Dodge", f.Model, dir)
	if not f.Player then
		-- Players move themselves locally for responsiveness; NPCs are pushed here.
		Physics.Push(f.Root, dir * (D.Distance / D.Duration), D.Duration, true)
	end
	task.delay(D.Duration, function()
		if f.Token == token and not f.Dead then
			f:Settle()
		end
	end)
end

---------------------------------------------------------------- input

-- Single entry point for players and NPCs. Returns true if accepted (or queued).
function CombatService.Request(f, action: string, payload: { [string]: any }?): boolean
	if not f or f.Dead then
		return false
	end
	payload = payload or {}

	if action == "M1" or action == "Critical" then
		if action == "M1" and f.State == S.Attacking and f.Phase == "Recovery" then
			f.Queued = { action, payload }
			return true
		end
		if not CombatStates.Can(f.State, action, ctxOf(f)) then
			return false
		end
		if action == "Critical" and now() < f.CritReadyAt then
			return false
		end
		task.spawn(CombatService.Attack, f, action, payload.Seq)
		return true
	elseif action == "BlockStart" then
		f.BlockHeld = true
		return CombatService.StartBlock(f)
	elseif action == "BlockEnd" then
		f.BlockHeld = false
		if f.State == S.Blocking then
			f:SetState(S.Idle)
		end
		return true
	elseif action == "Dodge" then
		if not CombatStates.Can(f.State, "Dodge", ctxOf(f)) or now() < f.DodgeReadyAt then
			return false
		end
		local dir = payload.Dir
		if typeof(dir) ~= "Vector3" or dir ~= dir then
			dir = -f.Root.CFrame.LookVector
		end
		dir = Vector3.new(dir.X, 0, dir.Z)
		if dir.Magnitude < 0.1 then
			dir = -f.Root.CFrame.LookVector
		end
		CombatService.Dodge(f, dir.Unit)
		return true
	elseif action == "Sprint" then
		f:SetSprint(payload.On == true)
		return f.Sprinting == (payload.On == true)
	elseif action == "Crouch" then
		f:SetCrouch(payload.On == true)
		return true
	end
	return false
end

local VALID_ACTIONS = { M1 = true, Critical = true, BlockStart = true, BlockEnd = true, Dodge = true, Sprint = true, Crouch = true }

local function onPlayerInput(player: Player, action: any, payload: any)
	if typeof(action) ~= "string" or not VALID_ACTIONS[action] then
		return
	end
	if typeof(payload) ~= "table" then
		payload = {}
	end
	local f = CombatService.Get(player.Character)
	if not f then
		return
	end
	local ok = CombatService.Request(f, action, payload)
	if not ok and (action == "M1" or action == "Critical" or action == "Dodge") then
		fxRemote:FireClient(player, "Reject", f.Model, action, payload.Seq)
	end
end

---------------------------------------------------------------- registration

local function currentWeaponId(model: Model): string?
	local tool = model:FindFirstChildOfClass("Tool")
	return tool and tool:GetAttribute("WeaponId") or nil
end

function CombatService.Register(model: Model, player: Player?)
	local humanoid = model:WaitForChild("Humanoid") :: Humanoid
	humanoid.MaxHealth = G.MaxHealth
	humanoid.Health = G.MaxHealth
	humanoid.BreakJointsOnDeath = false

	local f = Fighter.new(model, humanoid, player)
	fighters[model] = f

	-- Equip / unequip / swap: switch class and cancel whatever was running.
	local function onToolChanged(child: Instance)
		if child:IsA("Tool") and not f.Dead then
			task.defer(function()
				local tokenBefore = f.Token
				local before = f.State
				f:SetWeapon(currentWeaponId(model))
				-- Only an attack that was actually cut (windup/active) needs its animation stopped.
				if before == S.Attacking and f.Token ~= tokenBefore then
					CombatService.FX("Cancel", model)
				end
			end)
		end
	end
	model.ChildAdded:Connect(onToolChanged)
	model.ChildRemoved:Connect(onToolChanged)
	f:SetWeapon(currentWeaponId(model))

	humanoid.Died:Connect(function()
		f:Kill()
		fighters[model] = nil
	end)
	model.Destroying:Connect(function()
		f:Kill()
		fighters[model] = nil
	end)
	return f
end

function CombatService.Init()
	inputRemote = Net.Remote("Input")
	fxRemote = Net.Remote("FX")
	inputRemote.OnServerEvent:Connect(onPlayerInput)

	-- Posture regeneration.
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < 0.1 then
			return
		end
		for _, f in fighters do
			f:RegenPosture(acc)
		end
		acc = 0
	end)

	Players.PlayerRemoving:Connect(function(player)
		local f = CombatService.Get(player.Character)
		if f then
			f:Kill()
		end
	end)
end

return CombatService
