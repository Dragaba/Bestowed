-- Bestowed test prototype - server
-- Unified inventory slots 1-10: weapons and blessings occupy the same hotbar.
-- Fire/Water/Wind use the exact same blessing mechanics; only element/VFX data differs.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Debris = game:GetService("Debris")

local remotes = ReplicatedStorage:FindFirstChild("BestowedRemotes") or Instance.new("Folder")
remotes.Name = "BestowedRemotes"
remotes.Parent = ReplicatedStorage

local function remote(className, name)
    local x = remotes:FindFirstChild(name)
    if x then return x end
    x = Instance.new(className)
    x.Name = name
    x.Parent = remotes
    return x
end

local UseSlot = remote("RemoteEvent", "UseSlot")
local CombatInput = remote("RemoteEvent", "CombatInput")
local FX = remote("RemoteEvent", "FX")
local GetInventory = remote("RemoteFunction", "GetInventory")

local INVENTORY = {
    [1] = {Id="Sword", Name="Sword", Type="Weapon", Damage=20, Cooldown=.48, Range=7},
    [2] = {Id="Fire", Name="Fire", Type="Blessing", Element="Fire", Damage=18, Cooldown=1.4, Range=60},
    [3] = {Id="Water", Name="Water", Type="Blessing", Element="Water", Damage=18, Cooldown=1.4, Range=60},
    [4] = {Id="Wind", Name="Wind", Type="Blessing", Element="Wind", Damage=18, Cooldown=1.4, Range=60},
}

local COLORS = {
    Fire = Color3.fromRGB(255,100,35),
    Water = Color3.fromRGB(45,150,255),
    Wind = Color3.fromRGB(175,255,215),
}

local state = {}
local cooldown = {}

local function getChar(player)
    local c = player.Character
    if not c then return end
    local h = c:FindFirstChildOfClass("Humanoid")
    local r = c:FindFirstChild("HumanoidRootPart")
    local head = c:FindFirstChild("Head")
    if not h or h.Health <= 0 or not r or not head then return end
    return c,h,r,head
end

local function ready(player, key, cd)
    cooldown[player] = cooldown[player] or {}
    local t = os.clock()
    if (cooldown[player][key] or 0) > t then return false end
    cooldown[player][key] = t + cd
    return true
end

local function targetHumanoid(inst)
    if not inst then return end
    local m = inst:FindFirstAncestorOfClass("Model")
    if not m then return end
    return m:FindFirstChildOfClass("Humanoid"), m
end

local function canDamage(attacker, hum)
    if not hum or hum.Health <= 0 then return false end
    local model = hum.Parent
    if attacker.Character == model then return false end
    return true
end

local function sword(player, item)
    local c,_,r = getChar(player)
    if not c or not ready(player,item.Id,item.Cooldown) then return end
    local params = OverlapParams.new()
    params.FilterType = Enum.RaycastFilterType.Exclude
    params.FilterDescendantsInstances = {c}
    local cf = r.CFrame * CFrame.new(0,0,-3.5)
    local parts = workspace:GetPartBoundsInBox(cf, Vector3.new(7,6,item.Range), params)
    local seen = {}
    for _,p in ipairs(parts) do
        local hum = targetHumanoid(p)
        if hum and not seen[hum] and canDamage(player,hum) then
            seen[hum] = true
            hum:TakeDamage(item.Damage)
        end
    end
    FX:FireAllClients("Swing", r.Position, r.CFrame.LookVector)
end

local function blessing(player,item,aim)
    local c,_,r,head = getChar(player)
    if not c or typeof(aim) ~= "Vector3" or aim.Magnitude < .2 then return end
    if not ready(player,item.Id,item.Cooldown) then return end
    aim = aim.Unit
    if aim:Dot(r.CFrame.LookVector) < -.7 then return end
    local origin = head.Position + aim*1.6
    local rp = RaycastParams.new()
    rp.FilterType = Enum.RaycastFilterType.Exclude
    rp.FilterDescendantsInstances = {c}
    local hit = workspace:Raycast(origin, aim*item.Range, rp)
    local endpoint = origin + aim*item.Range
    if hit then
        endpoint = hit.Position
        local hum = targetHumanoid(hit.Instance)
        if hum and canDamage(player,hum) then hum:TakeDamage(item.Damage) end
    end
    FX:FireAllClients("Blessing", item.Element, origin, endpoint, COLORS[item.Element])
end

UseSlot.OnServerEvent:Connect(function(player,slot,aim)
    if typeof(slot) ~= "number" then return end
    slot = math.floor(slot)
    if slot < 1 or slot > 10 then return end
    local item = INVENTORY[slot]
    if not item then return end
    if item.Type == "Weapon" then sword(player,item) else blessing(player,item,aim) end
end)

GetInventory.OnServerInvoke = function()
    local t = {}
    for i=1,10 do
        local x = INVENTORY[i]
        t[i] = x and {Name=x.Name, Type=x.Type, Element=x.Element} or {Name=""}
    end
    return t
end

CombatInput.OnServerEvent:Connect(function(player,action)
    local c,h,r = getChar(player)
    if not c then return end
    state[player] = state[player] or {Blocking=false,ParryUntil=0}
    local s = state[player]
    if action == "BlockStart" then
        s.Blocking = true
        s.ParryUntil = os.clock()+.22
        c:SetAttribute("Blocking",true)
    elseif action == "BlockEnd" then
        s.Blocking = false
        c:SetAttribute("Blocking",false)
    elseif action == "Dodge" then
        if ready(player,"Dodge",1.0) then
            r.AssemblyLinearVelocity = r.CFrame.LookVector*48 + Vector3.new(0,r.AssemblyLinearVelocity.Y,0)
            c:SetAttribute("DodgingUntil",os.clock()+.22)
            FX:FireAllClients("Dodge",r.Position)
        end
    end
end)

local function part(parent,name,size,cf,color,material)
    local p=Instance.new("Part")
    p.Name=name
    p.Size=size
    p.CFrame=cf
    p.Anchored=true
    p.Color=color
    p.Material=material or Enum.Material.SmoothPlastic
    p.Parent=parent
    return p
end

local function makeDummy(pos,index)
    local m=Instance.new("Model")
    m.Name="Training Dummy "..index
    m.Parent=workspace
    local root=part(m,"HumanoidRootPart",Vector3.new(2,2,1),CFrame.new(pos),Color3.fromRGB(80,80,80))
    root.Transparency=1
    local torso=part(m,"Torso",Vector3.new(2,2,1),CFrame.new(pos+Vector3.new(0,1,0)),Color3.fromRGB(90,90,100))
    local head=part(m,"Head",Vector3.new(2,1,1),CFrame.new(pos+Vector3.new(0,2.5,0)),Color3.fromRGB(170,145,120))
    local hum=Instance.new("Humanoid")
    hum.MaxHealth=150
    hum.Health=150
    hum.Parent=m
    m.PrimaryPart=root
    hum.Died:Connect(function()
        task.delay(3,function()
            if m.Parent then m:Destroy() end
            makeDummy(pos,index)
        end)
    end)
    task.spawn(function()
        while m.Parent and hum.Health>0 do
            task.wait(1.8)
            local nearest,dist
            for _,plr in ipairs(Players:GetPlayers()) do
                local c,ph,pr = getChar(plr)
                if c then
                    local d=(pr.Position-root.Position).Magnitude
                    if d<9 and (not dist or d<dist) then nearest,dist=plr,d end
                end
            end
            if nearest then
                local c,ph = getChar(nearest)
                if c and ph then
                    local dodging=(c:GetAttribute("DodgingUntil") or 0)>os.clock()
                    local s=state[nearest]
                    if dodging then
                        FX:FireAllClients("Evade",root.Position)
                    elseif s and s.Blocking and s.ParryUntil>os.clock() then
                        FX:FireAllClients("Parry",root.Position)
                        task.wait(.8)
                    elseif s and s.Blocking then
                        ph:TakeDamage(3)
                        FX:FireAllClients("Block",root.Position)
                    else
                        ph:TakeDamage(10)
                        FX:FireAllClients("Hit",root.Position)
                    end
                end
            end
        end
    end)
end

local function buildArena()
    if workspace:FindFirstChild("BestowedTestArena") then return end
    local arena=Instance.new("Folder")
    arena.Name="BestowedTestArena"
    arena.Parent=workspace
    part(arena,"Floor",Vector3.new(120,2,120),CFrame.new(0,-1,0),Color3.fromRGB(47,50,56),Enum.Material.Slate)
    part(arena,"North",Vector3.new(120,16,2),CFrame.new(0,7,-60),Color3.fromRGB(28,30,35),Enum.Material.Slate)
    part(arena,"South",Vector3.new(120,16,2),CFrame.new(0,7,60),Color3.fromRGB(28,30,35),Enum.Material.Slate)
    part(arena,"East",Vector3.new(2,16,120),CFrame.new(60,7,0),Color3.fromRGB(28,30,35),Enum.Material.Slate)
    part(arena,"West",Vector3.new(2,16,120),CFrame.new(-60,7,0),Color3.fromRGB(28,30,35),Enum.Material.Slate)
    local spawn=Instance.new("SpawnLocation")
    spawn.Name="TestSpawn"
    spawn.Size=Vector3.new(8,1,8)
    spawn.CFrame=CFrame.new(0,.5,35)
    spawn.Anchored=true
    spawn.Neutral=true
    spawn.Color=Color3.fromRGB(90,130,95)
    spawn.Parent=arena
    for i,x in ipairs({-16,0,16}) do makeDummy(Vector3.new(x,2,-12),i) end
end

buildArena()

Players.PlayerAdded:Connect(function(p)
    state[p]={Blocking=false,ParryUntil=0}
end)
Players.PlayerRemoving:Connect(function(p)
    state[p]=nil
    cooldown[p]=nil
end)
for _,p in ipairs(Players:GetPlayers()) do state[p]={Blocking=false,ParryUntil=0} end
