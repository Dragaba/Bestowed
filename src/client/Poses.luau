-- Procedural placeholder poses for R6, used for any slot that no clip set provides yet
-- (see Animations.Fallback). AnimController turns them into simple clips.
--
-- Angles are degrees {X, Y, Z} applied as CFrame.Angles in TORSO space (X = character's right,
-- Y = up, Z = back), pivoting at each joint, and are converted to the joint's own frame:
--   Right/Left Shoulder:  X+ lifts the arm forward/up, Y+ turns it toward the character's left,
--                         Z+ swings it toward the character's right (right arm: out, left arm: across)
--   RootJoint / Neck:     X+ leans forward / looks down (X is negated for these two),
--                         Y+ turns left, Z+ tilts left
-- "RightGrip" (the wrist) is given directly in the grip frame (Z+ tips the blade down toward the
-- arm's line, see animation/AUTHORING.md).
-- Attack poses have Windup (reached at the end of the windup) and Strike (end of active frames);
-- held poses have Hold. Armed = true composes the right shoulder with Poses.ArmedBase (weapon
-- raised), which the weapon attack poses were designed on top of.

local Poses = {}

Poses.ArmedBase = { ["Right Shoulder"] = { 90, 0, 0 } }

-- Fists
Poses.JabRight = {
	Windup = { ["Right Shoulder"] = { 30, 0, 0 }, RootJoint = { 0, -20, 0 } },
	Strike = { ["Right Shoulder"] = { 90, 0, 0 }, RootJoint = { 0, 25, 0 } },
}
Poses.JabLeft = {
	Windup = { ["Left Shoulder"] = { 30, 0, 0 }, RootJoint = { 0, 20, 0 } },
	Strike = { ["Left Shoulder"] = { 90, 0, 0 }, RootJoint = { 0, -25, 0 } },
}
Poses.HookLeft = {
	Windup = { ["Left Shoulder"] = { 70, 0, -50 }, RootJoint = { 0, 30, 0 } },
	Strike = { ["Left Shoulder"] = { 85, 0, 30 }, RootJoint = { 0, -35, 0 } },
}
Poses.Uppercut = {
	Windup = { ["Right Shoulder"] = { -25, 0, 0 }, RootJoint = { -5, -25, 0 }, Neck = { 10, 0, 0 } },
	Strike = { ["Right Shoulder"] = { 165, 0, 0 }, RootJoint = { -15, 20, 0 }, Neck = { -15, 0, 0 } },
}
Poses.BlockFists = {
	Hold = { ["Right Shoulder"] = { 100, 35, 0 }, ["Left Shoulder"] = { 100, -35, 0 }, RootJoint = { 5, 0, 0 } },
}

-- Weapons
Poses.HoldWeapon = {
	Hold = { ["Right Shoulder"] = { 35, 0, 0 } },
}
Poses.SlashRight = {
	Armed = true,
	Windup = { ["Right Shoulder"] = { 50, -60, 0 }, RootJoint = { 0, -35, 0 } },
	Strike = { ["Right Shoulder"] = { -30, 70, 0 }, RootJoint = { 0, 35, 0 } },
}
Poses.SlashLeft = {
	Armed = true,
	Windup = { ["Right Shoulder"] = { 50, 60, 0 }, RootJoint = { 0, 30, 0 } },
	Strike = { ["Right Shoulder"] = { -30, -70, 0 }, RootJoint = { 0, -35, 0 } },
}
Poses.Overhead = {
	Armed = true,
	Windup = { ["Right Shoulder"] = { 80, 0, 0 }, ["Left Shoulder"] = { 150, 0, 0 }, RootJoint = { -15, 0, 0 } },
	Strike = { ["Right Shoulder"] = { -70, 0, 0 }, ["Left Shoulder"] = { 40, 0, 0 }, RootJoint = { 25, 0, 0 } },
}
Poses.Slam = {
	Armed = true,
	Windup = { ["Right Shoulder"] = { 95, 0, 0 }, ["Left Shoulder"] = { 170, 0, 0 }, RootJoint = { -25, 0, 0 }, Neck = { -10, 0, 0 } },
	Strike = { ["Right Shoulder"] = { -80, 0, 0 }, ["Left Shoulder"] = { 50, 0, 0 }, RootJoint = { 35, 0, 0 }, Neck = { 15, 0, 0 } },
}
Poses.Stab = {
	Armed = true,
	Windup = { ["Right Shoulder"] = { -35, -10, 0 }, RootJoint = { 0, -25, 0 }, RightGrip = { 0, 0, 60 } },
	Strike = { ["Right Shoulder"] = { -60, 0, 0 }, RootJoint = { 5, 20, 0 }, RightGrip = { 0, 0, 90 } },
}
Poses.Thrust = {
	Armed = true,
	Windup = { ["Right Shoulder"] = { -40, -25, 0 }, RootJoint = { 0, -45, 0 }, RightGrip = { 0, 0, 60 } },
	Strike = { ["Right Shoulder"] = { -70, 0, 0 }, RootJoint = { 10, 25, 0 }, RightGrip = { 0, 0, 90 } },
}
Poses.BlockWeapon = {
	Hold = { ["Right Shoulder"] = { 100, 45, 0 }, ["Left Shoulder"] = { 80, -20, 0 }, RootJoint = { 0, -10, 0 }, RightGrip = { 0, 0, -20 } },
}

-- Shared
Poses.Parry = {
	Hold = { ["Right Shoulder"] = { 130, 50, 0 }, ["Left Shoulder"] = { 60, -30, 0 }, RootJoint = { 0, -15, 0 } },
}
Poses.Roll = {
	Hold = { RootJoint = { 45, 0, 0 }, Neck = { 25, 0, 0 }, ["Right Shoulder"] = { 40, 0, 0 }, ["Left Shoulder"] = { 40, 0, 0 } },
}
Poses.Hitstun = {
	Hold = { RootJoint = { -15, 0, 8 }, Neck = { -20, 0, 0 } },
}
Poses.Stagger = {
	Hold = { RootJoint = { -25, 0, 0 }, Neck = { -25, 0, 0 }, ["Right Shoulder"] = { -30, 0, 40 }, ["Left Shoulder"] = { -30, 0, -40 } },
}
Poses.GuardBroken = {
	Hold = { RootJoint = { 35, 0, 0 }, Neck = { 30, 0, 0 }, ["Right Shoulder"] = { -15, 0, 0 }, ["Left Shoulder"] = { -15, 0, 0 } },
}

return Poses
