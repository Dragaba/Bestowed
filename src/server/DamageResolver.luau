-- Decides what a landed hit does: dodge (i-frames), parry, block (chip + posture,
-- guard break), or a clean hit (damage, hitstun, knockback).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CombatConfig = require(Shared.CombatConfig)
local CombatStates = require(Shared.CombatStates)
local Physics = require(script.Parent.Physics)
local WeaponClasses = require(Shared.WeaponClasses)

local S = CombatStates.States
local G = CombatConfig.Global
local P = CombatConfig.Parry

local DamageResolver = {}

local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function knockback(attacker, victim, distance: number, launch: number?)
	if distance <= 0 and (launch or 0) <= 0 then
		return
	end
	local dir = flat(victim.Root.Position - attacker.Root.Position)
	dir = dir.Magnitude > 0.01 and dir.Unit or flat(attacker.Root.CFrame.LookVector).Unit
	local duration = G.KnockbackDuration
	local velocity = dir * (distance / duration)
	if launch and launch > 0 then
		Physics.Push(victim.Root, velocity + Vector3.yAxis * (launch / duration), duration, false)
	else
		Physics.Push(victim.Root, velocity, duration, true)
	end
end

-- fx(kind, victimModel, attackerModel, position) sends the feedback event to clients.
-- Returns "Dodged", "Parried", "Blocked", "GuardBreak" or "Hit".
function DamageResolver.Resolve(attacker, victim, attack, position: Vector3, fx): string
	local t = workspace:GetServerTimeNow()

	-- 1. Rolling with i-frames: nothing happens.
	if victim.State == S.Rolling and t >= victim.IFrameStart and t <= victim.IFrameEnd then
		fx("Dodged", victim.Model, attacker.Model, position)
		return "Dodged"
	end

	local toAttacker = flat(attacker.Root.Position - victim.Root.Position)
	local facing = toAttacker.Magnitude < 0.01
		or flat(victim.Root.CFrame.LookVector).Unit:Dot(toAttacker.Unit) >= math.cos(math.rad(G.BlockConeDegrees / 2))

	-- 2. Parry: the attacker is staggered. The staggered attacker can still parry back (shorter window).
	if victim.State == S.Parrying and facing then
		victim.ParrySucceeded = true
		victim:AddPosture(-P.PostureRefund)
		attacker:Stun(P.AttackerStagger, "Parried")
		fx("Parried", victim.Model, attacker.Model, position)
		return "Parried"
	end

	-- 3. Block: reduced damage, posture damage, guard break when full (or on a block-breaking attack).
	if victim.State == S.Blocking and facing then
		local reduction = WeaponClasses.BlockReduction(victim.WeaponId)
		victim.Humanoid:TakeDamage(attack.Damage * (1 - reduction))
		local full = victim:AddPosture(attack.PostureDamage)
		if attack.BreaksBlock or full then
			victim.Posture = G.MaxPosture
			victim:Stun(G.GuardBreakStun, "GuardBreak", S.GuardBroken)
			knockback(attacker, victim, attack.Knockback)
			fx("GuardBreak", victim.Model, attacker.Model, position)
			return "GuardBreak"
		end
		knockback(attacker, victim, attack.Knockback * 0.5)
		fx("Blocked", victim.Model, attacker.Model, position)
		return "Blocked"
	end

	-- 4. Clean hit.
	victim.Humanoid:TakeDamage(attack.Damage)
	if victim.State ~= S.GuardBroken then
		local remaining = victim.State == S.Stunned and (victim.StunUntil - t) or 0
		victim:Stun(math.max(G.Hitstun, remaining), "Hit")
	end
	knockback(attacker, victim, attack.Knockback, attack.Launch)
	fx(attack.Kind == "Critical" and "CritHit" or "Hit", victim.Model, attacker.Model, position)
	return "Hit"
end

return DamageResolver
