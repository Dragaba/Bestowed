--[[
	BestowedClient
	Input (click / F / Q), procedural combat poses (from v04, extended with combo swings
	and stagger), dodge + knockback pushes on our own character, impact VFX and the HUD.
	The server decides every outcome; the client only animates what it is told.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")

local Shared = require(ReplicatedStorage:WaitForChild("CombatShared"))

local player = Players.LocalPlayer
local mouse = player:GetMouse()
local remotes = ReplicatedStorage:WaitForChild("BestowedRemotes")
local UseTool = remotes:WaitForChild("UseTool")
local CombatRemote = remotes:WaitForChild("Combat")
local FX = remotes:WaitForChild("FX")

local colors = Shared.ElementColors

local function rad(x, y, z)
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

local function aim(): Vector3
	local c = player.Character
	local h = c and c:FindFirstChild("Head")
	if not h then
		return workspace.CurrentCamera.CFrame.LookVector
	end
	local d = mouse.Hit.Position - h.Position
	return d.Magnitude > 0.1 and d.Unit or workspace.CurrentCamera.CFrame.LookVector
end

-- ======================================================================
-- PROCEDURAL COMBAT ANIMATOR
-- Writes Motor6D.Transform every render frame while an action is active, so the
-- pose shows even while Roblox's default Animate script runs. Works on R6 and R15.
-- ======================================================================

local JOINTS = { "Core", "RightShoulder", "LeftShoulder", "RightHip", "LeftHip" }

local IDLE = {}
local REST = "REST" -- keyframe placeholder: BLOCK while F is held, otherwise IDLE

local BLOCK = {
	Core = rad(-8, 0, 0),
	RightShoulder = rad(-72, -12, 58),
	LeftShoulder = rad(-66, 12, -58),
	RightHip = rad(9, 0, 0),
	LeftHip = rad(9, 0, 0),
}
local PARRY_WINDUP = {
	Core = rad(-10, -22, 0),
	RightShoulder = rad(-115, 15, 95),
	LeftShoulder = rad(-48, 12, -45),
	RightHip = rad(8, 12, 0),
	LeftHip = rad(8, 12, 0),
}
local PARRY_STRIKE = {
	Core = rad(-6, 32, -4),
	RightShoulder = rad(-40, -65, -95),
	LeftShoulder = rad(-85, 20, -25),
	RightHip = rad(4, -18, 0),
	LeftHip = rad(4, -18, 0),
}
local DODGE_CROUCH = {
	Core = CFrame.new(0, -0.28, 0) * rad(-32, 0, 0),
	RightShoulder = rad(28, 0, 32),
	LeftShoulder = rad(28, 0, -32),
	RightHip = rad(42, 0, 8),
	LeftHip = rad(42, 0, -8),
}
local DODGE_DASH = {
	Core = CFrame.new(0, -0.42, 0.12) * rad(-58, 0, 0),
	RightShoulder = rad(72, 0, 24),
	LeftShoulder = rad(72, 0, -24),
	RightHip = rad(58, 0, 12),
	LeftHip = rad(58, 0, -12),
}
local STAGGER = {
	Core = rad(16, 0, 6),
	RightShoulder = rad(-25, 0, 55),
	LeftShoulder = rad(-25, 0, -55),
	RightHip = rad(-10, 0, 6),
	LeftHip = rad(-10, 0, -6),
}

-- One { windup, strike } pair per combo step; steps past the list wrap around.
local SWINGS = {
	{ -- 1: forehand, right to left
		PARRY_WINDUP,
		PARRY_STRIKE,
	},
	{ -- 2: backhand, left to right
		{ Core = rad(-6, 28, 0), RightShoulder = rad(-60, -60, -90), LeftShoulder = rad(-30, 0, -20) },
		{ Core = rad(-6, -30, 0), RightShoulder = rad(-80, 40, 80), LeftShoulder = rad(-20, 0, -30) },
	},
	{ -- 3: overhead chop
		{ Core = rad(6, 0, 0), RightShoulder = rad(-160, 0, 10), LeftShoulder = rad(-150, 0, -10) },
		{ Core = rad(-20, 0, 0), RightShoulder = rad(-55, 0, 0), LeftShoulder = rad(-50, 0, 0), RightHip = rad(14, 0, 0), LeftHip = rad(-8, 0, 0) },
	},
	{ -- 4: thrust
		{ Core = rad(-4, -20, 0), RightShoulder = rad(-45, 0, 25), LeftShoulder = rad(-40, 0, -30) },
		{ Core = rad(-14, 15, 0), RightShoulder = rad(-95, 0, 0), LeftShoulder = rad(-20, 0, -40), RightHip = rad(10, 0, 0) },
	},
}

local blocking = false
local action = nil -- { keys = {{t, pose}...}, started, duration }
local controlledMotors = {}
local motorCache = {}

local function findMotor(label: string)
	local c = player.Character
	if not c then
		return nil
	end
	local cached = motorCache[label]
	if cached and cached.Parent and cached:IsDescendantOf(c) then
		return cached
	end
	local candidates = label == "Core" and { "waist", "rootjoint", "root" } or { string.lower(label) }
	for _, wanted in ipairs(candidates) do
		for _, obj in ipairs(c:GetDescendants()) do
			if obj:IsA("Motor6D") and string.lower(obj.Name):gsub(" ", "") == wanted then
				motorCache[label] = obj
				return obj
			end
		end
	end
	return nil
end

local function blendPose(a, b, t: number)
	t = math.clamp(t, 0, 1)
	local out = {}
	for _, name in ipairs(JOINTS) do
		out[name] = (a[name] or CFrame.identity):Lerp(b[name] or CFrame.identity, t)
	end
	return out
end

-- Guard pose follows the server: F held AND the server says we're blocking
-- (so a stun or guard break drops the arms even while F is still down).
local function guardUp(): boolean
	local c = player.Character
	return blocking and c ~= nil and c:GetAttribute("Blocking") == true
end

local function rest()
	return guardUp() and BLOCK or IDLE
end

local function play(keys, duration: number)
	action = { keys = keys, started = os.clock(), duration = math.max(duration, 0.05) }
end

local function currentPose()
	if not action then
		return guardUp() and BLOCK or nil
	end
	local p = (os.clock() - action.started) / action.duration
	if p >= 1 then
		action = nil
		return guardUp() and BLOCK or nil
	end
	local keys = action.keys
	for i = 2, #keys do
		local k0, k1 = keys[i - 1], keys[i]
		if p <= k1[1] then
			local a = k0[2] == REST and rest() or k0[2]
			local b = k1[2] == REST and rest() or k1[2]
			local span = k1[1] - k0[1]
			return blendPose(a, b, span > 0 and (p - k0[1]) / span or 1)
		end
	end
	return nil
end

local function applyPose(pose)
	local nowControlled = {}
	if pose then
		for name, cf in pairs(pose) do
			local m = findMotor(name)
			if m then
				m.Transform = cf
				nowControlled[m] = true
			end
		end
	end
	for m in pairs(controlledMotors) do
		if not nowControlled[m] and m.Parent then
			m.Transform = CFrame.identity
		end
	end
	controlledMotors = nowControlled
end

RunService:BindToRenderStep("BestowedCombatPose", Enum.RenderPriority.Character.Value + 20, function()
	applyPose(currentPose())
end)

local function fovKick(amount: number, outTime: number, hold: number, backTime: number)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local original = 70 -- Roblox default; reading it live drifts when kicks overlap
	TweenService:Create(camera, TweenInfo.new(outTime), { FieldOfView = original + amount }):Play()
	task.delay(hold, function()
		TweenService:Create(camera, TweenInfo.new(backTime), { FieldOfView = original }):Play()
	end)
end

local function parryAnim()
	play({ { 0, BLOCK }, { 0.22, PARRY_WINDUP }, { 0.52, PARRY_STRIKE }, { 1, REST } }, 0.42)
	fovKick(7, 0.07, 0.08, 0.16)
end

local function dodgeAnim()
	play({ { 0, IDLE }, { 0.18, DODGE_CROUCH }, { 0.64, DODGE_DASH }, { 1, REST } }, 0.52)
	fovKick(10, 0.09, 0.17, 0.22)
end

local function staggerAnim(duration: number)
	play({ { 0, IDLE }, { 0.12, STAGGER }, { 0.85, STAGGER }, { 1, REST } }, duration)
end

local function swingAnim(weaponName: string, combo: number, final: boolean)
	local w = Shared.Weapons[weaponName]
	if not w then
		return
	end
	local pair = SWINGS[((combo - 1) % #SWINGS) + 1]
	local total = w.Windup + w.Recovery
	local windupEnd = w.Windup / total
	local strikeEnd = windupEnd + (1 - windupEnd) * 0.35
	play({ { 0, REST }, { windupEnd, pair[1] }, { strikeEnd, pair[2] }, { 1, REST } }, total)
	if final then
		task.delay(w.Windup, function()
			fovKick(w.Class == "Heavy" and 6 or 3, 0.05, 0.06, 0.15)
		end)
	end
end

-- ======================================================================
-- VFX
-- ======================================================================

local function ball(pos: Vector3, col: Color3, size: number, life: number)
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball
	p.Size = Vector3.new(size, size, size)
	p.Position = pos
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Material = Enum.Material.Neon
	p.Color = col
	p.Parent = workspace
	Debris:AddItem(p, life)
end

local function beam(a: Vector3, b: Vector3, col: Color3)
	local d = (b - a).Magnitude
	if d < 0.1 then
		return
	end
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Material = Enum.Material.Neon
	p.Color = col
	p.Size = Vector3.new(0.55, 0.55, d)
	p.CFrame = CFrame.lookAt(a:Lerp(b, 0.5), b)
	p.Parent = workspace
	Debris:AddItem(p, 0.13)
	ball(b, col, 1.5, 0.18)
end

local function castAnim(tool: Tool)
	local c = player.Character
	local hand = c and (c:FindFirstChild("RightHand") or c:FindFirstChild("Right Arm"))
	if hand then
		ball(hand.Position, colors[tool:GetAttribute("BlessingElement")] or Color3.new(1, 1, 1), 0.8, 0.18)
	end
end

local function push(velocity: Vector3, duration: number)
	local c = player.Character
	local hrp = c and c:FindFirstChild("HumanoidRootPart")
	if hrp then
		Shared.applyPush(hrp, velocity, duration)
	end
end

-- ======================================================================
-- HUD: health, posture, weapon, controls
-- ======================================================================

local gui = Instance.new("ScreenGui")
gui.Name = "BestowedHUD"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = false
gui.Parent = player:WaitForChild("PlayerGui")

local panel = Instance.new("Frame")
panel.AnchorPoint = Vector2.new(0.5, 1)
panel.Position = UDim2.new(0.5, 0, 1, -78)
panel.Size = UDim2.fromOffset(320, 40)
panel.BackgroundTransparency = 1
panel.Parent = gui

local function hudBar(y: number, color: Color3, height: number)
	local back = Instance.new("Frame")
	back.Position = UDim2.fromOffset(0, y)
	back.Size = UDim2.new(1, 0, 0, height)
	back.BackgroundColor3 = Color3.fromRGB(18, 18, 22)
	back.BackgroundTransparency = 0.2
	back.BorderSizePixel = 0
	back.Parent = panel
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 3)
	corner.Parent = back
	local fill = Instance.new("Frame")
	fill.Size = UDim2.fromScale(1, 1)
	fill.BackgroundColor3 = color
	fill.BorderSizePixel = 0
	fill.Parent = back
	local c2 = corner:Clone()
	c2.Parent = fill
	return fill, back
end

local hpFill = hudBar(0, Color3.fromRGB(215, 65, 65), 12)
local postureFill = hudBar(16, Color3.fromRGB(240, 200, 70), 7)

local status = Instance.new("TextLabel")
status.Position = UDim2.fromOffset(0, 26)
status.Size = UDim2.new(1, 0, 0, 16)
status.BackgroundTransparency = 1
status.Font = Enum.Font.GothamBold
status.TextSize = 13
status.TextColor3 = Color3.new(1, 1, 1)
status.TextStrokeTransparency = 0.5
status.Text = ""
status.Parent = panel

local hint = Instance.new("TextLabel")
hint.Position = UDim2.fromOffset(12, 12)
hint.Size = UDim2.fromOffset(420, 70)
hint.BackgroundTransparency = 1
hint.Font = Enum.Font.Gotham
hint.TextSize = 13
hint.TextXAlignment = Enum.TextXAlignment.Left
hint.TextYAlignment = Enum.TextYAlignment.Top
hint.TextColor3 = Color3.fromRGB(230, 230, 235)
hint.TextStrokeTransparency = 0.6
hint.Text = "1-0  equip    Click  attack / cast    F  block (tap on hit = parry)\n"
	.. "Q  dodge    E  at a weapon stand to switch weapon\n"
	.. "Posture fills while blocking. Full posture = guard break."
hint.Parent = gui

local POSTURE_OK = Color3.fromRGB(240, 200, 70)
local POSTURE_DANGER = Color3.fromRGB(255, 90, 40)

RunService.RenderStepped:Connect(function()
	local c = player.Character
	local hum = c and c:FindFirstChildOfClass("Humanoid")
	if not hum then
		return
	end
	hpFill.Size = UDim2.fromScale(math.clamp(hum.Health / math.max(hum.MaxHealth, 1), 0, 1), 1)
	local maxP = c:GetAttribute("MaxPosture") or Shared.Combat.MaxPosture
	local ratio = math.clamp((c:GetAttribute("Posture") or 0) / maxP, 0, 1)
	postureFill.Size = UDim2.fromScale(ratio, 1)
	postureFill.BackgroundColor3 = POSTURE_OK:Lerp(POSTURE_DANGER, math.clamp((ratio - 0.5) * 2, 0, 1))

	local weapon = player:GetAttribute("Weapon") or Shared.DefaultWeapon
	local stunnedFor = (c:GetAttribute("StunnedUntil") or 0) - workspace:GetServerTimeNow()
	if stunnedFor > 0 then
		status.Text = string.format("STUNNED %.1fs", stunnedFor)
		status.TextColor3 = POSTURE_DANGER
	elseif c:GetAttribute("Blocking") then
		status.Text = weapon .. "  ·  GUARD"
		status.TextColor3 = Color3.fromRGB(150, 190, 255)
	else
		status.Text = weapon
		status.TextColor3 = Color3.new(1, 1, 1)
	end
end)

-- ======================================================================
-- INPUT
-- ======================================================================

local connected = {}

local function connect(tool: Instance)
	if connected[tool] or not tool:IsA("Tool") then
		return
	end
	connected[tool] = true
	tool.Activated:Connect(function()
		if tool:GetAttribute("BlessingElement") then
			castAnim(tool)
		end
		UseTool:FireServer(aim())
	end)
	tool.Destroying:Connect(function()
		connected[tool] = nil
	end)
end

local backpack = player:WaitForChild("Backpack")
local function watchBackpack(bp: Instance)
	bp.ChildAdded:Connect(connect)
	for _, x in ipairs(bp:GetChildren()) do
		connect(x)
	end
end
watchBackpack(backpack)

local function onCharacter(c: Model)
	controlledMotors = {}
	motorCache = {}
	action = nil
	blocking = false
	c.ChildAdded:Connect(connect)
	for _, x in ipairs(c:GetChildren()) do
		connect(x)
	end
end
player.CharacterAdded:Connect(onCharacter)
player.ChildAdded:Connect(function(x)
	if x:IsA("Backpack") then
		watchBackpack(x) -- Backpack is recreated on respawn
	end
end)
if player.Character then
	onCharacter(player.Character)
end

local function dodgeDirection(): Vector3
	local c = player.Character
	local hum = c and c:FindFirstChildOfClass("Humanoid")
	local root = c and c:FindFirstChild("HumanoidRootPart")
	if hum and hum.MoveDirection.Magnitude > 0.1 then
		return hum.MoveDirection
	end
	return root and root.CFrame.LookVector or Vector3.new(0, 0, -1)
end

UIS.InputBegan:Connect(function(input, gp)
	if gp then
		return
	end
	if input.KeyCode == Enum.KeyCode.F then
		blocking = true
		CombatRemote:FireServer("BlockStart")
	elseif input.KeyCode == Enum.KeyCode.Q then
		CombatRemote:FireServer("Dodge", dodgeDirection())
	end
end)

UIS.InputEnded:Connect(function(input)
	if input.KeyCode == Enum.KeyCode.F then
		blocking = false
		CombatRemote:FireServer("BlockEnd")
	end
end)

-- ======================================================================
-- SERVER EVENTS
-- ======================================================================

FX.OnClientEvent:Connect(function(kind, a, b, c, d)
	if kind == "Blessing" then
		beam(b, c, d or colors[a] or Color3.new(1, 1, 1))
	elseif kind == "Parry" then
		ball(a, Color3.fromRGB(255, 240, 145), 2.2, 0.18)
	elseif kind == "Block" then
		ball(a, Color3.fromRGB(145, 185, 255), 1.3, 0.12)
	elseif kind == "GuardBreak" then
		ball(a, Color3.fromRGB(255, 120, 40), 3.2, 0.25)
	elseif kind == "Hit" then
		ball(a, Color3.fromRGB(255, 95, 95), 1.1, 0.12)
	elseif kind == "Evade" or kind == "Dodge" then
		ball(a, Color3.fromRGB(225, 225, 225), 1, 0.1)
	elseif kind == "ParrySelf" then
		parryAnim()
	elseif kind == "DodgeSelf" then
		dodgeAnim()
		push(a * Shared.Combat.DodgeSpeed, Shared.Combat.DodgeTime)
	elseif kind == "SwingSelf" then
		swingAnim(a, b, c)
	elseif kind == "StaggerSelf" then
		staggerAnim(a)
	elseif kind == "Knockback" then
		push(a, b)
	end
end)
