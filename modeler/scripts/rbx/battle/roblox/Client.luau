-- Client: puts the armies on the field and shows the four buttons. For your own film use _G.Battle (see the list at the end).
local Players = game:GetService("Players")
local pack = script.Parent
local Scene = require(pack:WaitForChild("Scene"))
local Army = require(pack:WaitForChild("Army"))
local Weather = require(pack:WaitForChild("Weather"))
local Director = require(pack:WaitForChild("Director"))
local Settings = require(pack:WaitForChild("Settings"))

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
if playerGui:FindFirstChild("BattleGui") then
	return
end
if #Scene.Troops > 0 then
	pack:WaitForChild("Soldiers", 30)
end

local Battle = { Troops = {}, Running = false }
local round = 0

local function v(t)
	return Vector3.new(t[1], t[2], t[3]) + Scene.Where
end

function Battle.Reset()
	round += 1
	Battle.Running = false
	Army.Clear()
	Battle.Troops = {}
	-- too many soldiers for the limit: every big troop gets smaller, kings and commanders always stay
	local all = 0
	for _, t in Scene.Troops do
		all += t.Rows * t.Wide
	end
	local share = math.min(1, Settings.MaxSoldiers / math.max(1, all))
	for _, t in Scene.Troops do
		local rows, wide = t.Rows, t.Wide
		if share < 1 and rows * wide > 3 then
			rows = math.max(1, math.floor(rows * math.sqrt(share) + 0.5))
			wide = math.max(2, math.floor(t.Rows * t.Wide * share / rows + 0.5))
			wide = math.min(wide, t.Wide)
		end
		local troop = Army.New({ Name = t.Name, Team = t.Team, Kind = t.Kind, Rows = rows, Wide = wide, Gap = Vector2.new(t.Gap[1], t.Gap[2]), Rider = t.Rider, Flag = t.Flag, Side = t.Side, Where = CFrame.new(v(t.At)) * CFrame.Angles(0, math.rad(t.Turn + 180), 0) })
		if troop then
			troop.Kind = t.Kind
			Army.Play(troop, t.Move)
			Battle.Troops[t.Name] = troop
		end
	end
end

local function each(side, run)
	for name, troop in Battle.Troops do
		if troop.Side == side then
			run(troop, name)
		end
	end
end

-- the whole battle: march, charge, fight, victory of side 1 (defenders) or 2 (attackers)
function Battle.Start(winner)
	Battle.Reset()
	Battle.Running = true
	local mine = round
	winner = winner or Settings.Winner
	local function wait(seconds)
		task.wait(seconds)
		return mine == round
	end
	task.spawn(function()
		each(2, function(troop)
			Army.Walk(troop, Scene.March, 6.4, if troop.Rider then "Walk" else "March", "Stand")
		end)
		if not wait(Scene.March / 6.4 + 0.6) then
			return
		end
		each(2, function(troop)
			Army.Play(troop, "Cheer")
		end)
		if not wait(2.2) then
			return
		end
		each(2, function(troop)
			local ahead = Scene.Charge - (if troop.Rider then 6 else 0)
			Army.Walk(troop, ahead, if troop.Rider then 21 else 17, "Charge", "Attack")
		end)
		each(1, function(troop)
			if troop.Kind ~= "archer" and not troop.Rider then
				Army.Play(troop, "Shield_Wall")
			end
		end)
		if not wait(Scene.Charge / 17 + 0.2) then
			return
		end
		each(1, function(troop, name)
			if not troop.Rider and not name:find("archer") and not name:find("guard") then
				Army.Play(troop, "Thrust")
			end
		end)
		for _ = 1, 4 do
			if not wait(2) then
				return
			end
			each(1, function(troop)
				Army.Fall(troop, if winner == 1 then 0.05 else 0.24)
			end)
			each(2, function(troop)
				if not troop.Rider then
					Army.Fall(troop, if winner == 1 then 0.24 else 0.05)
				end
			end)
		end
		each(winner, function(troop)
			Army.Play(troop, "Cheer")
		end)
		each(3 - winner, function(troop)
			Army.Play(troop, if troop.Rider then "Stand" else "Kneel")
		end)
		Battle.Running = false
	end)
end

-- all camera shots of the map, or only one: Battle.Film("Castle")
function Battle.Film(only)
	local list = {}
	for _, s in Scene.Shots do
		if not only or s.Name == only then
			table.insert(list, { From = v(s.From), To = v(s.To), Look = v(s.Look), LookTo = v(s.LookTo), Zoom = s.Zoom, ZoomTo = s.Zoom * 0.94, Time = s.Time, Fade = 0.35 })
		end
	end
	if #list == 0 then
		warn("There is no camera shot with the name " .. tostring(only))
		return
	end
	Director.Play(list, Settings.BlackBars)
end

Battle.Army, Battle.Weather, Battle.Director = Army, Weather, Director
_G.Battle = Battle

---------------------------------------------------------------- buttons
local gui = Instance.new("ScreenGui")
gui.Name = "BattleGui"
gui.ResetOnSpawn = false
gui.Parent = playerGui
local bar = Instance.new("Frame")
bar.Name = "Buttons"
bar.AnchorPoint = Vector2.new(0.5, 0)
bar.Position = UDim2.new(0.5, 0, 0, 8)
bar.Size = UDim2.fromOffset(436, 40)
bar.BackgroundTransparency = 1
bar.Parent = gui
local row = Instance.new("UIListLayout")
row.FillDirection = Enum.FillDirection.Horizontal
row.HorizontalAlignment = Enum.HorizontalAlignment.Center
row.Padding = UDim.new(0, 8)
row.Parent = bar
local function button(text, run)
	local b = Instance.new("TextButton")
	b.Name = text
	b.Text = text
	b.Size = UDim2.fromOffset(100, 38)
	b.BackgroundColor3 = Color3.fromRGB(32, 30, 40)
	b.BackgroundTransparency = 0.2
	b.TextColor3 = Color3.fromRGB(255, 236, 196)
	b.Font = Enum.Font.GothamBold
	b.TextSize = 15
	b.AutoButtonColor = true
	local round8 = Instance.new("UICorner")
	round8.CornerRadius = UDim.new(0, 8)
	round8.Parent = b
	b.Activated:Connect(function()
		run(b)
	end)
	b.Parent = bar
	return b
end
if #Scene.Troops > 0 then
	button("BATTLE", function()
		Battle.Start()
	end)
end
button("FILM", function()
	if Director.Playing then
		Director.Stop()
	else
		Battle.Film()
	end
end)
button("WEATHER", function(b)
	local at = table.find(Weather.Names, Weather.Current or "") or 0
	Weather.Set(Weather.Names[at % #Weather.Names + 1], 2)
	b.Text = string.upper(Weather.Current)
end)
button("HIDE", function()
	gui.Enabled = false
end)
gui.Enabled = Settings.ShowButtons
Battle.Gui = gui

Weather.Amount(Settings.Particles)
Weather.Set(Settings.Weather or Scene.Weather, 0)
Weather.Day(Settings.DayMinutes)
Battle.Reset()

-- FOR YOUR OWN FILM (LocalScript or Command Bar while the game runs):
--   _G.Battle.Start(1)                                      battle, side 1 wins (2 = the attackers win)
--   _G.Battle.Film()   _G.Battle.Film("Castle")             all camera shots, or one
--   _G.Battle.Weather.Set("Storm", 4)                       change the weather in 4 seconds
--   _G.Battle.Weather.Lightning()   _G.Battle.Weather.Day(5)   a day in 5 minutes
--   local troop = _G.Battle.Troops["NAME"]                  names are in the script Scene
--   _G.Battle.Army.Play(troop, "Cheer")                     Stand Guard March Charge Spear_Ready Attack Thrust Shield_Wall Cheer Shoot Point Kneel
--   _G.Battle.Army.Walk(troop, 60, 7, "March", "Stand")     walks 60 studs
--   _G.Battle.Gui.Enabled = true                            shows the buttons again
