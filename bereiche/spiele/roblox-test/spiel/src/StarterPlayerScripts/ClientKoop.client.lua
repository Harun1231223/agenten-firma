--!nonstrict
-- Client Koop-Modus (Storm Tower): Oberfläche, Kran-Anzeige (lokal bewegt), Eingabe für Maus und Touch, Emotes, Farbwahl.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")
local Debris = game:GetService("Debris")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
if Config.Modus ~= "koop" then
	return -- v1.0-a: dieser Client gehoert zum Koop-Modus (Storm Tower); Sky Race nutzt ClientRennen
end
local Katalog = require(Shared:WaitForChild("Katalog"))
local Kran = require(Shared:WaitForChild("Kran"))

local spieler = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local info = ReplicatedStorage:WaitForChild("RundenInfo")
local kraeneOrdner = Workspace:WaitForChild("Kraene")

local function neu(klasse, eigenschaften, parent)
	local o = Instance.new(klasse)
	for k, v in pairs(eigenschaften) do
		o[k] = v
	end
	o.Parent = parent
	return o
end

-- "2026-12-14" -> "Dec 14, 2026" (nur Anzeige, der Schluessel bleibt ISO)
local MONATE = { "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec" }
local function datumEnglisch(tag)
	local j, m, t = string.match(tostring(tag or ""), "^(%d+)-(%d+)-(%d+)$")
	if not j then
		return tostring(tag or "")
	end
	return string.format("%s %d, %s", MONATE[tonumber(m)] or m, tonumber(t), j)
end

-- Sound: spielt nur, wenn in Config.Sounds eine ID steht (leer = still, kein Fehler).
-- tempo = PlaybackSpeed (Tonhoehe), laut = Lautstaerke-Faktor 0..1.
local soundAn = true
local function ton(name, tempo, laut)
	if not soundAn then
		return
	end
	local id = Config.Sounds[name]
	if id and id ~= "" then
		local s = neu("Sound", {
			SoundId = id,
			Volume = (Config.SoundLautstaerke or 0.5) * (laut or 1),
			PlaybackSpeed = tempo or 1,
		}, Workspace)
		s:Play()
		Debris:AddItem(s, 5)
	end
end

-- Oberfläche ---------------------------------------------------------------------

local weiss = Color3.fromRGB(255, 255, 255)
local dunkel = Color3.fromRGB(25, 28, 40)

local screen = neu("ScreenGui", { Name = "HUD", ResetOnSpawn = false }, spieler:WaitForChild("PlayerGui"))

local kopf = neu("Frame", {
	Size = UDim2.fromOffset(460, 92),
	Position = UDim2.new(0.5, -230, 0, 8),
	BackgroundColor3 = dunkel,
	BackgroundTransparency = 0.3,
	BorderSizePixel = 0,
}, screen)
neu("UICorner", { CornerRadius = UDim.new(0, 10) }, kopf)
local statusLabel = neu("TextLabel", {
	Size = UDim2.new(1, 0, 0, 38),
	BackgroundTransparency = 1,
	TextColor3 = weiss,
	Font = Enum.Font.GothamBold,
	TextSize = 22,
	Text = "",
}, kopf)
local infoLabel = neu("TextLabel", {
	Position = UDim2.fromOffset(0, 38),
	Size = UDim2.new(1, 0, 0, 28),
	BackgroundTransparency = 1,
	TextColor3 = Color3.fromRGB(210, 220, 240),
	Font = Enum.Font.Gotham,
	TextSize = 16,
	Text = "",
}, kopf)
-- v0.6: "Next block" mittig unter der Hoehenanzeige (nicht mehr oben links, dort liegt der Chat)
local naechsterLabel = neu("TextLabel", {
	Position = UDim2.fromOffset(0, 66),
	Size = UDim2.new(1, 0, 0, 22),
	BackgroundTransparency = 1,
	TextColor3 = Color3.fromRGB(255, 220, 120),
	Font = Enum.Font.GothamBold,
	TextSize = 16,
	Text = "",
}, kopf)
-- "Daily tower <Datum>" unten mittig, klein (Nebeninfo)
local ecke = neu("TextLabel", {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -8),
	Size = UDim2.fromOffset(240, 18),
	BackgroundTransparency = 1,
	TextColor3 = weiss,
	TextStrokeTransparency = 0.5,
	Font = Enum.Font.Gotham,
	TextSize = 13,
	Text = "",
}, screen)

local windBanner = neu("TextLabel", {
	Size = UDim2.fromOffset(460, 54),
	Position = UDim2.new(0.5, -230, 0, 112),
	BackgroundColor3 = Color3.fromRGB(200, 60, 50),
	BackgroundTransparency = 0.2,
	TextColor3 = weiss,
	Font = Enum.Font.GothamBlack,
	TextSize = 28,
	Visible = false,
	Text = "",
}, screen)
neu("UICorner", { CornerRadius = UDim.new(0, 10) }, windBanner)

local toast = neu("TextLabel", {
	Size = UDim2.fromOffset(460, 40),
	Position = UDim2.new(0.5, -230, 0, 174),
	BackgroundColor3 = dunkel,
	BackgroundTransparency = 0.25,
	TextColor3 = weiss,
	Font = Enum.Font.GothamMedium,
	TextSize = 17,
	TextWrapped = true,
	Visible = false,
	Text = "",
}, screen)
neu("UICorner", { CornerRadius = UDim.new(0, 8) }, toast)

local hinweis = neu("TextLabel", {
	Size = UDim2.fromOffset(460, 48),
	Position = UDim2.new(0.5, -230, 1, -250),
	BackgroundColor3 = dunkel,
	BackgroundTransparency = 0.3,
	TextColor3 = weiss,
	Font = Enum.Font.Gotham,
	TextSize = 15,
	TextWrapped = true,
	Text = "Click, tap or press E to drop your block. Aim at the platform. Together we keep the tower standing through the storm.",
}, screen)
neu("UICorner", { CornerRadius = UDim.new(0, 8) }, hinweis)
task.delay(40, function()
	hinweis.Visible = false
end)

-- Wurf-Knopf mit Wartebalken
local wurfKnopf = neu("TextButton", {
	Size = UDim2.fromOffset(240, 60),
	Position = UDim2.new(0.5, -120, 1, -85),
	BackgroundColor3 = Color3.fromRGB(60, 150, 90),
	TextColor3 = weiss,
	Font = Enum.Font.GothamBold,
	TextSize = 20,
	Text = "Drop block",
	AutoButtonColor = true,
}, screen)
neu("UICorner", { CornerRadius = UDim.new(0, 12) }, wurfKnopf)
local balken = neu("Frame", {
	Size = UDim2.new(0, 0, 0, 6),
	Position = UDim2.new(0, 0, 1, -6),
	BackgroundColor3 = Color3.fromRGB(255, 255, 255),
	BackgroundTransparency = 0.3,
	BorderSizePixel = 0,
}, wurfKnopf)

-- Sound an/aus (neben dem Wurfknopf)
local soundKnopf = neu("TextButton", {
	Size = UDim2.fromOffset(90, 36),
	Position = UDim2.new(0.5, 130, 1, -73),
	BackgroundColor3 = dunkel,
	BackgroundTransparency = 0.25,
	TextColor3 = weiss,
	Font = Enum.Font.GothamBold,
	TextSize = 14,
	Text = "Sound: on",
}, screen)
neu("UICorner", { CornerRadius = UDim.new(0, 8) }, soundKnopf)
soundKnopf.Activated:Connect(function()
	soundAn = not soundAn
	soundKnopf.Text = soundAn and "Sound: on" or "Sound: off"
end)

-- Emotes
local emoteLeiste = neu("Frame", {
	Size = UDim2.fromOffset(240, 44),
	Position = UDim2.new(0, 10, 1, -150),
	BackgroundTransparency = 1,
}, screen)
neu("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 6) }, emoteLeiste)
for _, e in ipairs(Config.Emotes) do
	local b = neu("TextButton", {
		Size = UDim2.fromOffset(76, 44),
		BackgroundColor3 = dunkel,
		BackgroundTransparency = 0.25,
		TextColor3 = weiss,
		Font = Enum.Font.GothamBold,
		TextSize = 13,
		Text = e.text,
		TextWrapped = true,
	}, emoteLeiste)
	neu("UICorner", { CornerRadius = UDim.new(0, 8) }, b)
	b.Activated:Connect(function()
		remotes.Emote:FireServer(e.id)
	end)
end

-- Blockfarben
local farbLeiste = neu("Frame", {
	Size = UDim2.fromOffset(260, 44),
	Position = UDim2.new(0.5, -130, 1, -140),
	BackgroundTransparency = 1,
}, screen)
neu("UIListLayout", {
	FillDirection = Enum.FillDirection.Horizontal,
	HorizontalAlignment = Enum.HorizontalAlignment.Center,
	Padding = UDim.new(0, 8),
}, farbLeiste)
local farbKnoepfe = {}
for _, e in ipairs(Katalog.Eintraege) do
	if e.art == "blockfarbe" then
		local b = neu("TextButton", {
			Size = UDim2.fromOffset(40, 40),
			BackgroundColor3 = e.farbe,
			TextColor3 = weiss,
			Font = Enum.Font.GothamBold,
			TextSize = 11,
			Text = "",
			TextStrokeTransparency = 0.3,
		}, farbLeiste)
		neu("UICorner", { CornerRadius = UDim.new(0, 8) }, b)
		local strich = neu("UIStroke", { Color = weiss, Thickness = 0 }, b)
		b.Activated:Connect(function()
			remotes.FarbeWaehlen:FireServer(e.id)
		end)
		farbKnoepfe[e.id] = { knopf = b, strich = strich, eintrag = e }
	end
end

local function farbenAktualisieren()
	local inv = {}
	for id in string.gmatch(spieler:GetAttribute("Inventar") or "", "[^,]+") do
		inv[id] = true
	end
	local gewaehlt = spieler:GetAttribute("Gewaehlt")
	for id, f in pairs(farbKnoepfe) do
		local besitzt = inv[id] == true
		f.knopf.BackgroundTransparency = besitzt and 0 or 0.6
		f.knopf.Active = besitzt
		f.knopf.AutoButtonColor = besitzt
		f.strich.Thickness = (id == gewaehlt) and 3 or 0
		if besitzt then
			f.knopf.Text = ""
		else
			f.knopf.Text = "Day " .. tostring(f.eintrag.ab or "?")
			f.knopf.TextWrapped = true
		end
	end
end
spieler:GetAttributeChangedSignal("Inventar"):Connect(farbenAktualisieren)
spieler:GetAttributeChangedSignal("Gewaehlt"):Connect(farbenAktualisieren)
farbenAktualisieren()

-- Nachrichten
local toastZaehler = 0
remotes.Nachricht.OnClientEvent:Connect(function(text, art)
	toastZaehler += 1
	local mein = toastZaehler
	toast.Text = text
	toast.BackgroundColor3 = (art == "gut" and Color3.fromRGB(40, 130, 70)) or (art == "schlecht" and Color3.fromRGB(150, 50, 50)) or dunkel
	toast.Visible = true
	task.delay(5, function()
		if toastZaehler == mein then
			toast.Visible = false
		end
	end)
end)

-- Wurf / Eingabe ----------------------------------------------------------------

local letzterWurf = -100

local function werfen()
	if info:GetAttribute("Phase") ~= "Bau" or not spieler:GetAttribute("Slot") then
		return
	end
	if os.clock() - letzterWurf < Config.WurfPause then
		return
	end
	letzterWurf = os.clock()
	remotes.Wurf:FireServer(Workspace:GetServerTimeNow())
	ton("wurf", 1, 0.8)
end

wurfKnopf.Activated:Connect(werfen)

UserInputService.InputBegan:Connect(function(eingabe, verarbeitet)
	if verarbeitet then
		return
	end
	if eingabe.UserInputType == Enum.UserInputType.MouseButton1 or eingabe.KeyCode == Enum.KeyCode.E then
		werfen()
	end
end)
-- Touch: nur echtes Tippen in die Welt (kein Kamera-Wischen)
UserInputService.TouchTapInWorld:Connect(function(_position, vonUI)
	if not vonUI then
		werfen()
	end
end)

-- Kran-Anzeige (lokal) -----------------------------------------------------------

local lokal = neu("Folder", { Name = "KraeneLokal" }, Workspace)
local visuals = {}

local function baueVisual(teil)
	local function stueck(name, groesse, farbe, material)
		return neu("Part", {
			Name = name,
			Anchored = true,
			CanCollide = false,
			CanQuery = false,
			CanTouch = false,
			CastShadow = false,
			Size = groesse,
			Color = farbe,
			Material = material or Enum.Material.SmoothPlastic,
			Transparency = 1,
		}, lokal)
	end
	local v = {}
	v.wagen = stueck("Wagen", Vector3.new(3, 1, 3), Color3.fromRGB(230, 150, 40))
	v.vorschau = stueck("Vorschau", Vector3.new(3, 3, 3), Color3.fromRGB(200, 200, 200), Enum.Material.Plastic)
	v.zielstrahl = stueck("Zielstrahl", Vector3.new(0.15, 10, 0.15), Color3.fromRGB(255, 255, 255), Enum.Material.Neon)
	local bg = neu("BillboardGui", {
		Size = UDim2.fromOffset(140, 22),
		StudsOffset = Vector3.new(0, 2, 0),
		MaxDistance = 200,
		Adornee = v.wagen,
	}, v.wagen)
	v.name = neu("TextLabel", {
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		TextColor3 = weiss,
		TextStrokeTransparency = 0.4,
		Font = Enum.Font.GothamBold,
		TextSize = 14,
		Text = "",
	}, bg)
	v.formZuletzt = ""
	visuals[teil] = v
end

for _, t in ipairs(kraeneOrdner:GetChildren()) do
	baueVisual(t)
end
kraeneOrdner.ChildAdded:Connect(baueVisual)

local function kraeneBewegen()
	local t = Workspace:GetServerTimeNow()
	local form = Config.Formen[info:GetAttribute("NaechsteForm") or ""]
	local meinSlot = spieler:GetAttribute("Slot")
	local bauPhase = info:GetAttribute("Phase") == "Bau"
	for teil, v in pairs(visuals) do
		local aktiv = teil:GetAttribute("Aktiv") == true
		local zeigeVorschau = aktiv and form ~= nil and bauPhase
		v.wagen.Transparency = aktiv and 0 or 1
		v.vorschau.Transparency = zeigeVorschau and 0.1 or 1
		local meins = aktiv and teil:GetAttribute("Slot") == meinSlot
		v.zielstrahl.Transparency = (meins and bauPhase) and 0.5 or 1
		v.name.Parent.Enabled = aktiv
		if aktiv then
			local pos = Kran.position(
				teil:GetAttribute("Achse"),
				teil:GetAttribute("Versatz"),
				teil:GetAttribute("Hoehe"),
				teil:GetAttribute("Amp"),
				teil:GetAttribute("Speed"),
				teil:GetAttribute("Phase"),
				t
			)
			v.wagen.Position = pos
			local besitzer = teil:GetAttribute("Besitzer")
			local text = meins and "You" or besitzer
			if v.name.Text ~= text then
				v.name.Text = text
			end
			if zeigeVorschau then
				if v.formZuletzt ~= info:GetAttribute("NaechsteForm") then
					v.formZuletzt = info:GetAttribute("NaechsteForm")
					v.vorschau.Size = form.groesse
				end
				v.vorschau.Color = teil:GetAttribute("BlockFarbe")
				v.vorschau.Position = pos - Vector3.new(0, 0.5 + form.groesse.Y / 2 + 0.2, 0)
			end
			if meins then
				local laenge = math.max(1, pos.Y - Config.Karte.PlattformOben)
				v.zielstrahl.Size = Vector3.new(0.15, laenge, 0.15)
				v.zielstrahl.Position = Vector3.new(pos.X, Config.Karte.PlattformOben + laenge / 2, pos.Z)
			end
		end
	end
	-- Wartebalken am Knopf
	local anteil = math.clamp((os.clock() - letzterWurf) / Config.WurfPause, 0, 1)
	balken.Size = UDim2.new(anteil, 0, 0, 6)
end

-- Klang-Ereignisse (nur Client; ohne IDs still) ----------------------------------------

local letzteLandung = 0
local function blockBeobachten(block)
	if not block:IsA("BasePart") then
		return
	end
	local fertig = false
	block.Touched:Connect(function()
		if fertig then
			return
		end
		local tempo = block.AssemblyLinearVelocity.Magnitude
		if tempo < Config.LandungMinTempo then
			return
		end
		local jetzt = os.clock()
		if jetzt - letzteLandung < Config.LandungMinAbstand then
			return
		end
		fertig = true
		letzteLandung = jetzt
		local ziel = math.max(1, Config.Karte.ZielHoehe)
		local hoeheAnteil = math.clamp((info:GetAttribute("Hoehe") or 0) / ziel, 0, 1)
		ton("landung", 0.9 + 0.4 * hoeheAnteil, math.clamp(tempo / 60, 0.3, 1))
	end)
end
local bloeckeOrdner = Workspace:WaitForChild("Bloecke")
bloeckeOrdner.ChildAdded:Connect(blockBeobachten)

local wackelSound = nil
local function wackelnPruefen(bau)
	local id = Config.Sounds.wackeln
	if not id or id == "" then
		return
	end
	local tempo = 0
	if bau and soundAn then
		local hoechster, hoehe = nil, -math.huge
		for _, b in ipairs(bloeckeOrdner:GetChildren()) do
			if b:IsA("BasePart") and b.Position.Y > hoehe and b.Position.Y < 200 then
				hoehe = b.Position.Y
				hoechster = b
			end
		end
		if hoechster then
			tempo = hoechster.AssemblyLinearVelocity.Magnitude
		end
	end
	if tempo > 1.5 then
		if not wackelSound then
			wackelSound = neu("Sound", { SoundId = id, Looped = true, Volume = 0 }, Workspace)
			wackelSound:Play()
		end
		wackelSound.Volume = (Config.SoundLautstaerke or 0.5) * math.clamp(tempo / 8, 0.2, 1)
	elseif wackelSound then
		wackelSound:Destroy()
		wackelSound = nil
	end
end

local meilensteine = {}
local letzterBoe = 0
local letzteSekunde = nil
local letztePhase = ""

-- Textanzeige --------------------------------------------------------------------

local letzteWindPhase = ""

local function hudAktualisieren()
	local phase = info:GetAttribute("Phase") or "Warten"
	local jetzt = Workspace:GetServerTimeNow()
	local s1, s2 = "", ""
	local zuschauer = spieler:GetAttribute("Slot") == nil

	if phase == "Warten" then
		s1 = "Waiting for players ..."
		local bis = info:GetAttribute("WarteBis") or 0
		if bis > 0 then
			s2 = string.format("Starting in %d s with 2 bot cranes if nobody joins", math.max(0, math.ceil(bis - jetzt)))
		else
			s2 = "The server is waiting for the first player"
		end
	elseif phase == "Countdown" then
		s1 = string.format("Round starts in %d", math.max(0, math.ceil((info:GetAttribute("EndeZeit") or jetzt) - jetzt)))
		s2 = "Get ready!"
	elseif phase == "Bau" then
		local windStart = info:GetAttribute("WindStart") or 0
		local windPhase = info:GetAttribute("WindPhase") or ""
		local sturm = info:GetAttribute("IstSturm") == true
		if windPhase == "wind" then
			s1 = sturm and "STORM! Hold on!" or "Wind gust!"
		elseif windStart > 0 then
			s1 = string.format("%s in %d s", sturm and "The storm is coming" or "Next gust", math.max(0, math.ceil(windStart - jetzt)))
		else
			s1 = "Hang in there!"
		end
		s2 = string.format(
			"Height %.0f / Goal %d    Blocks %d/%d    Lost %d/%d",
			info:GetAttribute("Hoehe") or 0,
			info:GetAttribute("Ziel") or 0,
			info:GetAttribute("Bloecke") or 0,
			info:GetAttribute("Limit") or 0,
			info:GetAttribute("Abgefallen") or 0,
			info:GetAttribute("AbgefallenMax") or 0
		)
	else
		local erg = info:GetAttribute("Ergebnis")
		if erg == "sturm" then
			s1 = "Storm survived!"
		elseif erg == "einsturz" then
			s1 = "Tower fell!"
		else
			s1 = "Round over"
		end
		s2 = string.format(
			"Highest point %.0f    Next round soon ...",
			info:GetAttribute("Spitze") or 0
		)
	end
	if zuschauer then
		s2 = s2 .. "    (Spectating)"
	end
	statusLabel.Text = s1
	infoLabel.Text = s2

	-- Wind-Banner
	local wp = info:GetAttribute("WindPhase") or ""
	if phase == "Bau" and wp ~= "" then
		local sturm = info:GetAttribute("IstSturm") == true
		windBanner.Visible = true
		if wp == "warnung" then
			windBanner.Text = string.format("%s in %d s", sturm and "STORM" or "GUST", math.max(0, math.ceil((info:GetAttribute("WindStart") or jetzt) - jetzt)))
		else
			windBanner.Text = sturm and "STORM!" or "GUST!"
		end
	else
		windBanner.Visible = false
	end
	if wp ~= letzteWindPhase then
		if wp == "warnung" then
			ton("boe_kommt")
		end
		letzteWindPhase = wp
	end
	if phase == "Bau" and wp == "wind" and os.clock() - letzterBoe >= Config.Wind.PulsPeriode then
		letzterBoe = os.clock()
		ton("boe", info:GetAttribute("IstSturm") and 0.8 or 1)
	end

	-- Countdown-Pieper, Rundenende
	if phase == "Countdown" then
		local rest = math.max(0, math.ceil((info:GetAttribute("EndeZeit") or jetzt) - jetzt))
		if rest ~= letzteSekunde and rest <= 3 and rest >= 1 then
			ton("countdown")
		end
		letzteSekunde = rest
	else
		letzteSekunde = nil
	end
	if phase ~= letztePhase then
		if phase == "Bau" and letztePhase == "Countdown" then
			ton("countdown_start")
			meilensteine = {}
		elseif phase ~= "Bau" and phase ~= "Countdown" and letztePhase == "Bau" then
			local erg = info:GetAttribute("Ergebnis")
			if erg == "sturm" then
				ton("sieg")
			elseif erg == "einsturz" then
				ton("einsturz")
			else
				ton("niederlage")
			end
		end
		letztePhase = phase
	end
	if phase == "Bau" then
		local ziel = math.max(1, info:GetAttribute("Ziel") or Config.Karte.ZielHoehe)
		local h = info:GetAttribute("Hoehe") or 0
		for _, anteil in ipairs({ 0.25, 0.5, 0.75 }) do
			if h >= ziel * anteil and not meilensteine[anteil] then
				meilensteine[anteil] = true
				ton("meilenstein", 0.9 + anteil * 0.4)
			end
		end
	end
	wackelnPruefen(phase == "Bau")

	local form = Config.Formen[info:GetAttribute("NaechsteForm") or ""]
	naechsterLabel.Text = "Next block: " .. (form and form.name or "-")
	ecke.Text = "Daily tower " .. datumEnglisch(info:GetAttribute("Tag"))
end

local zaehler = 0
RunService.RenderStepped:Connect(function(dt)
	kraeneBewegen()
	zaehler += dt
	if zaehler >= 0.1 then
		zaehler = 0
		hudAktualisieren()
	end
end)
