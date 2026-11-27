-- Remote events shared by server and client.
--   Input (client -> server): action name + payload table
--   FX    (server -> clients): event name + args (actions, hits, cancels)
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local NAMES = { "Input", "FX" }

local Net = {}
local folder: Folder? = nil

local function getFolder(): Folder
	if folder then
		return folder
	end
	if RunService:IsServer() then
		local f = ReplicatedStorage:FindFirstChild("Remotes") or Instance.new("Folder")
		f.Name = "Remotes"
		for _, name in NAMES do
			if not f:FindFirstChild(name) then
				local remote = Instance.new("RemoteEvent")
				remote.Name = name
				remote.Parent = f
			end
		end
		f.Parent = ReplicatedStorage
		folder = f
	else
		folder = ReplicatedStorage:WaitForChild("Remotes") :: Folder
	end
	return folder :: Folder
end

function Net.Remote(name: string): RemoteEvent
	return getFolder():WaitForChild(name) :: RemoteEvent
end

return Net
