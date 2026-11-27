-- What each weapon-giver NPC hands out. Taking one resets your character and
-- replaces your whole loadout with that list. Add more weapon ids to a list later
-- (for example "GildedRiftblade" in Greatsword) to give more than one weapon.

local Loadouts = {}

Loadouts.Default = "Fists"

Loadouts.List = {
	Fists = { Weapons = {} },
	Dagger = { Weapons = { "SilverScout" } },
	Sword = { Weapons = { "RecruitMedium" } },
	Greatsword = { Weapons = { "RecruitGreatsword" } },
}

-- The giver NPCs in the test place, left to right.
Loadouts.Givers = {
	{ Loadout = "Fists", Name = "Brawler", Prompt = "Take Fists" },
	{ Loadout = "Dagger", Name = "Scout", Prompt = "Take Dagger" },
	{ Loadout = "Sword", Name = "Swordsman", Prompt = "Take Sword" },
	{ Loadout = "Greatsword", Name = "Warden", Prompt = "Take Greatsword" },
}

return Loadouts
