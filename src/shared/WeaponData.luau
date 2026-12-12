-- Every weapon as data. Adding a weapon = adding a row here (and to a loadout in Loadouts).
--
-- Class:      Light / Medium / Heavy. The class gives combo length, base timings, knockback, hitbox
--             radius, M1 swing paths, block reduction, the class critical attack (see CombatConfig)
--             and every animation: all weapons of a class share the class clip set
--             (src/shared/AnimationClips/<Class>). A weapon only gets its own clips if a folder named
--             after its id is added there.
-- Stats:      this weapon's own numbers: Damage and PostureDamage of its M1, and WindupScale, a multiplier
--             on the class M1 windup only (< 1 shorter, > 1 longer). The swing and the recovery always
--             run at the class speed. Critical attacks use the class definition as-is, so they are not
--             scaled by Stats.
-- Rarity:     display tag. "Legendary" weapons also carry a Legendary table (empty slot for later).
-- Model:      file name in Sword_Collection_10_Optimized (FBX/GLB/Blender).
-- MeshId:     "rbxassetid://..." once the mesh is imported. While empty, a placeholder blade Part is used.
-- Size:       mesh size in studs, Roblox axes (X = guard width, Y = length pommel->tip, Z = thickness).
-- GripCenter: distance from the pommel end to the middle of the grip (from manifest.json).
--
-- Optional per-weapon overrides (any weapon may set them; otherwise the class value is used):
--   BlockReduction  damage reduction while blocking
--   Critical        a full critical attack table, same shape as CombatConfig.Classes.X.Critical
--   M1Paths         list of M1 swing paths, same shape as CombatConfig.Classes.X.M1.Paths
--   Reach           fixed reach in studs (instead of arm + blade length)
-- Unarmed = true marks a weapon with no Tool and no mesh (Fists). It is not in WeaponData.Order
-- and is what a fighter uses with nothing equipped.

local WeaponData = {}

-- One shared texture atlas for all ten swords. Fill these in after importing textures/.
WeaponData.SharedTextures = {
	ColorMap = "rbxassetid://125801126044394", -- Swords_BaseColor_1024.png
	MetalnessMap = "rbxassetid://81097737943231", -- Swords_Metalness_512.png
	RoughnessMap = "rbxassetid://72833707158307", -- Swords_Roughness_512.png
}

local LIGHT_STEEL = Color3.fromRGB(205, 210, 220)
local MEDIUM_STEEL = Color3.fromRGB(165, 170, 175)
local DARK_STEEL = Color3.fromRGB(70, 78, 90)

WeaponData.Weapons = {
	-- Unarmed: used when nothing is equipped. Never built as a Tool and not in Order.
	Fists = {
		Name = "Fists",
		Class = "Light",
		Rarity = "Common",
		Unarmed = true,
		Stats = { Damage = 4, PostureDamage = 6, WindupScale = 0.85 },
		Reach = 3.5,
		BlockReduction = 0.5, -- fists block worse than daggers
		M1Paths = {
			{ Type = "Thrust" },
			{ Type = "Thrust" },
			{ Type = "Thrust" },
			{ Type = "Sweep", From = 50, To = -40 },
		},
		Critical = {
			Name = "Uppercut",
			Windup = 0.35,
			Active = 0.12,
			Recovery = 0.35,
			Damage = 10,
			PostureDamage = 15,
			Cooldown = 4,
			BreaksBlock = false,
			Knockback = 3,
			Launch = 6,
			ReachBonus = 0.5,
			Radius = 1.4,
			Path = { Type = "Vertical", From = -30, To = 70 },
		},
	},
	SilverScout = {
		Name = "Silver Scout",
		Class = "Light",
		Rarity = "Common",
		Model = "01_Silver_Scout",
		MeshId = "rbxassetid://134783263308551",
		Size = Vector3.new(1.0367, 3.42, 0.212),
		GripCenter = 0.58,
		Stats = { Damage = 6, PostureDamage = 8, WindupScale = 1.0 },
		PlaceholderColor = LIGHT_STEEL,
	},
	Needle = {
		Name = "Needle",
		Class = "Light",
		Rarity = "Common",
		Model = "02_Needle",
		MeshId = "rbxassetid://131721908992041",
		Size = Vector3.new(0.7964, 3.41, 0.1952),
		GripCenter = 0.58,
		Stats = { Damage = 5, PostureDamage = 6, WindupScale = 0.9 },
		PlaceholderColor = LIGHT_STEEL,
	},
	Swiftsilver = {
		Name = "Swiftsilver",
		Class = "Light",
		Rarity = "Common",
		Model = "03_Swiftsilver",
		MeshId = "rbxassetid://125203547547883",
		Size = Vector3.new(0.8691, 3.4509, 0.1952),
		GripCenter = 0.5702,
		Stats = { Damage = 7, PostureDamage = 9, WindupScale = 1.05 },
		PlaceholderColor = LIGHT_STEEL,
	},
	RecruitMedium = {
		Name = "Recruit Sword",
		Class = "Medium",
		Rarity = "Common",
		Model = "04_Recruit_Medium",
		MeshId = "rbxassetid://134482414881974",
		Size = Vector3.new(0.7971, 4.88, 0.1669),
		GripCenter = 0.73,
		Stats = { Damage = 9, PostureDamage = 12, WindupScale = 1.0 },
		PlaceholderColor = MEDIUM_STEEL,
	},
	WatchmanMedium = {
		Name = "Watchman Sword",
		Class = "Medium",
		Rarity = "Common",
		Model = "05_Watchman_Medium",
		MeshId = "rbxassetid://120464701512962",
		Size = Vector3.new(0.7982, 4.85, 0.2492),
		GripCenter = 0.72,
		Stats = { Damage = 8, PostureDamage = 15, WindupScale = 1.05 },
		PlaceholderColor = MEDIUM_STEEL,
	},
	WayfarerMedium = {
		Name = "Wayfarer Sword",
		Class = "Medium",
		Rarity = "Common",
		Model = "06_Wayfarer_Medium",
		MeshId = "rbxassetid://121932524418016",
		Size = Vector3.new(0.7971, 4.8154, 0.1669),
		GripCenter = 0.7167,
		Stats = { Damage = 10, PostureDamage = 11, WindupScale = 1.0 },
		PlaceholderColor = MEDIUM_STEEL,
	},
	RecruitGreatsword = {
		Name = "Recruit Greatsword",
		Class = "Heavy",
		Rarity = "Common",
		Model = "07_Recruit_Greatsword",
		MeshId = "rbxassetid://100649125876924",
		Size = Vector3.new(1.6666, 6.8, 0.4044),
		GripCenter = 1.1516,
		Stats = { Damage = 15, PostureDamage = 20, WindupScale = 1.0 },
		PlaceholderColor = DARK_STEEL,
	},
	WatchmanGreatsword = {
		Name = "Watchman Greatsword",
		Class = "Heavy",
		Rarity = "Common",
		Model = "08_Watchman_Greatsword",
		MeshId = "rbxassetid://103752127711879",
		Size = Vector3.new(1.695, 6.8, 0.6127),
		GripCenter = 1.0927,
		Stats = { Damage = 14, PostureDamage = 24, WindupScale = 1.05 },
		PlaceholderColor = DARK_STEEL,
	},
	WayfarerGreatsword = {
		Name = "Wayfarer Greatsword",
		Class = "Heavy",
		Rarity = "Common",
		Model = "09_Wayfarer_Greatsword",
		MeshId = "rbxassetid://96869963830881",
		Size = Vector3.new(1.6885, 6.7982, 0.4097),
		GripCenter = 1.1469,
		Stats = { Damage = 16, PostureDamage = 18, WindupScale = 1.0 },
		PlaceholderColor = DARK_STEEL,
	},
	GildedRiftblade = {
		Name = "Gilded Riftblade",
		Class = "Heavy",
		Rarity = "Legendary",
		Model = "10_Gilded_Riftblade",
		MeshId = "rbxassetid://94494614477869",
		Size = Vector3.new(2.333, 7.3632, 0.37),
		GripCenter = 1.65,
		Stats = { Damage = 17, PostureDamage = 22, WindupScale = 1.0 },
		PlaceholderColor = Color3.fromRGB(230, 190, 90),
		-- Slot for the legendary effect or stat bonus. Nothing reads these yet.
		Legendary = {
			Effect = nil,
			StatBonus = nil,
		},
	},
}

-- Hotbar / listing order.
WeaponData.Order = {
	"SilverScout",
	"Needle",
	"Swiftsilver",
	"RecruitMedium",
	"WatchmanMedium",
	"WayfarerMedium",
	"RecruitGreatsword",
	"WatchmanGreatsword",
	"WayfarerGreatsword",
	"GildedRiftblade",
}

function WeaponData.Get(id: string?)
	if not id or id == "" then
		return nil
	end
	return WeaponData.Weapons[id]
end

-- The weapon entry for an id, falling back to Fists for nil / "" / unknown ids.
function WeaponData.Resolve(id: string?)
	return WeaponData.Get(id) or WeaponData.Weapons.Fists
end

-- Distances measured from the hand (grip center) along the blade.
function WeaponData.TipDistance(weapon): number
	return weapon.Size.Y - weapon.GripCenter
end

function WeaponData.GuardDistance(weapon): number
	return weapon.GripCenter -- the guard sits about one grip-half above the grip center
end

return WeaponData
