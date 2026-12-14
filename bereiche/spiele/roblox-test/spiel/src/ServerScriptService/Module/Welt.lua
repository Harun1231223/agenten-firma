--!nonstrict
-- Baut die ganze Karte per Code (Boden, Plattform, Kran-Gerüst, Höhenlinie, Baumeister, Windpfeil).
local Workspace = game:GetService("Workspace")
local Lighting = game:GetService("Lighting")
local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Kran = require(ReplicatedStorage.Shared.Kran)
local K = Config.Karte

local Welt = {}

local function neuerTeil(parent, name, groesse, position, farbe, material)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = groesse
	p.Position = position
	p.Color = farbe
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end
Welt.neuerTeil = neuerTeil

local function ohneKollision(p)
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
end

local function baueBaumeister(parent)
	local m = Instance.new("Model")
	m.Name = "Baumeister"
	local basis = CFrame.new(-14, K.BodenOben, 16)
	local blau = Color3.fromRGB(50, 70, 130)
	local orange = Color3.fromRGB(235, 130, 40)
	local haut = Color3.fromRGB(245, 205, 160)
	local gelb = Color3.fromRGB(250, 210, 50)

	local function teil(name, groesse, offset, farbe, kugel)
		local p = Instance.new("Part")
		p.Name = name
		p.Anchored = true
		p.CanCollide = false
		p.Size = groesse
		p.CFrame = basis * CFrame.new(offset)
		p.Color = farbe
		p.Material = Enum.Material.SmoothPlastic
		if kugel then
			p.Shape = Enum.PartType.Ball
		end
		p.Parent = m
		return p
	end

	teil("BeinL", Vector3.new(0.8, 1.6, 0.8), Vector3.new(-0.55, 0.8, 0), blau)
	teil("BeinR", Vector3.new(0.8, 1.6, 0.8), Vector3.new(0.55, 0.8, 0), blau)
	local torso = teil("Torso", Vector3.new(2, 2.4, 1.2), Vector3.new(0, 2.8, 0), orange)
	teil("ArmL", Vector3.new(0.6, 2, 0.6), Vector3.new(-1.35, 2.9, 0), orange)
	teil("ArmR", Vector3.new(0.6, 2, 0.6), Vector3.new(1.35, 2.9, 0), orange)
	teil("Kopf", Vector3.new(1.7, 1.7, 1.7), Vector3.new(0, 4.85, 0), haut, true)
	teil("Helm", Vector3.new(2.1, 0.7, 2.1), Vector3.new(0, 5.65, 0), gelb)
	m.PrimaryPart = torso
	m.Parent = parent
	return m
end

local function baueWindpfeil(parent)
	local teile = {}
	local function add(groesse, rel)
		local p = Instance.new("Part")
		p.Name = "Windpfeil"
		p.Anchored = true
		ohneKollision(p)
		p.Size = groesse
		p.Color = Color3.fromRGB(255, 255, 255)
		p.Material = Enum.Material.Neon
		p.Transparency = 1
		p.Parent = parent
		table.insert(teile, { teil = p, rel = rel })
	end
	add(Vector3.new(14, 0.7, 0.7), CFrame.new())
	local w = math.rad(35)
	local spitze = Vector3.new(7, 0, 0)
	for _, vz in ipairs({ 1, -1 }) do
		local d = Vector3.new(-math.cos(w), 0, vz * math.sin(w))
		local mitte = spitze + d * 2
		add(Vector3.new(0.7, 0.7, 4), CFrame.lookAt(mitte, mitte + d))
	end
	return teile
end

-- Windpfeil zeigen/verstecken. winkel in Bogenmaß (Richtung, in die der Wind weht).
function Welt.windpfeil(refs, winkel, sichtbar)
	if sichtbar then
		local dir = Vector3.new(math.cos(winkel), 0, math.sin(winkel))
		local mitte = Vector3.new(0, K.PlattformOben + 26, 0) - dir * 14
		local pivot = CFrame.new(mitte) * CFrame.Angles(0, -winkel, 0)
		for _, e in ipairs(refs.Windpfeil) do
			e.teil.CFrame = pivot * e.rel
		end
	end
	for _, e in ipairs(refs.Windpfeil) do
		e.teil.Transparency = sichtbar and 0.15 or 1
	end
end

-- kleine Animation des Platzhalter-Baumeisters: "zittern" oder "jubeln"
function Welt.animiere(modell, art, dauer)
	if modell:GetAttribute("Animiert") then
		return
	end
	modell:SetAttribute("Animiert", true)
	task.spawn(function()
		local basis = modell:GetPivot()
		local t0 = os.clock()
		while os.clock() - t0 < dauer do
			local t = os.clock() - t0
			if art == "zittern" then
				modell:PivotTo(basis * CFrame.Angles(0, 0, math.sin(t * 35) * 0.07))
			else
				modell:PivotTo(basis * CFrame.new(0, math.abs(math.sin(t * 7)) * 1.5, 0))
			end
			task.wait(0.05)
		end
		modell:PivotTo(basis)
		modell:SetAttribute("Animiert", nil)
	end)
end

function Welt.loescheBloecke(refs)
	refs.Bloecke:ClearAllChildren()
end

function Welt.bauen()
	local refs = {}

	-- Kollisionsgruppen: Spieler stoßen keine Blöcke um
	pcall(function()
		PhysicsService:RegisterCollisionGroup("Bloecke")
	end)
	pcall(function()
		PhysicsService:RegisterCollisionGroup("Spieler")
	end)
	pcall(function()
		PhysicsService:CollisionGroupSetCollidable("Spieler", "Bloecke", false)
	end)

	-- Standardteile der Vorlage entfernen
	for _, n in ipairs({ "Baseplate", "SpawnLocation" }) do
		local alt = Workspace:FindFirstChild(n)
		if alt then
			alt:Destroy()
		end
	end

	-- Schlicht und leistungsschonend
	Lighting.GlobalShadows = false
	Lighting.ClockTime = 14
	Lighting.Brightness = 2
	Lighting.Ambient = Color3.fromRGB(140, 140, 150)

	local karte = Instance.new("Folder")
	karte.Name = "Karte"
	karte.Parent = Workspace
	refs.Karte = karte

	-- Boden und Plattformsockel
	neuerTeil(karte, "Boden", Vector3.new(200, 4, 200), Vector3.new(0, K.BodenOben - 2, 0), Color3.fromRGB(110, 150, 100), Enum.Material.Grass)
	local hoeheSockel = K.PlattformOben - K.BodenOben
	neuerTeil(
		karte,
		"Plattform",
		Vector3.new(K.PlattformGroesse, hoeheSockel, K.PlattformGroesse),
		Vector3.new(0, (K.PlattformOben + K.BodenOben) / 2, 0),
		Color3.fromRGB(190, 190, 200)
	)

	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "SpawnLocation"
	spawn.Anchored = true
	spawn.Neutral = true
	spawn.Size = Vector3.new(14, 1, 14)
	spawn.Position = Vector3.new(-40, K.BodenOben + 0.5, 0)
	spawn.Color = Color3.fromRGB(120, 180, 230)
	spawn.TopSurface = Enum.SurfaceType.Smooth
	spawn.Parent = karte

	-- Kran-Gerüst: 4 Pfeiler, Rahmen, 8 Balken
	local grau = Color3.fromRGB(90, 95, 105)
	local rahmenY = K.BalkenHoehe + 4
	local pfeilerHoehe = rahmenY - K.BodenOben
	for _, sx in ipairs({ -1, 1 }) do
		for _, sz in ipairs({ -1, 1 }) do
			neuerTeil(karte, "Pfeiler", Vector3.new(1.5, pfeilerHoehe, 1.5), Vector3.new(sx * 13.5, K.BodenOben + pfeilerHoehe / 2, sz * 13.5), grau)
		end
	end
	for _, s in ipairs({ -1, 1 }) do
		ohneKollision(neuerTeil(karte, "Rahmen", Vector3.new(27, 0.8, 0.8), Vector3.new(0, rahmenY, s * 13.5), grau))
		ohneKollision(neuerTeil(karte, "Rahmen", Vector3.new(0.8, 0.8, 27), Vector3.new(s * 13.5, rahmenY, 0), grau))
	end
	for slot = 1, Config.MaxSlots do
		local achse, versatz, hoehe = Kran.slotDaten(slot)
		local groesse = achse == "X" and Vector3.new(27, 0.5, 0.5) or Vector3.new(0.5, 0.5, 27)
		local pos = achse == "X" and Vector3.new(0, hoehe, versatz) or Vector3.new(versatz, hoehe, 0)
		ohneKollision(neuerTeil(karte, "Balken" .. slot, groesse, pos, Color3.fromRGB(230, 160, 50)))
	end

	-- Höhenlinie (Teamziel)
	local linieY = K.PlattformOben + K.ZielHoehe
	local rot = Color3.fromRGB(255, 70, 70)
	local erste
	for _, s in ipairs({ -1, 1 }) do
		local a = neuerTeil(karte, "Hoehenlinie", Vector3.new(20, 0.3, 0.3), Vector3.new(0, linieY, s * 10), rot, Enum.Material.Neon)
		local b = neuerTeil(karte, "Hoehenlinie", Vector3.new(0.3, 0.3, 20), Vector3.new(s * 10, linieY, 0), rot, Enum.Material.Neon)
		ohneKollision(a)
		ohneKollision(b)
		a.Transparency = 0.2
		b.Transparency = 0.2
		erste = erste or a
	end
	local bg = Instance.new("BillboardGui")
	bg.Size = UDim2.fromOffset(90, 26)
	bg.StudsOffset = Vector3.new(0, 1.5, 0)
	bg.MaxDistance = 250
	bg.Parent = erste
	local tl = Instance.new("TextLabel")
	tl.Size = UDim2.fromScale(1, 1)
	tl.BackgroundTransparency = 1
	tl.Text = "ZIEL"
	tl.TextColor3 = rot
	tl.TextStrokeTransparency = 0.5
	tl.Font = Enum.Font.GothamBold
	tl.TextSize = 20
	tl.Parent = bg

	-- Daten-Teile der Kräne (unsichtbar, tragen die Attribute; Anzeige macht der Client)
	local kraene = Instance.new("Folder")
	kraene.Name = "Kraene"
	kraene.Parent = Workspace
	refs.Kraene = kraene

	local bloecke = Instance.new("Folder")
	bloecke.Name = "Bloecke"
	bloecke.Parent = Workspace
	refs.Bloecke = bloecke

	refs.Windpfeil = baueWindpfeil(karte)
	refs.Baumeister = baueBaumeister(karte)

	return refs
end

return Welt
