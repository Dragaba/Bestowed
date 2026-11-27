-- The combat state machine's states and which inputs each one allows.
-- Shared so the client can predict what the server will accept.
local CombatConfig = require(script.Parent.CombatConfig)

local CombatStates = {}

CombatStates.States = {
	Idle = "Idle",
	Attacking = "Attacking", -- phases: Windup, Active, Recovery
	Blocking = "Blocking",
	Parrying = "Parrying",
	Rolling = "Rolling",
	Stunned = "Stunned", -- StunReason: "Hit" (hitstun) or "Parried" (stagger)
	GuardBroken = "GuardBroken",
}
local S = CombatStates.States

export type Context = {
	StunReason: string?,
	Phase: string?,
	AttackKind: string?,
}

-- action: "M1", "Critical", "Block" (pressing F), "Dodge"
function CombatStates.Can(state: string, action: string, ctx: Context?): boolean
	ctx = ctx or {}
	if action == "M1" or action == "Critical" then
		return state == S.Idle or state == S.Blocking
	elseif action == "Block" then
		-- Pressing F starts a parry window. A staggered (parried) fighter may still try a shorter parry.
		return state == S.Idle or (state == S.Stunned and ctx.StunReason == "Parried")
	elseif action == "Dodge" then
		if state == S.Idle or state == S.Blocking then
			return true
		end
		return state == S.Attacking
			and ctx.Phase == "Windup"
			and ctx.AttackKind == "M1"
			and CombatConfig.Dodge.CancelsM1Windup
	end
	return false
end

return CombatStates
