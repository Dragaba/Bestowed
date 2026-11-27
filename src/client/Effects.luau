-- Placeholder feedback for every action: sounds, hit highlights, camera shake,
-- parry flash, critical windup glow, floating text. Swap the sound Ids for real ones later.
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Effects = {}

-- Built-in Studio sounds as placeholders. Replace Id with "rbxassetid://..." when you have real ones.
Effects.Sounds = {
	Swing = { Id = "rbxasset://sounds/action_jump.mp3", Speed = 1.8, Volume = 0.35 },
	Hit = { Id = "rbxasset://sounds/action_jump_land.mp3", Speed = 1.3, Volume = 0.9 },
	CritHit = { Id = "rbxasset://sounds/impact_explosion_03.mp3", Speed = 1.8, Volume = 0.35 },
	Blocked = { Id = "rbxasset://sounds/action_jump_land.mp3", Speed = 2.4, Volume = 0.7 },
	Parried = { Id = "rbxasset://sounds/impact_explosion_03.mp3", Speed = 3.2, Volume = 0.3 },
	GuardBreak = { Id = "rbxasset://sounds/impact_explosion_03.mp3", Speed = 1.1, Volume = 0.45 },
	Dodge = { Id = "rbxasset://sounds/action_swim.mp3", Speed = 2.2, Volume = 0.5 },
	Windup = { Id = "rbxasset://sounds/action_get_up.mp3", Speed = 1.5, Volume = 0.5 },
}

local COLORS = {
	Hit = Color3.fromRGB(255, 60, 60),
	CritHit = Color3.fromRGB(200, 0, 0),
	Blocked = Color3.fromRGB(140, 200, 255),
	Parried = Color3.fromRGB(255, 230, 120),
	GuardBreak = Color3.fromRGB(255, 140, 30),
	Dodged = Color3.fromRGB(255, 255, 255),
	CritWindup = Color3.fromRGB(255, 90, 40),
}

local player = Players.LocalPlayer

local function rootOf(model: Model?): BasePart?
	return model and model:FindFirstChild("HumanoidRootPart") :: BasePart?
end

function Effects.Sound(key: string, position: Vector3?)
	local def = Effects.Sounds[key]
	if not def then
		return
	end
	local holder = Instance.new("Attachment")
	holder.WorldPosition = position or Vector3.zero
	holder.Parent = workspace.Terrain
	local sound = Instance.new("Sound")
	sound.SoundId = def.Id
	sound.PlaybackSpeed = def.Speed
	sound.Volume = def.Volume
	sound.RollOffMaxDistance = 80
	sound.Parent = holder
	sound:Play()
	Debris:AddItem(holder, 3)
end

function Effects.Highlight(model: Model, color: Color3, duration: number, outlineOnly: boolean?)
	local h = Instance.new("Highlight")
	h.FillColor = color
	h.OutlineColor = color
	h.FillTransparency = outlineOnly and 1 or 0.45
	h.OutlineTransparency = 0
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Adornee = model
	h.Parent = model
	TweenService:Create(h, TweenInfo.new(duration), { FillTransparency = 1, OutlineTransparency = 1 }):Play()
	Debris:AddItem(h, duration + 0.05)
	return h
end

function Effects.Spark(position: Vector3, color: Color3, size: number)
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = Enum.Material.Neon
	p.Color = color
	p.Size = Vector3.one * size * 0.3
	p.Position = position
	p.Parent = workspace
	TweenService:Create(p, TweenInfo.new(0.18), { Size = Vector3.one * size, Transparency = 1 }):Play()
	Debris:AddItem(p, 0.2)
end

function Effects.Text(model: Model, text: string, color: Color3)
	local head = model:FindFirstChild("Head")
	if not head then
		return
	end
	local gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromOffset(160, 36)
	gui.StudsOffset = Vector3.new(0, 3, 0)
	gui.AlwaysOnTop = true
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Text = text
	label.TextColor3 = color
	label.TextStrokeTransparency = 0.2
	label.Font = Enum.Font.GothamBlack
	label.TextScaled = true
	label.Parent = gui
	gui.Parent = head
	TweenService:Create(gui, TweenInfo.new(0.7), { StudsOffset = Vector3.new(0, 4.5, 0) }):Play()
	TweenService:Create(label, TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		TextTransparency = 1,
		TextStrokeTransparency = 1,
	}):Play()
	Debris:AddItem(gui, 0.75)
end

local shakeUntil, shakeStrength = 0, 0
function Effects.Shake(strength: number, duration: number)
	shakeStrength = math.max(shakeStrength, strength)
	shakeUntil = math.max(shakeUntil, os.clock() + duration)
end

local flashFrame: Frame
function Effects.ScreenFlash(color: Color3, strength: number)
	flashFrame.BackgroundColor3 = color
	flashFrame.BackgroundTransparency = 1 - strength
	TweenService:Create(flashFrame, TweenInfo.new(0.18), { BackgroundTransparency = 1 }):Play()
end

---------------------------------------------------------------- events

local function involvesMe(a: Model?, b: Model?): boolean
	local me = player.Character
	return me ~= nil and (a == me or b == me)
end

-- An attack started (also called locally for your own predicted attacks).
function Effects.OnAction(model: Model, info)
	local root = rootOf(model)
	if not root then
		return
	end
	if info.Kind == "Critical" then
		-- Visible windup: orange glow for the whole windup.
		local h = Effects.Highlight(model, COLORS.CritWindup, info.Windup, false)
		h.FillTransparency = 0.6
		Effects.Sound("Windup", root.Position)
	end
	task.delay(info.Windup, function()
		local r = rootOf(model)
		if r then
			Effects.Sound("Swing", r.Position)
		end
	end)
end

function Effects.OnHit(victim: Model, attacker: Model, kind: string, position: Vector3)
	local mine = involvesMe(victim, attacker)
	Effects.Sound(kind == "Dodged" and "Dodge" or kind, position)

	if kind == "Hit" then
		Effects.Highlight(victim, COLORS.Hit, 0.15)
		Effects.Spark(position, COLORS.Hit, 1.2)
		if mine then
			Effects.Shake(0.15, 0.12)
		end
	elseif kind == "CritHit" then
		Effects.Highlight(victim, COLORS.CritHit, 0.25)
		Effects.Spark(position, COLORS.CritHit, 2)
		if mine then
			Effects.Shake(0.35, 0.2)
		end
	elseif kind == "Blocked" then
		Effects.Highlight(victim, COLORS.Blocked, 0.12)
		Effects.Spark(position, COLORS.Blocked, 1.2)
		if mine then
			Effects.Shake(0.08, 0.08)
		end
	elseif kind == "Parried" then
		Effects.Highlight(victim, COLORS.Parried, 0.25)
		Effects.Highlight(attacker, COLORS.Parried, 0.25, true)
		Effects.Spark(position, COLORS.Parried, 3)
		Effects.Text(victim, "PARRY", COLORS.Parried)
		if mine then
			Effects.ScreenFlash(Color3.new(1, 1, 1), 0.45)
			Effects.Shake(0.25, 0.15)
		end
	elseif kind == "GuardBreak" then
		Effects.Highlight(victim, COLORS.GuardBreak, 0.5)
		Effects.Spark(position, COLORS.GuardBreak, 3.5)
		Effects.Text(victim, "GUARD BREAK", COLORS.GuardBreak)
		if mine then
			Effects.ScreenFlash(COLORS.GuardBreak, 0.3)
			Effects.Shake(0.5, 0.3)
		end
	elseif kind == "Dodged" then
		Effects.Highlight(victim, COLORS.Dodged, 0.2, true)
		Effects.Text(victim, "DODGE", COLORS.Dodged)
	end
end

function Effects.OnDodge(model: Model)
	local root = rootOf(model)
	if root then
		Effects.Sound("Dodge", root.Position)
	end
end

function Effects.Init()
	local gui = Instance.new("ScreenGui")
	gui.Name = "CombatFlash"
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 10
	flashFrame = Instance.new("Frame")
	flashFrame.Size = UDim2.fromScale(1, 1)
	flashFrame.BackgroundTransparency = 1
	flashFrame.BorderSizePixel = 0
	flashFrame.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")

	-- Camera shake through Humanoid.CameraOffset.
	RunService.RenderStepped:Connect(function()
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if not humanoid then
			return
		end
		local t = os.clock()
		if t < shakeUntil then
			local s = shakeStrength
			humanoid.CameraOffset = Vector3.new((math.random() - 0.5) * s, (math.random() - 0.5) * s, 0)
		elseif shakeStrength > 0 then
			shakeStrength = 0
			humanoid.CameraOffset = Vector3.zero
		end
	end)
end

return Effects
