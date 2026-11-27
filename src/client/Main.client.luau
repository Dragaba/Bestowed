-- Client entry point: wires the FX remote to animations and effects.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage:WaitForChild("Shared").Net)

local AnimController = require(script.Parent.AnimController)
local Effects = require(script.Parent.Effects)
local HUD = require(script.Parent.HUD)
local InputController = require(script.Parent.InputController)

local player = Players.LocalPlayer

AnimController.Init()
Effects.Init()
HUD.Init()
InputController.Init()

Net.Remote("FX").OnClientEvent:Connect(function(event: string, ...)
	if event == "Action" then
		local model, info = ...
		if not model then
			return
		end
		-- Our own predicted attack already started locally.
		if model == player.Character and info.Seq and InputController.Predicted[info.Seq] then
			InputController.Predicted[info.Seq] = nil
			return
		end
		AnimController.PlayAction(model, info)
		Effects.OnAction(model, info)
	elseif event == "Hit" then
		local victim, attacker, kind, position = ...
		if victim and attacker then
			Effects.OnHit(victim, attacker, kind, position)
		end
	elseif event == "Dodge" then
		local model = ...
		if model and model ~= player.Character then
			Effects.OnDodge(model)
		end
	elseif event == "Cancel" then
		local model = ...
		if model then
			AnimController.Stop(model)
			Effects.CancelCritical(model)
			if model == player.Character then
				InputController.ResetBusy()
			end
		end
	elseif event == "Reject" then
		InputController.OnReject(...)
	end
end)
