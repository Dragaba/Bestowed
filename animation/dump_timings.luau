-- Dumps every weapon's server attack timings (WeaponClasses.BuildAttack, includes each weapon's
-- Speed) as JSON. Run with MCP execute_luau (Edit datamodel) and wrap the result as
--   { "_about": "...", "weapons": <result> }  in animation/attack_timings.json.
-- make_set.py reads that file to print how much each attack clip gets stretched in game.
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local WeaponData = require(Shared.WeaponData)
local WeaponClasses = require(Shared.WeaponClasses)
local CombatConfig = require(Shared.CombatConfig)

local function r(x: number): number
	return math.floor(x * 1000 + 0.5) / 1000
end

local out = {}
local ids = table.clone(WeaponData.Order)
table.insert(ids, 1, "Fists")
for _, id in ids do
	local weapon = WeaponData.Weapons[id]
	local entry = { Class = weapon.Class, M1 = {} }
	local weaponArg = id ~= "Fists" and id or nil
	for i = 1, CombatConfig.GetClass(weapon.Class).M1.Length do
		local a = WeaponClasses.BuildAttack(weaponArg, "M1", i)
		table.insert(entry.M1, { Windup = r(a.Windup), Active = r(a.Active), Recovery = r(a.Recovery), Path = a.Path })
	end
	local c = WeaponClasses.BuildAttack(weaponArg, "Critical", 1)
	local def = weapon.Critical or CombatConfig.GetClass(weapon.Class).Critical
	entry.Critical = { Windup = r(c.Windup), Active = r(c.Active), Recovery = r(c.Recovery), Path = c.Path, Name = def.Name }
	out[id] = entry
end
return game:GetService("HttpService"):JSONEncode(out)
