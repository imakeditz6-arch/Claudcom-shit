-- Director: the film camera. Slow moves, zoom, soft cuts to black, black bars, follow a troop.
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")

local Director = { Playing = false }
local gui, black, top, bottom
local number = 0 -- a new film stops the old one

local function screen()
	if gui then
		return
	end
	gui = Instance.new("ScreenGui")
	gui.Name = "BattleFilm"
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 50
	local function bar(position, anchor)
		local f = Instance.new("Frame")
		f.BackgroundColor3 = Color3.new(0, 0, 0)
		f.BorderSizePixel = 0
		f.Size = UDim2.fromScale(1, 0)
		f.Position = position
		f.AnchorPoint = anchor
		f.Parent = gui
		return f
	end
	top = bar(UDim2.fromScale(0, 0), Vector2.new(0, 0))
	bottom = bar(UDim2.fromScale(0, 1), Vector2.new(0, 1))
	black = bar(UDim2.fromScale(0, 0), Vector2.new(0, 0))
	black.Size = UDim2.fromScale(1, 1)
	black.BackgroundTransparency = 1
	black.ZIndex = 5
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
end

local function soft(t)
	return t * t * (3 - 2 * t)
end

-- one frame of a shot: shot = { From, To, Look, LookTo, Zoom, ZoomTo, Shake, Follow }, t = 0..1
function Director.Frame(shot, t)
	local k = if shot.Straight then t else soft(t)
	local from, look = shot.From:Lerp(shot.To or shot.From, k), shot.Look:Lerp(shot.LookTo or shot.Look, k)
	if shot.Follow then
		local move = shot.Follow.Where.Position - shot.Start
		from += move
		look += move
	end
	if shot.Shake and shot.Shake > 0 then
		local now = os.clock() * 11
		look += Vector3.new(math.noise(now, 1), math.noise(now, 2), math.noise(now, 3)) * shot.Shake * (look - from).Magnitude * 0.03
	end
	local camera = workspace.CurrentCamera
	camera.CFrame = CFrame.lookAt(from, look)
	camera.FieldOfView = (shot.Zoom or 50) + ((shot.ZoomTo or shot.Zoom or 50) - (shot.Zoom or 50)) * k
end

-- plays shots one after the other; bars = black bars for a film look; done = function that runs at the end
function Director.Play(shots, bars, done)
	screen()
	number += 1
	local mine = number
	local camera = workspace.CurrentCamera
	local back = { camera.CameraType, camera.FieldOfView }
	if Director.Playing then
		back = Director.Back
	end
	Director.Back = back
	Director.Playing = true
	camera.CameraType = Enum.CameraType.Scriptable
	local size = UDim2.fromScale(1, if bars then 0.09 else 0)
	top.Size = size
	bottom.Size = size
	task.spawn(function()
		for i, shot in shots do
			if shot.Follow then
				shot.Start = shot.Follow.Where.Position
			end
			if shot.Do then
				task.spawn(shot.Do)
			end
			local began, long, fade = os.clock(), shot.Time or 4, shot.Fade or 0
			while true do
				if number ~= mine then
					return
				end
				local passed = os.clock() - began
				if passed >= long then
					break
				end
				Director.Frame(shot, passed / long)
				local dark = 1
				if fade > 0 then
					dark = math.min(1, passed / fade, (long - passed) / fade)
				end
				black.BackgroundTransparency = dark
				RunService.RenderStepped:Wait()
			end
			if i == #shots then
				Director.Stop()
			end
		end
		if done then
			done()
		end
	end)
end

function Director.Stop()
	if not Director.Playing then
		return
	end
	number += 1
	Director.Playing = false
	local camera = workspace.CurrentCamera
	camera.CameraType = if Director.Back[1] == Enum.CameraType.Scriptable then Enum.CameraType.Custom else Director.Back[1]
	camera.FieldOfView = Director.Back[2]
	black.BackgroundTransparency = 1
	top.Size = UDim2.fromScale(1, 0)
	bottom.Size = UDim2.fromScale(1, 0)
end

return Director
