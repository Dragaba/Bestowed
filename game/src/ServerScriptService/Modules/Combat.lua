--[[
	Combat (server)
	One state table per fighter (player character or training dummy). Every hit in the
	game goes through Combat.resolveHit so dodge i-frames, block cone, parry window,
	chip damage, posture / guard break and hitstun behave the same for everyone.
	All tunables come from ReplicatedStorage.CombatShared.
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = require(ReplicatedStorage:WaitForChild("CombatShared"))
local C = Shared.Combat

local Combat = {}

local states = {} -- [Model] = state
local FX: RemoteEvent

local BLOCK_WALKSPEED = 8
local STUN_WALKSPEED = 2
local PARRY_POSTURE_REFUND = 20

local function now()
	return os.clock()
end

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function playerOf(s)
	return Players:GetPlayerFromCharacter(s.Model)
end

local function syncPosture(s)
	local rounded = math.floor(s.Posture + 0.5)
	if s.Model:GetAttribute("Posture") ~= rounded then
		s.Model:SetAttribute("Posture", rounded)
	end
end

local function setBlocking(s, on: boolean, allowParry: boolean?)
	s.Blocking = on
	if on and allowParry then
		local t = now()
		if t >= s.NextParry then
			s.ParryUntil = t + C.ParryWindow
			s.NextParry = t + C.ParryCooldown
		end
	elseif not on then
		s.ParryUntil = 0
	end
	s.Model:SetAttribute("Blocking", on)
end

local function cancelSwing(s)
	s.SwingToken += 1
	s.Combo = 0
end

local function stun(s, duration: number)
	local t = now() + duration
	if t <= s.StunUntil then
		return
	end
	s.StunUntil = t
	s.BusyUntil = math.max(s.BusyUntil, t)
	cancelSwing(s)
	if s.Blocking then
		setBlocking(s, false)
	end
	s.Model:SetAttribute("StunnedUntil", workspace:GetServerTimeNow() + duration)
end

local function isFacing(s, fromPos: Vector3): boolean
	if not s.Root then
		return false
	end
	local to = flat(fromPos - s.Root.Position)
	local look = flat(s.Root.CFrame.LookVector)
	if to.Magnitude < 0.05 or look.Magnitude < 0.05 then
		return true
	end
	return look.Unit:Dot(to.Unit) >= math.cos(math.rad(C.BlockAngle))
end

-- Returns true when this posture damage broke the guard.
local function addPosture(s, amount: number, pos: Vector3): boolean
	s.Posture += amount
	s.LastPostureHit = now()
	if s.Posture < C.MaxPosture then
		syncPosture(s)
		return false
	end
	s.Posture = 0
	syncPosture(s)
	stun(s, C.GuardBreakStun)
	FX:FireAllClients("GuardBreak", pos)
	local p = playerOf(s)
	if p then
		FX:FireClient(p, "StaggerSelf", C.GuardBreakStun)
	end
	return true
end

local function knockback(s, velocity: Vector3)
	-- Players own their character physics, so their client applies the push.
	-- Dummies are anchored and simply don't move.
	local p = playerOf(s)
	if p then
		FX:FireClient(p, "Knockback", velocity, 0.15)
	end
end

-- ------------------------------------------------------------------ public API

function Combat.init(fxRemote: RemoteEvent)
	FX = fxRemote

	RunService.Heartbeat:Connect(function(dt)
		local t = now()
		for _, s in pairs(states) do
			local stunned = s.StunUntil > t

			-- Holding F through a stun / swing resumes the guard (without a fresh parry window).
			if s.WantsBlock and not s.Blocking and not stunned and s.BusyUntil <= t then
				setBlocking(s, true, false)
			end

			if s.Posture > 0 and t - s.LastPostureHit > C.PostureRegenDelay then
				s.Posture = math.max(0, s.Posture - C.PostureRegen * dt)
				syncPosture(s)
			end

			local hum = s.Humanoid
			if not s.IsDummy and hum and hum.Health > 0 then
				local speed = stunned and STUN_WALKSPEED or (s.Blocking and BLOCK_WALKSPEED) or s.BaseSpeed
				if hum.WalkSpeed ~= speed then
					hum.WalkSpeed = speed
				end
				local jump = stunned and 0 or s.BaseJump
				if hum.JumpHeight ~= jump then
					hum.JumpHeight = jump
				end
			end
		end
	end)
end

function Combat.register(model: Model, opts: { IsDummy: boolean?, WantsBlock: boolean? }?)
	opts = opts or {}
	local hum = model:FindFirstChildOfClass("Humanoid")
	local s = {
		Model = model,
		Humanoid = hum,
		Root = model:FindFirstChild("HumanoidRootPart"),
		IsDummy = opts.IsDummy == true,
		BaseSpeed = C.BaseWalkSpeed,
		BaseJump = hum and hum.JumpHeight or 7.2,
		Posture = 0,
		LastPostureHit = 0,
		Blocking = false,
		WantsBlock = opts.WantsBlock == true,
		ParryUntil = 0,
		NextParry = 0,
		StunUntil = 0,
		IFrameUntil = 0,
		NextDodge = 0,
		BusyUntil = 0,
		Combo = 0,
		LastSwing = 0,
		SwingToken = 0,
	}
	states[model] = s
	model:SetAttribute("Posture", 0)
	model:SetAttribute("MaxPosture", C.MaxPosture)
	model:SetAttribute("Blocking", false)

	model.AncestryChanged:Connect(function()
		if not model:IsDescendantOf(workspace) and states[model] == s then
			states[model] = nil
		end
	end)
	if hum then
		hum.Died:Connect(function()
			if states[model] == s then
				states[model] = nil
			end
		end)
	end
	return s
end

function Combat.get(model: Model?)
	return model and states[model]
end

function Combat.isStunned(s): boolean
	return s.StunUntil > now()
end

function Combat.canAct(s): boolean
	local t = now()
	return s ~= nil and s.StunUntil <= t and s.BusyUntil <= t and not s.Blocking
end

function Combat.blockStart(model: Model)
	local s = states[model]
	if not s then
		return
	end
	s.WantsBlock = true
	local t = now()
	if s.StunUntil <= t and s.BusyUntil <= t then
		setBlocking(s, true, true)
	end
end

function Combat.blockEnd(model: Model)
	local s = states[model]
	if not s then
		return
	end
	s.WantsBlock = false
	if s.Blocking then
		setBlocking(s, false)
	end
end

-- Dodging cancels a block and any swing still in its wind-up.
function Combat.dodge(model: Model): boolean
	local s = states[model]
	if not s then
		return false
	end
	local t = now()
	if s.StunUntil > t or t < s.NextDodge then
		return false
	end
	s.NextDodge = t + C.DodgeCooldown
	s.IFrameUntil = t + C.DodgeIFrames
	s.WantsBlock = false
	if s.Blocking then
		setBlocking(s, false)
	end
	cancelSwing(s)
	s.BusyUntil = t + C.DodgeTime
	return true
end

--[[
	hit = {
		Damage, Posture, HitStun,     -- numbers
		Melee = bool,                 -- melee hits can be parried into an attacker stun
		From = Vector3,               -- where the hit comes from (block-cone check)
		Position = Vector3,           -- where to play the impact FX
		Knockback = Vector3?,         -- optional push on a clean hit
	}
	Returns "Evade" | "Parry" | "Block" | "GuardBreak" | "Hit" | nil
]]
function Combat.resolveHit(attackerModel: Model?, targetModel: Model, hit)
	if targetModel == attackerModel then
		return nil
	end
	local target = states[targetModel]
	if not target or not target.Humanoid or target.Humanoid.Health <= 0 then
		return nil
	end
	local attacker = attackerModel and states[attackerModel]
	local t = now()
	local pos = hit.Position or (target.Root and target.Root.Position) or Vector3.zero
	local from = hit.From or (attacker and attacker.Root and attacker.Root.Position) or pos

	if target.IFrameUntil > t then
		FX:FireAllClients("Evade", pos)
		return "Evade"
	end

	if target.Blocking and target.StunUntil <= t and isFacing(target, from) then
		if target.ParryUntil > t then
			target.ParryUntil = 0
			target.Posture = math.max(0, target.Posture - PARRY_POSTURE_REFUND)
			syncPosture(target)
			FX:FireAllClients("Parry", pos)
			local tp = playerOf(target)
			if tp then
				FX:FireClient(tp, "ParrySelf")
			end
			if attacker and hit.Melee then
				stun(attacker, C.ParryStun)
				local ap = playerOf(attacker)
				if ap then
					FX:FireClient(ap, "StaggerSelf", C.ParryStun)
				end
			end
			return "Parry"
		end

		target.Humanoid:TakeDamage(math.max(1, math.floor(hit.Damage * C.BlockChip + 0.5)))
		if addPosture(target, hit.Posture or 0, pos) then
			return "GuardBreak"
		end
		FX:FireAllClients("Block", pos)
		return "Block"
	end

	target.Humanoid:TakeDamage(hit.Damage)
	if hit.HitStun and hit.HitStun > 0 then
		stun(target, hit.HitStun)
	end
	if hit.Knockback then
		knockback(target, hit.Knockback)
	end
	FX:FireAllClients("Hit", pos)
	return "Hit"
end

local function meleeHitbox(model: Model, s, w, final: boolean)
	local root = s.Root
	if not root or not root.Parent then
		return
	end
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = { model }

	local look = flat(root.CFrame.LookVector)
	look = look.Magnitude > 0.05 and look.Unit or Vector3.new(0, 0, -1)
	local cosArc = math.cos(math.rad(w.Arc))
	local push = final and look * (Shared.FinisherKnockback[w.Class] or 30) or nil

	local seen = {}
	for _, part in ipairs(workspace:GetPartBoundsInRadius(root.Position, w.Range, op)) do
		local m = part:FindFirstAncestorOfClass("Model")
		local ts = m and states[m]
		if ts and not seen[m] then
			seen[m] = true
			local targetPos = ts.Root and ts.Root.Position or part.Position
			local to = flat(targetPos - root.Position)
			if to.Magnitude < 1.5 or look:Dot(to.Unit) >= cosArc then
				Combat.resolveHit(model, m, {
					Damage = w.Damage,
					Posture = w.Posture,
					HitStun = w.HitStun,
					Melee = true,
					From = root.Position,
					Position = targetPos,
					Knockback = push,
				})
			end
		end
	end
end

-- M1 with a weapon from CombatShared.Weapons. Damage lands after the wind-up;
-- getting stunned (parried, hit, guard broken) or dodging during the wind-up cancels it.
-- Returns the combo step that started, or nil if the swing was refused.
function Combat.swing(model: Model, weaponName: string): number?
	local s = states[model]
	local w = Shared.Weapons[weaponName]
	if not s or not w or not s.Root or not Combat.canAct(s) then
		return nil
	end
	local t = now()
	if t - s.LastSwing > C.M1Reset or s.Combo >= w.Combo then
		s.Combo = 1
	else
		s.Combo += 1
	end
	s.LastSwing = t
	local combo = s.Combo
	local final = combo == w.Combo
	s.BusyUntil = t + w.Windup + w.Recovery + (final and w.EndLag or 0)
	s.SwingToken += 1
	local token = s.SwingToken

	local p = playerOf(s)
	if p then
		FX:FireClient(p, "SwingSelf", weaponName, combo, final)
	end

	task.delay(w.Windup, function()
		if states[model] ~= s or s.SwingToken ~= token or s.StunUntil > now() then
			return
		end
		if not s.Humanoid or s.Humanoid.Health <= 0 then
			return
		end
		meleeHitbox(model, s, w, final)
	end)
	return combo
end

return Combat
