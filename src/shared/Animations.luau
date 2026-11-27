-- Animation slots. Every slot is a clip name; clips are found by convention in
-- src/shared/AnimationClips/<Set>/<Clip>.luau (see ClipLibrary for the lookup chain).
--
-- Clip names:
--   attacks      M1_1 .. M1_4 (Heavy has 3), Critical
--   weapon       Hold (stance while the weapon is out), Equip (unsheathe), Unequip (sheathe), Block
--   locomotion   Idle, Walk, Run, Jump, Fall
--   shared       Parry, Roll, Hitstun, Stagger, GuardBroken
--
-- Fallback below is only used while no set in the chain has the clip: it names the procedural
-- placeholder pose (src/client/Poses.luau) for that slot, looked up along the same chain of set
-- names. A slot with no clip and no fallback pose simply doesn't animate.

local Animations = {}

function Animations.AttackClip(kind: string, index: number?): string
	if kind == "Critical" then
		return "Critical"
	end
	return "M1_" .. tostring(index or 1)
end

Animations.Fallback = {
	Fists = {
		Block = "BlockFists",
		M1_1 = "JabRight",
		M1_2 = "JabLeft",
		M1_3 = "JabRight",
		M1_4 = "HookLeft",
		Critical = "Uppercut",
	},
	Light = {
		Hold = "HoldWeapon",
		Block = "BlockWeapon",
		M1_1 = "SlashRight",
		M1_2 = "SlashLeft",
		M1_3 = "Stab",
		M1_4 = "SlashRight",
		Critical = "Stab",
	},
	Medium = {
		Hold = "HoldWeapon",
		Block = "BlockWeapon",
		M1_1 = "SlashRight",
		M1_2 = "SlashLeft",
		M1_3 = "SlashRight",
		M1_4 = "Overhead",
		Critical = "Thrust",
	},
	Heavy = {
		Hold = "HoldWeapon",
		Block = "BlockWeapon",
		M1_1 = "SlashRight",
		M1_2 = "SlashLeft",
		M1_3 = "Overhead",
		Critical = "Slam",
	},
	Shared = {
		Parry = "Parry",
		Roll = "Roll",
		Hitstun = "Hitstun",
		Stagger = "Stagger",
		GuardBroken = "GuardBroken",
	},
}

-- The fallback pose name for a clip along a chain of set names (nil if none).
function Animations.FallbackPose(chain: { string }, clipName: string): string?
	for _, setName in chain do
		local set = Animations.Fallback[setName]
		if set and set[clipName] then
			return set[clipName]
		end
	end
	return nil
end

return Animations
