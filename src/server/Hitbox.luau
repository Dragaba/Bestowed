-- Hit detection with spatial queries along the blade (or fist) during the active frames.
-- No .Touched. The server simulates the swing path from the attack data
-- (CombatConfig paths + blade length from WeaponData), so it does not depend on
-- animations replicating.
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CombatConfig = require(ReplicatedStorage:WaitForChild("Shared").CombatConfig)
local G = CombatConfig.Global

local Hitbox = {}

-- Set to true to draw the hitbox samples in the world (debugging).
Hitbox.Debug = false

local function drawDebug(pos: Vector3, radius: number)
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball
	p.Size = Vector3.one * radius * 2
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Material = Enum.Material.ForceField
	p.Color = Color3.fromRGB(255, 60, 60)
	p.Position = pos
	p.Parent = workspace
	game:GetService("Debris"):AddItem(p, 0.25)
end

local function directionAt(root: BasePart, path, t: number): Vector3
	local cf = root.CFrame
	if path.Type == "Sweep" then
		local angle = math.rad(path.From + (path.To - path.From) * t)
		return (cf * CFrame.Angles(0, angle, 0)).LookVector
	elseif path.Type == "Vertical" then
		local angle = math.rad(path.From + (path.To - path.From) * t)
		return (cf * CFrame.Angles(angle, 0, 0)).LookVector
	end
	return cf.LookVector
end

-- Runs the active frames of `attack`. Yields for attack.Active seconds.
--   getFighter(model) -> Fighter?   (who can be hit)
--   onHit(victimFighter, position) -> result string; "Parried" ends the sweep.
-- Stops early if the attacker's token changes (stunned, unequipped, ...).
function Hitbox.Sweep(attacker, attack, token: number, getFighter, onHit)
	local root: BasePart = attacker.Root
	local alreadyHit = {}
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { attacker.Model }

	local stopped = false

	local function sample(dir: Vector3)
		local origin = root.Position + root.CFrame.UpVector * G.HitboxOriginHeight
		local d = attack.BladeStart
		while true do
			local pos = origin + dir * d
			if Hitbox.Debug then
				drawDebug(pos, attack.Radius)
			end
			for _, part in workspace:GetPartBoundsInRadius(pos, attack.Radius, params) do
				local model = part:FindFirstAncestorOfClass("Model")
				local victim = model and getFighter(model)
				if victim and victim ~= attacker and not alreadyHit[model] and not victim.Dead then
					alreadyHit[model] = true
					if onHit(victim, pos) == "Parried" then
						stopped = true
						return
					end
					if attacker.Token ~= token then
						stopped = true
						return
					end
				end
			end
			if d >= attack.Reach then
				break
			end
			d = math.min(d + G.SampleSpacing, attack.Reach)
		end
	end

	local path = attack.Path
	local arc = 0
	if path.Type == "Sweep" or path.Type == "Vertical" then
		arc = math.abs(path.To - path.From)
	end

	local start = os.clock()
	local lastT = 0
	sample(directionAt(root, path, 0))
	while not stopped do
		RunService.Heartbeat:Wait()
		if attacker.Token ~= token or attacker.Dead then
			return
		end
		local t = math.clamp((os.clock() - start) / math.max(attack.Active, 1e-3), 0, 1)
		local steps = math.max(1, math.ceil(arc * (t - lastT) / G.MaxSweepStepDegrees))
		for i = 1, steps do
			sample(directionAt(root, path, lastT + (t - lastT) * i / steps))
			if stopped then
				return
			end
		end
		lastT = t
		if t >= 1 then
			break
		end
	end
end

return Hitbox
