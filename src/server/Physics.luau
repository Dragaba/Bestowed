-- Short pushes (knockback, NPC rolls) with a temporary LinearVelocity.
-- Created on the server, the constraint also moves player characters: their owning
-- client simulates it.
local Debris = game:GetService("Debris")

local Physics = {}

-- velocity: studs/second. keepGravity: push horizontally only and let the character fall normally.
function Physics.Push(root: BasePart, velocity: Vector3, duration: number, keepGravity: boolean?)
	for _, name in { "CombatPush", "CombatPushVelocity" } do
		local old = root:FindFirstChild(name)
		if old then
			old:Destroy()
		end
	end

	local attachment = Instance.new("Attachment")
	attachment.Name = "CombatPush"
	attachment.Parent = root

	local lv = Instance.new("LinearVelocity")
	lv.Name = "CombatPushVelocity"
	lv.Attachment0 = attachment
	lv.RelativeTo = Enum.ActuatorRelativeTo.World
	lv.MaxForce = 1e6
	if keepGravity then
		lv.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane
		lv.PrimaryTangentAxis = Vector3.xAxis
		lv.SecondaryTangentAxis = Vector3.zAxis
		lv.PlaneVelocity = Vector2.new(velocity.X, velocity.Z)
	else
		lv.VelocityConstraintMode = Enum.VelocityConstraintMode.Vector
		lv.VectorVelocity = velocity
	end
	lv.Parent = root

	Debris:AddItem(attachment, duration)
	Debris:AddItem(lv, duration)
end

return Physics
