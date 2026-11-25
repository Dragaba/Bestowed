local Players=game:GetService("Players")
local ReplicatedStorage=game:GetService("ReplicatedStorage")
local TweenService=game:GetService("TweenService")

local remotes=ReplicatedStorage:FindFirstChild("BestowedRemotes") or Instance.new("Folder")
remotes.Name="BestowedRemotes" remotes.Parent=ReplicatedStorage
local function remote(class,name)
 local r=remotes:FindFirstChild(name) or Instance.new(class)
 r.Name=name r.Parent=remotes return r
end
local UseTool=remote("RemoteEvent","UseTool")
local Combat=remote("RemoteEvent","Combat")
local FX=remote("RemoteEvent","FX")

local data={
 Sword={Type="Weapon",Damage=20,Cooldown=.5,Range=7},
 Fire={Type="Blessing",Element="Fire",Damage=18,Cooldown=1.4,Range=60},
 Water={Type="Blessing",Element="Water",Damage=18,Cooldown=1.4,Range=60},
 Wind={Type="Blessing",Element="Wind",Damage=18,Cooldown=1.4,Range=60},
}
local colors={Fire=Color3.fromRGB(255,105,35),Water=Color3.fromRGB(60,155,255),Wind=Color3.fromRGB(175,255,220)}
local cooldowns={} local states={}

local function char(player)
 local c=player.Character if not c then return end
 local h=c:FindFirstChildOfClass("Humanoid") local r=c:FindFirstChild("HumanoidRootPart") local head=c:FindFirstChild("Head")
 if not h or h.Health<=0 or not r or not head then return end
 return c,h,r,head
end
local function ready(p,key,cd)
 cooldowns[p]=cooldowns[p] or {} local t=os.clock()
 if (cooldowns[p][key] or 0)>t then return false end
 cooldowns[p][key]=t+cd return true
end
local function humanoidFrom(part)
 if not part then return end local m=part:FindFirstAncestorOfClass("Model") if not m then return end
 return m:FindFirstChildOfClass("Humanoid"),m
end
local function hurt(attacker,hum,amount,pos)
 if not hum or hum.Health<=0 or hum.Parent==attacker.Character then return end
 local targetPlayer=Players:GetPlayerFromCharacter(hum.Parent)
 if targetPlayer then
  local c=hum.Parent
  if (c:GetAttribute("DodgingUntil") or 0)>os.clock() then return end
  local s=states[targetPlayer]
  if s and s.Blocking then
   if s.ParryUntil>os.clock() then FX:FireAllClients("Parry",pos) FX:FireClient(targetPlayer,"ParrySelf") return end
   hum:TakeDamage(math.max(1,math.floor(amount*.2))) FX:FireAllClients("Block",pos) return
  end
 end
 hum:TakeDamage(amount) FX:FireAllClients("Hit",pos)
end

local function sword(player,d)
 local c,_,root=char(player) if not c or not ready(player,"Sword",d.Cooldown) then return end
 local op=OverlapParams.new() op.FilterType=Enum.RaycastFilterType.Exclude op.FilterDescendantsInstances={c}
 local parts=workspace:GetPartBoundsInBox(root.CFrame*CFrame.new(0,0,-3.5),Vector3.new(7,6,d.Range),op)
 local seen={}
 for _,p in ipairs(parts) do
  local h,m=humanoidFrom(p)
  if h and not seen[h] then seen[h]=true hurt(player,h,d.Damage,m:GetPivot().Position) end
 end
 FX:FireAllClients("SwordSwing",root.Position,root.CFrame.LookVector)
end
local function blessing(player,d,aim)
 local c,_,root,head=char(player) if not c or typeof(aim)~="Vector3" or aim.Magnitude<.1 or not ready(player,d.Element,d.Cooldown) then return end
 aim=aim.Unit if aim:Dot(root.CFrame.LookVector)<-.7 then return end
 local origin=head.Position+aim*1.5
 local rp=RaycastParams.new() rp.FilterType=Enum.RaycastFilterType.Exclude rp.FilterDescendantsInstances={c}
 local result=workspace:Raycast(origin,aim*d.Range,rp) local endpoint=origin+aim*d.Range
 if result then endpoint=result.Position local h=humanoidFrom(result.Instance) if h then hurt(player,h,d.Damage,result.Position) end end
 FX:FireAllClients("Blessing",d.Element,origin,endpoint,colors[d.Element])
end
UseTool.OnServerEvent:Connect(function(player,name,aim)
 local d=data[name] if not d then return end local c=player.Character if not c then return end
 local tool=c:FindFirstChild(name) if not tool or not tool:IsA("Tool") then return end
 if d.Type=="Weapon" then sword(player,d) else blessing(player,d,aim) end
end)
Combat.OnServerEvent:Connect(function(player,action)
 local c,_,root=char(player) if not c then return end
 states[player]=states[player] or {Blocking=false,ParryUntil=0} local s=states[player]
 if action=="BlockStart" then s.Blocking=true s.ParryUntil=os.clock()+.22 c:SetAttribute("Blocking",true)
 elseif action=="BlockEnd" then s.Blocking=false c:SetAttribute("Blocking",false)
 elseif action=="Dodge" and ready(player,"Dodge",1) then root.AssemblyLinearVelocity=root.CFrame.LookVector*48+Vector3.new(0,root.AssemblyLinearVelocity.Y,0) c:SetAttribute("DodgingUntil",os.clock()+.22) FX:FireClient(player,"DodgeSelf") FX:FireAllClients("Dodge",root.Position) end
end)

local function weld(handle,p)
 p.Anchored=false p.CanCollide=false p.CanTouch=false p.CanQuery=false p.Massless=true
 local w=Instance.new("WeldConstraint") w.Part0=handle w.Part1=p w.Parent=p
end
local function swordTool()
 local t=Instance.new("Tool") t.Name="Sword" t.ToolTip="Sword" t.RequiresHandle=true t.CanBeDropped=false
 local h=Instance.new("Part") h.Name="Handle" h.Size=Vector3.new(.32,1.35,.32) h.Color=Color3.fromRGB(85,55,35) h.Material=Enum.Material.Wood h.CanCollide=false h.Massless=true h.Parent=t
 local b=Instance.new("Part") b.Name="Blade" b.Size=Vector3.new(.22,3.5,.5) b.Color=Color3.fromRGB(210,215,225) b.Material=Enum.Material.Metal b.CFrame=h.CFrame*CFrame.new(0,2.3,0) b.Parent=t weld(h,b)
 local g=Instance.new("Part") g.Name="Guard" g.Size=Vector3.new(2.2,.22,.4) g.Color=Color3.fromRGB(170,130,55) g.Material=Enum.Material.Metal g.CFrame=h.CFrame*CFrame.new(0,.8,0) g.Parent=t weld(h,g)
 local p=Instance.new("Part") p.Name="Pommel" p.Shape=Enum.PartType.Ball p.Size=Vector3.new(.5,.5,.5) p.Color=g.Color p.Material=Enum.Material.Metal p.CFrame=h.CFrame*CFrame.new(0,-.85,0) p.Parent=t weld(h,p)
 t.Grip=CFrame.new(0,-.3,0)*CFrame.Angles(0,0,math.rad(-8)) return t
end
local function blessingTool(name)
 local t=Instance.new("Tool") t.Name=name t.ToolTip=name.." blessing" t.RequiresHandle=false t.CanBeDropped=false t:SetAttribute("BlessingElement",name) return t
end
local function give(player)
 local backpack=player:WaitForChild("Backpack")
 for _,x in ipairs(backpack:GetChildren()) do if x:IsA("Tool") then x:Destroy() end end
 swordTool().Parent=backpack blessingTool("Fire").Parent=backpack blessingTool("Water").Parent=backpack blessingTool("Wind").Parent=backpack
end

local function part(parent,name,size,cf,color,material)
 local p=Instance.new("Part") p.Name=name p.Size=size p.CFrame=cf p.Color=color p.Material=material or Enum.Material.SmoothPlastic p.Anchored=true p.Parent=parent return p
end
local function tweenPart(p,duration,target)
 local tw=TweenService:Create(p,TweenInfo.new(duration,Enum.EasingStyle.Quad,Enum.EasingDirection.Out),{CFrame=target})
 tw:Play() tw.Completed:Wait()
end

local function poseDummy(m,targetPos)
 local torso=m:FindFirstChild("Torso") if not torso then return end
 local flatTarget=Vector3.new(targetPos.X,torso.Position.Y,targetPos.Z)
 if (flatTarget-torso.Position).Magnitude>.1 then torso.CFrame=CFrame.lookAt(torso.Position,flatTarget) end
 local cf=torso.CFrame
 local root=m:FindFirstChild("HumanoidRootPart") if root then root.CFrame=CFrame.new(torso.Position-Vector3.new(0,1,0))*cf.Rotation end
 local head=m:FindFirstChild("Head") if head then head.CFrame=cf*CFrame.new(0,1.5,0) end
 local la=m:FindFirstChild("Left Arm") if la then la.CFrame=cf*CFrame.new(-1.5,0,0) end
 local ra=m:FindFirstChild("Right Arm") if ra then ra.CFrame=cf*CFrame.new(1.5,0,0) end
 local ll=m:FindFirstChild("Left Leg") if ll then ll.CFrame=cf*CFrame.new(-.5,-2,0) end
 local rl=m:FindFirstChild("Right Leg") if rl then rl.CFrame=cf*CFrame.new(.5,-2,0) end
end

local function dummyAttackAnimation(m,targetPos)
 local torso=m:FindFirstChild("Torso") local arm=m:FindFirstChild("Right Arm")
 if not torso or not arm then task.wait(.28) return end
 poseDummy(m,targetPos)
 local cf=torso.CFrame
 local shoulder=cf*CFrame.new(1.5,.7,0)
 local idle=shoulder*CFrame.new(0,-1,0)
 local windup=shoulder*CFrame.Angles(math.rad(15),math.rad(-15),math.rad(-105))*CFrame.new(0,-1,0)
 local strike=shoulder*CFrame.Angles(math.rad(-95),math.rad(5),math.rad(40))*CFrame.new(0,-1,0)
 tweenPart(arm,.22,windup)
 tweenPart(arm,.10,strike)
 task.delay(.12,function() if arm.Parent and torso.Parent then tweenPart(arm,.18,idle) end end)
end

local function dummy(pos,index)
 local m=Instance.new("Model") m.Name="Training Dummy "..index m.Parent=workspace
 local root=part(m,"HumanoidRootPart",Vector3.new(2,2,1),CFrame.new(pos),Color3.new(.3,.3,.3)) root.Transparency=1
 local torso=part(m,"Torso",Vector3.new(2,2,1),CFrame.new(pos+Vector3.new(0,1,0)),Color3.fromRGB(95,95,105))
 part(m,"Head",Vector3.new(2,1,1),CFrame.new(pos+Vector3.new(0,2.5,0)),Color3.fromRGB(175,150,125))
 part(m,"Left Arm",Vector3.new(1,2,1),CFrame.new(pos+Vector3.new(-1.5,1,0)),Color3.fromRGB(120,120,130))
 part(m,"Right Arm",Vector3.new(1,2,1),CFrame.new(pos+Vector3.new(1.5,1,0)),Color3.fromRGB(120,120,130))
 part(m,"Left Leg",Vector3.new(1,2,1),CFrame.new(pos+Vector3.new(-.5,-1,0)),Color3.fromRGB(70,70,78))
 part(m,"Right Leg",Vector3.new(1,2,1),CFrame.new(pos+Vector3.new(.5,-1,0)),Color3.fromRGB(70,70,78))
 local h=Instance.new("Humanoid") h.MaxHealth=150 h.Health=150 h.Parent=m m.PrimaryPart=root
 h.Died:Connect(function() task.delay(3,function() if m.Parent then m:Destroy() end dummy(pos,index) end) end)
 task.spawn(function()
  while m.Parent and h.Health>0 do task.wait(1.35)
   local nearest,dist,nearestRoot
   for _,plr in ipairs(Players:GetPlayers()) do local c,ph,pr=char(plr) if c then local d=(pr.Position-root.Position).Magnitude if d<9 and (not dist or d<dist) then nearest,dist,nearestRoot=plr,d,pr end end end
   if nearest and nearestRoot then
    dummyAttackAnimation(m,nearestRoot.Position)
    local c,ph=char(nearest) if c and ph and (nearestRoot.Position-root.Position).Magnitude<10 then local s=states[nearest]
     if (c:GetAttribute("DodgingUntil") or 0)>os.clock() then FX:FireAllClients("Evade",root.Position)
     elseif s and s.Blocking and s.ParryUntil>os.clock() then FX:FireAllClients("Parry",root.Position) FX:FireClient(nearest,"ParrySelf") task.wait(.55)
     elseif s and s.Blocking then ph:TakeDamage(3) FX:FireAllClients("Block",root.Position)
     else ph:TakeDamage(10) FX:FireAllClients("Hit",root.Position) end
    end
   end
  end
 end)
end
local function arena()
 if workspace:FindFirstChild("BestowedTestArena") then return end
 local a=Instance.new("Folder") a.Name="BestowedTestArena" a.Parent=workspace
 part(a,"Floor",Vector3.new(120,2,120),CFrame.new(0,-1,0),Color3.fromRGB(47,50,56),Enum.Material.Slate)
 part(a,"North",Vector3.new(120,16,2),CFrame.new(0,7,-60),Color3.fromRGB(28,30,35),Enum.Material.Slate)
 part(a,"South",Vector3.new(120,16,2),CFrame.new(0,7,60),Color3.fromRGB(28,30,35),Enum.Material.Slate)
 part(a,"East",Vector3.new(2,16,120),CFrame.new(60,7,0),Color3.fromRGB(28,30,35),Enum.Material.Slate)
 part(a,"West",Vector3.new(2,16,120),CFrame.new(-60,7,0),Color3.fromRGB(28,30,35),Enum.Material.Slate)
 local sp=Instance.new("SpawnLocation") sp.Name="TestSpawn" sp.Size=Vector3.new(8,1,8) sp.CFrame=CFrame.new(0,.5,35) sp.Anchored=true sp.Neutral=true sp.Parent=a
 for i,x in ipairs({-16,0,16}) do dummy(Vector3.new(x,2,-12),i) end
end
arena()
local function added(p)
 states[p]={Blocking=false,ParryUntil=0}
 p.CharacterAdded:Connect(function() task.wait(.5) give(p) end)
 if p.Character then task.defer(function() task.wait(.5) give(p) end) end
end
Players.PlayerAdded:Connect(added)
Players.PlayerRemoving:Connect(function(p) states[p]=nil cooldowns[p]=nil end)
for _,p in ipairs(Players:GetPlayers()) do added(p) end
