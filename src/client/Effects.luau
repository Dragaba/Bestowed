-- Placeholder feedback for every action: sounds, hit highlights, camera shake,
-- parry flash, class-coloured critical particles, floating text. Swap the sound Ids for real ones later.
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

---------------------------------------------------------------- critical particles
-- During a critical's windup the weapon glows in its class colour: sparkles and glow particles
-- from the blade, a beam and a trail from BladeBase to BladeTip (the attachments WeaponService
-- puts on every handle; Fists use the right arm), a light and a faint body highlight. At the
-- strike a burst of sparks, a flare and a shockwave ring go off at the blade. Everything is
-- client-side, made for every fighter's critical (NPCs and your own predicted one), and cleaned
-- up right after the strike or as soon as the attack is cancelled.

Effects.CriticalColors = {
	Light = Color3.fromRGB(70, 235, 255), -- cyan
	Medium = Color3.fromRGB(255, 200, 60), -- gold
	Heavy = Color3.fromRGB(255, 85, 30), -- red-orange
	Fists = Color3.fromRGB(255, 255, 255), -- white
}

-- Built-in textures (content/textures/particles in the Roblox install).
local TEX = {
	Sparkles = "rbxasset://textures/particles/sparkles_main.dds",
	Sparks = "rbxasset://textures/particles/fire_sparks_main.dds",
	Glow = "rbxasset://textures/particles/forcefield_glow_main.dds",
	Shockwave = "rbxasset://textures/particles/explosion01_shockwave_main.dds",
}

local activeCriticals: { [Model]: () -> () } = {}

local function numberSeq(a: number, b: number): NumberSequence
	return NumberSequence.new(a, b)
end

-- The part to decorate and two attachments along the blade (or the fist).
local function bladeOf(model: Model): (BasePart?, Attachment?, Attachment?, { Instance })
	local temp = {}
	local tool = model:FindFirstChildOfClass("Tool")
	local handle = tool and tool:FindFirstChild("Handle") :: BasePart?
	if handle then
		local base = handle:FindFirstChild("BladeBase") :: Attachment?
		local tip = handle:FindFirstChild("BladeTip") :: Attachment?
		if base and tip then
			return handle, base, tip, temp
		end
	end
	local arm = model:FindFirstChild("Right Arm") :: BasePart?
	if not arm then
		return nil, nil, nil, temp
	end
	local base = Instance.new("Attachment")
	base.Name = "CritFistBase"
	base.Position = Vector3.new(0, 0.2, 0)
	base.Parent = arm
	local tip = Instance.new("Attachment")
	tip.Name = "CritFistTip"
	tip.Position = Vector3.new(0, -1.1, 0)
	tip.Parent = arm
	table.insert(temp, base)
	table.insert(temp, tip)
	return arm, base, tip, temp
end

local function burst(position: Vector3, color: Color3)
	local holder = Instance.new("Attachment")
	holder.WorldPosition = position
	holder.Parent = workspace.Terrain
	local colorSeq = ColorSequence.new(color)

	local sparks = Instance.new("ParticleEmitter")
	sparks.Texture = TEX.Sparks
	sparks.Color = colorSeq
	sparks.LightEmission = 1
	sparks.Size = numberSeq(0.5, 0)
	sparks.Lifetime = NumberRange.new(0.25, 0.45)
	sparks.Speed = NumberRange.new(14, 26)
	sparks.SpreadAngle = Vector2.new(180, 180)
	sparks.Drag = 6
	sparks.Rate = 0
	sparks.Parent = holder
	sparks:Emit(40)

	local flare = Instance.new("ParticleEmitter")
	flare.Texture = TEX.Glow
	flare.Color = colorSeq
	flare.LightEmission = 1
	flare.Size = numberSeq(4, 0.5)
	flare.Transparency = numberSeq(0.1, 1)
	flare.Lifetime = NumberRange.new(0.25)
	flare.Speed = NumberRange.new(0)
	flare.Rate = 0
	flare.Parent = holder
	flare:Emit(3)

	local ring = Instance.new("ParticleEmitter")
	ring.Texture = TEX.Shockwave
	ring.Color = colorSeq
	ring.LightEmission = 1
	ring.Size = numberSeq(0.5, 7)
	ring.Transparency = numberSeq(0.2, 1)
	ring.Lifetime = NumberRange.new(0.3)
	ring.Speed = NumberRange.new(0)
	ring.Rate = 0
	ring.Parent = holder
	ring:Emit(1)

	local light = Instance.new("PointLight")
	light.Color = color
	light.Brightness = 6
	light.Range = 14
	light.Parent = holder
	TweenService:Create(light, TweenInfo.new(0.3), { Brightness = 0 }):Play()
	Debris:AddItem(holder, 1)
end

-- Stops a running critical effect early (attack cancelled / rejected).
function Effects.CancelCritical(model: Model)
	local cancel = activeCriticals[model]
	if cancel then
		cancel()
	end
end

function Effects.CriticalWindup(model: Model, info)
	Effects.CancelCritical(model)
	local part, base, tip, temp = bladeOf(model)
	if not part or not base or not tip then
		return
	end
	local unarmed = info.WeaponId == nil or info.WeaponId == ""
	local color = Effects.CriticalColors[unarmed and "Fists" or info.Class] or Effects.CriticalColors.Fists
	local colorSeq = ColorSequence.new(color)
	local made: { Instance } = table.clone(temp)
	local function add(inst: Instance, parent: Instance)
		inst.Parent = parent
		table.insert(made, inst)
		return inst
	end

	local sparkles = Instance.new("ParticleEmitter")
	sparkles.Name = "CritSparkles"
	sparkles.Texture = TEX.Sparkles
	sparkles.Color = colorSeq
	sparkles.LightEmission = 1
	sparkles.Size = numberSeq(0.8, 0)
	sparkles.Transparency = numberSeq(0, 1)
	sparkles.Lifetime = NumberRange.new(0.3, 0.55)
	sparkles.Speed = NumberRange.new(1, 3)
	sparkles.SpreadAngle = Vector2.new(180, 180)
	sparkles.Rate = 110
	add(sparkles, part)

	local glow = Instance.new("ParticleEmitter")
	glow.Name = "CritGlow"
	glow.Texture = TEX.Glow
	glow.Color = colorSeq
	glow.LightEmission = 1
	glow.Size = numberSeq(2.4, 0.6)
	glow.Transparency = numberSeq(0.2, 1)
	glow.Lifetime = NumberRange.new(0.2, 0.3)
	glow.Speed = NumberRange.new(0)
	glow.Rate = 45
	glow.LockedToPart = true
	add(glow, part)

	local beam = Instance.new("Beam")
	beam.Name = "CritBeam"
	beam.Attachment0 = base
	beam.Attachment1 = tip
	beam.Color = colorSeq
	beam.LightEmission = 1
	beam.LightInfluence = 0
	beam.Width0 = 0.8
	beam.Width1 = 0.4
	beam.FaceCamera = true
	beam.Transparency = numberSeq(0.25, 0.4)
	add(beam, part)

	local trail = Instance.new("Trail")
	trail.Name = "CritTrail"
	trail.Attachment0 = base
	trail.Attachment1 = tip
	trail.Color = colorSeq
	trail.LightEmission = 1
	trail.LightInfluence = 0
	trail.Lifetime = 0.2
	trail.MinLength = 0
	trail.Transparency = numberSeq(0.15, 1)
	add(trail, part)

	local light = Instance.new("PointLight")
	light.Name = "CritLight"
	light.Color = color
	light.Brightness = 4
	light.Range = 12
	add(light, part)

	local h = Effects.Highlight(model, color, info.Windup + 0.1, false)
	h.FillTransparency = 0.7
	table.insert(made, h)

	local startedAt = os.clock()
	local struck = false
	local done = false
	local conn: RBXScriptConnection
	local function cleanup()
		if done then
			return
		end
		done = true
		conn:Disconnect()
		if activeCriticals[model] == cleanup then
			activeCriticals[model] = nil
		end
		sparkles.Enabled = false
		glow.Enabled = false
		for _, inst in made do
			if inst:IsA("Beam") or inst:IsA("PointLight") then
				inst:Destroy()
			else
				Debris:AddItem(inst, 0.6)
			end
		end
	end
	activeCriticals[model] = cleanup

	conn = RunService.Heartbeat:Connect(function()
		local t = os.clock() - startedAt
		if not model.Parent or not part.Parent then
			cleanup()
			return
		end
		-- Cancelled (stunned, parried, swapped): the server state left Attacking. Attributes arrive
		-- late, so give it a moment before trusting them.
		if t > 0.25 and model:GetAttribute("State") ~= "Attacking" and not struck then
			cleanup()
			return
		end
		if not struck and t >= info.Windup then
			struck = true
			burst((base.WorldPosition + tip.WorldPosition) / 2, color)
			trail.Lifetime = 0.3
			sparkles.Rate = 0
		end
		if t >= info.Windup + info.Active + 0.25 then
			cleanup()
		end
	end)
end

-- An attack started (also called locally for your own predicted attacks).
function Effects.OnAction(model: Model, info)
	local root = rootOf(model)
	if not root then
		return
	end
	if info.Kind == "Critical" then
		Effects.CriticalWindup(model, info)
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
