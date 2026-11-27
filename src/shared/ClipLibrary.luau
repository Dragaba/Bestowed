-- Finds, loads and samples keyframe clips (src/shared/AnimationClips/<Set>/<Clip>.luau).
--
-- Discovery is by convention, nothing is registered by hand: every Folder under AnimationClips
-- is a set and every ModuleScript in it is a clip named after the file. Sets are looked up along
-- a chain, the first set that has the clip wins:
--   armed (a Tool):    <weapon id>  ->  <class>  ->  Fists  ->  Shared  ->  Default
--   unarmed (Fists):   Fists  ->  Shared  ->  Default
-- Locomotion (Idle / Walk / Run) uses its own chain:
--   weapon drawn:      <weapon id>  ->  <class>  ->  Default
--   sheathed / fists:  Default
-- When no set has the clip, callers fall back to the procedural Poses (client).
--
-- Clip module format (written by animation/export_clips.py):
--   Duration  seconds;  Looped  boolean
--   Joints    the joints this clip keys (only those are driven; others show the layers below)
--   Markers   { [name] = seconds }  (attack clips need WindupEnd and StrikeEnd)
--   Keyframes { { Time, Poses = { [joint] = { Rot = {x, y, z}, Pos = {x, y, z}?, Ease = "Cubic.Out" } } } }
--     Rot: degrees, applied as CFrame.Angles(x, y, z) in the joint's frame (see Rig.luau).
--     Pos: studs in the joint's frame (normally only RootJoint).
--     Ease: easing of the segment from this key to the same joint's next key.
--           "Linear", "Constant", or "<Style>.<In|Out|InOut>" with a Roblox EasingStyle name.
local TweenService = game:GetService("TweenService")

local WeaponData = require(script.Parent.WeaponData)

local ClipLibrary = {}

ClipLibrary.AttackClips = { M1_1 = true, M1_2 = true, M1_3 = true, M1_4 = true, M1_5 = true, Critical = true }

local root: Instance? = script.Parent:FindFirstChild("AnimationClips")
local cache: { [string]: { [string]: any } } = {}

local function invalidate()
	table.clear(cache)
end
if root then
	root.DescendantAdded:Connect(invalidate)
	root.DescendantRemoving:Connect(invalidate)
end

---------------------------------------------------------------- chains

function ClipLibrary.Chain(weaponId: string?): { string }
	local weapon = WeaponData.Resolve(weaponId)
	if weapon.Unarmed then
		return { "Fists", "Shared", "Default" }
	end
	return { weaponId :: string, weapon.Class, "Fists", "Shared", "Default" }
end

function ClipLibrary.LocomotionChain(weaponId: string?, drawn: boolean): { string }
	local weapon = WeaponData.Resolve(weaponId)
	if not drawn or weapon.Unarmed then
		return { "Default" }
	end
	return { weaponId :: string, weapon.Class, "Default" }
end

---------------------------------------------------------------- loading

local function parseEase(ease: string?)
	if ease == nil or ease == "Linear" then
		return Enum.EasingStyle.Linear, Enum.EasingDirection.In, false
	elseif ease == "Constant" then
		return Enum.EasingStyle.Linear, Enum.EasingDirection.In, true
	end
	local styleName, dirName = string.match(ease, "^(%a+)%.(%a+)$")
	local okStyle, style = pcall(function()
		return (Enum.EasingStyle :: any)[styleName or ease]
	end)
	local okDir, dir = pcall(function()
		return (Enum.EasingDirection :: any)[dirName or "Out"]
	end)
	if not okStyle or not style then
		style = Enum.EasingStyle.Linear
	end
	if not okDir or not dir then
		dir = Enum.EasingDirection.Out
	end
	return style, dir, false
end

local function compile(data, setName: string, clipName: string)
	if type(data) ~= "table" or type(data.Keyframes) ~= "table" or type(data.Duration) ~= "number" then
		warn(string.format("[ClipLibrary] %s/%s is not a valid clip", setName, clipName))
		return nil
	end
	local clip = {
		Name = clipName,
		Set = setName,
		Duration = math.max(data.Duration, 1e-3),
		Looped = data.Looped == true,
		Markers = data.Markers or {},
		Joints = {},
		Tracks = {},
		IsAttack = ClipLibrary.AttackClips[clipName] == true,
	}
	for _, key in data.Keyframes do
		for joint, pose in key.Poses or {} do
			local track = clip.Tracks[joint]
			if not track then
				track = {}
				clip.Tracks[joint] = track
				table.insert(clip.Joints, joint)
			end
			local rot = pose.Rot or { 0, 0, 0 }
			local pos = pose.Pos
			local style, dir, constant = parseEase(pose.Ease)
			table.insert(track, {
				t = key.Time,
				rx = math.rad(rot[1]),
				ry = math.rad(rot[2]),
				rz = math.rad(rot[3]),
				px = pos and pos[1] or 0,
				py = pos and pos[2] or 0,
				pz = pos and pos[3] or 0,
				style = style,
				dir = dir,
				constant = constant,
			})
		end
	end
	for _, track in clip.Tracks do
		table.sort(track, function(a, b)
			return a.t < b.t
		end)
	end
	if clip.IsAttack then
		local w, s = clip.Markers.WindupEnd, clip.Markers.StrikeEnd
		if type(w) ~= "number" or type(s) ~= "number" or not (w > 0 and s > w and s <= clip.Duration) then
			warn(string.format("[ClipLibrary] %s/%s: attack clips need markers 0 < WindupEnd < StrikeEnd <= Duration", setName, clipName))
			return nil
		end
	end
	return clip
end

-- The compiled clip, or nil if that set doesn't have it.
function ClipLibrary.Get(setName: string, clipName: string)
	local set = cache[setName]
	if not set then
		set = {}
		cache[setName] = set
	end
	local cached = set[clipName]
	if cached ~= nil then
		return cached or nil
	end
	local clip = nil
	local folder = root and root:FindFirstChild(setName)
	local module = folder and folder:FindFirstChild(clipName)
	if module and module:IsA("ModuleScript") then
		local ok, data = pcall(require, module)
		if ok then
			clip = compile(data, setName, clipName)
		else
			warn(string.format("[ClipLibrary] %s/%s failed to load: %s", setName, clipName, tostring(data)))
		end
	end
	set[clipName] = clip or false
	return clip
end

-- First clip with this name along a chain of sets.
function ClipLibrary.Find(chain: { string }, clipName: string)
	for _, setName in chain do
		local clip = ClipLibrary.Get(setName, clipName)
		if clip then
			return clip
		end
	end
	return nil
end

-- Every set folder and its clip names (debugging / tooling).
function ClipLibrary.List(): { [string]: { string } }
	local out = {}
	if root then
		for _, folder in root:GetChildren() do
			local names = {}
			for _, m in folder:GetChildren() do
				if m:IsA("ModuleScript") then
					table.insert(names, m.Name)
				end
			end
			table.sort(names)
			out[folder.Name] = names
		end
	end
	return out
end

-- Builds a clip from already-compiled-shaped data (used for the procedural Pose fallbacks).
function ClipLibrary.FromData(data, setName: string, clipName: string)
	return compile(data, setName, clipName)
end

---------------------------------------------------------------- sampling

local function lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end

local function keyCFrame(k): CFrame
	return CFrame.new(k.px, k.py, k.pz) * CFrame.Angles(k.rx, k.ry, k.rz)
end

local function blendKeys(a, b, alpha: number): CFrame
	if a.constant then
		return keyCFrame(a)
	end
	local e = a.style == Enum.EasingStyle.Linear and alpha or TweenService:GetValue(alpha, a.style, a.dir)
	return CFrame.new(lerp(a.px, b.px, e), lerp(a.py, b.py, e), lerp(a.pz, b.pz, e))
		* CFrame.Angles(lerp(a.rx, b.rx, e), lerp(a.ry, b.ry, e), lerp(a.rz, b.rz, e))
end

-- Value of one joint track at clip time t (seconds).
function ClipLibrary.SampleTrack(clip, track, t: number): CFrame
	local n = #track
	local first, last = track[1], track[n]
	if n == 1 then
		return keyCFrame(first)
	end
	if t <= first.t then
		if clip.Looped and first.t > 0 then
			local span = clip.Duration - last.t + first.t
			return blendKeys(last, first, span > 0 and (t + clip.Duration - last.t) / span or 1)
		end
		return keyCFrame(first)
	end
	if t >= last.t then
		if clip.Looped and last.t < clip.Duration then
			local span = clip.Duration - last.t + first.t
			return blendKeys(last, first, span > 0 and (t - last.t) / span or 1)
		end
		return keyCFrame(last)
	end
	-- Few keys per track: a linear scan is fine.
	for i = 1, n - 1 do
		local a, b = track[i], track[i + 1]
		if t < b.t then
			local span = b.t - a.t
			return blendKeys(a, b, span > 0 and (t - a.t) / span or 1)
		end
	end
	return keyCFrame(last)
end

-- Fills out[joint] = CFrame for every joint the clip keys.
function ClipLibrary.Sample(clip, t: number, out: { [string]: CFrame })
	if clip.Looped then
		t = t % clip.Duration
	end
	for joint, track in clip.Tracks do
		out[joint] = ClipLibrary.SampleTrack(clip, track, t)
	end
	return out
end

-- Attack time warp: real time since the attack started -> clip time, so the clip's WindupEnd
-- marker lands exactly at `windup`, StrikeEnd at windup + active, and the rest of the clip is
-- stretched over `recovery`. Returns the clip time and whether the attack is over.
function ClipLibrary.AttackTime(clip, elapsed: number, windup: number, active: number, recovery: number): (number, boolean)
	local w = clip.Markers.WindupEnd
	local s = clip.Markers.StrikeEnd
	local d = clip.Duration
	if elapsed < windup then
		return elapsed / math.max(windup, 1e-3) * w, false
	elseif elapsed < windup + active then
		return w + (elapsed - windup) / math.max(active, 1e-3) * (s - w), false
	elseif elapsed < windup + active + recovery then
		return s + (elapsed - windup - active) / math.max(recovery, 1e-3) * (d - s), false
	end
	return d, true
end

return ClipLibrary
