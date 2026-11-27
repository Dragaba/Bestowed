-- Procedural placeholder poses, used for every animation slot that has no real Id yet.
-- Angles are degrees {X, Y, Z} applied on top of each R15 joint's rest offset
-- (Motor6D.C0, or the parent attachment of an AnimationConstraint joint):
--   X+  lifts an arm forward/up (or tilts the torso/head forward for Waist/Neck)
--   Y+  turns toward the character's left
--   Z+  right arm swings out to the side / left arm swings in
-- Attack poses have Windup (reached at the end of the windup) and Strike (end of active frames).
-- Held poses (block, stun...) have Hold.
-- Weapon poses assume the tool hold already raises the right arm forward.

local Poses = {}

-- Fists
Poses.JabRight = {
	Windup = { RightShoulder = { 30, 0, 0 }, Waist = { 0, -20, 0 } },
	Strike = { RightShoulder = { 90, 0, 0 }, Waist = { 0, 25, 0 } },
}
Poses.JabLeft = {
	Windup = { LeftShoulder = { 30, 0, 0 }, Waist = { 0, 20, 0 } },
	Strike = { LeftShoulder = { 90, 0, 0 }, Waist = { 0, -25, 0 } },
}
Poses.HookLeft = {
	Windup = { LeftShoulder = { 70, 0, -50 }, Waist = { 0, 30, 0 } },
	Strike = { LeftShoulder = { 85, 0, 30 }, Waist = { 0, -35, 0 } },
}
Poses.Uppercut = {
	Windup = { RightShoulder = { -25, 0, 0 }, Waist = { -5, -25, 0 }, Neck = { 10, 0, 0 } },
	Strike = { RightShoulder = { 165, 0, 0 }, Waist = { -15, 20, 0 }, Neck = { -15, 0, 0 } },
}
Poses.BlockFists = {
	Hold = { RightShoulder = { 100, 35, 0 }, LeftShoulder = { 100, -35, 0 }, Waist = { 5, 0, 0 } },
}

-- Weapons
Poses.SlashRight = {
	Windup = { RightShoulder = { 50, -60, 0 }, Waist = { 0, -35, 0 } },
	Strike = { RightShoulder = { -30, 70, 0 }, Waist = { 0, 35, 0 } },
}
Poses.SlashLeft = {
	Windup = { RightShoulder = { 50, 60, 0 }, Waist = { 0, 30, 0 } },
	Strike = { RightShoulder = { -30, -70, 0 }, Waist = { 0, -35, 0 } },
}
Poses.Overhead = {
	Windup = { RightShoulder = { 80, 0, 0 }, LeftShoulder = { 150, 0, 0 }, Waist = { -15, 0, 0 } },
	Strike = { RightShoulder = { -70, 0, 0 }, LeftShoulder = { 40, 0, 0 }, Waist = { 25, 0, 0 } },
}
Poses.Slam = {
	Windup = { RightShoulder = { 95, 0, 0 }, LeftShoulder = { 170, 0, 0 }, Waist = { -25, 0, 0 }, Neck = { -10, 0, 0 } },
	Strike = { RightShoulder = { -80, 0, 0 }, LeftShoulder = { 50, 0, 0 }, Waist = { 35, 0, 0 }, Neck = { 15, 0, 0 } },
}
Poses.Stab = {
	Windup = { RightShoulder = { -35, -10, 0 }, Waist = { 0, -25, 0 } },
	Strike = { RightShoulder = { -60, 0, 0 }, Waist = { 5, 20, 0 } },
}
Poses.Thrust = {
	Windup = { RightShoulder = { -40, -25, 0 }, Waist = { 0, -45, 0 } },
	Strike = { RightShoulder = { -70, 0, 0 }, Waist = { 10, 25, 0 } },
}
Poses.BlockWeapon = {
	Hold = { RightShoulder = { 10, 45, 0 }, LeftShoulder = { 80, -20, 0 }, Waist = { 0, -10, 0 } },
}

-- Shared
Poses.Parry = {
	Hold = { RightShoulder = { 40, 50, 0 }, LeftShoulder = { 60, -30, 0 }, Waist = { 0, -15, 0 } },
}
Poses.Roll = {
	Hold = { Waist = { 45, 0, 0 }, Neck = { 25, 0, 0 }, RightShoulder = { 40, 0, 0 }, LeftShoulder = { 40, 0, 0 } },
}
Poses.Hitstun = {
	Hold = { Waist = { -15, 0, 8 }, Neck = { -20, 0, 0 } },
}
Poses.Stagger = {
	Hold = { Waist = { -25, 0, 0 }, Neck = { -25, 0, 0 }, RightShoulder = { -30, 0, 40 }, LeftShoulder = { -30, 0, -40 } },
}
Poses.GuardBroken = {
	Hold = { Waist = { 35, 0, 0 }, Neck = { 30, 0, 0 }, RightShoulder = { -15, 0, 0 }, LeftShoulder = { -15, 0, 0 } },
}

return Poses
