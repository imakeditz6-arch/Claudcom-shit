-- Weather: light, air and particles of every kingdom. Only this player sees it, so it never slows the server.
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Weather = {}
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
local rgb = Color3.fromRGB

-- one kind of particle: picture, how many each second, size, life, speed, wind (x, y, z), colour, transparency, glow
local KINDS = {
	Embers = { SPARK, 60, { 0.35, 0.1 }, { 3, 6 }, { 2, 6 }, Vector3.new(3, 4, 1), rgb(255, 140, 40), 0.1, 1 },
	Ash = { SMOKE, 45, { 0.35, 0.3 }, { 6, 9 }, { 1, 3 }, Vector3.new(2, -3, 1), rgb(70, 62, 62), 0.25, 0 },
	Snow = { SMOKE, 170, { 0.4, 0.4 }, { 6, 9 }, { 1, 3 }, Vector3.new(2, -9, 1), rgb(255, 255, 255), 0.05, 0.2 },
	Blizzard = { SMOKE, 330, { 0.5, 0.5 }, { 3, 5 }, { 4, 9 }, Vector3.new(46, -14, 8), rgb(250, 252, 255), 0.1, 0.2 },
	IceDust = { SPARK, 55, { 0.18, 0.3 }, { 4, 7 }, { 0.3, 1 }, Vector3.new(1, -1.2, 0.5), rgb(170, 230, 255), 0.15, 0.9 },
	Sand = { SMOKE, 60, { 9, 16 }, { 3, 5 }, { 4, 9 }, Vector3.new(52, -1, 6), rgb(222, 178, 116), 0.86, 0 },
	Grains = { SMOKE, 160, { 0.16, 0.12 }, { 2, 3 }, { 6, 12 }, Vector3.new(60, -2, 8), rgb(240, 200, 140), 0.3, 0 },
	Dust = { SMOKE, 9, { 5, 11 }, { 6, 9 }, { 0.5, 2 }, Vector3.new(4, 0.4, 1), rgb(214, 188, 150), 0.93, 0 },
	Rain = { SPARK, 420, { 0.12, 0.12 }, { 1, 1.5 }, { 1, 2 }, Vector3.new(6, -95, 2), rgb(190, 210, 235), 0.35, 0.3 },
	Mist = { SMOKE, 12, { 16, 26 }, { 8, 12 }, { 0.5, 2 }, Vector3.new(3, 0.1, 1), rgb(225, 232, 240), 0.92, 0 },
	Leaves = { SMOKE, 5, { 0.4, 0.4 }, { 7, 10 }, { 2, 5 }, Vector3.new(9, -2.5, 3), rgb(190, 150, 50), 0.05, 0 },
}

-- time, brightness, shade colour, sun colour, air (thickness, haze, colour), picture (contrast, saturation, tint), particles, lightning
local SETS = {
	Clear = { 9.4, 2.6, rgb(96, 104, 122), rgb(255, 238, 214), { 0.26, 0.7, rgb(200, 220, 245) }, { 0.06, 0.10, rgb(255, 252, 246) }, { "Leaves" } },
	Fire = { 17.7, 2.1, rgb(104, 62, 54), rgb(255, 160, 96), { 0.40, 2.4, rgb(160, 78, 52) }, { 0.12, 0.06, rgb(255, 232, 216) }, { "Embers", "Ash" } },
	Ash = { 16.8, 1.3, rgb(84, 70, 70), rgb(255, 178, 130), { 0.50, 3.6, rgb(112, 92, 90) }, { 0.08, -0.18, rgb(255, 240, 232) }, { "Ash", "Embers" } },
	Ice = { 8.0, 2.4, rgb(96, 128, 164), rgb(206, 230, 255), { 0.32, 1.3, rgb(180, 214, 246) }, { 0.08, 0.04, rgb(236, 246, 255) }, { "IceDust" } },
	Snow = { 8.6, 2.0, rgb(112, 122, 142), rgb(255, 232, 214), { 0.38, 2.0, rgb(214, 224, 238) }, { 0.04, -0.04, rgb(246, 250, 255) }, { "Snow" } },
	Blizzard = { 10.5, 1.3, rgb(140, 148, 162), rgb(226, 234, 246), { 0.62, 8.0, rgb(220, 228, 238) }, { 0.0, -0.20, rgb(240, 246, 255) }, { "Blizzard", "Mist" } },
	Desert = { 15.2, 2.9, rgb(122, 102, 80), rgb(255, 224, 170), { 0.30, 1.6, rgb(240, 208, 160) }, { 0.08, 0.08, rgb(255, 246, 230) }, { "Dust" } },
	Sandstorm = { 14.0, 1.6, rgb(150, 118, 80), rgb(255, 210, 150), { 0.60, 7.0, rgb(214, 166, 104) }, { 0.02, -0.08, rgb(255, 232, 196) }, { "Sand", "Grains" } },
	Rain = { 13.0, 1.1, rgb(92, 100, 114), rgb(200, 212, 230), { 0.42, 3.0, rgb(150, 162, 178) }, { 0.04, -0.16, rgb(236, 243, 252) }, { "Rain" } },
	Storm = { 19.0, 0.7, rgb(66, 72, 92), rgb(170, 184, 214), { 0.46, 3.6, rgb(96, 106, 128) }, { 0.10, -0.18, rgb(224, 234, 250) }, { "Rain", "Mist" }, true },
	Fog = { 7.4, 1.4, rgb(128, 134, 144), rgb(255, 240, 224), { 0.66, 6.0, rgb(206, 214, 224) }, { 0.0, -0.12, rgb(250, 250, 250) }, { "Mist" } },
	Sunset = { 17.9, 2.2, rgb(112, 84, 92), rgb(255, 176, 112), { 0.34, 2.0, rgb(255, 184, 140) }, { 0.10, 0.12, rgb(255, 238, 224) }, { "Dust" } },
	Night = { 0.2, 1.6, rgb(46, 56, 88), rgb(150, 176, 226), { 0.30, 0.8, rgb(56, 70, 106) }, { 0.08, -0.06, rgb(222, 232, 255) }, {} },
}
Weather.Names = { "Clear", "Sunset", "Night", "Fire", "Ash", "Ice", "Snow", "Blizzard", "Desert", "Sandstorm", "Rain", "Storm", "Fog" }
Weather.Current = nil

local before = nil
local made = {} -- air, picture, glow
local cloud = nil
local emitters = {}
local lightning = false
local nextFlash = 0
local flashUntil = 0
local dayLength = nil -- seconds for a whole day, nil = the time stands still
local amount = 1

local function effect(class, parent)
	local thing = Instance.new(class)
	thing.Name = "Battle" .. class
	thing.Parent = parent
	table.insert(made, thing)
	return thing
end

local function remember()
	if before then
		return
	end
	before = {}
	for _, name in { "ClockTime", "Brightness", "Ambient", "OutdoorAmbient", "ColorShift_Top" } do
		before[name] = (Lighting :: any)[name]
	end
	before.air = Lighting:FindFirstChildOfClass("Atmosphere")
	if before.air then
		before.air.Parent = nil
	end
end

local function emitter(kind)
	local k = KINDS[kind]
	local e = Instance.new("ParticleEmitter")
	e.Name = kind
	e.Texture = k[1]
	e.Rate = k[2] * amount
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, k[3][1] * 0.6), NumberSequenceKeypoint.new(0.3, k[3][1]), NumberSequenceKeypoint.new(1, k[3][2]) })
	e.Lifetime = NumberRange.new(k[4][1], k[4][2])
	e.Speed = NumberRange.new(k[5][1], k[5][2])
	e.SpreadAngle = Vector2.new(180, 180)
	e.Color = ColorSequence.new(k[7])
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.15, k[8]), NumberSequenceKeypoint.new(0.8, k[8]), NumberSequenceKeypoint.new(1, 1) })
	e.LightEmission = k[9]
	e.LightInfluence = if k[9] > 0.5 then 0 else 1
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-60, 60)
	e.Acceleration = k[6] * 0.25
	e.VelocityInheritance = 0
	if kind == "Rain" then
		e.Squash = NumberSequence.new(3)
		e.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
		e.Rotation = NumberRange.new(0)
		e.RotSpeed = NumberRange.new(0)
		e.Acceleration = k[6]
	end
	e:SetAttribute("Wind", k[6])
	return e
end

-- name = one of Weather.Names, seconds = how long the change takes
function Weather.Set(name, seconds)
	local set = SETS[name]
	if not set then
		warn("There is no weather with the name " .. tostring(name))
		return
	end
	remember()
	Weather.Current = name
	local first = #made == 0
	if first then
		effect("Atmosphere", Lighting)
		effect("ColorCorrectionEffect", Lighting)
		local bloom = effect("BloomEffect", Lighting)
		bloom.Intensity = 0.35
		bloom.Size = 26
		bloom.Threshold = 1.4
	end
	local info = TweenInfo.new(math.max(0.01, if first then 0.01 else (seconds or 2)), Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	local light = { Brightness = set[2], Ambient = set[3], OutdoorAmbient = set[3], ColorShift_Top = set[4] }
	if not dayLength then
		(light :: any).ClockTime = set[1]
	end
	TweenService:Create(Lighting, info, light):Play()
	TweenService:Create(made[1], info, { Density = set[5][1], Haze = set[5][2], Color = set[5][3], Decay = set[5][3] }):Play()
	TweenService:Create(made[2], info, { Contrast = set[6][1], Saturation = set[6][2], TintColor = set[6][3] }):Play()
	if not cloud then
		cloud = Instance.new("Part")
		cloud.Name = "BattleWeather"
		cloud.Anchored = true
		cloud.CanCollide = false
		cloud.CanQuery = false
		cloud.CanTouch = false
		cloud.Transparency = 1
		cloud.Size = Vector3.new(110, 46, 110)
		cloud.Parent = workspace
	end
	for _, e in emitters do
		e.Enabled = false
		task.delay(10, function()
			e:Destroy()
		end)
	end
	emitters = {}
	for _, kind in set[7] do
		local e = emitter(kind)
		e.Parent = cloud
		table.insert(emitters, e)
	end
	lightning = set[8] == true
	nextFlash = os.clock() + 2
end

-- one flash with a bolt; at = Vector3 on the ground (or nothing: somewhere far in front of the camera)
function Weather.Lightning(at)
	local camera = workspace.CurrentCamera
	local look = camera.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = if flat.Magnitude > 0.05 then flat.Unit else Vector3.new(0, 0, -1)
	local spot = at or (camera.CFrame.Position + flat * math.random(240, 420) + Vector3.new(math.random(-160, 160), -20, math.random(-160, 160)))
	local folder = Instance.new("Folder")
	folder.Name = "Bolt"
	folder.Parent = workspace
	local p = spot
	for _ = 1, 14 do
		local q = p + Vector3.new(math.random(-13, 13), math.random(14, 22), math.random(-13, 13))
		local bar = Instance.new("Part")
		bar.Anchored = true
		bar.CanCollide = false
		bar.CanQuery = false
		bar.CastShadow = false
		bar.Material = Enum.Material.Neon
		bar.Color = rgb(225, 235, 255)
		bar.Size = Vector3.new(0.9, 0.9, (q - p).Magnitude)
		bar.CFrame = CFrame.lookAt((p + q) / 2, q)
		bar.Parent = folder
		p = q
	end
	flashUntil = os.clock() + 0.16
	task.delay(0.22, function()
		folder:Destroy()
	end)
end

-- minutes for one whole day; nothing = the time stands still
function Weather.Day(minutes)
	dayLength = if minutes and minutes > 0 then minutes * 60 else nil
end

-- 0 = no particles (weak phones), 1 = normal, 2 = a lot
function Weather.Amount(k)
	amount = math.clamp(k, 0, 3)
	for _, e in emitters do
		e.Rate = KINDS[e.Name][2] * amount
	end
end

-- everything back to how it was
function Weather.Off()
	for _, thing in made do
		thing:Destroy()
	end
	made = {}
	if cloud then
		cloud:Destroy()
		cloud = nil
	end
	emitters = {}
	lightning = false
	Weather.Current = nil
	if before then
		for name, value in before do
			if name ~= "air" then
				(Lighting :: any)[name] = value
			end
		end
		if before.air then
			before.air.Parent = Lighting
		end
		before = nil
	end
end

RunService.RenderStepped:Connect(function(dt)
	if cloud then
		local camera = workspace.CurrentCamera
		local at = camera.CFrame.Position + camera.CFrame.LookVector * 34
		cloud.CFrame = CFrame.new(at + Vector3.new(0, 10, 0))
	end
	if made[2] then
		made[2].Brightness = if os.clock() < flashUntil then 0.35 else 0
	end
	if lightning and os.clock() > nextFlash then
		nextFlash = os.clock() + math.random(3, 9)
		Weather.Lightning()
	end
	if dayLength and Weather.Current then
		Lighting.ClockTime = (Lighting.ClockTime + dt * 24 / dayLength) % 24
	end
end)

return Weather
