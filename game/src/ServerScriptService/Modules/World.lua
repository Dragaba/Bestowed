--[[
	World (server)
	Generates the test arena: floor + walls, spawn, a row of weapon stands
	(ProximityPrompt -> pick weapon) and training dummies.
	  Attacker dummies wind up and swing at the nearest player: practise parry / block / dodge.
	  Guard dummy always holds block: practise posture damage and guard breaks.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = require(ReplicatedStorage:WaitForChild("CombatShared"))
local Combat = require(script.Parent.Combat)
local Tools = require(script.Parent.Tools)
local D = Shared.Dummy

local World = {}

local function part(parent, name, size, cf, color, material)
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.Anchored = true
	p.Parent = parent
	return p
end

local function aliveRoot(plr: Player)
	local c = plr.Character
	local h = c and c:FindFirstChildOfClass("Humanoid")
	local r = c and c:FindFirstChild("HumanoidRootPart")
	if h and r and h.Health > 0 then
		return c, r
	end
end

local function nearestPlayer(pos: Vector3, maxDist: number)
	local best, bestRoot, bestDist
	for _, plr in ipairs(Players:GetPlayers()) do
		local c, r = aliveRoot(plr)
		if c then
			local d = (r.Position - pos).Magnitude
			if d < maxDist and (not bestDist or d < bestDist) then
				best, bestRoot, bestDist = c, r, d
			end
		end
	end
	return best, bestRoot
end

-- ------------------------------------------------------------------ dummy visuals

local function poseDummy(m: Model, targetPos: Vector3)
	local torso = m:FindFirstChild("Torso")
	if not torso then
		return
	end
	local flatTarget = Vector3.new(targetPos.X, torso.Position.Y, targetPos.Z)
	if (flatTarget - torso.Position).Magnitude > 0.1 then
		torso.CFrame = CFrame.lookAt(torso.Position, flatTarget)
	end
	local cf = torso.CFrame
	local offsets = {
		HumanoidRootPart = CFrame.new(0, -1, 0),
		Head = CFrame.new(0, 1.5, 0),
		["Left Arm"] = CFrame.new(-1.5, 0, 0),
		["Right Arm"] = CFrame.new(1.5, 0, 0),
		["Left Leg"] = CFrame.new(-0.5, -2, 0),
		["Right Leg"] = CFrame.new(0.5, -2, 0),
	}
	for name, offset in pairs(offsets) do
		local p = m:FindFirstChild(name)
		if p then
			p.CFrame = cf * offset
		end
	end
end

local function tweenPart(p, duration, target)
	local tw = TweenService:Create(p, TweenInfo.new(duration, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CFrame = target })
	tw:Play()
	tw.Completed:Wait()
end

local function dummyAttackAnimation(m: Model, targetPos: Vector3)
	local torso = m:FindFirstChild("Torso")
	local arm = m:FindFirstChild("Right Arm")
	if not torso or not arm then
		task.wait(0.32)
		return
	end
	poseDummy(m, targetPos)
	local shoulder = torso.CFrame * CFrame.new(1.5, 0.7, 0)
	local idle = shoulder * CFrame.new(0, -1, 0)
	local windup = shoulder * CFrame.Angles(math.rad(15), math.rad(-15), math.rad(-105)) * CFrame.new(0, -1, 0)
	local strike = shoulder * CFrame.Angles(math.rad(-95), math.rad(5), math.rad(40)) * CFrame.new(0, -1, 0)
	tweenPart(arm, 0.22, windup)
	tweenPart(arm, 0.10, strike)
	task.delay(0.12, function()
		if arm.Parent and torso.Parent then
			tweenPart(arm, 0.18, idle)
		end
	end)
end

local function guardPose(m: Model, on: boolean)
	local torso = m:FindFirstChild("Torso")
	if not torso then
		return
	end
	local cf = torso.CFrame
	local la, ra = m:FindFirstChild("Left Arm"), m:FindFirstChild("Right Arm")
	if on then
		if la then la.CFrame = cf * CFrame.new(-0.9, 0.6, -0.8) * CFrame.Angles(math.rad(80), 0, math.rad(-35)) end
		if ra then ra.CFrame = cf * CFrame.new(0.9, 0.6, -0.8) * CFrame.Angles(math.rad(80), 0, math.rad(35)) end
	else
		if la then la.CFrame = cf * CFrame.new(-1.5, 0, 0) end
		if ra then ra.CFrame = cf * CFrame.new(1.5, 0, 0) end
	end
end

local function bar(parent, y, color)
	local back = Instance.new("Frame")
	back.Size = UDim2.new(1, 0, 0, 8)
	back.Position = UDim2.new(0, 0, 0, y)
	back.BackgroundColor3 = Color3.fromRGB(20, 20, 24)
	back.BorderSizePixel = 0
	back.Parent = parent
	local fill = Instance.new("Frame")
	fill.Size = UDim2.fromScale(0, 1)
	fill.BackgroundColor3 = color
	fill.BorderSizePixel = 0
	fill.Parent = back
	return fill
end

local function dummyBillboard(m: Model, h: Humanoid, label: string)
	local head = m:FindFirstChild("Head")
	if not head then
		return
	end
	local gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromOffset(120, 44)
	gui.StudsOffset = Vector3.new(0, 2.4, 0)
	gui.AlwaysOnTop = true
	gui.MaxDistance = 60
	gui.Parent = head
	local text = Instance.new("TextLabel")
	text.Size = UDim2.new(1, 0, 0, 18)
	text.BackgroundTransparency = 1
	text.Text = label
	text.TextColor3 = Color3.new(1, 1, 1)
	text.TextStrokeTransparency = 0.4
	text.Font = Enum.Font.GothamBold
	text.TextSize = 14
	text.Parent = gui
	local hp = bar(gui, 22, Color3.fromRGB(220, 70, 70))
	local posture = bar(gui, 33, Color3.fromRGB(240, 200, 70))

	local function refresh()
		hp.Size = UDim2.fromScale(math.clamp(h.Health / h.MaxHealth, 0, 1), 1)
		local maxP = m:GetAttribute("MaxPosture") or 100
		posture.Size = UDim2.fromScale(math.clamp((m:GetAttribute("Posture") or 0) / maxP, 0, 1), 1)
		text.Text = (m:GetAttribute("Blocking") and (label .. "  [GUARD]")) or label
	end
	h.HealthChanged:Connect(refresh)
	m:GetAttributeChangedSignal("Posture"):Connect(refresh)
	m:GetAttributeChangedSignal("Blocking"):Connect(refresh)
	refresh()
end

-- ------------------------------------------------------------------ dummies

local function spawnDummy(pos: Vector3, index: number, kind: string)
	local label = kind == "Guard" and "Guard Dummy" or "Training Dummy"
	local m = Instance.new("Model")
	m.Name = label .. " " .. index
	local root = part(m, "HumanoidRootPart", Vector3.new(2, 2, 1), CFrame.new(pos), Color3.new(0.3, 0.3, 0.3))
	root.Transparency = 1
	local bodyColor = kind == "Guard" and Color3.fromRGB(70, 95, 130) or Color3.fromRGB(95, 95, 105)
	part(m, "Torso", Vector3.new(2, 2, 1), CFrame.new(pos + Vector3.new(0, 1, 0)), bodyColor)
	part(m, "Head", Vector3.new(2, 1, 1), CFrame.new(pos + Vector3.new(0, 2.5, 0)), Color3.fromRGB(175, 150, 125))
	part(m, "Left Arm", Vector3.new(1, 2, 1), CFrame.new(pos + Vector3.new(-1.5, 1, 0)), Color3.fromRGB(120, 120, 130))
	part(m, "Right Arm", Vector3.new(1, 2, 1), CFrame.new(pos + Vector3.new(1.5, 1, 0)), Color3.fromRGB(120, 120, 130))
	part(m, "Left Leg", Vector3.new(1, 2, 1), CFrame.new(pos + Vector3.new(-0.5, -1, 0)), Color3.fromRGB(70, 70, 78))
	part(m, "Right Leg", Vector3.new(1, 2, 1), CFrame.new(pos + Vector3.new(0.5, -1, 0)), Color3.fromRGB(70, 70, 78))
	local h = Instance.new("Humanoid")
	h.MaxHealth = D.MaxHealth
	h.Health = D.MaxHealth
	h.Parent = m
	m.PrimaryPart = root
	m.Parent = workspace

	local s = Combat.register(m, { IsDummy = true, WantsBlock = kind == "Guard" })
	dummyBillboard(m, h, label)

	h.Died:Connect(function()
		task.delay(3, function()
			if m.Parent then
				m:Destroy()
			end
			spawnDummy(pos, index, kind)
		end)
	end)

	task.spawn(function()
		local nextAttack = os.clock() + D.AttackEvery
		local wasGuarding = false
		while m.Parent and h.Health > 0 do
			task.wait(0.1)
			local stunned = Combat.isStunned(s)
			if kind == "Guard" then
				local guarding = s.Blocking and not stunned
				if not stunned then
					local _, targetRoot = nearestPlayer(root.Position, 30)
					if targetRoot then
						poseDummy(m, targetRoot.Position)
						wasGuarding = false -- poseDummy reset the arms
					end
				end
				if guarding ~= wasGuarding then
					guardPose(m, guarding)
					wasGuarding = guarding
				end
			elseif not stunned and os.clock() >= nextAttack then
				local target, targetRoot = nearestPlayer(root.Position, D.Aggro)
				if target then
					dummyAttackAnimation(m, targetRoot.Position)
					nextAttack = os.clock() + D.AttackEvery
					local inReach = targetRoot.Parent and (targetRoot.Position - root.Position).Magnitude < D.Reach
					if inReach and h.Health > 0 and not Combat.isStunned(s) then
						Combat.resolveHit(m, target, {
							Damage = D.Damage,
							Posture = D.Posture,
							HitStun = D.HitStun,
							Melee = true,
							From = root.Position,
							Position = targetRoot.Position,
						})
					end
				end
			end
		end
	end)
end

-- ------------------------------------------------------------------ weapon stands

local function weaponStands(parent: Instance, onPick: (Player, string) -> ())
	local count = #Shared.WeaponOrder
	local spacing = 8
	for i, name in ipairs(Shared.WeaponOrder) do
		local w = Shared.Weapons[name]
		local x = (i - (count + 1) / 2) * spacing
		local base = part(parent, name .. "Stand", Vector3.new(3, 3, 3), CFrame.new(x, 1.5, 50),
			Color3.fromRGB(60, 52, 45), Enum.Material.WoodPlanks)

		local display = Tools.display(name)
		display:PivotTo(CFrame.new(x, 4.6, 50))
		display.Parent = parent

		local prompt = Instance.new("ProximityPrompt")
		prompt.ActionText = "Take"
		prompt.ObjectText = string.format("%s  (%s · %d dmg · %d-hit)", name, w.Class, w.Damage, w.Combo)
		prompt.KeyboardKeyCode = Enum.KeyCode.E
		prompt.HoldDuration = 0
		prompt.MaxActivationDistance = 8
		prompt.RequiresLineOfSight = false
		prompt.Parent = base
		prompt.Triggered:Connect(function(plr)
			onPick(plr, name)
		end)
	end
end

-- ------------------------------------------------------------------ build

function World.build(onPickWeapon: (Player, string) -> ())
	if workspace:FindFirstChild("BestowedTestArena") then
		return
	end
	local a = Instance.new("Folder")
	a.Name = "BestowedTestArena"
	a.Parent = workspace

	local wall = Color3.fromRGB(28, 30, 35)
	part(a, "Floor", Vector3.new(120, 2, 140), CFrame.new(0, -1, 0), Color3.fromRGB(47, 50, 56), Enum.Material.Slate)
	part(a, "North", Vector3.new(120, 16, 2), CFrame.new(0, 7, -70), wall, Enum.Material.Slate)
	part(a, "South", Vector3.new(120, 16, 2), CFrame.new(0, 7, 70), wall, Enum.Material.Slate)
	part(a, "East", Vector3.new(2, 16, 140), CFrame.new(60, 7, 0), wall, Enum.Material.Slate)
	part(a, "West", Vector3.new(2, 16, 140), CFrame.new(-60, 7, 0), wall, Enum.Material.Slate)

	local sp = Instance.new("SpawnLocation")
	sp.Name = "TestSpawn"
	sp.Size = Vector3.new(8, 1, 8)
	sp.CFrame = CFrame.new(0, 0.5, 35)
	sp.Anchored = true
	sp.Neutral = true
	sp.Parent = a

	weaponStands(a, onPickWeapon)

	spawnDummy(Vector3.new(-16, 2, -12), 1, "Attacker")
	spawnDummy(Vector3.new(0, 2, -12), 2, "Guard")
	spawnDummy(Vector3.new(16, 2, -12), 3, "Attacker")
end

return World
