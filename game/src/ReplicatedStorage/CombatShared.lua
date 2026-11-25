--[[
	CombatShared  (ModuleScript -> ReplicatedStorage.CombatShared)
	Tunables, weapon stats and move metadata shared by server + client.
]]

local Debris = game:GetService("Debris")

local Shared = {}

-- ---------------------------------------------------------------- core combat
Shared.Combat = {
	ParryWindow = 0.28, -- seconds after pressing F where a hit is a parry
	ParryCooldown = 0.9, -- can't get a new parry window until this passes (anti-spam)
	ParryStun = 1.4, -- how long the parried attacker is staggered
	BlockChip = 0.2, -- fraction of damage that gets through a block
	BlockAngle = 100, -- half-angle (deg) of your blocking cone
	MaxPosture = 100, -- posture bar; full = guard break
	PostureRegenDelay = 2.0,
	PostureRegen = 18, -- per second
	GuardBreakStun = 2.0,
	DodgeCooldown = 1.4,
	DodgeIFrames = 0.28,
	DodgeSpeed = 75,
	DodgeTime = 0.22,
	BaseWalkSpeed = 16,
	PlayerMaxHealth = 150,
	M1Reset = 1.3, -- combo resets if you wait longer than this
}

-- ---------------------------------------------------------------- weapons
Shared.Weapons = {
	Fists = {
		Class = "Fist", Damage = 5, Range = 6.5, Arc = 70, Windup = 0.10, Recovery = 0.20,
		Combo = 4, EndLag = 0.45, HitStun = 0.30, Posture = 8,
		Color = Color3.fromRGB(230, 200, 170),
	},
	Rapier = {
		Class = "Light", Damage = 6, Range = 8.5, Arc = 45, Windup = 0.09, Recovery = 0.22,
		Combo = 3, EndLag = 0.40, HitStun = 0.30, Posture = 8,
		Size = Vector3.new(0.25, 0.25, 4.6), Color = Color3.fromRGB(210, 210, 225),
	},
	Sword = {
		Class = "Medium", Damage = 9, Range = 8.5, Arc = 65, Windup = 0.15, Recovery = 0.30,
		Combo = 3, EndLag = 0.55, HitStun = 0.35, Posture = 12,
		Size = Vector3.new(0.35, 0.5, 5), Color = Color3.fromRGB(190, 195, 205),
	},
	Greatsword = {
		Class = "Heavy", Damage = 16, Range = 10.5, Arc = 80, Windup = 0.32, Recovery = 0.50,
		Combo = 2, EndLag = 0.85, HitStun = 0.50, Posture = 22,
		Size = Vector3.new(0.6, 0.9, 7), Color = Color3.fromRGB(150, 155, 170),
	},
	Dagger = {
		Class = "Light", Damage = 5, Range = 7, Arc = 50, Windup = 0.07, Recovery = 0.16,
		Combo = 4, EndLag = 0.35, HitStun = 0.25, Posture = 6,
		Size = Vector3.new(0.2, 0.35, 2.6), Color = Color3.fromRGB(200, 205, 215),
	},
}
Shared.WeaponOrder = { "Fists", "Dagger", "Rapier", "Sword", "Greatsword" }
Shared.DefaultWeapon = "Sword"

-- Knockback speed (studs/s) applied by the last hit of a combo.
Shared.FinisherKnockback = { Fist = 26, Light = 24, Medium = 32, Heavy = 48 }

-- ---------------------------------------------------------------- blessings
-- Generic elemental bolt every blessing tool uses until the individual Moves are built.
-- Fire/Water/Wind are deliberately identical here; only colour/VFX differs.
Shared.Blessing = { Damage = 18, Cooldown = 1.4, Range = 60, Posture = 10, HitStun = 0.3 }
Shared.ElementOrder = { "Fire", "Water", "Wind" }
Shared.ElementColors = {
	Fire = Color3.fromRGB(255, 105, 35),
	Water = Color3.fromRGB(60, 155, 255),
	Wind = Color3.fromRGB(175, 255, 220),
}

-- ---------------------------------------------------------------- training dummies
Shared.Dummy = { MaxHealth = 150, Damage = 10, Posture = 18, HitStun = 0.35, AttackEvery = 1.35, Reach = 10, Aggro = 9 }

-- ---------------------------------------------------------------- moves
-- Cooldown = seconds per level. Desc = text per level (shown nowhere critical, used for tooltips).
local function move(name, element, maxLevel, cooldown, desc)
	return { Name = name, Element = element, MaxLevel = maxLevel, Cooldown = cooldown, Desc = desc }
end

Shared.Moves = {
	-- FIRE ---------------------------------------------------------
	FireCall = move("Fire Call", "Fire", 3, { 4, 5, 7 }, {
		"Quick short swipe: low damage, hitstun + burn. Sparks fly to every torch/lamp nearby and light them.",
		"Wider, harder swipe. Still lights torches/lamps.",
		"Crouch, then a huge flaming sweep: burns and blinds ~1s. Lights torches/lamps.",
	}),
	FireInfusion = move("Fire Infusion", "Fire", 3, { 20, 14, 28 }, {
		"Infuse your fists/weapon: M1s deal bonus fire damage and burn (15s).",
		"Flame lunge forward with a fiery strike, then you are infused (12s).",
		"Fire Imbuing: ring of fire, then your whole body is engulfed: +damage, +speed, burning aura (20s).",
	}),
	FireGun = move("Fire Gun", "Fire", 3, { 2.5, 6, 12 }, {
		"Shoot a fire bolt from your palm.",
		"Hunting-rifle form: condense the fire on your weapon tip, then fire a fast piercing shot.",
		"Fire Bazooka: crouch, charge, fire a big rocket that explodes.",
	}),
	-- WATER --------------------------------------------------------
	WaterClone = move("Water Clone", "Water", 3, { 12, 14, 25 }, {
		"Summon a water clone with a shield (decoy).",
		"Clone has a chance to parry hits for you.",
		"Also summons a giant water guardian that slams enemies.",
	}),
	FishNet = move("Fish Net", "Water", 3, { 10, 10, 20 }, {
		"Throw a net that roots the target.",
		"Press again while netted to reel the victim in.",
		"Trap yourself and the victim in a duel ring for 8s.",
	}),
	BringUmbrella = move("Bring an Umbrella", "Water", 3, { 18, 20, 26 }, {
		"Drain water from an enemy and make it rain (heals allies, snuffs fire, slows enemies).",
		"After a few seconds the rain turns to snow (heavy slow).",
		"Snow piles up and gives allies a shield.",
	}),
	WaveAttack = move("Wave Attack", "Water", 3, { 8, 10, 16 }, {
		"Send a wave forward.",
		"Bigger wave.",
		"Tsunami: huge knockback and daze.",
	}),
	BubbleBath = move("Bubble Bath", "Water", 3, { 12, 14, 16 }, {
		"Throw a bubble: stunned/dazed enemies inside get trapped in the air, others are slowed.",
		"Allies inside the bubble gain a shield.",
		"Allies inside the bubble also heal.",
	}),
	RideTheWave = move("Ride the Wave", "Water", 3, { 8, 8, 9 }, {
		"Jump on a wave and ride it away.",
		"Longer ride that shoves enemies aside.",
		"Longest ride, splashes and dazes at the end.",
	}),
	HandOfPoseidon = move("Hand of Poseidon", "Water", 3, { 5, 6, 8 }, {
		"Slap enemies with water.",
		"Two-slap combo.",
		"Two slaps that end with an uppercut launcher.",
	}),
	WaterJavelin = move("Water Javelin", "Water", 3, { 5.5, 6, 8 }, {
		"Summon and throw a spear.",
		"Spear pierces through blocks (heavy chip damage).",
		"Spear is a block breaker (instant guard break).",
	}),
	WaterSplash = move("Water Splash", "Water", 2, { 7, 10 }, {
		"Throw water into eyes: blurs vision.",
		"After blinding, build an ice wall.",
	}),
	Together = move("Together", "Water", 4, { 10, 12, 14, 10 }, {
		"Mark the teammate closest to your cursor and pull them to you.",
		"Pull them to you and give them a speed buff.",
		"Swap places with them.",
		"Teleport to them.",
	}),
	-- WIND ---------------------------------------------------------
	WindDash = move("Wind Dash", "Wind", 3, { 4, 5, 8 }, {
		"Dash.",
		"Dash and daze enemies you pass through.",
		"Dash behind the nearest enemy and daze them (hits from behind ignore blocks).",
	}),
	WindDaggers = move("Wind Daggers", "Wind", 3, { 4, 7, 14 }, {
		"Throw three wind daggers.",
		"Daggers that miss fly back to you.",
		"Blade storm: rapid volley of returning daggers.",
	}),
	WindBoost = move("Wind Boost", "Wind", 3, { 14, 14, 16 }, {
		"Speed boost (slide/move) for 8s.  [best-guess from tiny notes]",
		"Speed + jump boost for 8s.  [best-guess]",
		"Updraft: launch skyward + speed boost.  [best-guess]",
	}),
}

Shared.Loadouts = {
	["Fire"] = { "FireCall", "FireInfusion", "FireGun" },
	["Water Combat"] = { "WaterClone", "FishNet", "WaveAttack", "HandOfPoseidon", "WaterJavelin", "WaterSplash" },
	["Water Support"] = { "WaterClone", "BringUmbrella", "BubbleBath", "RideTheWave", "Together", "WaterSplash" },
	["Wind"] = { "WindDash", "WindDaggers", "WindBoost" },
	["Mix"] = { "FireCall", "FireGun", "WaveAttack", "WaterJavelin", "WindDash", "WindDaggers", "RideTheWave", "FishNet", "BubbleBath" },
}
Shared.LoadoutOrder = { "Fire", "Water Combat", "Water Support", "Wind", "Mix" }

-- ---------------------------------------------------------------- helpers
-- Used by the server (dummies) and by the client (for the local player's own body,
-- because the client owns its character physics).
function Shared.applyPush(hrp, velocity, duration)
	if not hrp or not hrp.Parent then
		return
	end
	local att = Instance.new("Attachment")
	att.Name = "PushAtt"
	att.Parent = hrp

	local lv = Instance.new("LinearVelocity")
	lv.Attachment0 = att
	lv.RelativeTo = Enum.ActuatorRelativeTo.World
	lv.VelocityConstraintMode = Enum.VelocityConstraintMode.Vector
	lv.VectorVelocity = velocity
	lv.ForceLimitMode = Enum.ForceLimitMode.PerAxis
	local big = 1e7
	local vertical = math.abs(velocity.Y) > 0.1
	lv.MaxAxesForce = Vector3.new(big, vertical and big or 0, big)
	lv.Parent = hrp

	Debris:AddItem(lv, duration)
	Debris:AddItem(att, duration + 0.05)
end

return Shared
