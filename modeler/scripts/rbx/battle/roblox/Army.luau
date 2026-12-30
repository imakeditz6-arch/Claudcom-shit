-- Army: moves hundreds of soldiers and horses on this computer or phone only (no lag on the server).
-- A troop = soldiers that do the same thing. Army.Play(troop, "Charge")   Army.Walk(troop, studs, speed, "March")
local RunService = game:GetService("RunService")
local Moves = require(script.Parent:WaitForChild("Moves"))

local Army = { Troops = {} }
local AXES = CFrame.fromMatrix(Vector3.zero, Vector3.new(1, 0, 0), Vector3.new(0, 0, -1), Vector3.new(0, 1, 0))
local FRAMES = Moves.Frames
local ghost = RaycastParams.new()
ghost.FilterType = Enum.RaycastFilterType.Exclude
local home = Instance.new("Folder")
home.Name = "BattleArmy"
home.Parent = workspace
ghost.FilterDescendantsInstances = { home }

-- all pictures of a move as finished CFrames (made once, when it is needed)
local cache = {}
local function turn(j)
	return CFrame.Angles(0, 0, math.rad(j[3])) * CFrame.Angles(0, math.rad(j[2]), 0) * CFrame.Angles(math.rad(-j[1]), 0, 0)
end
local function pictures(rigName, moveName)
	local key = rigName .. moveName
	if cache[key] then
		return cache[key]
	end
	local rig, move = Moves.Rigs[rigName], Moves[rigName][moveName]
	assert(move, "There is no move with the name " .. tostring(moveName))
	local list = table.create(FRAMES + 1)
	for i = 1, FRAMES + 1 do
		local now, r = {}, move.Root[i]
		local pivot = CFrame.new(rig.Pivot)
		local root = CFrame.new(r[1], r[2], r[3]) * pivot * CFrame.Angles(math.rad(-r[4]), 0, 0) * pivot:Inverse()
		for _, part in rig.Parts do
			local up = if part.Up then now[part.Up] else root
			local joint = CFrame.new(part.Joint)
			local angles = move[part.Name]
			now[part.Name] = if angles then up * joint * turn(angles[i]) * joint:Inverse() else up
		end
		list[i] = now
	end
	cache[key] = { list = list, time = move.Time, loop = move.Loop }
	return cache[key]
end

-- with which move of the rider a move of the horse goes
local RIDER = { Stand = "Ride", Walk = "Ride", Gallop = "Ride_Charge", Rear = "Ride_Point" }
local HORSE = { Stand = "Stand", March = "Walk", Guard = "Stand", Charge = "Gallop", Attack = "Rear", Cheer = "Rear", Point = "Rear", Shield_Wall = "Stand", Walk = "Walk", Gallop = "Gallop", Rear = "Rear", Fall = "Rear" }

local function copyOf(modelName)
	local store = script.Parent:FindFirstChild("Soldiers")
	local model = store and store:FindFirstChild(modelName)
	if not model then
		return nil
	end
	local parts, rests, names = {}, {}, {}
	for _, item in model:GetChildren() do
		local copy = item:Clone()
		copy.Anchored = true
		copy.CanCollide = false
		copy.CanQuery = false
		copy.CanTouch = false
		copy.Parent = home
		table.insert(parts, copy)
		table.insert(rests, item:GetAttribute("Rest"))
		table.insert(names, item:GetAttribute("Limb"))
	end
	return parts, rests, names
end

local function groundAt(x, y, z)
	local hit = workspace:Raycast(Vector3.new(x, y + 40, z), Vector3.new(0, -160, 0), ghost)
	return if hit then hit.Position.Y else y
end

-- where = CFrame of the middle of the first row; the soldiers look to its LookVector
function Army.New(options)
	local troop = { Name = options.Name, Soldiers = {}, Move = options.Move or "Stand", Rider = options.Rider == true, Where = options.Where, Left = 0, Speed = 0, Side = options.Side or 1 }
	local rows, wide, gap = options.Rows or 3, options.Wide or 8, options.Gap or Vector2.new(3.8, 4.4)
	local rough = troop.Rider and 1.6 or 0.35
	for r = 0, rows - 1 do
		for c = 0, wide - 1 do
			local kind = options.Kind
			if r == 0 and c == wide // 2 and options.Flag then
				kind = "flag"
			end
			local parts, rests, names = copyOf("Army_" .. options.Team .. "_" .. kind)
			if not parts then
				warn("The army file has no soldier " .. options.Team .. " " .. kind)
				return nil
			end
			local s = { parts = parts, rests = rests, names = names, offset = CFrame.new((c - (wide - 1) / 2) * gap.X + (math.random() - 0.5) * rough, 0, r * gap.Y + (math.random() - 0.5) * rough), shift = math.random(), start = 0, y = nil, seen = -1, dead = false }
			if troop.Rider then
				s.hparts, s.hrests, s.hnames = copyOf("Army_" .. options.Team .. "_horse")
			end
			table.insert(troop.Soldiers, s)
		end
	end
	table.insert(Army.Troops, troop)
	return troop
end

-- everybody of the troop starts this move, not all in the same moment
function Army.Play(troop, move)
	if troop.Rider then
		move = HORSE[move] or "Stand"
		pictures("Horse", move)
	else
		pictures("Man", move)
	end
	troop.Move = move
	troop.Began = os.clock()
	for _, s in troop.Soldiers do
		if not s.dead then
			s.start = os.clock() + math.random() * 0.25
		end
	end
end

-- goes forward: how many studs, studs each second, move (March, Charge, Walk, Gallop), move at the end
function Army.Walk(troop, studs, speed, move, after)
	troop.Left = studs
	troop.Speed = speed
	troop.After = after or "Stand"
	Army.Play(troop, move or "March")
end

-- some soldiers fall down and disappear softly after a while
function Army.Fall(troop, share)
	for _, s in troop.Soldiers do
		if not s.dead and math.random() < share then
			s.dead = true
			s.start = os.clock() + math.random() * 1.5
		end
	end
end

function Army.Clear()
	for _, troop in Army.Troops do
		for _, s in troop.Soldiers do
			for _, p in s.parts do
				p:Destroy()
			end
			for _, p in s.hparts or {} do
				p:Destroy()
			end
		end
	end
	Army.Troops = {}
end

local partList, frameList = {}, {}
local function pose(parts, rests, names, base, film, t, smooth)
	local at = (if film.loop then (t / film.time) % 1 else math.clamp(t / film.time, 0, 1)) * FRAMES
	local i = math.min(FRAMES, math.floor(at) + 1)
	local k = at - (i - 1)
	local a, b = film.list[i], film.list[math.min(FRAMES + 1, i + 1)]
	for n, part in parts do
		local m = a[names[n]]
		if smooth and k > 0.02 then
			m = m:Lerp(b[names[n]], k)
		end
		table.insert(partList, part)
		table.insert(frameList, base * m * rests[n])
	end
end
Army.Pose = pictures

local count = 0
function Army.Step(dt)
	count += 1
	table.clear(partList)
	table.clear(frameList)
	local now = os.clock()
	local eye = workspace.CurrentCamera.CFrame
	for _, troop in Army.Troops do
		if troop.Left > 0 then
			local step = math.min(troop.Left, troop.Speed * dt)
			troop.Left -= step
			troop.Where *= CFrame.new(0, 0, -step)
			if troop.Left <= 0 then
				Army.Play(troop, troop.After)
			end
		end
		local rigFilm = pictures(if troop.Rider then "Horse" else "Man", if troop.Rider then (HORSE[troop.Move] or troop.Move) else troop.Move)
		if not rigFilm.loop and troop.Began and now - troop.Began > rigFilm.time + 0.3 and troop.Rider then
			Army.Play(troop, "Stand")
		end
		for index, s in troop.Soldiers do
			local spot = troop.Where * s.offset
			local away = (spot.Position - eye.Position)
			local far = away.Magnitude
			local behind = far > 30 and away.Unit:Dot(eye.LookVector) < 0.1
			-- far soldiers and soldiers behind the camera get new pictures less often
			local every = if behind then 12 elseif far > 420 then 6 elseif far > 200 then 3 elseif far > 110 then 2 else 1
			if s.gone or (s.seen >= 0 and (count + index) % every ~= 0) then
				continue
			end
			if s.y == nil or troop.Left > 0 and (count + index) % 9 == 0 then
				s.y = groundAt(spot.X, spot.Y, spot.Z)
				s.floor = s.floor or s.y
			end
			s.floor += (s.y - s.floor) * math.min(1, dt * every * 9)
			s.seen = count
			local base = CFrame.new(spot.X, s.floor, spot.Z) * spot.Rotation * CFrame.Angles(0, math.pi, 0) * AXES
			local film, t = rigFilm, now - s.start + (if rigFilm.loop then s.shift * (if troop.Move == "March" then 0.06 else rigFilm.time) else 0)
			if s.dead and now >= s.start then
				if now - s.start > 9 then
					s.gone = true
					for _, p in s.parts do
						p.Transparency = 1
					end
					for _, p in s.hparts or {} do
						p.Transparency = 1
					end
					continue
				end
				if not troop.Rider then
					film, t = pictures("Man", "Fall"), now - s.start
				end
			end
			local smooth = far < 130
			if troop.Rider then
				pose(s.hparts, s.hrests, s.hnames, base, film, t, smooth)
				local at = (if film.loop then (t / film.time) % 1 else math.clamp(t / film.time, 0, 1)) * FRAMES
				local i = math.min(FRAMES, math.floor(at) + 1)
				local body = film.list[i].HBody
				if smooth then
					body = body:Lerp(film.list[math.min(FRAMES + 1, i + 1)].HBody, at - (i - 1))
				end
				local man = pictures("Man", RIDER[if HORSE[troop.Move] then HORSE[troop.Move] else "Stand"] or "Ride")
				pose(s.parts, s.rests, s.names, base * body * CFrame.new(Moves.Seat), { list = man.list, time = film.time, loop = film.loop }, t, smooth)
			else
				pose(s.parts, s.rests, s.names, base, film, math.max(0, t), smooth)
			end
		end
	end
	if #partList > 0 then
		workspace:BulkMoveTo(partList, frameList, Enum.BulkMoveMode.FireCFrameChanged)
	end
	return #partList
end
RunService.RenderStepped:Connect(Army.Step)

return Army
