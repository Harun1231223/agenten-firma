--!nonstrict
-- v1.0-a Sky Race: baut die Wolkeninsel, die Plattformen im Halbkreis (pro Runde neu), Cloud Lines,
-- Windpfeile und die Lichtstimmung. Nur Roblox-Grundteile, keine Katalog-Assets.
local Workspace = game:GetService("Workspace")
local Lighting = game:GetService("Lighting")
local PhysicsService = game:GetService("PhysicsService")
local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local K = Config.Karte
local R = Config.Rennen

local Arena = {}
local refs = {}
local pfeile = {} -- slot -> {teile}
local checkpoints = {} -- index -> { {label, balken = {parts}} je Turm }
local stimmungStufe = nil

local function teil(parent, name, groesse, cf, farbe, material)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = groesse
	p.CFrame = cf
	p.Color = farbe
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function ohneKollision(p)
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
end

-- Position und Rahmen eines Turms. k = 1..n von links nach rechts. Blickrichtung (LookVector) = nach aussen,
-- RightVector = Tangente = Kamera-Rechts.
function Arena.turmRahmen(k, n)
	local a = (k - (n + 1) / 2) * R.BogenSchritt
	local pos = Vector3.new(R.Radius * math.sin(a), 0, -R.Radius * math.cos(a))
	local aussen = Vector3.new(math.sin(a), 0, -math.cos(a))
	return CFrame.lookAt(pos, pos + aussen), a
end

function Arena.init()
	pcall(function()
		PhysicsService:RegisterCollisionGroup("Bloecke")
	end)
	pcall(function()
		PhysicsService:RegisterCollisionGroup("Spieler")
	end)
	pcall(function()
		PhysicsService:CollisionGroupSetCollidable("Spieler", "Bloecke", false)
	end)
	for _, n in ipairs({ "Baseplate", "SpawnLocation" }) do
		local alt = Workspace:FindFirstChild(n)
		if alt then
			alt:Destroy()
		end
	end

	-- Licht und Stimmung
	Lighting.GlobalShadows = false
	Lighting.ClockTime = 9
	Lighting.Brightness = 2.4
	Lighting.Ambient = Color3.fromRGB(150, 155, 170)
	Lighting.OutdoorAmbient = Color3.fromRGB(150, 155, 170)
	for _, klasse in ipairs({ "Atmosphere", "BloomEffect", "SunRaysEffect", "Sky" }) do
		local alt = Lighting:FindFirstChildOfClass(klasse)
		if alt then
			alt:Destroy()
		end
	end
	Instance.new("Sky").Parent = Lighting
	local atm = Instance.new("Atmosphere")
	atm.Density = 0.28
	atm.Offset = 0.25
	atm.Color = Color3.fromRGB(205, 220, 240)
	atm.Decay = Color3.fromRGB(150, 170, 205)
	atm.Glare = 0.2
	atm.Haze = 1.2
	atm.Parent = Lighting
	local bloom = Instance.new("BloomEffect")
	bloom.Intensity = 0.35
	bloom.Size = 24
	bloom.Threshold = 1.1
	bloom.Parent = Lighting
	local rays = Instance.new("SunRaysEffect")
	rays.Intensity = 0.06
	rays.Spread = 0.6
	rays.Parent = Lighting

	local karte = Instance.new("Folder")
	karte.Name = "Karte"
	karte.Parent = Workspace
	refs.Karte = karte

	-- Wolkeninsel (Zylinder, Achse senkrecht)
	local boden = teil(karte, "Wolkeninsel", Vector3.new(4, 240, 240), CFrame.new(0, K.BodenOben - 2, 0) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(238, 244, 252))
	boden.Shape = Enum.PartType.Cylinder
	local rand = teil(karte, "InselRand", Vector3.new(6, 236, 236), CFrame.new(0, K.BodenOben - 6.2, 0) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(200, 215, 235))
	rand.Shape = Enum.PartType.Cylinder

	-- weiche Wolken (Kugeln), deterministisch
	local rng = Random.new(7)
	local wolken = Instance.new("Folder")
	wolken.Name = "Wolken"
	wolken.Parent = karte
	for i = 1, 26 do
		local ang = rng:NextNumber(0, 2 * math.pi)
		local dist = rng:NextNumber(120, 230)
		local g = rng:NextNumber(28, 70)
		local y = rng:NextNumber(-70, i % 5 == 0 and 30 or -14)
		local w = teil(wolken, "Wolke", Vector3.new(g * 1.6, g * 0.7, g), CFrame.new(math.cos(ang) * dist, y, math.sin(ang) * dist), Color3.fromRGB(255, 255, 255))
		w.Shape = Enum.PartType.Ball
		w.Transparency = 0.12
		ohneKollision(w)
	end

	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "SpawnLocation"
	spawn.Anchored = true
	spawn.Neutral = true
	spawn.Size = Vector3.new(16, 1, 16)
	spawn.Position = Vector3.new(0, K.BodenOben + 0.5, 28)
	spawn.Color = Color3.fromRGB(168, 230, 207)
	spawn.TopSurface = Enum.SurfaceType.Smooth
	spawn.Parent = karte

	refs.Plattformen = Instance.new("Folder")
	refs.Plattformen.Name = "Plattformen"
	refs.Plattformen.Parent = karte

	-- Kran-Datenteile (Attribute), 8 Slots, unsichtbar
	local kraene = Instance.new("Folder")
	kraene.Name = "Kraene"
	kraene.Parent = Workspace
	refs.Kraene = kraene
	refs.KranTeile = {}
	for slot = 1, R.MaxTuerme do
		local p = Instance.new("Part")
		p.Name = "Kran_" .. slot
		p.Anchored = true
		p.Transparency = 1
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.Size = Vector3.one
		p:SetAttribute("Slot", slot)
		p:SetAttribute("Aktiv", false)
		p:SetAttribute("Bogen", true)
		p.Parent = kraene
		refs.KranTeile[slot] = p
	end

	local bloecke = Instance.new("Folder")
	bloecke.Name = "Bloecke"
	bloecke.Parent = Workspace
	refs.Bloecke = bloecke

	return refs
end

function Arena.loescheBloecke()
	refs.Bloecke:ClearAllChildren()
end

-- plan = Liste {cf = Turmrahmen, farbe = Color3}; baut Sockel, Rand in Turmfarbe, Cloud Line und Windpfeil je Turm
function Arena.bauePlattformen(plan)
	refs.Plattformen:ClearAllChildren()
	pfeile = {}
	checkpoints = {}
	local hoeheSockel = K.PlattformOben - K.BodenOben
	local g = R.Plattform
	for slot, e in ipairs(plan) do
		local ordner = Instance.new("Folder")
		ordner.Name = "Turm" .. slot
		ordner.Parent = refs.Plattformen
		local cf = e.cf
		teil(ordner, "Sockel", Vector3.new(g, hoeheSockel, g), cf * CFrame.new(0, (K.PlattformOben + K.BodenOben) / 2, 0), Color3.fromRGB(196, 202, 214))
		-- Rand in der Turmfarbe (4 duenne Streifen auf der Plattform)
		for _, s in ipairs({ -1, 1 }) do
			local a = teil(ordner, "Rand", Vector3.new(g, 0.25, 0.7), cf * CFrame.new(0, K.PlattformOben + 0.12, s * (g / 2 - 0.35)), e.farbe, Enum.Material.Neon)
			local b = teil(ordner, "Rand", Vector3.new(0.7, 0.25, g - 1.4), cf * CFrame.new(s * (g / 2 - 0.35), K.PlattformOben + 0.12, 0), e.farbe, Enum.Material.Neon)
			ohneKollision(a)
			ohneKollision(b)
		end
		-- Cloud Line
		local linieY = K.PlattformOben + R.Ziel
		local weiss = Color3.fromRGB(255, 255, 255)
		local ersterStreifen
		for _, s in ipairs({ -1, 1 }) do
			local a = teil(ordner, "CloudLine", Vector3.new(g + 2, 0.3, 0.3), cf * CFrame.new(0, linieY, s * (g / 2 + 1)), weiss, Enum.Material.Neon)
			local b = teil(ordner, "CloudLine", Vector3.new(0.3, 0.3, g + 2), cf * CFrame.new(s * (g / 2 + 1), linieY, 0), weiss, Enum.Material.Neon)
			a.Transparency = 0.3
			b.Transparency = 0.3
			ohneKollision(a)
			ohneKollision(b)
			ersterStreifen = ersterStreifen or a
		end
		local bg = Instance.new("BillboardGui")
		bg.Size = UDim2.fromOffset(110, 24)
		bg.StudsOffset = Vector3.new(0, 1.6, 0)
		bg.MaxDistance = 400
		bg.AlwaysOnTop = false
		bg.Parent = ersterStreifen
		local tl = Instance.new("TextLabel")
		tl.Size = UDim2.fromScale(1, 1)
		tl.BackgroundTransparency = 1
		tl.Text = "CLOUD LINE"
		tl.TextColor3 = weiss
		tl.TextStrokeTransparency = 0.4
		tl.Font = Enum.Font.GothamBold
		tl.TextSize = 16
		tl.Parent = bg

		-- v1.1 Checkpoint-Banner (Wolkenbanner bei Anteil von Ziel)
		for i, anteil in ipairs(R.Checkpoints) do
			local hoehe = math.floor(R.Ziel * anteil + 0.5)
			local cy = K.PlattformOben + R.Ziel * anteil
			local gold = Color3.fromRGB(255, 214, 120)
			local balken = {}
			local labelTeil
			for _, sgn in ipairs({ -1, 1 }) do
				local a = teil(ordner, "Checkpoint" .. i, Vector3.new(g + 2, 0.25, 0.25), cf * CFrame.new(0, cy, sgn * (g / 2 + 1)), gold, Enum.Material.Neon)
				local b = teil(ordner, "Checkpoint" .. i, Vector3.new(0.25, 0.25, g + 2), cf * CFrame.new(sgn * (g / 2 + 1), cy, 0), gold, Enum.Material.Neon)
				a.Transparency = 0.35
				b.Transparency = 0.35
				ohneKollision(a)
				ohneKollision(b)
				table.insert(balken, a)
				table.insert(balken, b)
				labelTeil = labelTeil or a
			end
			local cbg = Instance.new("BillboardGui")
			cbg.Size = UDim2.fromOffset(190, 26)
			cbg.StudsOffset = Vector3.new(0, 1.6, 0)
			cbg.MaxDistance = 400
			cbg.AlwaysOnTop = false
			cbg.Parent = labelTeil
			local ctl = Instance.new("TextLabel")
			ctl.Size = UDim2.fromScale(1, 1)
			ctl.BackgroundTransparency = 1
			ctl.Text = "CHECKPOINT " .. hoehe
			ctl.TextColor3 = gold
			ctl.TextStrokeTransparency = 0.4
			ctl.Font = Enum.Font.GothamBold
			ctl.TextSize = 15
			ctl.Parent = cbg
			checkpoints[i] = checkpoints[i] or {}
			table.insert(checkpoints[i], { label = ctl, balken = balken, hoehe = hoehe })
		end

		-- Windpfeil (3 Teile), wird bei Gust/Breeze gezeigt
		local teile = {}
		local function add(groesse, rel)
			local p = Instance.new("Part")
			p.Name = "Windpfeil"
			p.Anchored = true
			ohneKollision(p)
			p.Size = groesse
			p.Color = Color3.fromRGB(168, 230, 207) -- Fiep-Mint
			p.Material = Enum.Material.Neon
			p.Transparency = 1
			p.Parent = ordner
			table.insert(teile, { teil = p, rel = rel })
		end
		add(Vector3.new(12, 0.7, 0.7), CFrame.new())
		local w = math.rad(35)
		local spitze = Vector3.new(6, 0, 0)
		for _, vz in ipairs({ 1, -1 }) do
			local d = Vector3.new(-math.cos(w), 0, vz * math.sin(w))
			local mitte = spitze + d * 2
			add(Vector3.new(0.7, 0.7, 4), CFrame.lookAt(mitte, mitte + d))
		end
		pfeile[slot] = { teile = teile, cf = cf }
	end
end

-- Erster Turm am Checkpoint i: Name leuchtet auf allen Bannern auf
function Arena.checkpointErster(i, name, farbe)
	for _, e in ipairs(checkpoints[i] or {}) do
		e.label.Text = "First: " .. name
		e.label.TextColor3 = farbe
		e.label.TextSize = 18
		for _, b in ipairs(e.balken) do
			b.Color = farbe
			b.Transparency = 0.05
		end
	end
end

function Arena.checkpointZuruecksetzen()
	for _, liste in pairs(checkpoints) do
		for _, e in ipairs(liste) do
			e.label.Text = "CHECKPOINT " .. e.hoehe
			e.label.TextColor3 = Color3.fromRGB(255, 214, 120)
			e.label.TextSize = 15
			for _, b in ipairs(e.balken) do
				b.Color = Color3.fromRGB(255, 214, 120)
				b.Transparency = 0.35
			end
		end
	end
end

-- Windpfeil ueber dem Turm zeigen/verstecken. winkel = Richtung (Bogenmass) in der Welt, hoeheY = absolute Hoehe
function Arena.pfeil(slot, winkel, sichtbar, hoeheY)
	local pf = pfeile[slot]
	if not pf then
		return
	end
	if sichtbar then
		local dir = Vector3.new(math.cos(winkel), 0, math.sin(winkel))
		local basis = pf.cf.Position
		local mitte = Vector3.new(basis.X, hoeheY, basis.Z) - dir * 12
		local pivot = CFrame.new(mitte) * CFrame.Angles(0, -winkel, 0)
		for _, e in ipairs(pf.teile) do
			e.teil.CFrame = pivot * e.rel
		end
	end
	for _, e in ipairs(pf.teile) do
		e.teil.Transparency = sichtbar and 0.1 or 1
	end
end

-- Lichtstimmung nach dem Anteil der hoechsten Hoehe am Ziel: Morgen, Gold, Sonnenuntergang, Nacht
local STIMMUNGEN = {
	{ ab = 0, clock = 9, hell = 2.4 },
	{ ab = 0.25, clock = 15.3, hell = 2.3 },
	{ ab = 0.5, clock = 17.9, hell = 2.0 },
	{ ab = 0.75, clock = 22, hell = 1.4 },
}
function Arena.stimmung(anteil)
	local stufe = 1
	for i, s in ipairs(STIMMUNGEN) do
		if anteil >= s.ab then
			stufe = i
		end
	end
	if stufe == stimmungStufe then
		return
	end
	stimmungStufe = stufe
	local s = STIMMUNGEN[stufe]
	TweenService:Create(Lighting, TweenInfo.new(4, Enum.EasingStyle.Sine), { ClockTime = s.clock, Brightness = s.hell }):Play()
end

function Arena.stimmungZuruecksetzen()
	stimmungStufe = nil
	Arena.stimmung(0)
end

return Arena
