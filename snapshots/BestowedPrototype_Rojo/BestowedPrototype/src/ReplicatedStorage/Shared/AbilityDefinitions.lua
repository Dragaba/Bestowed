local CombatConstants = require(script.Parent.CombatConstants)

local function elementalBlessing(id, displayName, element)
	return {
		Id = id,
		DisplayName = displayName,
		Type = "Blessing",
		Element = element,

		-- Fire / Water / Wind intentionally share the same gameplay values.
		Damage = CombatConstants.BLESSING_DAMAGE,
		Range = CombatConstants.BLESSING_RANGE,
		Cooldown = CombatConstants.BLESSING_COOLDOWN,
	}
end

local Definitions = {
	TrainingSword = {
		Id = "TrainingSword",
		DisplayName = "Training Sword",
		Type = "Weapon",
		WeaponClass = "Sword",
		Damage = CombatConstants.MELEE_DAMAGE,
		Range = CombatConstants.MELEE_RANGE,
		Radius = CombatConstants.MELEE_RADIUS,
		Cooldown = CombatConstants.MELEE_COOLDOWN,
	},

	FireBurst = elementalBlessing("FireBurst", "Fire Burst", "Fire"),
	WaterBurst = elementalBlessing("WaterBurst", "Water Burst", "Water"),
	WindBurst = elementalBlessing("WindBurst", "Wind Burst", "Wind"),
}

return Definitions
