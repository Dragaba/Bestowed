-- Plays combat animations for every fighter on this client.
--   * Slots with a real animation Id: only the owner plays them (your own character here,
--     NPCs on the server); Roblox replicates them to everyone else.
--   * Slots without an Id: every client draws the procedural pose from Poses.luau by
--     tweening the R15 joint offsets (visual only, nothing replicates).
-- Attacks are driven by Action events; held poses (block, parry, roll, stun) by the
-- State attribute the server sets on each character.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Animations = require(Shared.Animations)
local CombatConfig = require(Shared.CombatConfig)
local Poses = require(script.Parent.Poses)

local AnimController = {}

local JOINTS = { "RightShoulder", "LeftShoulder", "RightElbow", "LeftElbow", "Waist", "Neck" }
local rigs = setmetatable({}, { __mode = "k" })

local function getRig(model: Model)
	local rig = rigs[model]
	if rig then
		return rig
	end
	-- joints[name] = { target = instance to tween, prop = property name }
	-- Motor6D rigs: tween C0. AnimationConstraint rigs (Studio's newer default): tween the
	-- parent-side attachment's CFrame, which plays the same role as C0.
	rig = { joints = {}, base = {}, tweens = {}, seq = 0, tracks = {}, heldTrack = nil, lastState = "Idle" }
	for _, d in model:GetDescendants() do
		if table.find(JOINTS, d.Name) then
			if d:IsA("Motor6D") then
				rig.joints[d.Name] = { target = d, prop = "C0" }
				rig.base[d.Name] = d.C0
			elseif d:IsA("AnimationConstraint") and d.Attachment0 then
				rig.joints[d.Name] = { target = d.Attachment0, prop = "CFrame" }
				rig.base[d.Name] = d.Attachment0.CFrame
			end
		end
	end
	rigs[model] = rig
	return rig
end

local function tweenTo(rig, pose, duration: number, style: Enum.EasingStyle?, direction: Enum.EasingDirection?)
	local info = TweenInfo.new(math.max(duration, 0.01), style or Enum.EasingStyle.Quad, direction or Enum.EasingDirection.Out)
	for name, joint in rig.joints do
		if joint.target.Parent then
			local a = pose and pose[name]
			local offset = a and CFrame.Angles(math.rad(a[1]), math.rad(a[2]), math.rad(a[3])) or CFrame.identity
			if rig.tweens[name] then
				rig.tweens[name]:Cancel()
			end
			local tween = TweenService:Create(joint.target, info, { [joint.prop] = rig.base[name] * offset })
			rig.tweens[name] = tween
			tween:Play()
		end
	end
end

local function isLocal(model: Model): boolean
	return model == Players.LocalPlayer.Character
end

local function getTrack(model: Model, rig, id: string): AnimationTrack?
	local track = rig.tracks[id]
	if track then
		return track
	end
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	if not animator then
		return nil
	end
	local anim = Instance.new("Animation")
	anim.AnimationId = id
	local ok, result = pcall(function()
		return (animator :: Animator):LoadAnimation(anim)
	end)
	if not ok then
		return nil
	end
	result.Priority = Enum.AnimationPriority.Action
	rig.tracks[id] = result
	return result
end

local function playTrack(model: Model, rig, id: string, duration: number?)
	local track = getTrack(model, rig, id)
	if not track then
		return nil
	end
	track:Play(0.05)
	if duration and duration > 0 then
		task.defer(function()
			if track.Length > 0 then
				track:AdjustSpeed(track.Length / duration)
			end
		end)
	end
	return track
end

local function stopHeldTrack(rig)
	if rig.heldTrack then
		rig.heldTrack:Stop(0.1)
		rig.heldTrack = nil
	end
end

-- info: { Kind, Index, Class, WeaponId, Windup, Active, Recovery }
function AnimController.PlayAction(model: Model, info)
	local rig = getRig(model)
	rig.seq += 1
	local my = rig.seq
	stopHeldTrack(rig)

	local slot = Animations.Slot(info.Class, info.Kind, info.Index, info.WeaponId)
	if not slot then
		return
	end
	local id = Animations.IdOf(slot)
	if id then
		tweenTo(rig, nil, 0.08)
		if isLocal(model) then
			playTrack(model, rig, id, info.Windup + info.Active + info.Recovery)
		end
		return
	end

	local pose = Poses[slot.Pose]
	if not pose then
		return
	end
	tweenTo(rig, pose.Windup, info.Windup, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	task.delay(info.Windup, function()
		if rig.seq == my then
			tweenTo(rig, pose.Strike, info.Active, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		end
	end)
	task.delay(info.Windup + info.Active + 0.04, function()
		if rig.seq == my then
			tweenTo(rig, nil, math.max(info.Recovery, 0.12), Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		end
	end)
end

-- Holds a pose (block, parry, roll, stun). Optional duration releases it automatically.
function AnimController.Hold(model: Model, slot, duration: number?)
	local rig = getRig(model)
	rig.seq += 1
	local my = rig.seq
	stopHeldTrack(rig)
	if not slot then
		return
	end
	local id = Animations.IdOf(slot)
	if id then
		tweenTo(rig, nil, 0.08)
		if isLocal(model) then
			rig.heldTrack = playTrack(model, rig, id, duration)
		end
	else
		local pose = Poses[slot.Pose]
		tweenTo(rig, pose and pose.Hold, 0.08)
	end
	if duration then
		task.delay(duration, function()
			if rig.seq == my then
				AnimController.Release(model)
			end
		end)
	end
end

function AnimController.Release(model: Model)
	local rig = getRig(model)
	rig.seq += 1
	stopHeldTrack(rig)
	tweenTo(rig, nil, 0.12)
end

-- Cancels everything (weapon switch, rejected input).
function AnimController.Stop(model: Model)
	local rig = getRig(model)
	for _, track in rig.tracks do
		if track.IsPlaying then
			track:Stop(0.08)
		end
	end
	AnimController.Release(model)
end

local function onStateChanged(model: Model)
	local rig = getRig(model)
	local state = model:GetAttribute("State") or "Idle"
	local prev = rig.lastState
	rig.lastState = state
	local class = model:GetAttribute("Class")
	local weaponId = model:GetAttribute("WeaponId")

	if state == "Blocking" then
		AnimController.Hold(model, Animations.Slot(class, "Block", nil, weaponId))
	elseif state == "Parrying" then
		AnimController.Hold(model, Animations.Shared.Parry)
	elseif state == "Rolling" then
		AnimController.Hold(model, Animations.Shared.Roll, CombatConfig.Dodge.Duration)
	elseif state == "Stunned" then
		if model:GetAttribute("StunReason") == "Parried" then
			AnimController.Hold(model, Animations.Shared.Stagger)
		else
			AnimController.Hold(model, Animations.Shared.Hitstun)
		end
	elseif state == "GuardBroken" then
		AnimController.Hold(model, Animations.Shared.GuardBroken)
	elseif state == "Idle" then
		-- An attack finishing returns to rest on its own; anything else is released now.
		if prev ~= "Attacking" then
			AnimController.Release(model)
		end
	end
end

local function track(model: Model)
	if rigs[model] and rigs[model].connected then
		return
	end
	local rig = getRig(model)
	rig.connected = true
	model:GetAttributeChangedSignal("State"):Connect(function()
		onStateChanged(model)
	end)
	-- StunReason can arrive after State in the same frame.
	model:GetAttributeChangedSignal("StunReason"):Connect(function()
		if model:GetAttribute("State") == "Stunned" then
			onStateChanged(model)
		end
	end)
	-- Apply the state it already has (e.g. the Blocker NPC is Blocking from the start).
	if (model:GetAttribute("State") or "Idle") ~= "Idle" then
		onStateChanged(model)
	end
end

function AnimController.Init()
	local CollectionService = game:GetService("CollectionService")
	for _, model in CollectionService:GetTagged("Fighter") do
		task.spawn(track, model)
	end
	CollectionService:GetInstanceAddedSignal("Fighter"):Connect(function(model)
		task.defer(track, model)
	end)
end

return AnimController
