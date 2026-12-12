-- Every combat number lives here, so balancing never touches logic.
-- Times are in seconds, distances in studs, angles in degrees.
--
-- Attack paths (where the hitbox travels during the active frames):
--   { Type = "Sweep", From, To }    horizontal arc, yaw angle. Negative = character's right, positive = left.
--   { Type = "Vertical", From, To } vertical arc, pitch angle. Positive = up, negative = down.
--   { Type = "Thrust" }             straight forward along the facing direction.
-- Reach for weapons = Global.ArmReach + the weapon's blade (from WeaponData) + the attack's ReachBonus.
-- (Unarmed weapons such as Fists use their own fixed Reach instead of the blade.)
-- Knockback and Launch are distances in studs.
--
-- Classes (Light / Medium / Heavy) define what every weapon of a class shares: combo length, base
-- M1 timings, knockback, hitbox radius, M1 swing paths, block damage reduction and the class
-- critical attack. Per-weapon numbers (M1 damage, M1 posture damage, speed) live in WeaponData.Stats.
-- A weapon may override BlockReduction, Critical and M1Paths in WeaponData.

local CombatConfig = {}

CombatConfig.Global = {
	MaxHealth = 100,
	MaxPosture = 100,
	PostureRegenDelay = 1.5, -- no posture damage for this long, then it drains
	PostureRegenRate = 15, -- posture per second
	ComboResetTime = 0.9, -- M1 combo goes back to hit 1 after this long without swinging
	InputBuffer = 0.2, -- an M1 pressed this close to the end of the previous swing is queued
	Hitstun = 0.35,
	GuardBreakStun = 1.5,
	BlockConeDegrees = 140, -- block and parry only work against hits from inside this front cone
	ArmReach = 1.5, -- shoulder to hand (R6: 1.25 from the shoulder joint to the grip; a bit of slack)
	HitboxOriginHeight = 0.5, -- hitbox origin above the HumanoidRootPart center (R6 shoulder height)
	SampleSpacing = 0.8, -- distance between hitbox samples along the blade
	MaxSweepStepDegrees = 12, -- arcs are subdivided so fast swings can't skip a target
	KnockbackDuration = 0.15,
}

-- Walk speed per combat state. Run is the sprint speed (hold LeftShift or double-tap W), only
-- while Idle: attacking, blocking, parrying, rolling or being stunned stops the sprint.
-- Crouch (toggle with C) caps the speed in every state. Sprint or Space stands you up.
CombatConfig.Speeds = {
	Idle = 16,
	Run = 24,
	Crouch = 8,
	Attacking = 9,
	Blocking = 8,
	Parrying = 10,
	Rolling = 16,
	Stunned = 3,
	GuardBroken = 0,
}

CombatConfig.Parry = {
	Window = 0.2, -- tap F this long before a hit lands
	StaggeredWindow = 0.1, -- shorter window when you are staggered after being parried
	WhiffCooldown = 0.6, -- a parry that catches nothing locks parrying (not blocking) for this long
	AttackerStagger = 0.9, -- how long the parried attacker is staggered
	PostureRefund = 20, -- posture removed from the parrier on a successful parry
}

CombatConfig.Dodge = {
	Duration = 0.4,
	IFrameStart = 0.05,
	IFrameEnd = 0.3,
	Distance = 12,
	Cooldown = 1.2,
	CancelsM1Windup = true, -- Q during an M1 windup cancels it into a roll
}

CombatConfig.Classes = {
	Light = {
		BlockReduction = 0.65,
		M1 = {
			Length = 4,
			Windup = 0.15,
			Active = 0.1,
			Recovery = 0.12,
			FinalRecovery = 0.35,
			Knockback = 1.5,
			FinalKnockback = 7,
			Radius = 1.1,
			Paths = {
				{ Type = "Sweep", From = -60, To = 60 },
				{ Type = "Sweep", From = 60, To = -60 },
				{ Type = "Thrust" },
				{ Type = "Sweep", From = -70, To = 70 },
			},
		},
		Critical = {
			Name = "Quick Stab",
			Windup = 0.3,
			Active = 0.1,
			Recovery = 0.3,
			Damage = 14,
			PostureDamage = 15,
			Cooldown = 4,
			BreaksBlock = false,
			Knockback = 4,
			ReachBonus = 1,
			Radius = 1.0,
			Path = { Type = "Thrust" },
		},
	},

	Medium = {
		BlockReduction = 0.75,
		M1 = {
			Length = 4,
			Windup = 0.22,
			Active = 0.12,
			Recovery = 0.15,
			FinalRecovery = 0.45,
			Knockback = 2,
			FinalKnockback = 8,
			Radius = 1.3,
			-- Matches the Medium clips (WarriorCombo): diagonal cut, level backhand, overhand, front kick.
			Paths = {
				{ Type = "Sweep", From = -70, To = 70 },
				{ Type = "Sweep", From = 70, To = -70 },
				{ Type = "Vertical", From = 80, To = -20 },
				{ Type = "Thrust" },
			},
		},
		Critical = {
			Name = "Piercing Thrust", -- stays in place, reaches further
			Windup = 0.5,
			Active = 0.15,
			Recovery = 0.4,
			Damage = 16,
			PostureDamage = 45,
			Cooldown = 6,
			BreaksBlock = false,
			Knockback = 5,
			ReachBonus = 3.5,
			Radius = 1.1,
			Path = { Type = "Thrust" },
		},
	},

	Heavy = {
		BlockReduction = 0.85,
		M1 = {
			Length = 3,
			Windup = 0.38,
			Active = 0.15,
			Recovery = 0.22,
			FinalRecovery = 0.6,
			Knockback = 3,
			FinalKnockback = 10,
			Radius = 1.6,
			Paths = {
				{ Type = "Sweep", From = -80, To = 80 },
				{ Type = "Sweep", From = 80, To = -80 },
				{ Type = "Vertical", From = 85, To = -25 },
			},
		},
		Critical = {
			Name = "Slamdown",
			Windup = 0.9,
			Active = 0.15,
			Recovery = 0.6,
			Damage = 24,
			PostureDamage = 40,
			Cooldown = 8,
			BreaksBlock = true, -- guard break on a blocker (a parry still beats it)
			Knockback = 4,
			ReachBonus = 0,
			Radius = 2.0,
			Path = { Type = "Vertical", From = 85, To = -35 },
		},
	},
}

function CombatConfig.GetClass(className: string?)
	return CombatConfig.Classes[className or "Light"] or CombatConfig.Classes.Light
end

return CombatConfig
