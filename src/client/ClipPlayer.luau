-- Keyframe clip player for R6 rigs (visual only, runs on every client for every fighter).
--
-- Three layers, evaluated bottom to top:
--   1 Locomotion   Idle / Walk / Run / Jump / Fall
--   2 Hold         the weapon stance while a weapon is out
--   3 Action       attacks, equip / unequip, block, parry, roll, reactions
-- A track only drives the joints its clip keys (clip.Joints); every other joint shows the layers
-- below. Inside a layer a new track cross-fades over the old one, which fades out.
--
-- Pelvis lock: R6 has no waist, so turning the RootJoint turns the legs too. When a higher layer
-- keys RootJoint but not the hips, the hips are counter-rotated so the legs keep the orientation
-- the lower layer (e.g. the walk cycle) gave them. Key the hips yourself to move the whole body.
--
-- Joint values are written as C0 = frame * T * frame:Inverse() * C0rest (see Rig.luau), which for
-- Motor6Ds is C0rest * T, the same as Motor6D.Transform.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ClipLibrary = require(Shared.ClipLibrary)
local Rig = require(Shared.Rig)

local ClipPlayer = {}

ClipPlayer.Layer = { Locomotion = 1, Hold = 2, Action = 3 }
local LAYERS = 3

local rigs: { [Model]: any } = setmetatable({}, { __mode = "k" }) :: any

local IDENTITY = CFrame.identity

local function now(): number
	return os.clock()
end

function ClipPlayer.GetRig(model: Model)
	local rig = rigs[model]
	if rig then
		return rig
	end
	rig = { model = model, joints = {}, layers = {}, rootC1 = IDENTITY, grip = nil }
	for i = 1, LAYERS do
		rig.layers[i] = { tracks = {} }
	end
	for name, def in Rig.Motors do
		local part0 = model:FindFirstChild(def.Part0)
		local motor = part0 and part0:FindFirstChild(name)
		if motor and motor:IsA("Motor6D") then
			rig.joints[name] = { inst = motor, base = motor.C0 }
			if name == "RootJoint" then
				rig.rootC1 = motor.C1
			end
		end
	end
	rig.rightArm = model:FindFirstChild("Right Arm")
	rigs[model] = rig
	return rig
end

function ClipPlayer.HasRig(model: Model): boolean
	return rigs[model] ~= nil
end

-- The RightGrip weld comes and goes with the Tool: pick it up (and its untouched C0) when it appears.
local function refreshGrip(rig)
	local arm = rig.rightArm
	local weld = arm and arm.Parent and arm:FindFirstChild("RightGrip")
	local current = rig.joints.RightGrip
	if weld and weld:IsA("JointInstance") then
		if not current or current.inst ~= weld then
			rig.joints.RightGrip = { inst = weld, base = (weld :: any).C0, frame = Rig.HandGrip }
		end
	elseif current then
		rig.joints.RightGrip = nil
	end
end

---------------------------------------------------------------- tracks

-- opts:
--   fadeIn     seconds to blend in (default 0.15); the previous track of the layer fades out as long
--   speed      playback rate (default 1); change track.speed any time
--   start      clip time to start at (default 0)
--   timeFn     function(elapsed) -> (clipTime, finished): custom timing (attack warp)
--   duration   stretch the whole clip to this many seconds (non-looped clips)
--   autoStop   fade-out time to stop by itself when the clip finishes (default: hold the last frame)
--   name       a label (defaults to clip.Name)
function ClipPlayer.Play(model: Model, layerIndex: number, clip, opts)
	opts = opts or {}
	local rig = ClipPlayer.GetRig(model)
	local layer = rig.layers[layerIndex]
	local fadeIn = opts.fadeIn or 0.15
	for _, old in layer.tracks do
		if not old.stopping then
			old.stopping = true
			old.stopAt = now()
			old.stopFade = math.max(fadeIn, 0.05)
			old.stopWeight = old.weight
		end
	end
	local track = {
		clip = clip,
		name = opts.name or clip.Name,
		started = now(),
		elapsed = 0,
		speed = opts.speed or 1,
		start = opts.start or 0,
		timeFn = opts.timeFn,
		duration = opts.duration,
		autoStop = opts.autoStop,
		fadeIn = fadeIn,
		weight = 0,
		stopping = false,
		finished = false,
		buffer = {},
	}
	table.insert(layer.tracks, track)
	return track
end

-- The newest (non-stopping) track of a layer.
function ClipPlayer.Current(model: Model, layerIndex: number)
	local rig = rigs[model]
	if not rig then
		return nil
	end
	local tracks = rig.layers[layerIndex].tracks
	local last = tracks[#tracks]
	if last and not last.stopping then
		return last
	end
	return nil
end

function ClipPlayer.Stop(model: Model, layerIndex: number, fadeOut: number?)
	local rig = rigs[model]
	if not rig then
		return
	end
	for _, track in rig.layers[layerIndex].tracks do
		if not track.stopping then
			track.stopping = true
			track.stopAt = now()
			track.stopFade = math.max(fadeOut or 0.15, 0.01)
			track.stopWeight = track.weight
		end
	end
end

local function clipTime(track): (number, boolean)
	local clip = track.clip
	if track.timeFn then
		return track.timeFn(track.elapsed)
	end
	if track.duration then
		local t = track.elapsed / math.max(track.duration, 1e-3) * clip.Duration
		return math.min(t, clip.Duration), t >= clip.Duration
	end
	local t = track.start + track.elapsed
	if clip.Looped then
		return t % clip.Duration, false
	end
	return math.min(t, clip.Duration), t >= clip.Duration
end

---------------------------------------------------------------- evaluation

local result: { [string]: CFrame } = {}
local level: { [string]: number } = {}
local rootAfter: { [number]: CFrame } = {}

local function evaluate(rig, dt: number)
	table.clear(result)
	table.clear(level)
	local t = now()
	for li = 1, LAYERS do
		local tracks = rig.layers[li].tracks
		local i = 1
		while i <= #tracks do
			local track = tracks[i]
			track.elapsed += dt * track.speed
			local ct, finished = clipTime(track)
			if finished and not track.finished then
				track.finished = true
				if track.autoStop and not track.stopping then
					track.stopping = true
					track.stopAt = t
					track.stopFade = math.max(track.autoStop, 0.01)
					track.stopWeight = track.weight
				end
			end
			local w = track.fadeIn > 0 and math.clamp((t - track.started) / track.fadeIn, 0, 1) or 1
			if track.stopping then
				local k = 1 - (t - track.stopAt) / track.stopFade
				w = math.min(w, track.stopWeight * math.max(k, 0))
				if k <= 0 then
					table.remove(tracks, i)
					continue
				end
			end
			track.weight = w
			if w > 0 then
				local sample = ClipLibrary.Sample(track.clip, ct, track.buffer)
				for joint, cf in sample do
					if rig.joints[joint] then
						local below = result[joint] or IDENTITY
						result[joint] = w >= 1 and cf or below:Lerp(cf, w)
						level[joint] = li
					end
				end
			end
			i += 1
		end
		rootAfter[li] = result.RootJoint or IDENTITY
	end

	-- Pelvis lock (rotation only: the hips still follow the torso's position).
	local rootLevel = level.RootJoint
	if rootLevel then
		local final = result.RootJoint or IDENTITY
		local c1 = rig.rootC1
		for _, hip in Rig.Hips do
			local hipLevel = level[hip] or 0
			local joint = rig.joints[hip]
			if joint and rootLevel > hipLevel then
				local lower = hipLevel > 0 and rootAfter[hipLevel] or IDENTITY
				local delta = (c1 * final:Inverse() * lower * c1:Inverse()).Rotation
				local baseRot = joint.base.Rotation
				result[hip] = baseRot:Inverse() * delta * baseRot * (result[hip] or IDENTITY)
			end
		end
	end

	for name, joint in rig.joints do
		local inst = joint.inst
		if inst.Parent then
			local value = result[name] or IDENTITY
			if joint.frame then
				inst.C0 = joint.frame * value * joint.frame:Inverse() * joint.base
			else
				inst.C0 = joint.base * value
			end
		end
	end
end

-- Steps every rig. Call once per frame (AnimController does, after updating locomotion).
function ClipPlayer.Step(dt: number)
	for model, rig in rigs do
		if not model.Parent then
			rigs[model] = nil
			continue
		end
		refreshGrip(rig)
		evaluate(rig, dt)
	end
end

-- Puts a rig back to its rest pose and forgets it.
function ClipPlayer.Reset(model: Model)
	local rig = rigs[model]
	if not rig then
		return
	end
	for _, joint in rig.joints do
		if joint.inst.Parent then
			(joint.inst :: any).C0 = joint.base
		end
	end
	rigs[model] = nil
end

return ClipPlayer
