-- Animation slots per weapon class (Light / Medium / Heavy), per-weapon overrides, plus shared ones.
--
--   Id:   an Animation asset ("rbxassetid://123"). When set (and UseIds is true) the real
--         animation plays and the procedural pose for that slot is skipped.
--   Pose: name of the procedural placeholder pose in src/client/Poses.luau, used while Id is empty.
--
-- The Ids below are basic Roblox-owned R15 animations (default Animate script and Knight pack),
-- checked as creator "Roblox", so they load in any game. They are stand-ins: replace them with
-- your own animations. Slots with no Id had no reasonable Roblox-owned animation.

local ROBLOX = {
	ToolHold = "rbxassetid://507768375", -- R15 toolnone
	ToolSlash = "rbxassetid://522635514", -- R15 sword slash
	ToolLunge = "rbxassetid://522638767", -- R15 sword lunge
	KnightFall = "rbxassetid://657600338", -- Knight pack fall, used as stagger
}

local Animations = {}

-- Set to false to see only the procedural poses (useful to compare timings).
Animations.UseIds = true

-- Per-weapon overrides, keyed by weapon id. Checked before the class slots. Only the slots a
-- weapon defines are overridden; everything else falls through to its class, then Shared.
-- Fists are the unarmed weapon (an empty "WeaponId" resolves to "Fists").
Animations.Weapons = {
	Fists = {
		Hold = { Id = "" },
		Block = { Id = "", Pose = "BlockFists" },
		M1 = {
			{ Id = "", Pose = "JabRight" },
			{ Id = "", Pose = "JabLeft" },
			{ Id = "", Pose = "JabRight" },
			{ Id = "", Pose = "HookLeft" },
		},
		Critical = { Id = "", Pose = "Uppercut" },
	},
}

Animations.Classes = {
	Light = {
		Hold = { Id = ROBLOX.ToolHold },
		Block = { Id = "", Pose = "BlockWeapon" },
		M1 = {
			{ Id = ROBLOX.ToolSlash, Pose = "SlashRight" },
			{ Id = ROBLOX.ToolSlash, Pose = "SlashLeft" },
			{ Id = ROBLOX.ToolSlash, Pose = "Stab" },
			{ Id = ROBLOX.ToolSlash, Pose = "SlashRight" },
		},
		Critical = { Id = ROBLOX.ToolLunge, Pose = "Stab" },
	},
	Medium = {
		Hold = { Id = ROBLOX.ToolHold },
		Block = { Id = "", Pose = "BlockWeapon" },
		M1 = {
			{ Id = ROBLOX.ToolSlash, Pose = "SlashRight" },
			{ Id = ROBLOX.ToolSlash, Pose = "SlashLeft" },
			{ Id = ROBLOX.ToolSlash, Pose = "SlashRight" },
			{ Id = ROBLOX.ToolSlash, Pose = "Overhead" },
		},
		Critical = { Id = ROBLOX.ToolLunge, Pose = "Thrust" },
	},
	Heavy = {
		Hold = { Id = ROBLOX.ToolHold },
		Block = { Id = "", Pose = "BlockWeapon" },
		M1 = {
			{ Id = ROBLOX.ToolSlash, Pose = "SlashRight" },
			{ Id = ROBLOX.ToolSlash, Pose = "SlashLeft" },
			{ Id = ROBLOX.ToolSlash, Pose = "Overhead" },
		},
		Critical = { Id = "", Pose = "Slam" },
	},
}

Animations.Shared = {
	Parry = { Id = "", Pose = "Parry" },
	Roll = { Id = "", Pose = "Roll" },
	Hitstun = { Id = "", Pose = "Hitstun" },
	Stagger = { Id = ROBLOX.KnightFall, Pose = "Stagger" },
	GuardBroken = { Id = "", Pose = "GuardBroken" },
}

-- action: "Hold", "Block", "M1", "Critical", or a Shared slot name.
-- Lookup order: Animations.Weapons[weaponId], then the class, then Shared. A nil / "" weaponId is Fists.
function Animations.Slot(className: string?, action: string, index: number?, weaponId: string?)
	local key = (weaponId and weaponId ~= "") and weaponId or "Fists"
	local weaponSet = Animations.Weapons[key]
	local classSet = Animations.Classes[className or "Light"] or Animations.Classes.Light
	if action == "M1" then
		local list = (weaponSet and weaponSet.M1) or classSet.M1
		return list[(((index or 1) - 1) % #list) + 1]
	end
	return (weaponSet and weaponSet[action]) or classSet[action] or Animations.Shared[action]
end

function Animations.IdOf(slot): string?
	if Animations.UseIds and slot and slot.Id and slot.Id ~= "" then
		return slot.Id
	end
	return nil
end

return Animations
