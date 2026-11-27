-- Minimal HUD: health and posture bars, cooldowns (R critical, Q dodge, F parry),
-- current weapon/class and combat state. Other fighters get small overhead bars.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")

local player = Players.LocalPlayer

local HUD = {}

local function make(className: string, props, parent: Instance?)
	local inst = Instance.new(className)
	for k, v in props do
		(inst :: any)[k] = v
	end
	if parent then
		inst.Parent = parent
	end
	return inst
end

local function bar(parent: Instance, y: number, color: Color3, label: string)
	local back = make("Frame", {
		Size = UDim2.fromOffset(260, 18),
		Position = UDim2.fromOffset(0, y),
		BackgroundColor3 = Color3.fromRGB(25, 25, 30),
		BorderSizePixel = 0,
	}, parent)
	make("UICorner", { CornerRadius = UDim.new(0, 4) }, back)
	local fill = make("Frame", {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = color,
		BorderSizePixel = 0,
	}, back)
	make("UICorner", { CornerRadius = UDim.new(0, 4) }, fill)
	local text = make("TextLabel", {
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Text = label,
		TextColor3 = Color3.new(1, 1, 1),
		TextStrokeTransparency = 0.5,
		Font = Enum.Font.GothamBold,
		TextSize = 12,
		ZIndex = 2,
	}, back)
	return fill, text
end

local function chip(parent: Instance, x: number, key: string, name: string)
	local back = make("Frame", {
		Size = UDim2.fromOffset(82, 26),
		Position = UDim2.fromOffset(x, 0),
		BackgroundColor3 = Color3.fromRGB(45, 45, 55),
		BorderSizePixel = 0,
		ClipsDescendants = true,
	}, parent)
	make("UICorner", { CornerRadius = UDim.new(0, 4) }, back)
	local cover = make("Frame", {
		Size = UDim2.fromScale(0, 1),
		BackgroundColor3 = Color3.fromRGB(0, 0, 0),
		BackgroundTransparency = 0.35,
		BorderSizePixel = 0,
		ZIndex = 2,
	}, back)
	make("TextLabel", {
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Text = key .. "  " .. name,
		TextColor3 = Color3.new(1, 1, 1),
		Font = Enum.Font.GothamBold,
		TextSize = 12,
		ZIndex = 3,
	}, back)
	return cover
end

local function postureColor(ratio: number): Color3
	if ratio > 0.8 then
		return Color3.fromRGB(235, 60, 40)
	elseif ratio > 0.5 then
		return Color3.fromRGB(240, 150, 40)
	end
	return Color3.fromRGB(240, 210, 70)
end

---------------------------------------------------------------- overheads

local function isMine(model: Model): boolean
	return model == player.Character or Players:GetPlayerFromCharacter(model) == player
end

local function addOverhead(model: Model)
	local head = model:WaitForChild("Head", 5)
	-- The tag can arrive before player.Character is set, so wait a moment before checking.
	task.wait(0.2)
	if not head or not model.Parent or isMine(model) then
		return
	end
	local gui = make("BillboardGui", {
		Name = "CombatOverhead",
		Size = UDim2.fromOffset(110, 34),
		StudsOffset = Vector3.new(0, 2.6, 0),
		MaxDistance = 70,
		AlwaysOnTop = false,
	})
	make("TextLabel", {
		Size = UDim2.new(1, 0, 0, 14),
		BackgroundTransparency = 1,
		Text = model.Name,
		TextColor3 = Color3.new(1, 1, 1),
		TextStrokeTransparency = 0.4,
		Font = Enum.Font.GothamBold,
		TextSize = 12,
	}, gui)
	local hpBack = make("Frame", {
		Size = UDim2.new(1, 0, 0, 7),
		Position = UDim2.fromOffset(0, 16),
		BackgroundColor3 = Color3.fromRGB(25, 25, 30),
		BorderSizePixel = 0,
	}, gui)
	local hp = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(220, 60, 60), BorderSizePixel = 0 }, hpBack)
	local postureBack = make("Frame", {
		Size = UDim2.new(1, 0, 0, 5),
		Position = UDim2.fromOffset(0, 25),
		BackgroundColor3 = Color3.fromRGB(25, 25, 30),
		BorderSizePixel = 0,
	}, gui)
	local posture = make("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = Color3.fromRGB(240, 210, 70), BorderSizePixel = 0 }, postureBack)
	gui.Parent = head

	local humanoid = model:FindFirstChildOfClass("Humanoid")
	local conn
	conn = RunService.Heartbeat:Connect(function()
		if not gui.Parent or not humanoid then
			conn:Disconnect()
			return
		end
		hp.Size = UDim2.fromScale(math.clamp(humanoid.Health / humanoid.MaxHealth, 0, 1), 1)
		local ratio = (model:GetAttribute("Posture") or 0) / (model:GetAttribute("MaxPosture") or 100)
		posture.Size = UDim2.fromScale(math.clamp(ratio, 0, 1), 1)
		posture.BackgroundColor3 = postureColor(ratio)
	end)
end

---------------------------------------------------------------- init

function HUD.Init()
	pcall(function()
		StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Health, false)
	end)

	local gui = make("ScreenGui", { Name = "CombatHUD", ResetOnSpawn = false })
	local root = make("Frame", {
		Size = UDim2.fromOffset(270, 112),
		Position = UDim2.new(0, 16, 1, -128),
		BackgroundTransparency = 1,
	}, gui)

	local info = make("TextLabel", {
		Size = UDim2.fromOffset(270, 18),
		BackgroundTransparency = 1,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = Color3.new(1, 1, 1),
		TextStrokeTransparency = 0.4,
		Font = Enum.Font.GothamBold,
		TextSize = 14,
		Text = "",
	}, root)
	local hpFill, hpText = bar(root, 22, Color3.fromRGB(220, 60, 60), "HP")
	local postureFill, postureText = bar(root, 44, Color3.fromRGB(240, 210, 70), "Posture")
	local chips = make("Frame", { Size = UDim2.fromOffset(270, 26), Position = UDim2.fromOffset(0, 70), BackgroundTransparency = 1 }, root)
	local critCover = chip(chips, 0, "R", "Critical")
	local dodgeCover = chip(chips, 88, "Q", "Dodge")
	local parryCover = chip(chips, 176, "F", "Parry")
	gui.Parent = player:WaitForChild("PlayerGui")

	local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
	local CombatConfig = require(Shared.CombatConfig)
	local WeaponData = require(Shared.WeaponData)
	local WeaponClasses = require(Shared.WeaponClasses)

	local function cooldown(cover: Frame, readyAt: number, total: number)
		local left = readyAt - workspace:GetServerTimeNow()
		cover.Size = UDim2.fromScale(left > 0 and math.clamp(left / total, 0, 1) or 0, 1)
	end

	RunService.RenderStepped:Connect(function()
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if not character or not humanoid then
			return
		end
		hpFill.Size = UDim2.fromScale(math.clamp(humanoid.Health / humanoid.MaxHealth, 0, 1), 1)
		hpText.Text = string.format("HP  %d / %d", math.ceil(humanoid.Health), humanoid.MaxHealth)

		local posture = character:GetAttribute("Posture") or 0
		local maxPosture = character:GetAttribute("MaxPosture") or 100
		local ratio = posture / maxPosture
		postureFill.Size = UDim2.fromScale(math.clamp(ratio, 0, 1), 1)
		postureFill.BackgroundColor3 = postureColor(ratio)
		postureText.Text = string.format("Posture  %d / %d", posture, maxPosture)

		local weaponId = character:GetAttribute("WeaponId")
		local className = WeaponClasses.Resolve(weaponId)
		local weapon = WeaponData.Resolve(weaponId)
		local state = character:GetAttribute("State") or "Idle"
		local reason = character:GetAttribute("StunReason")
		if state == "Stunned" and reason == "Parried" then
			state = "Staggered (F to parry back)"
		end
		info.Text = string.format("%s (%s)  ·  %s", weapon.Name, className, state)

		local critTotal = WeaponClasses.BuildAttack(weaponId, "Critical", 1).Cooldown
		cooldown(critCover, character:GetAttribute("CritReadyAt") or 0, critTotal)
		cooldown(dodgeCover, character:GetAttribute("DodgeReadyAt") or 0, CombatConfig.Dodge.Cooldown)
		cooldown(parryCover, character:GetAttribute("ParryLockUntil") or 0, CombatConfig.Parry.WhiffCooldown)
	end)

	for _, model in CollectionService:GetTagged("Fighter") do
		task.spawn(addOverhead, model)
	end
	CollectionService:GetInstanceAddedSignal("Fighter"):Connect(function(model)
		task.spawn(addOverhead, model)
	end)
end

return HUD
