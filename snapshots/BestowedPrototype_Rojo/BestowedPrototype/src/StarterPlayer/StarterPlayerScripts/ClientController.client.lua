local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Debris = game:GetService("Debris")

local player = Players.LocalPlayer
local mouse = player:GetMouse()

local remotes = ReplicatedStorage:WaitForChild("BestowedRemotes")
local useSlotRemote = remotes:WaitForChild("UseSlot")
local inventoryStateRemote = remotes:WaitForChild("GetInventoryState")
local fxRemote = remotes:WaitForChild("CombatFX")

local inventoryState = inventoryStateRemote:InvokeServer()

local selectedSlot = 1
local slotButtons = {}

local KEY_TO_SLOT = {
	[Enum.KeyCode.One] = 1,
	[Enum.KeyCode.Two] = 2,
	[Enum.KeyCode.Three] = 3,
	[Enum.KeyCode.Four] = 4,
	[Enum.KeyCode.Five] = 5,
	[Enum.KeyCode.Six] = 6,
	[Enum.KeyCode.Seven] = 7,
	[Enum.KeyCode.Eight] = 8,
	[Enum.KeyCode.Nine] = 9,
	[Enum.KeyCode.Zero] = 10,
}

local ELEMENT_COLORS = {
	Fire = Color3.fromRGB(255, 110, 35),
	Water = Color3.fromRGB(55, 150, 255),
	Wind = Color3.fromRGB(170, 255, 210),
}

local function slotKeyText(slot)
	if slot == 10 then
		return "0"
	end

	return tostring(slot)
end

local function updateSelection()
	for slot, button in slotButtons do
		if slot == selectedSlot then
			button.BackgroundTransparency = 0.05
			button.BorderSizePixel = 3
		else
			button.BackgroundTransparency = 0.25
			button.BorderSizePixel = 1
		end
	end
end

local function buildHotbar()
	local gui = Instance.new("ScreenGui")
	gui.Name = "BestowedHotbar"
	gui.ResetOnSpawn = false
	gui.Parent = player:WaitForChild("PlayerGui")

	local holder = Instance.new("Frame")
	holder.Name = "Holder"
	holder.AnchorPoint = Vector2.new(0.5, 1)
	holder.Position = UDim2.fromScale(0.5, 0.97)
	holder.Size = UDim2.fromOffset(790, 72)
	holder.BackgroundTransparency = 1
	holder.Parent = gui

	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	layout.Padding = UDim.new(0, 6)
	layout.Parent = holder

	for slot = 1, 10 do
		local entry = inventoryState[slot]

		local button = Instance.new("TextButton")
		button.Name = "Slot" .. slot
		button.Size = UDim2.fromOffset(72, 64)
		button.BackgroundColor3 = Color3.fromRGB(24, 24, 28)
		button.TextColor3 = Color3.new(1, 1, 1)
		button.TextScaled = false
		button.TextSize = 12
		button.TextWrapped = true
		button.AutoButtonColor = false

		local displayName = entry and entry.DisplayName or ""
		button.Text = slotKeyText(slot) .. "\n" .. displayName

		if entry and entry.Element and ELEMENT_COLORS[entry.Element] then
			button.BackgroundColor3 = ELEMENT_COLORS[entry.Element]:Lerp(Color3.new(0, 0, 0), 0.65)
		end

		button.Parent = holder
		slotButtons[slot] = button

		button.MouseButton1Click:Connect(function()
			selectedSlot = slot
			updateSelection()
		end)
	end

	updateSelection()
end

local function getAimDirection()
	local character = player.Character
	if not character then
		return Vector3.new(0, 0, -1)
	end

	local head = character:FindFirstChild("Head")
	if not head then
		return Vector3.new(0, 0, -1)
	end

	local targetPosition = mouse.Hit.Position
	local delta = targetPosition - head.Position

	if delta.Magnitude < 0.1 then
		return workspace.CurrentCamera.CFrame.LookVector
	end

	return delta.Unit
end

local function useSelectedSlot()
	useSlotRemote:FireServer(selectedSlot, getAimDirection())
end

local function makeTracer(origin, endpoint, color)
	local distance = (endpoint - origin).Magnitude
	if distance <= 0.05 then
		return
	end

	local midpoint = origin:Lerp(endpoint, 0.5)

	local beam = Instance.new("Part")
	beam.Name = "BlessingFX"
	beam.Anchored = true
	beam.CanCollide = false
	beam.CanTouch = false
	beam.CanQuery = false
	beam.Material = Enum.Material.Neon
	beam.Color = color
	beam.Size = Vector3.new(0.55, 0.55, distance)
	beam.CFrame = CFrame.lookAt(midpoint, endpoint)
	beam.Parent = workspace

	local endpointBall = Instance.new("Part")
	endpointBall.Name = "BlessingImpactFX"
	endpointBall.Shape = Enum.PartType.Ball
	endpointBall.Anchored = true
	endpointBall.CanCollide = false
	endpointBall.CanTouch = false
	endpointBall.CanQuery = false
	endpointBall.Material = Enum.Material.Neon
	endpointBall.Color = color
	endpointBall.Size = Vector3.new(1.6, 1.6, 1.6)
	endpointBall.Position = endpoint
	endpointBall.Parent = workspace

	Debris:AddItem(beam, 0.12)
	Debris:AddItem(endpointBall, 0.18)
end

fxRemote.OnClientEvent:Connect(function(effectType, element, origin, endpoint, color)
	if effectType ~= "BlessingCast" then
		return
	end

	makeTracer(
		origin,
		endpoint,
		color or ELEMENT_COLORS[element] or Color3.new(1, 1, 1)
	)
end)

UserInputService.InputBegan:Connect(function(input, gameProcessed)
	if gameProcessed then
		return
	end

	local slot = KEY_TO_SLOT[input.KeyCode]
	if slot then
		selectedSlot = slot
		updateSelection()
		return
	end

	if input.UserInputType == Enum.UserInputType.MouseButton1 then
		useSelectedSlot()
	end
end)

buildHotbar()
