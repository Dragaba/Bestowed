-- Drives the clip player for every fighter on this client (players and NPCs; nothing replicates).
--   * Locomotion: Idle / Walk / Run / Jump / Fall / Crouch / CrouchWalk from the character's
--     velocity, floor and the server's "Sprinting" and "Crouching" attributes. Sheathed or unarmed: the Default set. Weapon out: that
--     weapon's set chain (weapon -> class -> Default).
--   * Hold: the weapon stance ("Hold") while a Tool is equipped, except while running.
--   * Actions: attacks (from Action events, time-warped to the server timing), Equip / Unequip
--     (Tool added to / removed from the character) and held states (block, parry, roll, stun)
--     from the State attribute.
-- Clips come from ClipLibrary; a slot no set provides falls back to the procedural Poses.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Animations = require(Shared.Animations)
local ClipLibrary = require(Shared.ClipLibrary)
local CombatConfig = require(Shared.CombatConfig)
local Rig = require(Shared.Rig)

local ClipPlayer = require(script.Parent.ClipPlayer)
local Poses = require(script.Parent.Poses)

local L = ClipPlayer.Layer

local AnimController = {}

-- Reference speeds the Walk / Run clips are authored for (playback scales with the real speed).
AnimController.WalkReference = CombatConfig.Speeds.Idle
AnimController.RunReference = CombatConfig.Speeds.Run
AnimController.CrouchReference = CombatConfig.Speeds.Crouch
AnimController.MaxDistance = 250 -- fighters further than this from the camera are not animated

local states: { [Model]: any } = setmetatable({}, { __mode = "k" }) :: any

---------------------------------------------------------------- pose fallbacks -> clips

local poseClips: { [string]: any } = {}

local function toJointDegrees(joint: string, deg): { number }
	if joint == "RightGrip" then
		return { deg[1], deg[2], deg[3] }
	end
	local x = deg[1]
	if joint == "RootJoint" or joint == "Neck" then
		x = -x
	end
	local o = CFrame.Angles(math.rad(x), math.rad(deg[2]), math.rad(deg[3]))
	local f = (Rig.RestC0[joint] or CFrame.identity).Rotation
	local rx, ry, rz = (f:Inverse() * o * f):ToEulerAnglesXYZ()
	return { math.deg(rx), math.deg(ry), math.deg(rz) }
end

local function convertPose(pose, armed: boolean)
	local out = {}
	for joint, deg in pose do
		if armed and joint == "Right Shoulder" then
			local base = Poses.ArmedBase[joint]
			local o = CFrame.Angles(math.rad(deg[1]), math.rad(deg[2]), math.rad(deg[3]))
				* CFrame.Angles(math.rad(base[1]), math.rad(base[2]), math.rad(base[3]))
			local rx, ry, rz = o:ToEulerAnglesXYZ()
			deg = { math.deg(rx), math.deg(ry), math.deg(rz) }
		end
		out[joint] = { Rot = toJointDegrees(joint, deg), Ease = "Quad.InOut" }
	end
	return out
end

-- mode "attack": Windup -> Strike with the WindupEnd / StrikeEnd markers; "hold": one held pose.
local function poseClip(poseName: string, mode: string)
	local key = poseName .. "/" .. mode
	if poseClips[key] ~= nil then
		return poseClips[key] or nil
	end
	local pose = Poses[poseName]
	local clip = nil
	if pose and mode == "attack" and pose.Windup and pose.Strike then
		local windup = convertPose(pose.Windup, pose.Armed == true)
		local strike = convertPose(pose.Strike, pose.Armed == true)
		for joint in windup do
			strike[joint] = strike[joint] or { Rot = { 0, 0, 0 } }
		end
		for joint in strike do
			windup[joint] = windup[joint] or { Rot = { 0, 0, 0 } }
		end
		clip = ClipLibrary.FromData({
			Duration = 1,
			Looped = false,
			Markers = { WindupEnd = 0.4, StrikeEnd = 0.6 },
			Keyframes = {
				{ Time = 0.4, Poses = windup },
				{ Time = 0.6, Poses = strike },
			},
		}, "Poses", poseName)
	elseif pose and pose.Hold then
		clip = ClipLibrary.FromData({
			Duration = 0.1,
			Looped = false,
			Markers = {},
			Keyframes = { { Time = 0, Poses = convertPose(pose.Hold, pose.Armed == true) } },
		}, "Poses", poseName)
	end
	if clip then
		clip.IsPose = true
		clip.IsAttack = mode == "attack"
	end
	poseClips[key] = clip or false
	return clip
end

-- The clip for a slot along a chain, or the fallback pose turned into a clip.
local function resolve(chain: { string }, clipName: string, mode: string)
	local clip = ClipLibrary.Find(chain, clipName)
	if clip then
		return clip
	end
	local poseName = Animations.FallbackPose(chain, clipName)
	if poseName then
		return poseClip(poseName, mode)
	end
	return nil
end
AnimController.Resolve = resolve

---------------------------------------------------------------- per-fighter state

-- The equipped weapon id (nil = unarmed) and whether a weapon is drawn.
local function weaponOf(model: Model): (string?, boolean)
	local tool = model:FindFirstChildOfClass("Tool")
	local id = tool and tool:GetAttribute("WeaponId")
	if type(id) == "string" and id ~= "" then
		return id, true
	end
	return nil, false
end

local function getState(model: Model)
	local s = states[model]
	if not s then
		s = {
			model = model,
			humanoid = model:FindFirstChildOfClass("Humanoid"),
			root = model:FindFirstChild("HumanoidRootPart"),
			lastState = "Idle",
			airSince = nil,
			action = nil, -- "attack" | "held" | "oneshot"
		}
		states[model] = s
		ClipPlayer.GetRig(model)
	end
	return s
end

local function playAction(model: Model, clip, opts, kind: string)
	local s = getState(model)
	s.action = kind
	opts.name = opts.name or clip.Name
	return ClipPlayer.Play(model, L.Action, clip, opts)
end

---------------------------------------------------------------- public API

-- An attack started. info: { Kind, Index, Class, WeaponId, Windup, Active, Recovery }
function AnimController.PlayAction(model: Model, info)
	local weaponId = (info.WeaponId and info.WeaponId ~= "") and info.WeaponId or nil
	local clip = resolve(ClipLibrary.Chain(weaponId), Animations.AttackClip(info.Kind, info.Index), "attack")
	if not clip then
		AnimController.Release(model)
		return
	end
	local windup, active, recovery = info.Windup, info.Active, info.Recovery
	playAction(model, clip, {
		fadeIn = clip.IsPose and math.max(windup * 0.8, 0.05) or 0.06,
		timeFn = function(elapsed)
			return ClipLibrary.AttackTime(clip, elapsed, windup, active, recovery)
		end,
		autoStop = 0.25,
	}, "attack")
end

-- A held action ("Block", "Parry", "Roll", "Hitstun", "Stagger", "GuardBroken").
-- duration stretches the whole clip to that many seconds and then releases it.
function AnimController.PlayHeld(model: Model, clipName: string, duration: number?)
	local s = getState(model)
	local current = ClipPlayer.Current(model, L.Action)
	if current and current.name == clipName and s.action == "held" and os.clock() - current.started < 0.3 then
		return -- already playing (our own prediction, then the server's state)
	end
	local weaponId = weaponOf(model)
	local clip = resolve(ClipLibrary.Chain(weaponId), clipName, "hold")
	if not clip then
		AnimController.Release(model)
		return
	end
	playAction(model, clip, {
		fadeIn = 0.08,
		duration = (duration and not clip.Looped) and duration or nil,
		autoStop = duration and 0.12 or nil,
		name = clipName,
	}, "held")
end

-- A one-shot at natural speed that ends by itself (Equip / Unequip). No clip: nothing plays.
function AnimController.PlayOneShot(model: Model, clipName: string, weaponId: string?)
	local clip = ClipLibrary.Find(ClipLibrary.Chain(weaponId), clipName)
	if not clip then
		return
	end
	playAction(model, clip, { fadeIn = 0.08, autoStop = 0.2, name = clipName }, "oneshot")
end

function AnimController.Release(model: Model)
	if states[model] then
		states[model].action = nil
	end
	ClipPlayer.Stop(model, L.Action, 0.15)
end

-- Cancels the current action (weapon switch, rejected input).
function AnimController.Stop(model: Model)
	if states[model] then
		states[model].action = nil
	end
	ClipPlayer.Stop(model, L.Action, 0.1)
end

---------------------------------------------------------------- locomotion + hold (every frame)

local function updateLocomotion(s)
	local model, humanoid, root = s.model, s.humanoid, s.root
	if not humanoid or not root or not root.Parent then
		return
	end
	local weaponId, drawn = weaponOf(model)
	local velocity = root.AssemblyLinearVelocity
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude

	if humanoid.FloorMaterial == Enum.Material.Air then
		s.airSince = s.airSince or os.clock()
	else
		s.airSince = nil
	end
	local name
	-- A real jump (fast upward) plays Jump at once: the rise only lasts ~0.25 s. Other air time
	-- (stepping off a ledge, small bumps) waits 0.1 s so the legs don't flicker into Fall.
	if s.airSince and velocity.Y > 8 then
		name = "Jump"
	elseif s.airSince and os.clock() - s.airSince > 0.1 then
		name = velocity.Y > 1 and "Jump" or "Fall"
	elseif model:GetAttribute("Crouching") then
		name = speed < 0.75 and "Crouch" or "CrouchWalk"
	elseif speed < 0.75 then
		name = "Idle"
	elseif model:GetAttribute("Sprinting") and speed > (AnimController.WalkReference + AnimController.RunReference) / 2 then
		name = "Run"
	else
		name = "Walk"
	end

	local airborne = name == "Jump" or name == "Fall"
	local chain = airborne and ClipLibrary.Chain(weaponId) or ClipLibrary.LocomotionChain(weaponId, drawn)
	local clip = ClipLibrary.Find(chain, name)
	if not clip and (name == "Crouch" or name == "CrouchWalk") then
		name = name == "Crouch" and "Idle" or "Walk" -- no crouch clip in this chain: stand
		clip = ClipLibrary.Find(chain, name)
	end
	if not clip and airborne then
		clip = ClipLibrary.Find(ClipLibrary.LocomotionChain(weaponId, drawn), "Idle")
	end
	local current = ClipPlayer.Current(model, L.Locomotion)
	if clip and (not current or current.clip ~= clip) then
		local start = 0
		-- Walk <-> Run <-> CrouchWalk keep the step phase so the feet don't jump.
		local stepping = name == "Walk" or name == "Run" or name == "CrouchWalk"
		if current and current.clip.Looped and clip.Looped and stepping then
			local phase = ((current.start + current.elapsed) % current.clip.Duration) / current.clip.Duration
			start = phase * clip.Duration
		end
		current = ClipPlayer.Play(model, L.Locomotion, clip, {
			fadeIn = airborne and 0.1 or 0.2,
			start = start,
			name = name,
		})
	elseif not clip and current then
		ClipPlayer.Stop(model, L.Locomotion, 0.2)
		current = nil
	end
	if current then
		if name == "Walk" then
			current.speed = math.clamp(speed / AnimController.WalkReference, 0.4, 1.6)
		elseif name == "Run" then
			current.speed = math.clamp(speed / AnimController.RunReference, 0.6, 1.5)
		elseif name == "CrouchWalk" then
			current.speed = math.clamp(speed / AnimController.CrouchReference, 0.4, 1.6)
		else
			current.speed = 1
		end
	end

	-- Hold stance: weapon out and not running.
	local hold = nil
	if drawn and name ~= "Run" then
		hold = resolve(ClipLibrary.Chain(weaponId), "Hold", "hold")
	end
	local currentHold = ClipPlayer.Current(model, L.Hold)
	if hold and (not currentHold or currentHold.clip ~= hold) then
		ClipPlayer.Play(model, L.Hold, hold, { fadeIn = 0.2, name = "Hold" })
	elseif not hold and currentHold then
		ClipPlayer.Stop(model, L.Hold, 0.2)
	end
end

---------------------------------------------------------------- state -> held actions

local function onStateChanged(model: Model)
	local s = getState(model)
	local state = model:GetAttribute("State") or "Idle"
	local prev = s.lastState
	s.lastState = state

	if state == "Blocking" then
		AnimController.PlayHeld(model, "Block")
	elseif state == "Parrying" then
		AnimController.PlayHeld(model, "Parry")
	elseif state == "Rolling" then
		AnimController.PlayHeld(model, "Roll", CombatConfig.Dodge.Duration)
	elseif state == "Stunned" then
		if model:GetAttribute("StunReason") == "Parried" then
			AnimController.PlayHeld(model, "Stagger")
		else
			AnimController.PlayHeld(model, "Hitstun")
		end
	elseif state == "GuardBroken" then
		AnimController.PlayHeld(model, "GuardBroken")
	elseif state == "Idle" then
		-- An attack or a one-shot finishes on its own; held states are released now.
		if prev ~= "Attacking" and s.action == "held" then
			AnimController.Release(model)
		end
	end
end

local function track(model: Model)
	if states[model] and states[model].connected then
		return
	end
	model:WaitForChild("Torso", 10)
	model:WaitForChild("HumanoidRootPart", 10)
	if not model.Parent then
		return
	end
	ClipPlayer.Reset(model) -- re-read the joints now that the rig is complete
	states[model] = nil
	local s = getState(model)
	s.connected = true

	model:GetAttributeChangedSignal("State"):Connect(function()
		onStateChanged(model)
	end)
	-- StunReason can arrive after State in the same frame.
	model:GetAttributeChangedSignal("StunReason"):Connect(function()
		if model:GetAttribute("State") == "Stunned" then
			onStateChanged(model)
		end
	end)
	-- Equip / unequip (cosmetic; the server's cancel logic is separate).
	model.ChildAdded:Connect(function(child)
		if child:IsA("Tool") and s.action ~= "attack" then
			AnimController.PlayOneShot(model, "Equip", child:GetAttribute("WeaponId"))
		end
	end)
	model.ChildRemoved:Connect(function(child)
		if child:IsA("Tool") and model.Parent and s.action ~= "attack" then
			AnimController.PlayOneShot(model, "Unequip", child:GetAttribute("WeaponId"))
		end
	end)
	-- Apply the state it already has (e.g. the Blocker NPC is Blocking from the start).
	if (model:GetAttribute("State") or "Idle") ~= "Idle" then
		onStateChanged(model)
	end
end

function AnimController.Init()
	for _, model in CollectionService:GetTagged("Fighter") do
		task.spawn(track, model)
	end
	CollectionService:GetInstanceAddedSignal("Fighter"):Connect(function(model)
		task.spawn(track, model)
	end)

	RunService.RenderStepped:Connect(function(dt)
		local camera = workspace.CurrentCamera
		local eye = camera and camera.CFrame.Position or Vector3.zero
		for model, s in states do
			if not model.Parent then
				states[model] = nil
				continue
			end
			if s.connected and s.root and (s.root.Position - eye).Magnitude < AnimController.MaxDistance then
				updateLocomotion(s)
			end
		end
		ClipPlayer.Step(dt)
	end)
end

return AnimController
