-- Turns (weapon, attack kind, combo index) into one concrete attack table.
-- The class (Light / Medium / Heavy) supplies timings, knockback, radius, paths and the critical;
-- the weapon supplies M1 damage / posture damage / windup scale (Stats) and may override paths, critical,
-- block reduction and reach. Used by the server to run attacks and by the client to time poses.
local CombatConfig = require(script.Parent.CombatConfig)
local WeaponData = require(script.Parent.WeaponData)

local WeaponClasses = {}

export type Attack = {
	Kind: string, -- "M1" or "Critical"
	Index: number,
	IsFinal: boolean,
	Windup: number,
	Active: number,
	Recovery: number,
	Damage: number,
	PostureDamage: number,
	Knockback: number,
	Launch: number,
	BreaksBlock: boolean,
	Cooldown: number,
	Reach: number,
	BladeStart: number,
	Radius: number,
	Path: { [string]: any },
}

-- Class name for this weapon (Fists, or no weapon, resolves to "Light").
function WeaponClasses.Resolve(weaponId: string?): string
	local weapon = WeaponData.Resolve(weaponId)
	if CombatConfig.Classes[weapon.Class] then
		return weapon.Class
	end
	return "Light"
end

-- Damage reduction while blocking with this weapon: its own override or the class value.
function WeaponClasses.BlockReduction(weaponId: string?): number
	local weapon = WeaponData.Resolve(weaponId)
	if weapon.BlockReduction then
		return weapon.BlockReduction
	end
	return CombatConfig.GetClass(weapon.Class).BlockReduction
end

function WeaponClasses.BuildAttack(weaponId: string?, kind: string, index: number): Attack
	local weapon = WeaponData.Resolve(weaponId)
	local class = CombatConfig.GetClass(weapon.Class)
	local G = CombatConfig.Global
	local stats = weapon.Stats

	local def, path, isFinal
	local damage, postureDamage
	local windupScale = 1
	if kind == "Critical" then
		-- Criticals use their definition as-is (not scaled by the weapon's stats).
		def = weapon.Critical or class.Critical
		path = def.Path
		isFinal = true
		damage = def.Damage
		postureDamage = def.PostureDamage
	else
		def = class.M1
		index = math.clamp(index, 1, def.Length)
		local paths = weapon.M1Paths or def.Paths
		path = paths[((index - 1) % #paths) + 1]
		isFinal = index >= def.Length
		damage = stats.Damage
		postureDamage = stats.PostureDamage
		-- Only the windup changes per weapon; the swing and recovery keep the class speed.
		windupScale = stats.WindupScale or 1
	end

	local reach, bladeStart
	if weapon.Unarmed then
		reach = weapon.Reach or 3.5
		bladeStart = 1
	else
		reach = weapon.Reach or (G.ArmReach + WeaponData.TipDistance(weapon))
		bladeStart = G.ArmReach + WeaponData.GuardDistance(weapon)
	end
	reach += def.ReachBonus or 0

	local recovery = def.Recovery
	if kind == "M1" and isFinal then
		recovery = def.FinalRecovery
	end

	return {
		Kind = kind,
		Index = index,
		IsFinal = isFinal,
		Windup = def.Windup * windupScale,
		Active = def.Active,
		Recovery = recovery,
		Damage = damage,
		PostureDamage = postureDamage,
		Knockback = (kind == "M1" and isFinal) and def.FinalKnockback or def.Knockback,
		Launch = def.Launch or 0,
		BreaksBlock = def.BreaksBlock == true,
		Cooldown = def.Cooldown or 0,
		Reach = reach,
		BladeStart = math.min(bladeStart, reach),
		Radius = def.Radius,
		Path = path,
	}
end

return WeaponClasses
