-- Reads input, predicts what the server will accept (using the same state rules and
-- the state attributes the server sets), starts the pose/effects at once for
-- responsiveness, and sends the input. The server has the final say; a rejected
-- input comes back as "Reject" and the prediction is cancelled.
--
-- M1: left click (hold to keep swinging) · R: critical · F: tap = parry, hold = block · Q: dodge roll
-- LeftShift (hold) or double-tap W (hold W): sprint. The server decides the speed; sprinting pauses
-- during any action and resumes while the key is still held.
-- C: crouch toggle (slower, no jump). Space or sprint stands you up.
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CombatConfig = require(Shared.CombatConfig)
local CombatStates = require(Shared.CombatStates)
local Net = require(Shared.Net)
local WeaponClasses = require(Shared.WeaponClasses)

local AnimController = require(script.Parent.AnimController)
local Effects = require(script.Parent.Effects)

local player = Players.LocalPlayer

local InputController = {}
InputController.Predicted = {} :: { [number]: boolean }

local inputRemote: RemoteEvent
local seq = 0
local busyUntil = 0 -- local lock so we don't spam inputs before the server's state arrives
local mouseHeld = false

local function getCharacter()
	local character = player.Character
	if not character or not character:GetAttribute("Fighter") then
		return nil
	end
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 then
		return nil
	end
	return character, humanoid
end

local function context(character: Model)
	return {
		StunReason = character:GetAttribute("StunReason"),
		Phase = character:GetAttribute("Phase"),
		AttackKind = character:GetAttribute("AttackKind"),
	}
end

-- The equipped Tool first (it changes instantly on equip), then the server's attribute,
-- which lags one round trip behind. Same order as the server's currentWeaponId.
local function weaponIdOf(character: Model): string?
	local tool = character:FindFirstChildOfClass("Tool")
	local id = (tool and tool:GetAttribute("WeaponId")) or character:GetAttribute("WeaponId")
	return (id and id ~= "") and id or nil
end

local function send(action: string, payload)
	inputRemote:FireServer(action, payload)
end

local function nextSeq(): number
	seq += 1
	return seq
end

local function tryAttack(kind: string)
	local character = getCharacter()
	if not character then
		return
	end
	local t = os.clock()
	if t < busyUntil then
		return
	end
	local serverNow = workspace:GetServerTimeNow()
	if kind == "Critical" and serverNow < (character:GetAttribute("CritReadyAt") or 0) then
		return
	end
	local state = character:GetAttribute("State") or "Idle"
	local ctx = context(character)
	local can = CombatStates.Can(state, kind, ctx)
	local queueable = kind == "M1" and state == "Attacking" and ctx.Phase == "Recovery"
	if not can and not queueable then
		return
	end

	local id = nextSeq()
	if can then
		local index = 1
		if kind == "M1" then
			index = character:GetAttribute("Combo") or 1
			if serverNow - (character:GetAttribute("LastM1") or 0) > CombatConfig.Global.ComboResetTime then
				index = 1
			end
		end
		local weaponId = weaponIdOf(character)
		local attack = WeaponClasses.BuildAttack(weaponId, kind, index)
		local info = {
			Kind = kind,
			Index = attack.Index,
			Class = WeaponClasses.Resolve(weaponId),
			WeaponId = weaponId or "",
			Windup = attack.Windup,
			Active = attack.Active,
			Recovery = attack.Recovery,
		}
		InputController.Predicted[id] = true
		AnimController.PlayAction(character, info)
		Effects.OnAction(character, info)
		busyUntil = t + attack.Windup + attack.Active + attack.Recovery - CombatConfig.Global.InputBuffer
	else
		busyUntil = t + 0.1 -- the server queues it; don't resend every frame
	end
	send(kind, { Seq = id })
end

local function tryDodge()
	local character, humanoid = getCharacter()
	if not character then
		return
	end
	local serverNow = workspace:GetServerTimeNow()
	if serverNow < (character:GetAttribute("DodgeReadyAt") or 0) then
		return
	end
	local state = character:GetAttribute("State") or "Idle"
	-- Allow cancelling our own predicted M1 windup even if the server state hasn't arrived yet.
	if not CombatStates.Can(state, "Dodge", context(character)) then
		return
	end
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart
	local move = humanoid.MoveDirection
	local dir = Vector3.new(move.X, 0, move.Z)
	if dir.Magnitude < 0.1 then
		dir = -root.CFrame.LookVector -- no movement input: backstep
	end
	dir = Vector3.new(dir.X, 0, dir.Z).Unit

	-- Move locally right away (we own our character's physics).
	local D = CombatConfig.Dodge
	local attachment = Instance.new("Attachment")
	attachment.Name = "DodgePush"
	attachment.Parent = root
	local lv = Instance.new("LinearVelocity")
	lv.Name = "DodgePushVelocity"
	lv.Attachment0 = attachment
	lv.RelativeTo = Enum.ActuatorRelativeTo.World
	lv.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane
	lv.PrimaryTangentAxis = Vector3.xAxis
	lv.SecondaryTangentAxis = Vector3.zAxis
	lv.PlaneVelocity = Vector2.new(dir.X, dir.Z) * (D.Distance / D.Duration)
	lv.MaxForce = 1e6
	lv.Parent = root
	Debris:AddItem(attachment, D.Duration)
	Debris:AddItem(lv, D.Duration)

	busyUntil = os.clock() + D.Duration
	AnimController.PlayHeld(character, "Roll", D.Duration)
	Effects.OnDodge(character)
	send("Dodge", { Dir = dir, Seq = nextSeq() })
end

local function blockStart()
	local character = getCharacter()
	if not character then
		return
	end
	local state = character:GetAttribute("State") or "Idle"
	if CombatStates.Can(state, "Block", context(character)) then
		local locked = workspace:GetServerTimeNow() < (character:GetAttribute("ParryLockUntil") or 0)
		if not locked then
			AnimController.PlayHeld(character, "Parry")
		end
	end
	send("BlockStart", {})
end

local function blockEnd()
	send("BlockEnd", {})
end

-- The server cancelled our action (e.g. weapon swap): allow input again right away.
function InputController.ResetBusy()
	busyUntil = 0
end

-- Server said no: undo the prediction.
function InputController.OnReject(model: Model, action: string, rejectedSeq: number?)
	if model ~= player.Character then
		return
	end
	local predicted = rejectedSeq ~= nil and InputController.Predicted[rejectedSeq] == true
	if rejectedSeq then
		InputController.Predicted[rejectedSeq] = nil
	end
	-- A refused queue-resend was never predicted: the swing on screen is the server's real one.
	if not predicted and action ~= "Dodge" then
		return
	end
	busyUntil = 0
	AnimController.Stop(model)
	Effects.CancelCritical(model)
	if action == "Dodge" then
		local root = model:FindFirstChild("HumanoidRootPart")
		if root then
			for _, name in { "DodgePush", "DodgePushVelocity" } do
				local inst = root:FindFirstChild(name)
				if inst then
					inst:Destroy()
				end
			end
		end
	end
end

---------------------------------------------------------------- sprint

local shiftHeld = false
local doubleTapW = false
local lastWPress = 0
local sprintSent = false
local DOUBLE_TAP = 0.3

local function updateSprint(force: boolean?)
	local want = shiftHeld or doubleTapW
	if want ~= sprintSent or force then
		sprintSent = want
		send("Sprint", { On = want })
	end
end

---------------------------------------------------------------- crouch

-- C toggles crouch; Space stands back up. The server owns the state ("Crouching" attribute).
local function setCrouch(on: boolean)
	local character = getCharacter()
	if character and (character:GetAttribute("Crouching") == true) ~= on then
		send("Crouch", { On = on })
	end
end

function InputController.Init()
	inputRemote = Net.Remote("Input")

	UserInputService.InputBegan:Connect(function(input, gameProcessed)
		if gameProcessed then
			return
		end
		if input.UserInputType == Enum.UserInputType.MouseButton1 then
			mouseHeld = true
			tryAttack("M1")
		elseif input.KeyCode == Enum.KeyCode.R then
			tryAttack("Critical")
		elseif input.KeyCode == Enum.KeyCode.F then
			blockStart()
		elseif input.KeyCode == Enum.KeyCode.Q then
			tryDodge()
		elseif input.KeyCode == Enum.KeyCode.C then
			local character = getCharacter()
			setCrouch(not (character and character:GetAttribute("Crouching") == true))
		elseif input.KeyCode == Enum.KeyCode.Space then
			setCrouch(false)
		elseif input.KeyCode == Enum.KeyCode.LeftShift then
			shiftHeld = true
			updateSprint(true) -- always sent: it also stands a crouching fighter up
		elseif input.KeyCode == Enum.KeyCode.W then
			local t = os.clock()
			if t - lastWPress < DOUBLE_TAP then
				doubleTapW = true
				updateSprint()
			end
			lastWPress = t
		end
	end)

	UserInputService.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 then
			mouseHeld = false
		elseif input.KeyCode == Enum.KeyCode.F then
			blockEnd()
		elseif input.KeyCode == Enum.KeyCode.LeftShift then
			shiftHeld = false
			updateSprint()
		elseif input.KeyCode == Enum.KeyCode.W then
			doubleTapW = false
			updateSprint()
		end
	end)

	-- Holding M1 keeps the combo going.
	RunService.Heartbeat:Connect(function()
		if mouseHeld then
			tryAttack("M1")
		end
	end)

	-- New character: clear local locks.
	player.CharacterAdded:Connect(function()
		busyUntil = 0
		mouseHeld = false
		table.clear(InputController.Predicted)
		-- The new fighter starts not sprinting: tell the server again if the key is held.
		task.delay(0.5, updateSprint, true)
	end)
end

return InputController
