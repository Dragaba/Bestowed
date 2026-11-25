local Players=game:GetService("Players")
local ReplicatedStorage=game:GetService("ReplicatedStorage")
local UIS=game:GetService("UserInputService")
local TweenService=game:GetService("TweenService")
local Debris=game:GetService("Debris")

local player=Players.LocalPlayer local mouse=player:GetMouse()
local remotes=ReplicatedStorage:WaitForChild("BestowedRemotes")
local UseTool=remotes:WaitForChild("UseTool") local Combat=remotes:WaitForChild("Combat") local FX=remotes:WaitForChild("FX")
local colors={Fire=Color3.fromRGB(255,105,35),Water=Color3.fromRGB(60,155,255),Wind=Color3.fromRGB(175,255,220)}
local connected={}

local function aim()
 local c=player.Character local h=c and c:FindFirstChild("Head") if not h then return workspace.CurrentCamera.CFrame.LookVector end
 local d=mouse.Hit.Position-h.Position return d.Magnitude>.1 and d.Unit or workspace.CurrentCamera.CFrame.LookVector
end
local function shoulder()
 local c=player.Character if not c then return end
 for _,x in ipairs(c:GetDescendants()) do if x:IsA("Motor6D") and x.Name=="RightShoulder" then return x end end
end
local function pose(frames)
 local m=shoulder() if not m then return end local original=m.Transform
 task.spawn(function()
  for _,f in ipairs(frames) do local tw=TweenService:Create(m,TweenInfo.new(f[1],Enum.EasingStyle.Quad,Enum.EasingDirection.Out),{Transform=f[2]}) tw:Play() tw.Completed:Wait() end
  local tw=TweenService:Create(m,TweenInfo.new(.12,Enum.EasingStyle.Quad,Enum.EasingDirection.Out),{Transform=original}) tw:Play()
 end)
end
local function swordAnim(tool)
 pose({{.08,CFrame.Angles(math.rad(-15),math.rad(15),math.rad(80))},{.10,CFrame.Angles(math.rad(10),math.rad(-35),math.rad(-65))}})
 local g=tool.Grip task.spawn(function() tool.Grip=g*CFrame.Angles(0,0,math.rad(55)) task.wait(.06) tool.Grip=g*CFrame.Angles(0,0,math.rad(-60)) task.wait(.09) tool.Grip=g end)
end
local function castAnim(tool)
 pose({{.10,CFrame.Angles(math.rad(-55),0,math.rad(15))},{.08,CFrame.Angles(math.rad(-85),0,0)}})
 local c=player.Character local hand=c and (c:FindFirstChild("RightHand") or c:FindFirstChild("Right Arm"))
 if hand then local col=colors[tool:GetAttribute("BlessingElement")] or Color3.new(1,1,1) local p=Instance.new("Part") p.Shape=Enum.PartType.Ball p.Size=Vector3.new(.8,.8,.8) p.Material=Enum.Material.Neon p.Color=col p.Anchored=true p.CanCollide=false p.CanQuery=false p.CanTouch=false p.Position=hand.Position p.Parent=workspace Debris:AddItem(p,.18) end
end
local function connect(tool)
 if connected[tool] or not tool:IsA("Tool") then return end connected[tool]=true
 tool.Activated:Connect(function() if tool.Name=="Sword" then swordAnim(tool) else castAnim(tool) end UseTool:FireServer(tool.Name,aim()) end)
 tool.Destroying:Connect(function() connected[tool]=nil end)
end
local backpack=player:WaitForChild("Backpack") backpack.ChildAdded:Connect(connect)
local function scan()
 for _,x in ipairs(backpack:GetChildren()) do connect(x) end local c=player.Character if c then for _,x in ipairs(c:GetChildren()) do connect(x) end end
end
player.CharacterAdded:Connect(function(c) c.ChildAdded:Connect(connect) task.wait(.5) scan() end)
if player.Character then player.Character.ChildAdded:Connect(connect) end scan()

UIS.InputBegan:Connect(function(input,gp) if gp then return end if input.KeyCode==Enum.KeyCode.F then Combat:FireServer("BlockStart") elseif input.KeyCode==Enum.KeyCode.Q then Combat:FireServer("Dodge") end end)
UIS.InputEnded:Connect(function(input) if input.KeyCode==Enum.KeyCode.F then Combat:FireServer("BlockEnd") end end)

local function ball(pos,col,size,life)
 local p=Instance.new("Part") p.Shape=Enum.PartType.Ball p.Size=Vector3.new(size,size,size) p.Position=pos p.Anchored=true p.CanCollide=false p.CanQuery=false p.CanTouch=false p.Material=Enum.Material.Neon p.Color=col p.Parent=workspace Debris:AddItem(p,life)
end
local function beam(a,b,col)
 local d=(b-a).Magnitude if d<.1 then return end local p=Instance.new("Part") p.Anchored=true p.CanCollide=false p.CanQuery=false p.CanTouch=false p.Material=Enum.Material.Neon p.Color=col p.Size=Vector3.new(.55,.55,d) p.CFrame=CFrame.lookAt(a:Lerp(b,.5),b) p.Parent=workspace Debris:AddItem(p,.13) ball(b,col,1.5,.18)
end
FX.OnClientEvent:Connect(function(kind,a,b,c,d)
 if kind=="Blessing" then beam(b,c,d or colors[a] or Color3.new(1,1,1))
 elseif kind=="Parry" then ball(a,Color3.fromRGB(255,240,145),2.2,.18)
 elseif kind=="Block" then ball(a,Color3.fromRGB(145,185,255),1.3,.12)
 elseif kind=="Hit" then ball(a,Color3.fromRGB(255,95,95),1.1,.12)
 elseif kind=="Evade" or kind=="Dodge" then ball(a,Color3.fromRGB(225,225,225),1,.1) end
end)
