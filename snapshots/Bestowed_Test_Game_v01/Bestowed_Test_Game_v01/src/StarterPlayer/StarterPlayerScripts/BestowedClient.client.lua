-- Bestowed test prototype - client
local Players=game:GetService("Players")
local ReplicatedStorage=game:GetService("ReplicatedStorage")
local UIS=game:GetService("UserInputService")
local Debris=game:GetService("Debris")

local player=Players.LocalPlayer
local mouse=player:GetMouse()
local remotes=ReplicatedStorage:WaitForChild("BestowedRemotes")
local UseSlot=remotes:WaitForChild("UseSlot")
local CombatInput=remotes:WaitForChild("CombatInput")
local FX=remotes:WaitForChild("FX")
local GetInventory=remotes:WaitForChild("GetInventory")
local inv=GetInventory:InvokeServer()
local selected=1
local buttons={}

local COLORS={Fire=Color3.fromRGB(255,100,35),Water=Color3.fromRGB(45,150,255),Wind=Color3.fromRGB(175,255,215)}
local keys={
    [Enum.KeyCode.One]=1,[Enum.KeyCode.Two]=2,[Enum.KeyCode.Three]=3,[Enum.KeyCode.Four]=4,[Enum.KeyCode.Five]=5,
    [Enum.KeyCode.Six]=6,[Enum.KeyCode.Seven]=7,[Enum.KeyCode.Eight]=8,[Enum.KeyCode.Nine]=9,[Enum.KeyCode.Zero]=10,
}

local gui=Instance.new("ScreenGui")
gui.Name="BestowedUI"
gui.ResetOnSpawn=false
gui.Parent=player:WaitForChild("PlayerGui")

local bar=Instance.new("Frame")
bar.AnchorPoint=Vector2.new(.5,1)
bar.Position=UDim2.fromScale(.5,.985)
bar.Size=UDim2.new(.92,0,0,64)
bar.BackgroundTransparency=1
bar.Parent=gui
local list=Instance.new("UIListLayout")
list.FillDirection=Enum.FillDirection.Horizontal
list.HorizontalAlignment=Enum.HorizontalAlignment.Center
list.VerticalAlignment=Enum.VerticalAlignment.Center
list.Padding=UDim.new(0,4)
list.Parent=bar

local function refresh()
    for i,b in pairs(buttons) do
        b.BorderSizePixel=(i==selected) and 3 or 1
        b.BackgroundTransparency=(i==selected) and .05 or .22
    end
end

for i=1,10 do
    local data=inv[i]
    local b=Instance.new("TextButton")
    b.Size=UDim2.new(.095,-4,0,58)
    b.BackgroundColor3=Color3.fromRGB(27,28,33)
    if data and data.Element and COLORS[data.Element] then b.BackgroundColor3=COLORS[data.Element]:Lerp(Color3.new(),.68) end
    b.TextColor3=Color3.new(1,1,1)
    b.TextSize=12
    b.TextWrapped=true
    b.Font=Enum.Font.GothamMedium
    b.Text=(i==10 and "0" or tostring(i)).."\n"..((data and data.Name) or "")
    b.Parent=bar
    buttons[i]=b
    b.Activated:Connect(function() selected=i refresh() end)
end
refresh()

local function roundButton(name,text,pos)
    local b=Instance.new("TextButton")
    b.Name=name
    b.AnchorPoint=Vector2.new(1,1)
    b.Position=pos
    b.Size=UDim2.fromOffset(74,74)
    b.BackgroundColor3=Color3.fromRGB(35,37,44)
    b.BackgroundTransparency=.12
    b.Text=text
    b.TextColor3=Color3.new(1,1,1)
    b.Font=Enum.Font.GothamBold
    b.TextSize=15
    b.Parent=gui
    local c=Instance.new("UICorner") c.CornerRadius=UDim.new(1,0) c.Parent=b
    return b
end
local attack=roundButton("Attack","USE",UDim2.new(.98,0,.80,0))
local block=roundButton("Block","BLOCK",UDim2.new(.88,0,.88,0))
local dodge=roundButton("Dodge","DODGE",UDim2.new(.98,0,.91,0))
if not UIS.TouchEnabled then attack.Visible=false block.Visible=false dodge.Visible=false end

local function aim()
    local c=player.Character
    local h=c and c:FindFirstChild("Head")
    if not h then return workspace.CurrentCamera.CFrame.LookVector end
    local target
    if UIS.TouchEnabled then
        target=h.Position+workspace.CurrentCamera.CFrame.LookVector*100
    else
        target=mouse.Hit.Position
    end
    local d=target-h.Position
    return d.Magnitude>.1 and d.Unit or workspace.CurrentCamera.CFrame.LookVector
end
local function use() UseSlot:FireServer(selected,aim()) end
attack.Activated:Connect(use)
dodge.Activated:Connect(function() CombatInput:FireServer("Dodge") end)
block.MouseButton1Down:Connect(function() CombatInput:FireServer("BlockStart") end)
block.MouseButton1Up:Connect(function() CombatInput:FireServer("BlockEnd") end)

UIS.InputBegan:Connect(function(input,gp)
    if gp then return end
    if keys[input.KeyCode] then selected=keys[input.KeyCode] refresh() return end
    if input.UserInputType==Enum.UserInputType.MouseButton1 then use()
    elseif input.KeyCode==Enum.KeyCode.F then CombatInput:FireServer("BlockStart")
    elseif input.KeyCode==Enum.KeyCode.Q then CombatInput:FireServer("Dodge") end
end)
UIS.InputEnded:Connect(function(input,gp)
    if input.KeyCode==Enum.KeyCode.F then CombatInput:FireServer("BlockEnd") end
end)

local function neonBall(pos,color,size,time)
    local p=Instance.new("Part")
    p.Shape=Enum.PartType.Ball p.Size=Vector3.new(size,size,size) p.Position=pos p.Anchored=true p.CanCollide=false p.CanQuery=false p.CanTouch=false
    p.Material=Enum.Material.Neon p.Color=color p.Parent=workspace Debris:AddItem(p,time)
end
local function beam(a,b,color)
    local d=(b-a).Magnitude
    if d<.1 then return end
    local p=Instance.new("Part") p.Anchored=true p.CanCollide=false p.CanQuery=false p.CanTouch=false p.Material=Enum.Material.Neon p.Color=color
    p.Size=Vector3.new(.55,.55,d) p.CFrame=CFrame.lookAt(a:Lerp(b,.5),b) p.Parent=workspace Debris:AddItem(p,.13)
    neonBall(b,color,1.4,.18)
end
FX.OnClientEvent:Connect(function(kind,a,b,c,d)
    if kind=="Blessing" then beam(b,c,d or COLORS[a] or Color3.new(1,1,1))
    elseif kind=="Parry" then neonBall(a,Color3.fromRGB(255,240,140),2.2,.18)
    elseif kind=="Block" then neonBall(a,Color3.fromRGB(140,180,255),1.3,.12)
    elseif kind=="Hit" then neonBall(a,Color3.fromRGB(255,90,90),1.1,.12)
    elseif kind=="Evade" or kind=="Dodge" then neonBall(a,Color3.fromRGB(220,220,220),1,.1) end
end)
