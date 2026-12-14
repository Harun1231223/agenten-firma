--!nonstrict
-- Rundenablauf, Block-Physik, Wind, Höhenmessung, Bot-Kräne.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Katalog = require(ReplicatedStorage.Shared.Katalog)
local Tagesfolge = require(ReplicatedStorage.Shared.Tagesfolge)

local Modul = script.Parent
local Kraene = require(Modul.Kraene)
local Daten = require(Modul.Daten)
local Analytics = require(Modul.Analytics)
local Denkmal = require(Modul.Denkmal)
local Welt = require(Modul.Welt)

local K = Config.Karte
local R = Config.Runde

local Runde = {}
local info, remotes, refs
local z = nil -- Zustand der laufenden Runde
local letzterWurf = {}
local rundenNummer = 0
local rng = Random.new()

local function jetzt()
	return Workspace:GetServerTimeNow()
end

local function setInfo(t)
	for k, v in pairs(t) do
		info:SetAttribute(k, v)
	end
end

local function nachricht(text, art)
	remotes.Nachricht:FireAllClients(text, art or "info")
end

-- Blöcke ------------------------------------------------------------------

local function erzeugeBlock(x, zPos, kranHoehe, farbe, spieler)
	local idx = z.genutzt + 1
	local eintrag = z.folge.bloecke[idx]
	local form = Config.Formen[eintrag.form]

	local p = Instance.new("Part")
	p.Name = "Block"
	p.Size = form.groesse
	p.Color = farbe
	p.Material = Enum.Material.Plastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.CustomPhysicalProperties = PhysicalProperties.new(Config.Block.Dichte, Config.Block.Reibung, 0, 1, 1)
	p.CollisionGroup = "Bloecke"
	local y = math.max(kranHoehe - 3, K.PlattformOben + z.spitze + 14)
	p.CFrame = CFrame.new(x, y, zPos) * CFrame.Angles(0, math.rad(eintrag.drehung), 0)
	p.Parent = refs.Bloecke
	pcall(function()
		p:SetNetworkOwner(nil) -- Server-Physik
	end)

	z.genutzt = idx
	table.insert(z.bloecke, { teil = p, t0 = os.clock(), gefallen = false })
	local naechster = z.folge.bloecke[idx + 1]
	setInfo({ Bloecke = idx, NaechsteForm = naechster and naechster.form or "" })

	if spieler then
		z.erbauer[spieler.Name] = true
	end
end

local function werfen(player, clientZeit)
	if not z or info:GetAttribute("Phase") ~= "Bau" then
		return
	end
	local slot = Kraene.slotVon(player)
	if not slot then
		return
	end
	if os.clock() - (letzterWurf[player] or 0) < Config.WurfPause - 0.15 then
		return
	end
	if z.genutzt >= Config.BlockLimit then
		return
	end
	letzterWurf[player] = os.clock()

	local jetztZeit = jetzt()
	local t = jetztZeit
	if type(clientZeit) == "number" and clientZeit == clientZeit and math.abs(clientZeit) < 1e9 then
		t = math.clamp(clientZeit, jetztZeit - 0.35, jetztZeit)
	end
	local pos, hoehe = Kraene.position(slot, t)

	local farbe = Color3.fromRGB(200, 200, 200)
	local eintrag = Katalog.hole(player:GetAttribute("Gewaehlt"))
	if eintrag then
		farbe = eintrag.farbe
	end
	erzeugeBlock(pos.X, pos.Z, hoehe, farbe, player)
	z.teilnehmer[player] = true
	Analytics.ersterBlock(player)
end

-- Messung: Höhe der ruhenden Blöcke, abgefallene Blöcke ------------------------

local function messen()
	local oben = nil
	local jetztOs = os.clock()
	for _, b in ipairs(z.bloecke) do
		local p = b.teil
		if p.Parent and not b.gefallen then
			local pos = p.Position
			if pos.Y < K.Fallgrenze then
				b.gefallen = true
				if b.imTurm then
					z.abgefallen += 1 -- nur Bloecke, die vorher im Turm lagen (Fehlwuerfe zaehlen nicht)
				end
			elseif jetztOs - b.t0 > 1.5 and p.AssemblyLinearVelocity.Magnitude < 5 and math.abs(pos.X) < 11 and math.abs(pos.Z) < 11 then
				local cf = p.CFrame
				local s = p.Size
				local halb = (math.abs(cf.YVector.Y) * s.Y + math.abs(cf.XVector.Y) * s.X + math.abs(cf.ZVector.Y) * s.Z) / 2
				-- v0.5: "Teil des Turms" erst nach R.TurmRuhe s ruhig auf der Plattform (Fehlwuerfe, die nur kurz
				-- am Rand wippen oder rutschen, zaehlen nie als Turm-Block)
				if p.AssemblyLinearVelocity.Magnitude < 1.5 and math.abs(pos.X) < R.TurmRand and math.abs(pos.Z) < R.TurmRand then
					b.ruhe = (b.ruhe or 0) + (jetztOs - (b.letzteMessung or jetztOs))
					if b.ruhe >= R.TurmRuhe then
						b.imTurm = true
					end
				else
					b.ruhe = 0
				end
				local top = pos.Y + halb
				if not oben or top > oben then
					oben = top
				end
			else
				b.ruhe = 0
			end
			b.letzteMessung = jetztOs
		end
	end
	z.hoehe = oben and math.max(0, oben - K.PlattformOben) or 0
	if z.hoehe > z.spitze then
		z.spitze = z.hoehe
	end
	setInfo({ Hoehe = z.hoehe, Spitze = z.spitze, Abgefallen = z.abgefallen })
end

-- v0.5 Wind-Modell: Kraft haengt vom ABSTAND zur Turmspitze ab (nicht von der relativen Hoehe), damit ein
-- hoher Turm nicht mehr Bloecke "oben" hat als ein niedriger. Nur die obersten Studs (Config.Wind.Band) bekommen
-- volle Kraft, der Rest nur UntenFaktor. Boeen mit Pausen, Tempo-Deckel auf die waagerechte Gesamtgeschwindigkeit.
local function windAnwenden(winkel, beschleunigung, dt, tempoMax, band)
	local w = Config.Wind
	local dir = Vector3.new(math.cos(winkel), 0, math.sin(winkel))
	local spitzeY = K.PlattformOben + z.hoehe
	for _, b in ipairs(z.bloecke) do
		local p = b.teil
		if p.Parent and not b.gefallen then
			local d = spitzeY - p.Position.Y -- Studs unter der Spitze
			local nah = math.clamp(1 - d / band, 0, 1)
			local faktor = w.UntenFaktor + (1 - w.UntenFaktor) * nah ^ w.HoehenExponent
			-- Tempo-Deckel: ist der Block waagerecht schon schneller als tempoMax, wird nicht weiter beschleunigt
			local v = p.AssemblyLinearVelocity
			if Vector3.new(v.X, 0, v.Z).Magnitude < tempoMax then
				p:ApplyImpulse(dir * p.AssemblyMass * beschleunigung * faktor * dt)
			end
		end
	end
end

-- Eine Runde -----------------------------------------------------------------

local function spieleRunde()
	rundenNummer += 1
	local tag = Tagesfolge.schluessel(0)
	local folge = Tagesfolge.holen(tag)
	Welt.loescheBloecke(refs)
	z = {
		folge = folge,
		bloecke = {},
		genutzt = 0,
		abgefallen = 0,
		spitze = 0,
		hoehe = 0,
		erbauer = {},
		teilnehmer = {},
	}
	letzterWurf = {}

	local spielerAnzahl = Kraene.anzahlSpieler()
	Kraene.setzeBots(spielerAnzahl >= R.MinSpieler and 0 or 2)
	for _, p in ipairs(Kraene.spielerListe()) do
		z.teilnehmer[p] = true
		Analytics.rundeBegonnen(p)
	end

	local windZeiten = {}
	for i, t in ipairs(R.WindZeiten) do
		windZeiten[i] = t * R.ZeitFaktor
	end
	local ende = windZeiten[#windZeiten] + R.WindDauer + R.SchlussNachSturm
	local start = jetzt()

	setInfo({
		Phase = "Bau",
		Tag = tag,
		Ergebnis = "",
		Runde = rundenNummer,
		Bloecke = 0,
		Limit = Config.BlockLimit,
		Abgefallen = 0,
		AbgefallenMax = R.EinsturzAbgefallen,
		Hoehe = 0,
		Spitze = 0,
		Ziel = K.ZielHoehe,
		StartZeit = start,
		EndeZeit = start + ende,
		WindNr = 1,
		WindStart = start + windZeiten[1],
		WindPhase = "",
		IstSturm = false,
		NaechsteForm = folge.bloecke[1].form,
	})

	local windNr = 1
	local ergebnis
	local letzteMessung = 0
	local botNaechster = {}
	local warnungGezeigt = false
	local gustGestartet = false

	while true do
		local dt = task.wait()
		local t = jetzt() - start

		-- Wind
		local wz = windZeiten[windNr]
		if wz then
			local ist = t - wz
			local gust = folge.wind[windNr]
			local istSturm = windNr == #windZeiten
			if not warnungGezeigt and ist >= -R.WindWarnung then
				warnungGezeigt = true
				setInfo({ WindPhase = "warnung", IstSturm = istSturm })
				Welt.windpfeil(refs, gust.winkel, true)
			end
			if ist >= 0 and ist < R.WindDauer then
				if not gustGestartet then
					gustGestartet = true
					setInfo({ WindPhase = "wind" })
					Welt.animiere(refs.Baumeister, "zittern", R.WindDauer)
				end
				-- Boeen: Puls (Anteil der Periode an, Rest Pause), sanfte Huellkurve ueber die ganze Dauer
				local w = Config.Wind
				local huellkurve = 0.5 + 0.5 * math.sin(math.pi * ist / R.WindDauer)
				local ph = (ist % w.PulsPeriode) / w.PulsPeriode
				local puls = ph < w.PulsAnteil and math.sin(math.pi * ph / w.PulsAnteil) or 0
				windAnwenden(gust.winkel, R.WindStaerke[windNr] * gust.faktor * huellkurve * puls, dt, w.TempoMax[windNr], w.Band[windNr])
			elseif ist >= R.WindDauer then
				Welt.windpfeil(refs, 0, false)
				windNr += 1
				warnungGezeigt = false
				gustGestartet = false
				local naechste = windZeiten[windNr]
				setInfo({ WindPhase = "", WindNr = windNr, WindStart = naechste and (start + naechste) or 0 })
			end
		end

		-- Bot-Kräne
		for _, slot in ipairs(Kraene.botSlots()) do
			local zeit = botNaechster[slot]
			if not zeit then
				botNaechster[slot] = t + rng:NextNumber(R.BotAbstand[1] * 0.5, R.BotAbstand[2] * 0.5)
			elseif t >= zeit and z.genutzt < Config.BlockLimit then
				local pos, hoehe, achse = Kraene.position(slot, jetzt())
				local quer = achse == "X" and pos.X or pos.Z
				if math.abs(quer) < R.BotFenster then
					erzeugeBlock(pos.X, pos.Z, hoehe, Color3.fromRGB(150, 150, 160), nil)
					botNaechster[slot] = t + rng:NextNumber(R.BotAbstand[1], R.BotAbstand[2])
				end
			end
		end

		-- Messen
		if os.clock() - letzteMessung > 0.25 then
			letzteMessung = os.clock()
			messen()
			if z.abgefallen >= R.EinsturzAbgefallen then
				ergebnis = "einsturz"
				break
			end
		end

		if t >= ende then
			ergebnis = "sturm"
			break
		end
		if Kraene.anzahlSpieler() == 0 then
			ergebnis = "abbruch"
			break
		end
	end

	-- Ende
	Welt.windpfeil(refs, 0, false)
	messen()
	local abbruch = ergebnis == "abbruch"
	setInfo({ Phase = "Ende", Ergebnis = ergebnis, WindPhase = "", PauseBis = jetzt() + R.Pause })

	if not abbruch then
		local erreicht = z.spitze >= K.ZielHoehe
		if ergebnis == "sturm" then
			nachricht(
				erreicht and "Storm survived and goal reached. Great job!" or "Storm survived! We just missed the goal.",
				"gut"
			)
			Welt.animiere(refs.Baumeister, "jubeln", 3)
		else
			nachricht("The tower fell. The wind took the top blocks first. Build wide at the bottom and stack neatly! New round soon.", "schlecht")
			Welt.animiere(refs.Baumeister, "zittern", 2)
		end

		local dauer = jetzt() - start
		for p in pairs(z.teilnehmer) do
			if p.Parent then
				Analytics.rundeFertig(p, z.spitze, ergebnis, dauer)
			end
		end
		if z.spitze > 0 then
			local namen = {}
			for n in pairs(z.erbauer) do
				table.insert(namen, n)
			end
			table.sort(namen)
			local spitze = math.floor(z.spitze * 10 + 0.5) / 10
			task.spawn(Daten.meldeBester, tag, spitze, namen)
		end
	end

	task.wait(R.Pause)
	Welt.loescheBloecke(refs)
	z = nil
end

local function warteAufStart()
	setInfo({ Phase = "Warten", Ergebnis = "", Hoehe = 0, Spitze = 0, Bloecke = 0, Abgefallen = 0, WarteBis = 0 })
	local t0 = os.clock()
	while true do
		local n = Kraene.anzahlSpieler()
		if n == 0 then
			t0 = os.clock()
			info:SetAttribute("WarteBis", 0)
		elseif n >= R.MinSpieler or rundenNummer > 0 then -- nach Runde 1 kein 20-s-Warten mehr
			break
		else
			info:SetAttribute("WarteBis", jetzt() + R.WarteAllein - (os.clock() - t0))
			if os.clock() - t0 >= R.WarteAllein then
				break
			end
		end
		task.wait(0.5)
	end
	setInfo({ Phase = "Countdown", EndeZeit = jetzt() + R.Countdown, WarteBis = 0 })
	task.wait(R.Countdown)
end

function Runde.start(infoOrdner, remoteOrdner, refsIn)
	info, remotes, refs = infoOrdner, remoteOrdner, refsIn
	info:SetAttribute("Tag", Tagesfolge.schluessel(0))
	remotes.Wurf.OnServerEvent:Connect(werfen)
	Players.PlayerRemoving:Connect(function(p)
		letzterWurf[p] = nil
	end)
	task.spawn(function()
		while true do
			task.spawn(Denkmal.aktualisiereWennNoetig)
			warteAufStart()
			local ok, err = pcall(spieleRunde)
			if not ok then
				warn("[Runde] Fehler: " .. tostring(err))
				Welt.windpfeil(refs, 0, false)
				z = nil
				task.wait(3)
			end
		end
	end)
end

return Runde
