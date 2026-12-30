-- @@NAME@@ : builds the whole battle scene by itself in Roblox Studio
-- 1. Right-click ReplicatedStorage > Insert > Insert from File: BattleScene.rbxmx (soldiers' moves, film camera, weather, settings).
-- 2. File > Import 3D: import all .fbx files of this folder (kits, ground, army), one after the other. Do not move them.
-- 3. Copy ALL of this text, paste it in the Command Bar (Window > Command Bar) and press Enter.
-- 4. Press Play: buttons BATTLE, FILM, WEATHER, HIDE. The limits are in ReplicatedStorage > BattleScene > Settings.
-- The map is built in Workspace. The kits go to ServerStorage, so you can copy single buildings from there.

local LIGHTS_ON = true -- false = no lamps (faster on phones)
local WHERE = Vector3.new(0, 0.5, 0) -- the middle of the map
local MAP, KITS = "@@NAME@@", @@KITS@@
local SPAWN = Vector3.new(@@SPAWN@@)
local NEON = @@NEON@@
-- name, kit, place in the kit, folder
local PIECES = @@PIECES@@
-- name, x, y, z, power, reach, colour
local LIGHTS = @@LIGHTS@@
-- name, x, y, z, turn, size
local PLACES = @@PLACES@@

local function rows(text)
	local list = {}
	for row in text:gmatch("[^;\n]+") do
		table.insert(list, row:split(","))
	end
	return list
end

-- find the imported parts
local marks, groups, twice = {}, {}, false
for _, item in workspace:GetDescendants() do
	if item:IsA("MeshPart") then
		local axis, kit = item.Name:match("^" .. MAP .. "_Mark([OXY])_(%d+)")
		if axis then
			twice = twice or marks[axis .. kit] ~= nil
			marks[axis .. kit] = item
		else
			local piece = item.Name:match("^(.-)__")
			if piece then
				groups[piece] = groups[piece] or {}
				table.insert(groups[piece], item)
			end
		end
	end
end
local missing = {}
for kit = 1, KITS do
	if not (marks["O" .. kit] and marks["X" .. kit] and marks["Y" .. kit]) then
		table.insert(missing, kit == KITS and (if @@ARMY@@ then MAP .. "_Army.fbx" else MAP .. "_Ground.fbx") or kit == KITS - 1 and @@ARMY@@ and MAP .. "_Ground.fbx" or MAP .. "_Kit_" .. kit .. ".fbx")
	end
end
if #missing > 0 then
	error("Please import this first: " .. table.concat(missing, ", "), 0)
end
if twice then
	error("A kit was imported two times. Delete one of them and run this again.", 0)
end

if @@ARMY@@ and not game:GetService("ReplicatedStorage"):FindFirstChild("BattleScene") then
	error("Insert BattleScene.rbxmx in ReplicatedStorage first (right-click > Insert from File), then run this again.", 0)
end

local function plain(part, material, color, transparency)
	for _, child in part:GetChildren() do
		if child:IsA("SurfaceAppearance") then
			child:Destroy()
		end
	end
	pcall(function()
		part.TextureID = ""
	end)
	part.Material = material
	part.Color = color
	part.Transparency = transparency
	part.CastShadow = false
end

local exact = true
local function setup(part)
	local name = part.Name:match("__(.+)$") or part.Name
	part.Anchored = true
	local neon = name:match("Neon_(%a+)")
	local gem = name:match("Gem_(%a+)")
	local own = name:match("Neon_#(%x%x%x%x%x%x)")
	local stone = name:match("Gem_#(%x%x%x%x%x%x)")
	if name:find("Glow_Window") then
		plain(part, Enum.Material.Neon, Color3.fromRGB(255, 214, 150), 0)
	elseif name:find("Glow_Lamp") then
		plain(part, Enum.Material.Neon, Color3.fromRGB(255, 240, 214), 0)
	elseif own then
		plain(part, Enum.Material.Neon, Color3.fromHex("#" .. own), 0)
	elseif stone then
		plain(part, Enum.Material.Glass, Color3.fromHex("#" .. stone), 0.25)
	elseif neon and NEON[neon:lower()] then
		plain(part, Enum.Material.Neon, Color3.fromHex(NEON[neon:lower()]), 0)
	elseif gem and NEON[gem:lower()] then
		plain(part, Enum.Material.Glass, Color3.fromHex(NEON[gem:lower()]), 0.3)
	elseif name:find("Glass") then
		plain(part, Enum.Material.Glass, Color3.fromRGB(190, 225, 240), 0.75)
	elseif name:find("Tint") then
		plain(part, Enum.Material.Glass, Color3.fromRGB(38, 48, 62), 0.1)
	elseif name:find("Mirror") then
		plain(part, Enum.Material.Glass, Color3.fromRGB(190, 215, 230), 0.15)
	end
	if name:find("Leaves") or name:find("^Door") or name:find("Marks_") or name:find("River") or name:find("Pond") or name:find("water") then
		part.CanCollide = false
	end
	if name:find("Roof") or name:find("Leaves") then
		pcall(function()
			part.DoubleSided = true
		end)
	end
	-- exact collisions, so players can walk into the buildings
	if part.CanCollide then
		exact = pcall(function()
			part.CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition
		end) and exact
	end
end

-- how a kit was turned and scaled when it was imported
local function frame(kit)
	local o, x, y = marks["O" .. kit].Position, marks["X" .. kit].Position - marks["O" .. kit].Position, marks["Y" .. kit].Position - marks["O" .. kit].Position
	return CFrame.fromMatrix(o, x.Unit, y.Unit, x:Cross(y).Unit), x.Magnitude / 100
end

local lamps = {}
for _, r in rows(LIGHTS) do
	lamps[r[1]] = lamps[r[1]] or {}
	table.insert(lamps[r[1]], r)
end
local store = Instance.new("Folder")
store.Name = MAP .. "_Pieces"
local soldiers = Instance.new("Folder")
soldiers.Name = "Soldiers"
local ready, folder, problems = {}, {}, 0
for _, r in rows(PIECES) do
	local name, kit = r[1], tonumber(r[2])
	folder[name] = r[5]
	if groups[name] then
		local base, scale = frame(kit)
		local model = Instance.new("Model")
		model.Name = name
		for _, part in groups[name] do
			setup(part)
			part.Parent = model
		end
		local start = base * CFrame.new(Vector3.new(tonumber(r[3]), tonumber(r[4]), 0) * scale)
		for _, l in lamps[name] or {} do
			local spot = Instance.new("Attachment")
			spot.Name = "Lamp"
			spot.Parent = groups[name][1]
			spot.WorldPosition = (start * CFrame.new(Vector3.new(tonumber(l[2]), tonumber(l[3]), tonumber(l[4])) * scale)).Position
			local light = Instance.new("PointLight")
			light.Brightness = tonumber(l[5])
			light.Range = math.min(60, tonumber(l[6]))
			light.Color = Color3.fromRGB(tonumber(l[7]), tonumber(l[8]), tonumber(l[9]))
			light.Enabled = LIGHTS_ON
			light.Parent = spot
		end
		if r[5] == "Army" then
			-- soldiers: every part remembers its place, the script Army moves copies of it
			for _, part in groups[name] do
				local limb = part.Name:match("__(%a+)_") or "Torso"
				local rest = start:Inverse() * part.CFrame
				part:SetAttribute("Limb", limb)
				part:SetAttribute("Rest", rest.Rotation + rest.Position / scale)
				part.Size = part.Size / scale
				part.CanCollide = false
				part.CastShadow = limb == "Torso" or limb == "HBody"
			end
			model.Parent = soldiers
			continue
		end
		model.Parent = store
		ready[name] = { model = model, inside = start:Inverse() * model:GetPivot(), scale = scale }
	else
		problems += 1
		warn("not found in the kits: " .. name)
	end
end

local old = workspace:FindFirstChild(MAP)
if old then
	old:Destroy()
end
local map = Instance.new("Folder")
map.Name = MAP
local places = {}
for _, n in { "Buildings", "Street", "Nature", "Ground" } do
	places[n] = Instance.new("Folder")
	places[n].Name = n
	places[n].Parent = map
end
-- Blender: x right, y back, z up
local world = CFrame.fromMatrix(WHERE, Vector3.new(1, 0, 0), Vector3.new(0, 0, -1), Vector3.new(0, 1, 0))
local count = 0
for _, r in rows(PLACES) do
	local piece = ready[r[1]]
	if piece then
		local size = tonumber(r[6]) / piece.scale
		local copy = piece.model:Clone()
		if math.abs(size - 1) > 0.0005 then
			copy:ScaleTo(copy:GetScale() * size)
		end
		local target = world * CFrame.new(tonumber(r[2]), tonumber(r[3]), tonumber(r[4])) * CFrame.Angles(0, 0, math.rad(tonumber(r[5])))
		copy:PivotTo(target * (piece.inside.Rotation + piece.inside.Position * size))
		copy.Parent = places[folder[r[1]]]
		count += 1
	end
end
local spawn = Instance.new("SpawnLocation")
spawn.Name = "Spawn"
spawn.Anchored = true
spawn.CanCollide = false
spawn.Transparency = 1
spawn.Neutral = true
spawn.Size = Vector3.new(8, 1, 8)
spawn.CFrame = CFrame.new(WHERE + Vector3.new(SPAWN.X, SPAWN.Z, -SPAWN.Y))
for _, child in spawn:GetChildren() do
	child:Destroy()
end
spawn.Parent = map
map.Parent = workspace
if #soldiers:GetChildren() > 0 then
	local pack = game:GetService("ReplicatedStorage"):FindFirstChild("BattleScene")
	local former = pack:FindFirstChild("Soldiers")
	if former then
		former:Destroy()
	end
	soldiers.Parent = pack
end
for _, m in marks do
	m:Destroy()
end
store.Parent = game:GetService("ServerStorage")
game:GetService("ChangeHistoryService"):SetWaypoint("Built " .. MAP)
print(("%s is ready: %d pieces in Workspace.%s"):format(MAP, count, MAP) .. (problems > 0 and (" (" .. problems .. " kinds were missing)") or ""))
if not exact then
	print("To walk through doorways: select all MeshParts of the map and set CollisionFidelity to PreciseConvexDecomposition.")
end
