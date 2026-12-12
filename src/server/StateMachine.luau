-- One Fighter per character (players and NPCs): the combat state machine.
--
-- Every state change bumps Token. Running actions remember the token they started
-- with and stop as soon as it changes, so a stun, an unequip or a new action cancels
-- them cleanly (no stuck states, no lingering hitboxes).
--
-- State is mirrored to attributes on the character model so clients can read it
-- (HUD, poses, input prediction).
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CombatConfig = require(Shared.CombatConfig)
local CombatStates = require(Shared.CombatStates)
local WeaponClasses = require(Shared.WeaponClasses)

local S = CombatStates.States
local G = CombatConfig.Global

local Fighter = {}
Fighter.__index = Fighter

local function now(): number
	return workspace:GetServerTimeNow()
end
Fighter.Now = now

function Fighter.new(model: Model, humanoid: Humanoid, player: Player?)
	local self = setmetatable({}, Fighter)
	self.Model = model
	self.Humanoid = humanoid
	self.Player = player
	self.Root = model:WaitForChild("HumanoidRootPart") :: BasePart
	self.Dead = false

	self.State = S.Idle
	self.Token = 0
	self.Phase = nil :: string?
	self.AttackKind = nil :: string?
	self.Queued = nil :: { any }?

	self.ClassName = "Light" -- Fists (no weapon) are a Light weapon
	self.WeaponId = nil :: string?

	self.Posture = 0
	self.LastPostureHit = 0
	self.Combo = 1
	self.LastM1 = 0

	self.CritReadyAt = 0
	self.DodgeReadyAt = 0
	self.ParryLockUntil = 0
	self.ParrySucceeded = false
	self.StunUntil = 0
	self.StunReason = nil :: string?
	self.IFrameStart = 0
	self.IFrameEnd = 0
	self.BlockHeld = false
	self.SprintHeld = false -- the player is holding sprint (LeftShift / double-tap W)
	self.Sprinting = false -- actually running: SprintHeld and Idle
	self.Crouching = false -- toggled with C; sprinting stands the fighter up

	self.DefaultJump = humanoid.JumpHeight

	model:SetAttribute("Fighter", true)
	CollectionService:AddTag(model, "Fighter")
	self:_applyMovement()
	self:Sync()
	return self
end

function Fighter:Sync()
	local m = self.Model
	m:SetAttribute("State", self.State)
	m:SetAttribute("Phase", self.Phase or "")
	m:SetAttribute("AttackKind", self.AttackKind or "")
	m:SetAttribute("StunReason", self.StunReason or "")
	m:SetAttribute("Posture", math.floor(self.Posture + 0.5))
	m:SetAttribute("MaxPosture", G.MaxPosture)
	m:SetAttribute("Class", self.ClassName)
	m:SetAttribute("WeaponId", self.WeaponId or "")
	m:SetAttribute("CritReadyAt", self.CritReadyAt)
	m:SetAttribute("DodgeReadyAt", self.DodgeReadyAt)
	m:SetAttribute("ParryLockUntil", self.ParryLockUntil)
	m:SetAttribute("Combo", self.Combo) -- next M1 index (client uses it to pick the predicted pose)
	m:SetAttribute("LastM1", self.LastM1)
	m:SetAttribute("Sprinting", self.Sprinting) -- clients pick the Run clip from this
	m:SetAttribute("Crouching", self.Crouching) -- clients pick Crouch / CrouchWalk from this
end

function Fighter:_applyMovement()
	local h = self.Humanoid
	-- Sprinting only while Idle: any action (attack, block, parry, roll, stun) stops it, and it
	-- comes back on its own if the sprint key is still held when the fighter is Idle again.
	self.Sprinting = self.SprintHeld and self.State == S.Idle
	if self.Sprinting then
		h.WalkSpeed = CombatConfig.Speeds.Run
	else
		h.WalkSpeed = CombatConfig.Speeds[self.State] or CombatConfig.Speeds.Idle
	end
	if self.Crouching then
		h.WalkSpeed = math.min(h.WalkSpeed, CombatConfig.Speeds.Crouch)
	end
	local noJump = self.Crouching or (self.State ~= S.Idle and self.State ~= S.Rolling)
	h.JumpHeight = noJump and 0 or self.DefaultJump
end

-- Sprint key pressed / released (server-authoritative: the client only asks).
-- Pressing sprint stands a crouching fighter up.
function Fighter:SetSprint(held: boolean)
	self.SprintHeld = held
	if held then
		self.Crouching = false
	end
	self:_applyMovement()
	self:Sync()
end

-- Crouch toggle (C). Crouching drops a held sprint until the sprint key is pressed again.
function Fighter:SetCrouch(on: boolean)
	self.Crouching = on
	if on then
		self.SprintHeld = false
	end
	self:_applyMovement()
	self:Sync()
end

-- Changes state and cancels whatever was running. Returns the new token.
function Fighter:SetState(state: string): number
	self.Token += 1
	self.State = state
	if state ~= S.Attacking then
		self.Phase = nil
		self.AttackKind = nil
		self.Queued = nil
	end
	if state ~= S.Stunned and state ~= S.GuardBroken then
		self.StunReason = nil
	end
	self:_applyMovement()
	self:Sync()
	return self.Token
end

function Fighter:SetPhase(phase: string)
	self.Phase = phase
	self:Sync()
end

-- Back to neutral: Blocking if block is still held, otherwise Idle.
function Fighter:Settle()
	self:SetState(self.BlockHeld and S.Blocking or S.Idle)
end

-- Stunned (reason "Hit" or "Parried") or GuardBroken for `duration` seconds.
function Fighter:Stun(duration: number, reason: string, state: string?): number
	state = state or S.Stunned
	local token = self:SetState(state :: string)
	self.StunReason = reason
	self.StunUntil = now() + duration
	self.Combo = 1
	self:Sync()
	task.delay(duration, function()
		if self.Token == token and not self.Dead then
			if state == S.GuardBroken then
				self.Posture = 0
			end
			self:Settle()
		end
	end)
	return token
end

-- Adds (or removes, if negative) posture. Returns true when posture is full.
function Fighter:AddPosture(amount: number): boolean
	self.Posture = math.clamp(self.Posture + amount, 0, G.MaxPosture)
	if amount > 0 then
		self.LastPostureHit = now()
	end
	self:Sync()
	return self.Posture >= G.MaxPosture
end

function Fighter:RegenPosture(dt: number)
	if self.Posture <= 0 or self.State == S.GuardBroken then
		return
	end
	if now() - self.LastPostureHit < G.PostureRegenDelay then
		return
	end
	local before = math.floor(self.Posture + 0.5)
	self.Posture = math.max(0, self.Posture - G.PostureRegenRate * dt)
	if math.floor(self.Posture + 0.5) ~= before then
		self.Model:SetAttribute("Posture", math.floor(self.Posture + 0.5))
	end
end

-- Weapon switch (equip / unequip / swap). Cancels attacks and parries, resets the combo.
function Fighter:SetWeapon(weaponId: string?)
	self.WeaponId = weaponId
	self.ClassName = WeaponClasses.Resolve(weaponId)
	self.Combo = 1
	-- Swapping cancels an attack's windup/active frames (no lingering hitbox) and re-applies a held
	-- block with the new weapon. A parry window and an attack's recovery are NOT cut short, so
	-- swapping can't skip the whiff lock, a stagger or end lag.
	local cancellable = self.State == S.Blocking
		or (self.State == S.Attacking and self.Phase ~= "Recovery")
	if cancellable then
		self:Settle()
	else
		self:Sync()
	end
end

function Fighter:Kill()
	self.Dead = true
	self.Token += 1
end

return Fighter
