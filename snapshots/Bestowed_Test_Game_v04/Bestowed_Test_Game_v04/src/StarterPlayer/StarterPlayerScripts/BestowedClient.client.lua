local Players=game:GetService("Players")
local ReplicatedStorage=game:GetService("ReplicatedStorage")
local UIS=game:GetService("UserInputService")
local RunService=game:GetService("RunService")
local TweenService=game:GetService("TweenService")
local Debris=game:GetService("Debris")

local player=Players.LocalPlayer
local mouse=player:GetMouse()
local remotes=ReplicatedStorage:WaitForChild("BestowedRemotes")
local UseTool=remotes:WaitForChild("UseTool")
local Combat=remotes:WaitForChild("Combat")
local FX=remotes:WaitForChild("FX")

local colors={
 Fire=Color3.fromRGB(255,105,35),
 Water=Color3.fromRGB(60,155,255),
 Wind=Color3.fromRGB(175,255,220),
}

local connected={}

local function aim()
 local c=player.Character
 local h=c and c:FindFirstChild("Head")
 if not h then return workspace.CurrentCamera.CFrame.LookVector end
 local d=mouse.Hit.Position-h.Position
 return d.Magnitude>.1 and d.Unit or workspace.CurrentCamera.CFrame.LookVector
end

-- PROCEDURAL COMBAT ANIMATOR
-- This writes Motor6D.Transform every render frame while an action is active.
-- That makes the pose visible even while Roblox's default Animate script is running.

local blocking=false
local actionName=nil
local actionStarted=0
local actionDuration=0
local controlledMotors={}

local function normalized(s)
 return string.lower(s):gsub(" ","")
end

local function findMotor(label)
 local c=player.Character
 if not c then return nil end

 local candidates
 if label=="Core" then
  candidates={"Waist","RootJoint","Root"}
 else
  candidates={label}
 end

 for _,candidate in ipairs(candidates) do
  local wanted=normalized(candidate)
  for _,obj in ipairs(c:GetDescendants()) do
   if obj:IsA("Motor6D") and normalized(obj.Name)==wanted then
    return obj
   end
  end
 end
end

local function blendPose(a,b,t)
 t=math.clamp(t,0,1)
 local out={}
 local names={"Core","RightShoulder","LeftShoulder","RightHip","LeftHip"}
 for _,name in ipairs(names) do
  local ca=a[name] or CFrame.new()
  local cb=b[name] or CFrame.new()
  out[name]=ca:Lerp(cb,t)
 end
 return out
end

local IDLE={}
local BLOCK={
 Core=CFrame.Angles(math.rad(-8),0,0),
 RightShoulder=CFrame.Angles(math.rad(-72),math.rad(-12),math.rad(58)),
 LeftShoulder=CFrame.Angles(math.rad(-66),math.rad(12),math.rad(-58)),
 RightHip=CFrame.Angles(math.rad(9),0,0),
 LeftHip=CFrame.Angles(math.rad(9),0,0),
}

local PARRY_WINDUP={
 Core=CFrame.Angles(math.rad(-10),math.rad(-22),0),
 RightShoulder=CFrame.Angles(math.rad(-115),math.rad(15),math.rad(95)),
 LeftShoulder=CFrame.Angles(math.rad(-48),math.rad(12),math.rad(-45)),
 RightHip=CFrame.Angles(math.rad(8),math.rad(12),0),
 LeftHip=CFrame.Angles(math.rad(8),math.rad(12),0),
}

local PARRY_STRIKE={
 Core=CFrame.Angles(math.rad(-6),math.rad(32),math.rad(-4)),
 RightShoulder=CFrame.Angles(math.rad(-40),math.rad(-65),math.rad(-95)),
 LeftShoulder=CFrame.Angles(math.rad(-85),math.rad(20),math.rad(-25)),
 RightHip=CFrame.Angles(math.rad(4),math.rad(-18),0),
 LeftHip=CFrame.Angles(math.rad(4),math.rad(-18),0),
}

local DODGE_CROUCH={
 Core=CFrame.new(0,-0.28,0)*CFrame.Angles(math.rad(-32),0,0),
 RightShoulder=CFrame.Angles(math.rad(28),0,math.rad(32)),
 LeftShoulder=CFrame.Angles(math.rad(28),0,math.rad(-32)),
 RightHip=CFrame.Angles(math.rad(42),0,math.rad(8)),
 LeftHip=CFrame.Angles(math.rad(42),0,math.rad(-8)),
}

local DODGE_DASH={
 Core=CFrame.new(0,-0.42,0.12)*CFrame.Angles(math.rad(-58),0,0),
 RightShoulder=CFrame.Angles(math.rad(72),0,math.rad(24)),
 LeftShoulder=CFrame.Angles(math.rad(72),0,math.rad(-24)),
 RightHip=CFrame.Angles(math.rad(58),0,math.rad(12)),
 LeftHip=CFrame.Angles(math.rad(58),0,math.rad(-12)),
}

local function setAction(name,duration)
 actionName=name
 actionStarted=os.clock()
 actionDuration=duration
end

local function getActionPose()
 if not actionName then
  return blocking and BLOCK or nil
 end

 local elapsed=os.clock()-actionStarted
 local p=elapsed/actionDuration

 if p>=1 then
  actionName=nil
  return blocking and BLOCK or nil
 end

 if actionName=="Parry" then
  if p<.22 then
   return blendPose(BLOCK,PARRY_WINDUP,p/.22)
  elseif p<.52 then
   return blendPose(PARRY_WINDUP,PARRY_STRIKE,(p-.22)/.30)
  else
   local target=blocking and BLOCK or IDLE
   return blendPose(PARRY_STRIKE,target,(p-.52)/.48)
  end
 elseif actionName=="Dodge" then
  if p<.18 then
   return blendPose(IDLE,DODGE_CROUCH,p/.18)
  elseif p<.64 then
   return blendPose(DODGE_CROUCH,DODGE_DASH,(p-.18)/.46)
  else
   local target=blocking and BLOCK or IDLE
   return blendPose(DODGE_DASH,target,(p-.64)/.36)
  end
 end

 return nil
end

local function applyPose(pose)
 local nowControlled={}

 if pose then
  for name,cf in pairs(pose) do
   local m=findMotor(name)
   if m then
    m.Transform=cf
    nowControlled[m]=true
   end
  end
 end

 for m in pairs(controlledMotors) do
  if not nowControlled[m] and m.Parent then
   m.Transform=CFrame.new()
  end
 end

 controlledMotors=nowControlled
end

RunService:BindToRenderStep(
 "BestowedCombatPose",
 Enum.RenderPriority.Character.Value+20,
 function()
  applyPose(getActionPose())
 end
)

local function blockPose(on)
 blocking=on
end

local function parryAnim()
 setAction("Parry",.42)

 local camera=workspace.CurrentCamera
 if camera then
  local original=camera.FieldOfView
  local out=TweenService:Create(camera,TweenInfo.new(.07),{FieldOfView=original+7})
  out:Play()
  task.delay(.08,function()
   if camera then TweenService:Create(camera,TweenInfo.new(.16),{FieldOfView=original}):Play() end
  end)
 end
end

local function dodgeAnim()
 setAction("Dodge",.52)

 local camera=workspace.CurrentCamera
 if camera then
  local original=camera.FieldOfView
  TweenService:Create(camera,TweenInfo.new(.09),{FieldOfView=original+10}):Play()
  task.delay(.17,function()
   if camera then TweenService:Create(camera,TweenInfo.new(.22),{FieldOfView=original}):Play() end
  end)
 end
end

local function swordAnim(tool)
 setAction("Parry",.24)
 local g=tool.Grip
 task.spawn(function()
  tool.Grip=g*CFrame.Angles(0,0,math.rad(50))
  task.wait(.07)
  tool.Grip=g*CFrame.Angles(0,0,math.rad(-65))
  task.wait(.10)
  tool.Grip=g
 end)
end

local function castAnim(tool)
 local c=player.Character
 local hand=c and (c:FindFirstChild("RightHand") or c:FindFirstChild("Right Arm"))
 if hand then
  local col=colors[tool:GetAttribute("BlessingElement")] or Color3.new(1,1,1)
  local p=Instance.new("Part")
  p.Shape=Enum.PartType.Ball
  p.Size=Vector3.new(.8,.8,.8)
  p.Material=Enum.Material.Neon
  p.Color=col
  p.Anchored=true
  p.CanCollide=false p.CanQuery=false p.CanTouch=false
  p.Position=hand.Position
  p.Parent=workspace
  Debris:AddItem(p,.18)
 end
end

local function connect(tool)
 if connected[tool] or not tool:IsA("Tool") then return end
 connected[tool]=true

 tool.Activated:Connect(function()
  if tool.Name=="Sword" then swordAnim(tool) else castAnim(tool) end
  UseTool:FireServer(tool.Name,aim())
 end)

 tool.Destroying:Connect(function()
  connected[tool]=nil
 end)
end

local backpack=player:WaitForChild("Backpack")
backpack.ChildAdded:Connect(connect)

local function scan()
 for _,x in ipairs(backpack:GetChildren()) do connect(x) end
 local c=player.Character
 if c then for _,x in ipairs(c:GetChildren()) do connect(x) end end
end

player.CharacterAdded:Connect(function(c)
 controlledMotors={}
 actionName=nil
 blocking=false
 c.ChildAdded:Connect(connect)
 task.wait(.5)
 scan()
end)

if player.Character then player.Character.ChildAdded:Connect(connect) end
scan()

UIS.InputBegan:Connect(function(input,gp)
 if gp then return end

 if input.KeyCode==Enum.KeyCode.F then
  blockPose(true)
  Combat:FireServer("BlockStart")
 elseif input.KeyCode==Enum.KeyCode.Q then
  dodgeAnim()
  Combat:FireServer("Dodge")
 end
end)

UIS.InputEnded:Connect(function(input)
 if input.KeyCode==Enum.KeyCode.F then
  blockPose(false)
  Combat:FireServer("BlockEnd")
 end
end)

local function ball(pos,col,size,life)
 local p=Instance.new("Part")
 p.Shape=Enum.PartType.Ball
 p.Size=Vector3.new(size,size,size)
 p.Position=pos
 p.Anchored=true
 p.CanCollide=false p.CanQuery=false p.CanTouch=false
 p.Material=Enum.Material.Neon
 p.Color=col
 p.Parent=workspace
 Debris:AddItem(p,life)
end

local function beam(a,b,col)
 local d=(b-a).Magnitude
 if d<.1 then return end
 local p=Instance.new("Part")
 p.Anchored=true
 p.CanCollide=false p.CanQuery=false p.CanTouch=false
 p.Material=Enum.Material.Neon
 p.Color=col
 p.Size=Vector3.new(.55,.55,d)
 p.CFrame=CFrame.lookAt(a:Lerp(b,.5),b)
 p.Parent=workspace
 Debris:AddItem(p,.13)
 ball(b,col,1.5,.18)
end

FX.OnClientEvent:Connect(function(kind,a,b,c,d)
 if kind=="Blessing" then
  beam(b,c,d or colors[a] or Color3.new(1,1,1))
 elseif kind=="Parry" then
  ball(a,Color3.fromRGB(255,240,145),2.2,.18)
 elseif kind=="Block" then
  ball(a,Color3.fromRGB(145,185,255),1.3,.12)
 elseif kind=="Hit" then
  ball(a,Color3.fromRGB(255,95,95),1.1,.12)
 elseif kind=="Evade" or kind=="Dodge" then
  ball(a,Color3.fromRGB(225,225,225),1,.1)
 elseif kind=="ParrySelf" then
  parryAnim()
 elseif kind=="DodgeSelf" then
  if actionName~="Dodge" then dodgeAnim() end
 end
end)
