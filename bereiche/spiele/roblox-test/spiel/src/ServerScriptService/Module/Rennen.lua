--!nonstrict
-- v1.2: Bots staerker, Rematch + Serie, Quick Emotes, Mega Gust, Round Awards + Ticker, Rival/Revenge,
-- vorbereitete (ausgeschaltete) Strukturen: Bestenliste, Gruppe, Kosmetik. Gilt zusaetzlich zu v1.1.
-- v1.1: Checkpoints, Hold/Swap, Brace (Gegen-Boee), Curveball, Messung. Gilt zusaetzlich zu v1.0-a.
-- v1.0-a Sky Race: Rundenablauf mit eigenen Tuermen. Pro Turm: Bloecke, Hoehenmessung (ruhend 1,2 s), Foundation Lock,
-- Perfect/Combo, Windleiste, Gust/Anchor, Einsturz mit Hitstop und Rebuild-Bonus, Bots (Kip, Nubo, Rakel), Ergebnis, XP.
-- Der Client meldet nur den Wurfzeitpunkt, alles andere misst der Server.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")
local HttpService = game:GetService("HttpService")

local Config = require(ReplicatedStorage.Shared.Config)
local Fortschritt = require(ReplicatedStorage.Shared.Fortschritt)
local Tagesfolge = require(ReplicatedStorage.Shared.Tagesfolge)

local Modul = script.Parent
local Arena = require(Modul.Arena)
local Profil = require(Modul.Profil)
local Analytics = require(Modul.Analytics)
local Bestenliste = require(Modul.Bestenliste)
local Gruppe = require(Modul.Gruppe)

local K = Config.Karte
local R = Config.Rennen
local M = Config.Meter

local Rennen = {}
local info, remotes, refs
local z = nil -- Zustand der laufenden Runde
local rundenNummer = 0
local rng = Random.new()
local letzterWurf = {} -- player -> os.clock
local letzteAktion = {}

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

local function nachrichtAn(player, text, art)
	if player and player.Parent then
		remotes.Nachricht:FireClient(player, text, art or "info")
	end
end

local function ereignis(...)
	remotes.Ereignis:FireAllClients(...)
end

local function attr(T, name, wert)
	if T.cache[name] ~= wert then
		T.cache[name] = wert
		T.teil:SetAttribute(name, wert)
	end
end

-- v1.2 Zustand ausserhalb der Runde -----------------------------------------------------
local serie = {} -- key -> { name, siege, ord }  (Siege je Spieler seit Serverstart, Bots zaehlen mit)
local serieOrd = 0
local naechsteFolge = nil -- "same" | "new" | nil (Entscheidung der Abstimmung)
local schnellStart = false -- Lobby ueberspringen (Rematch-Mehrheit)
local letzteSalz, letzterSchluessel, letzteFolge = nil, nil, nil
local stimmen = {} -- player -> "same" | "new"
local abstimmungOffen = false
local letzteEmote = {} -- player -> os.clock
local tickerQueue, tickerLetzte = {}, 0

local QUICK = {}
for _, e in ipairs(Config.QuickEmotes) do
	QUICK[e.id] = e.text
end

-- Ticker: hoechstens 1 Zeile je M.TickerAbstand s, Warteschlange mit Obergrenze
local function ticker(text)
	if #tickerQueue < 6 then
		table.insert(tickerQueue, text)
	end
end

local function tickerPumpe()
	if #tickerQueue > 0 and os.clock() - tickerLetzte >= M.TickerAbstand then
		tickerLetzte = os.clock()
		ereignis("ticker", table.remove(tickerQueue, 1))
	end
end

local function emoteAnzeigen(T, id)
	local text = QUICK[id]
	if not text or not T then
		return false
	end
	attr(T, "EmoteText", text)
	attr(T, "EmoteBis", jetzt() + M.EmoteDauer)
	return true
end

-- Bot-Emote (ereignisgesteuert, dieselbe Begrenzung wie bei Spielern)
local function botEmote(T, id)
	if not T or not T.bot or T.weg then
		return
	end
	if os.clock() - (T.emoteOs or -100) < M.EmoteCooldown then
		return
	end
	if emoteAnzeigen(T, id) then
		T.emoteOs = os.clock()
		if z then
			z.botEmotes[id] = (z.botEmotes[id] or 0) + 1
		end
	end
end

local function emoteSpieler(player, id)
	if type(id) ~= "string" or not QUICK[id] or not z then
		return
	end
	local T = z.nachSpieler[player]
	if not T or T.weg then
		return
	end
	local ph = info:GetAttribute("Phase")
	if ph ~= "Bau" and ph ~= "Ende" then
		return
	end
	local nowOs = os.clock()
	if nowOs - (letzteEmote[player] or -100) < M.EmoteCooldown then
		return
	end
	letzteEmote[player] = nowOs
	emoteAnzeigen(T, id)
end

local function serieVeroeffentlichen()
	local liste = {}
	for key, e in pairs(serie) do
		table.insert(liste, { k = key, n = e.name, s = e.siege, o = e.ord })
	end
	table.sort(liste, function(a, b)
		if a.s ~= b.s then
			return a.s > b.s
		end
		return a.o < b.o
	end)
	local meister, best, anzahl = "", 0, 0
	for _, e in ipairs(liste) do
		if e.s > best then
			best, meister, anzahl = e.s, e.k, 1
		elseif e.s == best then
			anzahl += 1
		end
	end
	if best < 2 or anzahl > 1 then
		meister = "" -- Krone nur ab 2 Siegen und nur beim eindeutigen Meister
	end
	info:SetAttribute("Serie", HttpService:JSONEncode(liste))
	info:SetAttribute("SerieMeister", meister)
	if z then
		for _, T in pairs(z.tuerme) do
			attr(T, "Krone", meister ~= "" and T.key == meister)
		end
	end
end

-- Mega-Gust-Sperre: normale Gusts und Reflektionen pausieren, damit kein Turm zwei Boeen gleichzeitig hat
local function megaSperre()
	if not z or not z.start then
		return false
	end
	local t = jetzt() - z.start
	return t >= M.MegaGustZeit - (M.GustWarnung + M.GustDauer) and t <= M.MegaGustZeit + M.MegaGustWarnung + M.GustDauer
end

-- Hilfen ---------------------------------------------------------------------

local function halbY(p)
	local cf, s = p.CFrame, p.Size
	return (math.abs(cf.RightVector.Y) * s.X + math.abs(cf.UpVector.Y) * s.Y + math.abs(cf.LookVector.Y) * s.Z) / 2
end

-- halbe Ausdehnung im Rahmen des Turms (lokal X = Tangente, Z = Tiefe)
local function halbLokal(T, p)
	local rel = T.cf:ToObjectSpace(p.CFrame)
	local r, u, l = rel.RightVector, rel.UpVector, rel.LookVector
	local s = p.Size
	return Vector3.new(
		(math.abs(r.X) * s.X + math.abs(u.X) * s.Y + math.abs(l.X) * s.Z) / 2,
		(math.abs(r.Y) * s.X + math.abs(u.Y) * s.Y + math.abs(l.Y) * s.Z) / 2,
		(math.abs(r.Z) * s.X + math.abs(u.Z) * s.Y + math.abs(l.Z) * s.Z) / 2
	)
end

local function setAnch(b)
	if b.teil.Parent then
		b.teil.Anchored = (b.lock or b.anker or b.frost) == true
	end
end

-- Eintrag Nr. idx der Block-Reihenfolge dieses Turms. T.ueber = Ueberschreibungen nur fuer diesen Turm
-- (Hold/Swap und Curveball), die gemeinsame Seed-Folge bleibt unveraendert.
local function eintragFuer(T, idx)
	local u = T.ueber[idx]
	if u then
		return u
	end
	local folge = z.folge.bloecke
	return folge[(idx - 1) % #folge + 1]
end

local function formName(T, k)
	-- k-ter kommender Block (1 = naechster): liefert Form, Drehung (0/90) und ggf. den Curveball-Absender
	if T.rebuild >= k then
		return "wuerfel", 0
	end
	local e = eintragFuer(T, T.genutzt + k)
	return e.form, e.drehung, e.curve
end

local function vorschauAktualisieren(T)
	local teile = {}
	local curveVon, curveK = "", 0
	for k = 1, 3 do
		local f, d, c = formName(T, k)
		table.insert(teile, f .. ":" .. d)
		if c and curveK == 0 then
			curveVon, curveK = c, k
		end
	end
	attr(T, "NaechsteForm", (formName(T, 1)))
	attr(T, "Vorschau", table.concat(teile, ","))
	attr(T, "CurveVon", curveVon)
	attr(T, "CurveNr", curveK)
end

local function fuehrerHoehe()
	local h = 0
	for _, T in ipairs(z.tuerme) do
		if T.hoehe > h then
			h = T.hoehe
		end
	end
	return h
end

-- Fuehrender Turm ausser `ausser`
local function fuehrer(ausser)
	local best
	for _, T in ipairs(z.tuerme) do
		if T ~= ausser and (not best or T.hoehe > best.hoehe) then
			best = T
		end
	end
	return best
end

-- Windleiste ------------------------------------------------------------------------

local function leisteGeben(T, betrag, ohneAufholung)
	local faktor = 1
	local fh = fuehrerHoehe()
	if not ohneAufholung and fh > 0 and T.hoehe < fh * (1 - M.AufholSchwelle) then
		faktor = M.AufholFaktor
	end
	T.leiste = math.min(M.Voll, T.leiste + betrag * faktor)
	if T.leiste >= M.Voll then
		if not T.ladung then
			T.ladung = true
			if T.spieler then
				ereignis("ladung", T.slot)
			end
		end
	end
	attr(T, "Leiste", math.floor(T.leiste + 0.5))
	attr(T, "Ladung", T.ladung)
end

-- Perfect-Bewertung eines ruhenden Blocks
local function bewerte(T, b)
	local p = b.teil
	local lok = T.cf:PointToObjectSpace(p.Position)
	local he = halbLokal(T, p)
	local unten = lok.Y - he.Y
	-- Block darunter suchen
	local stuetze, bestAbstand = nil, math.huge
	for _, b2 in ipairs(T.bloecke) do
		if b2 ~= b and b2.teil.Parent and b2.drin then
			local l2 = T.cf:PointToObjectSpace(b2.teil.Position)
			local h2 = halbLokal(T, b2.teil)
			local oben2 = l2.Y + h2.Y
			if math.abs(oben2 - unten) < 0.7 and math.abs(lok.X - l2.X) < he.X + h2.X and math.abs(lok.Z - l2.Z) < he.Z + h2.Z then
				local ab = math.abs(oben2 - unten)
				if ab < bestAbstand then
					bestAbstand = ab
					stuetze = Vector2.new(l2.X, l2.Z)
				end
			end
		end
	end
	local versatz, grenze
	if stuetze then
		versatz = (Vector2.new(lok.X, lok.Z) - stuetze).Magnitude
		grenze = R.PerfektVersatz
	elseif unten - K.PlattformOben < 0.7 then
		versatz = Vector2.new(lok.X, lok.Z).Magnitude
		grenze = R.PerfektVersatzPlatte
	else
		versatz, grenze = math.huge, 0
	end
	local neigung = math.deg(math.acos(math.clamp(p.CFrame.UpVector.Y, -1, 1)))
	T.landungen += 1
	local perfekt = versatz <= grenze and neigung <= R.PerfektNeigung
	b.perfekt = perfekt
	if perfekt then
		T.combo += 1
		T.perfects += 1
		T.comboMax = math.max(T.comboMax, T.combo)
		local stufe = math.min(T.combo, M.ComboMax)
		leisteGeben(T, M.Perfekt + M.ComboStufe * math.max(0, stufe - 1))
		ereignis("perfect", T.slot, stufe, p)
	else
		T.combo = 0
		if neigung <= 15 and versatz < math.huge then
			leisteGeben(T, M.Solide)
		end
	end
	attr(T, "Combo", T.combo)
	attr(T, "Perfects", T.perfects)
end

-- Bloecke ------------------------------------------------------------------------

local function erzeugeBlock(T, x, zPos, kranY)
	local idx = T.genutzt + 1
	local eintrag = eintragFuer(T, idx)
	T.ueber[idx] = nil
	local formId = eintrag.form
	local reibung = Config.Block.Reibung
	if T.rebuild > 0 then
		if eintrag.curve then
			T.ueber[idx + 1] = eintrag -- Curveball-Block wartet bis nach den Rebuild-Cubes
		end
		formId = "wuerfel"
		reibung = R.RebuildReibung
		T.rebuild -= 1
	elseif eintrag.curve then
		T.curveOffen = nil
		T.curveGenutzt = (T.curveGenutzt or 0) + 1
		attr(T, "CurveWarnBis", 0)
	end
	local form = Config.Formen[formId]

	local p = Instance.new(form.klasse or "Part")
	p.Name = "Block"
	p.Size = form.groesse
	p.Color = T.farbe
	p.Material = Enum.Material.Plastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.CustomPhysicalProperties = PhysicalProperties.new(form.dichte or Config.Block.Dichte, reibung, 0, 1, 1)
	p.CollisionGroup = "Bloecke"
	local y = math.max(kranY - 3, K.PlattformOben + T.hoehe + 14)
	p.CFrame = CFrame.new(x, y, zPos) * T.cf.Rotation * CFrame.Angles(0, math.rad(eintrag.drehung), 0)
	p:SetAttribute("Slot", T.slot)
	p.Parent = refs.Bloecke
	pcall(function()
		p:SetNetworkOwner(nil)
	end)

	T.genutzt = idx
	table.insert(T.bloecke, { teil = p, t0 = os.clock(), ruhe = 0 })
	T.bloeckeGesamt += 1
	vorschauAktualisieren(T)
end

local function kranPos(T, t)
	return Vector3.new(
		T.cx + T.tx * T.amp * math.sin(t * T.speed + T.phase),
		0,
		T.cz + T.tz * T.amp * math.sin(t * T.speed + T.phase)
	),
		T.amp * math.sin(t * T.speed + T.phase)
end

local function werfenTurm(T, t)
	local pos = kranPos(T, t)
	erzeugeBlock(T, pos.X, pos.Z, T.kranY)
end

-- C6: Client-Zeit hoechstens um Ping + 0,05 s (und nie mehr als M.ClientRueckdatierung) zurueckdatieren
local function rueckdatierung(player)
	local ping = 0.1
	local ok, p = pcall(function()
		return player:GetNetworkPing()
	end)
	if ok and type(p) == "number" then
		ping = p
	end
	return math.clamp(ping + 0.05, 0.05, M.ClientRueckdatierung)
end

local function werfen(player, clientZeit)
	if not z or info:GetAttribute("Phase") ~= "Bau" then
		return
	end
	local T = z.nachSpieler[player]
	if not T or T.weg then
		return
	end
	if os.clock() - (letzterWurf[player] or 0) < Config.WurfPause - 0.15 then
		return
	end
	letzterWurf[player] = os.clock()
	local jetztZeit = jetzt()
	local t = jetztZeit
	if type(clientZeit) == "number" and clientZeit == clientZeit and math.abs(clientZeit) < 1e10 then
		t = math.clamp(clientZeit, jetztZeit - rueckdatierung(player), jetztZeit)
	end
	werfenTurm(T, t)
	Analytics.ersterBlock(player)
end

-- Wind ---------------------------------------------------------------------------

local function windAnwenden(T, winkel, beschleunigung, dt, tempoMax, band)
	local w = Config.Wind
	local dir = Vector3.new(math.cos(winkel), 0, math.sin(winkel))
	local spitzeY = T.topAbs
	for _, b in ipairs(T.bloecke) do
		local p = b.teil
		if p.Parent and not p.Anchored then
			local d = spitzeY - p.Position.Y
			local nah = math.clamp(1 - d / band, 0, 1)
			local faktor = w.UntenFaktor + (1 - w.UntenFaktor) * nah ^ w.HoehenExponent
			local v = p.AssemblyLinearVelocity
			if Vector3.new(v.X, 0, v.Z).Magnitude < tempoMax then
				p:ApplyImpulse(dir * p.AssemblyMass * beschleunigung * faktor * dt)
			end
		end
	end
end

local function pulsFaktor(ist, dauer)
	local w = Config.Wind
	local huell = 0.5 + 0.5 * math.sin(math.pi * math.clamp(ist / dauer, 0, 1))
	local ph = (ist % w.PulsPeriode) / w.PulsPeriode
	local puls = ph < w.PulsAnteil and math.sin(math.pi * ph / w.PulsAnteil) or 0
	return huell * puls
end

local function gustGueltig(ziel)
	if not ziel or ziel.gust or ziel.weg or megaSperre() then
		return false
	end
	if z.rush then
		return true -- Final Rush: keine Immunitaet
	end
	return jetzt() >= ziel.immunBis
end

-- von = sendender Turm (Leiste wird nur bei normalem Gust abgezogen), opt: reflektiert, staerke
local function gustStarten(von, ziel, opt)
	opt = opt or {}
	local now = jetzt()
	local g = {
		start = now + M.GustWarnung,
		ende = now + M.GustWarnung + M.GustDauer,
		winkel = rng:NextNumber(0, 2 * math.pi),
		faktor = rng:NextNumber(0.9, 1.1),
		von = von,
		reflektiert = opt.reflektiert == true,
		staerke = opt.staerke or 1,
	}
	ziel.gust = g
	ziel.gustEmpfangen = (ziel.gustEmpfangen or 0) + 1
	attr(ziel, "WarnBis", g.start)
	attr(ziel, "GustBis", g.ende)
	attr(ziel, "GustWinkel", g.winkel)
	attr(ziel, "GustVon", von.name)
	attr(ziel, "GustMega", false)
	if ziel.bot and ziel.bot.id == "nubo" and not g.reflektiert then
		botEmote(ziel, "whoosh")
	end
	Arena.pfeil(ziel.slot, g.winkel, true, ziel.topAbs + 9)
	-- Bot-Brace: wird vorab ausgewuerfelt und kurz vor Windbeginn angewendet
	if ziel.bot then
		z.botBoeen += 1
		if now >= ziel.braceBereit and rng:NextNumber() < (ziel.bot.brace or 0.35) then
			g.botBrace = (not g.reflektiert and rng:NextNumber() < 0.25) and "perfekt" or "halb"
		end
	end
	return g
end

-- Rival/Revenge (nur Rundenzustand, kein Datenspeicher): wer dich zuletzt mit Gust oder Curveball getroffen hat.
-- Erster Treffer auf das eigene Rival gibt einmal je Runde und Turm +RivalLeiste.
local function rivalLogik(T, ziel)
	if T.rival == ziel and not T.rivalBonus then
		T.rivalBonus = true
		leisteGeben(T, M.RivalLeiste, true)
		if T.spieler then
			nachrichtAn(T.spieler, "Revenge! +" .. M.RivalLeiste .. " wind.", "gut")
		end
		ticker(T.name .. " takes revenge on " .. ziel.name .. "!")
	end
	ziel.rival = T
	attr(ziel, "RivalSlot", T.slot)
	attr(ziel, "RivalName", T.name)
end

local function gustSenden(T, ziel)
	local g = gustStarten(T, ziel)
	T.ladung = false
	T.leiste = 0
	attr(T, "Leiste", 0)
	attr(T, "Ladung", false)
	rivalLogik(T, ziel)
	ereignis("gust", T.slot, ziel.slot)
	if ziel.spieler then
		nachrichtAn(ziel.spieler, T.name .. " sends a gust! Hold on. Brace (F) in the last moment.", "schlecht")
	end
	if T.spieler then
		nachrichtAn(T.spieler, "Gust sent to " .. ziel.name .. "!", "gut")
	end
	return g
end

-- Brace wirkt: art "halb" (Wirkung x0.5) oder "perfekt" (Boee prallt ab, trifft den Sender x0.5)
local function braceAnwenden(T, art, abw)
	local g = T.gust
	if not g or g.brace ~= nil then
		return
	end
	if abw == nil and T.bot then
		local halbP = M.BracePerfekt / 2
		abw = (art == "perfekt") and rng:NextNumber(0, halbP) or rng:NextNumber(halbP, M.BraceFenster / 2)
	end
	if abw then
		T.braceAbw = math.min(T.braceAbw or math.huge, abw)
	end
	T.braceBereit = jetzt() + M.BraceCooldown
	attr(T, "BraceBis", T.braceBereit)
	if art == "perfekt" and g.mega then
		-- Mega Gust: kein Sender, nichts wird reflektiert. Turm bleibt stehen, dafuer Leiste.
		g.brace = 0
		ereignis("brace", T.slot, "perfekt")
		leisteGeben(T, M.MegaGustLeiste, true)
		ticker(T.name .. ": Perfect brace!")
		if T.spieler then
			nachrichtAn(T.spieler, "Perfect brace! The Mega Gust can't touch you (+" .. M.MegaGustLeiste .. " wind).", "gut")
		end
		T.bracePerfekt = (T.bracePerfekt or 0) + 1
	elseif art == "perfekt" and not g.reflektiert then
		g.brace = 0
		ereignis("brace", T.slot, "perfekt")
		local sender = g.von
		if sender and sender ~= T and not sender.weg and not sender.gust and not megaSperre() then
			gustStarten(T, sender, { reflektiert = true, staerke = M.BraceReflekt })
			ereignis("gust", T.slot, sender.slot)
			ticker(T.name .. " reflected " .. sender.name .. "'s gust!")
			if sender.bot and sender.bot.id == "rakel" then
				botEmote(sender, "nice")
			end
			if sender.spieler then
				nachrichtAn(sender.spieler, "Reflected! " .. T.name .. " bounced your gust back at half force.", "schlecht")
			end
		elseif sender then
			ticker(T.name .. " bounced " .. sender.name .. "'s gust away!")
			if sender.spieler then
				nachrichtAn(sender.spieler, "Reflected! " .. T.name .. " bounced your gust away.", "schlecht")
			end
		end
		if T.spieler then
			nachrichtAn(T.spieler, "Perfect brace! Gust reflected at " .. (sender and sender.name or "the sender") .. ".", "gut")
		end
		T.bracePerfekt = (T.bracePerfekt or 0) + 1
	else
		g.brace = (art == "perfekt") and (M.BraceFaktor * 0.5) or M.BraceFaktor
		ereignis("brace", T.slot, "halb")
		if T.spieler then
			nachrichtAn(T.spieler, "Braced! The gust hits with half force.", "gut")
		end
	end
	T.braceAnzahl = (T.braceAnzahl or 0) + 1
	if T.bot then
		z.botBraces += 1
	end
end

-- Spieler-Brace: Zeitpunkt wird serverseitig geprueft (Client-Zeit nur um hoechstens 0,3 s zurueck)
local function braceNutzen(player, T, clientZeit, touch)
	local now = jetzt()
	local g = T.gust
	if not g or now >= g.ende then
		return
	end
	if os.clock() < (T.braceSperreOs or 0) then
		return
	end
	local t = now
	if type(clientZeit) == "number" and clientZeit == clientZeit and math.abs(clientZeit) < 1e10 then
		t = math.clamp(clientZeit, now - rueckdatierung(player), now)
	end
	if now < T.braceBereit then
		nachrichtAn(player, string.format("Brace is cooling down (%d s).", math.ceil(T.braceBereit - now)), "info")
		return
	end
	if g.brace ~= nil then
		return
	end
	local f = (touch == true) and M.BraceTouch or 1
	local fenster = M.BraceFenster * f
	local rest = g.start - t -- Sekunden bis Windbeginn
	if rest > fenster then
		T.braceSperreOs = os.clock() + M.BraceSperre
		nachrichtAn(player, "Too early! Brace in the last moment before the wind.", "info")
		return
	end
	if rest < 0 then
		nachrichtAn(player, "Too late!", "info")
		return
	end
	local mitte = fenster / 2
	local halbPerfekt = M.BracePerfekt * f / 2
	local abw = math.abs(rest - mitte)
	if abw <= halbPerfekt then
		braceAnwenden(T, "perfekt", abw)
	else
		braceAnwenden(T, "halb", abw)
	end
end

local function ankerNutzen(T)
	local kand = {}
	for _, b in ipairs(T.bloecke) do
		if b.teil.Parent and b.drin and (b.lock or b.ruhe >= 0.3) then
			table.insert(kand, b)
		end
	end
	table.sort(kand, function(a, c)
		return a.teil.Position.Y > c.teil.Position.Y
	end)
	local liste = {}
	for i = 1, math.min(M.AnchorBloecke, #kand) do
		local b = kand[i]
		b.anker = true
		setAnch(b)
		local h = Instance.new("Highlight")
		h.Name = "AnkerGlanz"
		h.FillColor = Color3.fromRGB(168, 230, 207)
		h.FillTransparency = 0.6
		h.OutlineColor = Color3.fromRGB(255, 255, 255)
		h.OutlineTransparency = 0.2
		h.Parent = b.teil
		table.insert(liste, b)
	end
	local bis = jetzt() + M.Anchor
	T.anker = { bis = bis, liste = liste }
	T.ladung = false
	T.leiste = 0
	attr(T, "Leiste", 0)
	attr(T, "Ladung", false)
	attr(T, "AnchorBis", bis)
	ereignis("anchor", T.slot)
end

local function ankerLoesen(T)
	if not T.anker then
		return
	end
	for _, b in ipairs(T.anker.liste) do
		b.anker = nil
		setAnch(b)
		local h = b.teil:FindFirstChild("AnkerGlanz")
		if h then
			h:Destroy()
		end
	end
	T.anker = nil
	attr(T, "AnchorBis", 0)
end

-- Curveball -----------------------------------------------------------------------------

local function curveGueltig(ziel)
	if not ziel or ziel.weg or ziel.curveOffen then
		return false
	end
	return jetzt() >= (ziel.curveImmunBis or 0)
end

local function curveSenden(T, ziel)
	local now = jetzt()
	T.curveNr = (T.curveNr or 0) + 1
	local art = (T.curveNr % 2 == 1) and "keil" or "schwer" -- feste Reihenfolge, kein Zufall
	ziel.curveOffen = { von = T.name, art = art, bis = now + M.CurveWarnung, angewandt = false }
	attr(ziel, "CurveWarnBis", ziel.curveOffen.bis)
	attr(ziel, "CurveWarnVon", T.name)
	attr(ziel, "CurveArt", art)
	T.ladung = false
	T.leiste = 0
	attr(T, "Leiste", 0)
	attr(T, "Ladung", false)
	rivalLogik(T, ziel)
	ereignis("curve", T.slot, ziel.slot)
	if ziel.spieler then
		nachrichtAn(ziel.spieler, "Curveball from " .. T.name .. "! Your next block changes. Swap (X) can push it back.", "schlecht")
	end
	if T.spieler then
		nachrichtAn(T.spieler, "Curveball sent to " .. ziel.name .. "!", "gut")
	end
end

local function curveAnwenden(T)
	local c = T.curveOffen
	c.angewandt = true
	local idx = T.genutzt + T.rebuild + 1
	T.ueber[idx] = { form = c.art, drehung = 0, curve = c.von }
	T.curveImmunBis = jetzt() + M.CurveImmun
	vorschauAktualisieren(T)
end

-- Hold/Swap: naechster und uebernaechster Block tauschen (nur fuer diesen Turm), 10 s Cooldown
local function tauschen(T, player)
	local now = os.clock()
	if now < T.swapBis then
		nachrichtAn(player, string.format("Swap is ready in %d s.", math.ceil(T.swapBis - now)), "info")
		return false
	end
	if T.rebuild > 0 then
		nachrichtAn(player, "Sticky rebuild cubes can't be swapped.", "info")
		return false
	end
	local i1, i2 = T.genutzt + 1, T.genutzt + 2
	local e1, e2 = eintragFuer(T, i1), eintragFuer(T, i2)
	T.ueber[i1] = e2
	T.ueber[i2] = e1
	T.swapBis = now + M.TauschCooldown
	attr(T, "SwapBis", jetzt() + M.TauschCooldown)
	T.swaps = (T.swaps or 0) + 1
	vorschauAktualisieren(T)
	ereignis("swap", T.slot)
	return true
end

-- Aktionen der Spieler (Gust/Anchor/Curveball/Swap/Brace)
local function zielWaehlen(T, zielSlot)
	local ziel = type(zielSlot) == "number" and z.tuerme[zielSlot] or nil
	if ziel == T then
		ziel = nil
	end
	return ziel or fuehrer(T)
end

local function aktion(player, art, a, b)
	if not z or info:GetAttribute("Phase") ~= "Bau" then
		return
	end
	local T = z.nachSpieler[player]
	if not T or T.weg then
		return
	end
	local limits = letzteAktion[player]
	if not limits then
		limits = {}
		letzteAktion[player] = limits
	end
	local grenze = (art == "brace") and 0.2 or 0.4
	if os.clock() - (limits[art] or 0) < grenze then
		return
	end
	limits[art] = os.clock()
	if art == "swap" then
		tauschen(T, player)
		return
	elseif art == "brace" then
		braceNutzen(player, T, a, b)
		return
	end
	if not T.ladung then
		nachrichtAn(player, "Wind meter not full yet. Land perfect blocks!", "info")
		return
	end
	if art == "gust" then
		local ziel = zielWaehlen(T, a)
		if not ziel then
			return
		end
		if megaSperre() then
			nachrichtAn(player, "The Mega Gust is coming. Normal gusts are paused for a moment.", "info")
			return
		end
		if not gustGueltig(ziel) then
			nachrichtAn(player, ziel.name .. " is protected right now. Pick another target.", "info")
			return
		end
		gustSenden(T, ziel)
	elseif art == "curveball" then
		local ziel = zielWaehlen(T, a)
		if not ziel then
			return
		end
		if not curveGueltig(ziel) then
			nachrichtAn(player, ziel.name .. " already has a curveball or is protected. Pick another target.", "info")
			return
		end
		curveSenden(T, ziel)
	elseif art == "anchor" then
		if T.anker then
			return
		end
		ankerNutzen(T)
		nachrichtAn(player, "Anchor! Your top blocks are glued for " .. M.Anchor .. " s.", "gut")
	end
end

-- Mega Gust (v1.2): trifft alle Tuerme gleichzeitig, gleiche Richtung, kein Sender --------------
local function megaStarten()
	z.mega = true
	local now = jetzt()
	local winkel = rng:NextNumber(0, 2 * math.pi)
	for _, T in pairs(z.tuerme) do
		if not T.gust then
			local g = {
				start = now + M.MegaGustWarnung,
				ende = now + M.MegaGustWarnung + M.GustDauer,
				winkel = winkel,
				faktor = 1,
				von = nil,
				reflektiert = false,
				staerke = M.MegaGustFaktor,
				mega = true,
			}
			T.gust = g
			attr(T, "WarnBis", g.start)
			attr(T, "GustBis", g.ende)
			attr(T, "GustWinkel", g.winkel)
			attr(T, "GustVon", "")
			attr(T, "GustMega", true)
			Arena.pfeil(T.slot, g.winkel, true, T.topAbs + 9)
			if T.bot then
				z.botBoeen += 1
				if now >= T.braceBereit and rng:NextNumber() < (T.bot.brace or 0.35) then
					g.botBrace = (rng:NextNumber() < 0.25) and "perfekt" or "halb"
				end
			end
		else
			warn("[Rennen] Mega Gust: Turm " .. T.slot .. " hatte noch eine Boee (sollte durch die Sperre nicht vorkommen)")
		end
	end
	z.megaStart = now
	z.megaHoehen = {}
	for _, T in pairs(z.tuerme) do
		z.megaHoehen[T.slot] = T.hoehe
	end
	ereignis("mega_warnung")
	nachricht("MEGA GUST! Every tower gets hit. Brace (F) in the last moment!", "schlecht")
	for _, T in pairs(z.tuerme) do
		if T.bot and T.bot.id == "nubo" then
			botEmote(T, "whoosh")
		end
	end
	print(string.format("[Mega] Runde %d: Warnung bei %.1f s", rundenNummer, now - z.start))
end

-- Einsturz ------------------------------------------------------------------------

local function einsturz(T)
	T.letzterEinsturz = os.clock()
	T.combo = 0
	attr(T, "Combo", 0)
	T.rebuild = R.RebuildBloecke
	vorschauAktualisieren(T)
	leisteGeben(T, R.RebuildLeiste)
	ereignis("einsturz", T.slot)
	ticker(T.name .. "'s tower is falling!")
	if T.bot and T.bot.id == "kip" then
		botEmote(T, "oops")
	end
	-- Hitstop: Turm des Opfers kurz einfrieren (Ersatz fuer Zeitlupe)
	local eingefroren = {}
	for _, b in ipairs(T.bloecke) do
		local p = b.teil
		if p.Parent and not p.Anchored then
			table.insert(eingefroren, { b = b, v = p.AssemblyLinearVelocity, w = p.AssemblyAngularVelocity })
			b.frost = true
			setAnch(b)
		end
	end
	task.delay(R.Hitstop, function()
		for _, e in ipairs(eingefroren) do
			e.b.frost = nil
			setAnch(e.b)
			if e.b.teil.Parent and not e.b.teil.Anchored then
				e.b.teil.AssemblyLinearVelocity = e.v
				e.b.teil.AssemblyAngularVelocity = e.w
			end
		end
	end)
	if T.spieler then
		nachrichtAn(T.spieler, "Your tower fell! Foundation stays. Next " .. R.RebuildBloecke .. " blocks are sticky cubes.", "info")
	end
end

-- Messung eines Turms -----------------------------------------------------------------

local function messen(T)
	local jetztOs = os.clock()
	local liste = T.bloecke
	local oben, obenB, obenLokX = nil, nil, 0
	local i = 1
	while i <= #liste do
		local b = liste[i]
		local p = b.teil
		if not p.Parent then
			table.remove(liste, i)
		else
			local pos = p.Position
			if pos.Y < K.Fallgrenze then
				table.insert(T.faelle, jetztOs)
				T.verloren += 1
				if b.anker then
					b.anker = nil
				end
				p:Destroy()
				table.remove(liste, i)
			else
				local lok = T.cf:PointToObjectSpace(pos)
				local drin = math.abs(lok.X) < R.TurmRand and math.abs(lok.Z) < R.TurmRand
				b.drin = drin
				local dt = jetztOs - (b.letzte or jetztOs)
				b.letzte = jetztOs
				if drin and (p.Anchored or p.AssemblyLinearVelocity.Magnitude < 1.5) then
					b.ruhe += dt
				else
					b.ruhe = 0
				end
				b.top = pos.Y + halbY(p)
				if drin and b.ruhe >= R.RuheZeit then
					if not oben or b.top > oben then
						oben = b.top
						obenB = b
						obenLokX = lok.X
					end
				end
				if not b.bewertet and drin and b.ruhe >= R.PerfektRuhe and not p.Anchored then
					b.bewertet = true
					bewerte(T, b)
				end
				i += 1
			end
		end
	end

	-- Hoehe
	T.topAbs = oben or K.PlattformOben
	T.hoehe = oben and math.max(0, oben - K.PlattformOben) or 0
	T.zielS = obenB and math.clamp(obenLokX, -6, 6) or 0
	if T.hoehe > T.spitze then
		T.spitze = T.hoehe
	end
	T.kranY = K.PlattformOben + R.KranAufschlag + math.floor(T.hoehe)
	attr(T, "Hoehe", T.kranY)
	attr(T, "TurmHoehe", math.floor(T.hoehe * 10 + 0.5) / 10)
	attr(T, "Spitze", math.floor(T.spitze * 10 + 0.5) / 10)

	-- Foundation Lock: ruhende Bloecke tief unter der Spitze verankern
	if oben then
		for _, b in ipairs(liste) do
			if not b.lock and b.drin and b.ruhe >= R.RuheZeit and (oben - b.top) > R.LockAbstand then
				b.lock = true
				setAnch(b)
			end
		end
	end
	-- Blocklimit: zu viele unverankerte Bloecke -> aelteste ruhende verankern
	local lose = 0
	for _, b in ipairs(liste) do
		if not b.lock then
			lose += 1
		end
	end
	if lose > R.BlockLimitTurm then
		for _, b in ipairs(liste) do
			if lose <= R.BlockLimitTurm then
				break
			end
			if not b.lock and b.drin and b.ruhe >= R.PerfektRuhe then
				b.lock = true
				setAnch(b)
				lose -= 1
			end
		end
	end
	T.lose = lose

	-- Einsturz: viele Bloecke kurz hintereinander von der Plattform
	for k = #T.faelle, 1, -1 do
		if jetztOs - T.faelle[k] > R.EinsturzFenster then
			table.remove(T.faelle, k)
		end
	end
	if #T.faelle >= R.EinsturzBloecke and jetztOs - T.letzterEinsturz > 6 then
		T.faelle = {}
		einsturz(T)
	end
end

-- Rangliste ----------------------------------------------------------------------

local function rangliste()
	local liste = {}
	for _, T in ipairs(z.tuerme) do
		table.insert(liste, T)
	end
	table.sort(liste, function(a, b)
		if (a.zielZeit ~= nil) ~= (b.zielZeit ~= nil) then
			return a.zielZeit ~= nil
		end
		if a.zielZeit and b.zielZeit then
			return a.zielZeit < b.zielZeit
		end
		if math.abs(a.hoehe - b.hoehe) > 0.05 then
			return a.hoehe > b.hoehe
		end
		return a.perfects > b.perfects
	end)
	for platz, T in ipairs(liste) do
		T.platz = platz
	end
	return liste
end

-- Bots --------------------------------------------------------------------------------

local function botSkala()
	local summe, n = 0, 0
	for _, T in ipairs(z.tuerme) do
		if T.spieler then
			local q = Profil.quote(T.spieler)
			if q then
				summe += q
				n += 1
			end
		end
	end
	local quote = n > 0 and summe / n or Config.BotSkala.QuoteStandard
	local B = Config.BotSkala
	return math.clamp(B.Max - (B.Max - B.Min) * (quote / 0.7), B.Min, B.Max)
end

local function botTick(T, now, nowOs)
	if T.weg then
		return
	end
	if nowOs >= T.botNaechst then
		local _, s = kranPos(T, now)
		if math.abs(s - T.zielS) <= T.bot.fenster * z.botSkala then
			werfenTurm(T, now)
			T.botNaechst = nowOs + T.bot.pause * rng:NextNumber(0.9, 1.3)
		end
	end
	if T.ladung and nowOs - T.botGust >= M.BotGustAbstand and nowOs >= T.botDenken then
		T.botDenken = nowOs + 1
		local ziel = fuehrer(T)
		if T.rival and not T.rival.weg and T.rival ~= T and not T.rivalBonus and rng:NextNumber() < 0.5 then
			ziel = T.rival -- Revenge: Bots rechnen auch mit ihrem Rival ab
		end
		if ziel and ziel.hoehe >= T.hoehe and ziel.hoehe >= 6 and curveGueltig(ziel) and rng:NextNumber() < (T.bot.curve or 0.3) then
			T.botGust = nowOs
			curveSenden(T, ziel)
		elseif ziel and ziel.hoehe >= T.hoehe and gustGueltig(ziel) and ziel.hoehe >= 6 then
			T.botGust = nowOs
			gustSenden(T, ziel)
		elseif ziel and T.hoehe > ziel.hoehe and not T.anker and T.hoehe >= 6 then
			T.botGust = nowOs
			ankerNutzen(T)
		end
	end
end

-- Kran-Geschwindigkeit aendern, ohne dass der Wagen springt
local function setzeSpeed(T, neu)
	local t = jetzt()
	local phaseNeu = math.fmod(T.phase + t * (T.speed - neu), 2 * math.pi)
	T.speed = neu
	T.phase = phaseNeu
	T.teil:SetAttribute("Speed", neu)
	T.teil:SetAttribute("Phase", phaseNeu)
end

-- Aufbau einer Runde --------------------------------------------------------------------

local function teilnehmerListe()
	local liste = {}
	for _, p in ipairs(Players:GetPlayers()) do
		if p.Parent and Profil.hole(p) and #liste < R.MaxTuerme then
			table.insert(liste, p)
		end
	end
	return liste
end

local function farbeFuer(player, benutzt)
	local d = Profil.hole(player)
	local level = Fortschritt.levelAusXp(d and d.xp or 0)
	local frei = Fortschritt.freigeschaltet(level)
	local wunsch = d and Fortschritt.hole(d.farbe)
	if wunsch and wunsch.level <= level and not benutzt[wunsch.id] then
		benutzt[wunsch.id] = true
		return wunsch
	end
	for _, e in ipairs(frei) do
		if not benutzt[e.id] then
			benutzt[e.id] = true
			return e
		end
	end
	return frei[1]
end

local function rundeAufbauen()
	rundenNummer += 1
	Arena.loescheBloecke()
	local menschen = teilnehmerListe()
	local anzahlBots = math.max(0, math.min(R.MinTuerme - #menschen, R.MaxTuerme - #menschen, #Config.Bots))
	local n = #menschen + anzahlBots

	-- Slot-Reihenfolge: von der Mitte nach aussen
	local reihenfolge = {}
	for k = 1, n do
		table.insert(reihenfolge, k)
	end
	local mitte = (n + 1) / 2
	table.sort(reihenfolge, function(a, b)
		local da, db = math.abs(a - mitte), math.abs(b - mitte)
		if da ~= db then
			return da < db
		end
		return a < b
	end)

	local plan = {}
	local tuerme = {}
	local benutzt = {}
	local belegt = {}
	-- Seed: "same" (Rematch) behaelt Tag und Salz, "new" waehlt eine Folge, die sich in mindestens 4 der ersten 6 Bloecke unterscheidet
	local schluesselTag, salz
	if naechsteFolge == "same" and letzteSalz and letzterSchluessel then
		schluesselTag, salz = letzterSchluessel, letzteSalz
	else
		schluesselTag, salz = Tagesfolge.schluessel(0), rundenNummer
		if letzteFolge then
			for _ = 1, 40 do
				local probe = Tagesfolge.holen(schluesselTag, 6, salz)
				local diff = 0
				for k = 1, 6 do
					local a, b = probe.bloecke[k], letzteFolge.bloecke[k]
					if a.form ~= b.form or a.drehung ~= b.drehung then
						diff += 1
					end
				end
				if diff >= 4 then
					break
				end
				salz += 1
			end
		end
	end
	local folgeArt = (naechsteFolge == "same" and letzteSalz) and "same" or "new"
	naechsteFolge = nil
	local folge = Tagesfolge.holen(schluesselTag, R.FolgeLaenge, salz)
	letzteSalz, letzterSchluessel, letzteFolge = salz, schluesselTag, folge
	info:SetAttribute("FolgeArt", folgeArt)
	local schluesselFarben = {}
	for _, bot in ipairs(Config.Bots) do
		schluesselFarben[bot.id] = true
	end

	local function neuerTurm(slot, name, farbe, spieler, bot)
		local cf, winkel = Arena.turmRahmen(slot, n)
		local teil = refs.KranTeile[slot]
		local pos = cf.Position
		local tang = cf.RightVector
		local T = {
			key = spieler and ("u" .. spieler.UserId) or (bot and bot.id) or ("s" .. slot),
			slot = slot,
			cf = cf,
			winkel = winkel,
			cx = pos.X,
			cz = pos.Z,
			tx = tang.X,
			tz = tang.Z,
			teil = teil,
			cache = {},
			name = name,
			farbe = farbe,
			spieler = spieler,
			bot = bot,
			bloecke = {},
			faelle = {},
			genutzt = 0,
			bloeckeGesamt = 0,
			verloren = 0,
			landungen = 0,
			hoehe = 0,
			spitze = 0,
			topAbs = K.PlattformOben,
			zielS = 0,
			leiste = 0,
			ladung = false,
			combo = 0,
			comboMax = 0,
			perfects = 0,
			immunBis = 0,
			ueber = {},
			swapBis = 0,
			braceBereit = 0,
			curveImmunBis = 0,
			cp = {},
			messung = {},
			gustEmpfangen = 0,
			braceAbw = nil,
			rival = nil,
			rivalBonus = false,
			emoteOs = -100,
			rebuild = 0,
			letzterEinsturz = -100,
			amp = Config.Kran.Amplitude,
			speed = R.KranSpeed,
			phase = slot * 1.3,
			kranY = K.PlattformOben + R.KranAufschlag,
			botNaechst = os.clock() + 2 + slot * 0.3,
			botGust = os.clock(),
			botDenken = 0,
		}
		tuerme[slot] = T
		plan[slot] = { cf = cf, farbe = farbe }
		return T
	end

	local hi = 0
	for i, slot in ipairs(reihenfolge) do
		if i <= #menschen then
			local p = menschen[i]
			local f = farbeFuer(p, benutzt)
			local T = neuerTurm(slot, p.DisplayName, f.farbe, p, nil)
			T.titel = Fortschritt.titelFuerLevel((Profil.level(p)))
		else
			hi += 1
			local bot = Config.Bots[hi]
			local T = neuerTurm(slot, bot.name .. " (bot)", bot.farbe, nil, bot)
			T.titel = bot.beschreibung
		end
	end
	Arena.bauePlattformen(plan)

	-- Kran-Teile setzen
	for slot = 1, R.MaxTuerme do
		local teil = refs.KranTeile[slot]
		local T = tuerme[slot]
		if T then
			teil:SetAttribute("Aktiv", true)
			teil:SetAttribute("Besitzer", T.name)
			teil:SetAttribute("Titel", T.titel or "")
			teil:SetAttribute("Bot", T.bot ~= nil)
			teil:SetAttribute("BlockFarbe", T.farbe)
			teil:SetAttribute("CX", T.cx)
			teil:SetAttribute("CZ", T.cz)
			teil:SetAttribute("TX", T.tx)
			teil:SetAttribute("TZ", T.tz)
			teil:SetAttribute("Hoehe", T.kranY)
			teil:SetAttribute("Amp", T.amp)
			teil:SetAttribute("Speed", T.speed)
			teil:SetAttribute("Phase", T.phase)
			teil:SetAttribute("UserId", T.spieler and T.spieler.UserId or 0)
			teil:SetAttribute("RivalName", "")
			teil:SetAttribute("EmoteText", "")
			teil:SetAttribute("GustMega", false)
			teil:SetAttribute("Krone", false)
			for _, k in ipairs({ "Leiste", "Combo", "Perfects", "TurmHoehe", "Spitze", "Platz", "WarnBis", "GustBis", "AnchorBis", "ImmunBis", "SwapBis", "BraceBis", "CurveWarnBis", "CurveNr", "RivalSlot", "EmoteBis" }) do
				teil:SetAttribute(k, 0)
			end
			teil:SetAttribute("Ladung", false)
			teil:SetAttribute("GustVon", "")
			teil:SetAttribute("GustWinkel", 0)
			teil:SetAttribute("CurveVon", "")
			teil:SetAttribute("CurveWarnVon", "")
			teil:SetAttribute("CurveArt", "")
			T.cache = {}
		else
			teil:SetAttribute("Aktiv", false)
			teil:SetAttribute("Besitzer", "")
		end
	end

	-- Spieler zuordnen
	local nachSpieler = {}
	for _, p in ipairs(Players:GetPlayers()) do
		p:SetAttribute("Slot", nil)
	end
	local istTeilnehmer = {}
	for _, T in pairs(tuerme) do
		if T.spieler then
			nachSpieler[T.spieler] = T
			istTeilnehmer[T.spieler] = true
			T.spieler:SetAttribute("Slot", T.slot)
			Analytics.rundeBegonnen(T.spieler)
		end
	end

	z = {
		folge = folge,
		tuerme = tuerme,
		nachSpieler = nachSpieler,
		n = n,
		rush = false,
		gewinner = nil,
		botSkala = 1,
		botBoeen = 0,
		botBraces = 0,
		cpHoehen = {},
		cpErster = {},
		mega = false,
		botEmotes = {},
		}
		for i, f in ipairs(R.Checkpoints) do
			z.cpHoehen[i] = R.Ziel * f
		end
	for _, T in pairs(tuerme) do
		vorschauAktualisieren(T)
	end
	z.botSkala = botSkala()
	-- Serie: jeder Teilnehmer bekommt einen Eintrag (Bots zaehlen mit)
	for _, T in pairs(tuerme) do
		local e = serie[T.key]
		if not e then
			serieOrd += 1
			e = { name = T.name, siege = 0, ord = serieOrd }
			serie[T.key] = e
		end
		e.name = T.name
	end
	tickerQueue = {}
	serieVeroeffentlichen()
	Arena.stimmungZuruecksetzen()
end

-- Round Awards (deterministisch aus der Statistik, nie Zufall) --------------------------------
-- tuerme: Liste nach Slot aufsteigend. Gleichstand: der erste Slot gewinnt (strikter Vergleich).
local function awardsBerechnen(tuerme)
	local out = {}
	local function besten(wert, kleiner)
		local best, bestWert = nil, nil
		for _, T in ipairs(tuerme) do
			local w = wert(T)
			if w ~= nil and (bestWert == nil or (kleiner and w < bestWert) or (not kleiner and w > bestWert)) then
				best, bestWert = T, w
			end
		end
		return best, bestWert
	end
	local T1, n1 = besten(function(T)
		return (T.gustEmpfangen or 0) > 0 and T.gustEmpfangen or nil
	end)
	if T1 then
		table.insert(out, { titel = "Wind Magnet", name = T1.name, detail = n1 .. (n1 == 1 and " gust" or " gusts") })
	end
	local T2, n2 = besten(function(T)
		return T.braceAbw
	end, true)
	if T2 then
		table.insert(out, { titel = "Closest Brace", name = T2.name, detail = string.format("%.2f s from perfect", n2) })
	end
	local T3, n3 = besten(function(T)
		return (T.perfects or 0) > 0 and T.perfects or nil
	end)
	if T3 then
		table.insert(out, { titel = "Perfect King", name = T3.name, detail = n3 .. " perfects" })
	end
	local T4, n4 = besten(function(T)
		if T.platz60 and T.platz and T.platz60 - T.platz >= 2 then
			return T.platz60 - T.platz
		end
		return nil
	end)
	if T4 then
		table.insert(out, { titel = "Comeback", name = T4.name, detail = "up " .. n4 .. " places since 1:00" })
	end
	if #out == 0 then
		local T5, n5 = besten(function(T)
			return T.spitze
		end)
		if T5 then
			table.insert(out, { titel = "Highest Tower", name = T5.name, detail = string.format("%.0f studs", n5) })
		end
	end
	return out
end

-- Ergebnis und XP -----------------------------------------------------------------------

local function ergebnisAuswerten(start, abbruch)
	for _, T in pairs(z.tuerme) do
		messen(T)
	end
	local liste = rangliste()
	if abbruch then
		return
	end
	local anzeige = {}
	for platz, T in ipairs(liste) do
		table.insert(anzeige, {
			platz = platz,
			slot = T.slot,
			name = T.name,
			titel = T.titel,
			bot = T.bot ~= nil,
			hoehe = math.floor(T.hoehe * 10 + 0.5) / 10,
			spitze = math.floor(T.spitze * 10 + 0.5) / 10,
			zeit = T.zielZeit and math.floor(T.zielZeit * 10 + 0.5) / 10 or nil,
			perfects = T.perfects,
			combo = T.comboMax,
			farbe = T.farbe,
		})
	end
	local dauer = jetzt() - start
	-- Serie: Sieger (Platz 1) zaehlt, Bots auch
	local sieger1 = liste[1]
	if sieger1 and serie[sieger1.key] then
		serie[sieger1.key].siege += 1
	end
	serieVeroeffentlichen()
	local nachSlot = {}
	for _, T in pairs(z.tuerme) do
		table.insert(nachSlot, T)
	end
	table.sort(nachSlot, function(a, b)
		return a.slot < b.slot
	end)
	local awards = awardsBerechnen(nachSlot)
	do
		local teile = {}
		for _, a in ipairs(awards) do
			table.insert(teile, a.titel .. "=" .. a.name .. " (" .. a.detail .. ")")
		end
		print(string.format("[Awards] Runde %d: %s", rundenNummer, table.concat(teile, "; ")))
	end
	local gesendet = {}
	for platz, T in ipairs(liste) do
		local p = T.spieler
		if p and p.Parent then
			local xp, posten = Fortschritt.xpRunde(T.spitze, T.perfects, platz)
			local res = Profil.rundeEintragen(p, {
				hoehe = T.spitze,
				perfects = T.perfects,
				combo = T.comboMax,
				bloecke = T.landungen,
				platz = platz,
				zielZeit = T.zielZeit,
				xp = xp,
			})
			local neu = {}
			if res then
				for lv = res.levelVorher + 1, res.levelNachher do
					for _, s in ipairs(Fortschritt.neuBei(lv)) do
						table.insert(neu, s)
					end
				end
				local d = Profil.hole(p)
				p:SetAttribute("Level", res.levelNachher)
				p:SetAttribute("Xp", d.xp)
				p:SetAttribute("XpImLevel", res.xpImLevel)
				p:SetAttribute("XpNoetig", res.xpNoetig)
				p:SetAttribute("Titel", Fortschritt.titelFuerLevel(res.levelNachher))
				p:SetAttribute("Siege", d.siege)
				p:SetAttribute("RekHoehe", d.rekorde.hoehe)
				p:SetAttribute("RekCombo", d.rekorde.combo)
				p:SetAttribute("RekPerfekt", d.rekorde.perfects)
				p:SetAttribute("RekZeit", d.rekorde.zeit)
			end
			remotes.Ergebnis:FireClient(p, {
				liste = anzeige,
				platz = platz,
				xp = xp,
				posten = posten,
				res = res,
				neu = neu,
				dauer = math.floor(dauer),
				awards = awards,
				ergebnisZeit = M.ErgebnisZeit,
			})
			Bestenliste.nachRunde(p, T.spitze, T.zielZeit, remotes)
			gesendet[p] = true
			Analytics.rundeFertig(p, T.spitze, "platz" .. platz, dauer)
			task.spawn(Profil.speichern, p)
		end
	end
	for _, p in ipairs(Players:GetPlayers()) do
		if not gesendet[p] then
			remotes.Ergebnis:FireClient(p, { liste = anzeige, zuschauer = true, awards = awards, ergebnisZeit = M.ErgebnisZeit })
		end
	end
end

-- Ergebnisfenster mit Rematch-Abstimmung (v1.2) ---------------------------------------------
-- Mehrheit der Menschen entscheidet. Mehrheit: Start nach M.RematchStart s. Sonst nach M.RematchAbstimmung s
-- Mehrheit der abgegebenen Stimmen, bei Gleichstand "new". Ohne Stimme: normale Lobby (neue Folge).
local function ergebnisPhase()
	stimmen = {}
	abstimmungOffen = true
	local t0 = os.clock()
	local ende = t0 + M.ErgebnisZeit
	local stimmEnde = t0 + M.RematchAbstimmung
	setInfo({ RematchBis = jetzt() + M.RematchAbstimmung, RematchSame = 0, RematchNew = 0, RematchEntscheid = "", RematchStart = 0 })
	local entscheid, entscheidOs, frueh = nil, 0, false
	while os.clock() < ende do
		task.wait(0.1)
		tickerPumpe()
		local same, neu, n = 0, 0, 0
		for _, p in ipairs(Players:GetPlayers()) do
			if p.Parent and Profil.hole(p) then
				n += 1
				if stimmen[p] == "same" then
					same += 1
				elseif stimmen[p] == "new" then
					neu += 1
				end
			end
		end
		if n == 0 then
			break
		end
		setInfo({ RematchSame = same, RematchNew = neu })
		if not entscheid then
			if same * 2 > n then
				entscheid, frueh = "same", true
			elseif neu * 2 > n then
				entscheid, frueh = "new", true
			elseif os.clock() >= stimmEnde and same + neu > 0 then
				entscheid = (same > neu) and "same" or "new"
			end
			if entscheid then
				entscheidOs = os.clock()
				local startIn = frueh and M.RematchStart or math.max(0, ende - os.clock())
				setInfo({ RematchEntscheid = entscheid, RematchStart = jetzt() + startIn })
				print(string.format("[Rematch] Runde %d: Entscheidung %s (%d same, %d new, %d Menschen), Start in %.1f s", rundenNummer, entscheid, same, neu, n, startIn))
			end
		end
		if frueh and entscheid and os.clock() - entscheidOs >= M.RematchStart then
			break
		end
	end
	abstimmungOffen = false
	naechsteFolge = entscheid
	schnellStart = entscheid ~= nil
end

-- Eine Runde ----------------------------------------------------------------------------

local MESSPUNKTE = { 30, 60, 90, 120 }

local function spieleRunde()
	local start = jetzt()
	local ende = start + R.Zeit
	z.start = start
	setInfo({
		Phase = "Bau",
		Runde = rundenNummer,
		Ziel = R.Ziel,
		StartZeit = start,
		EndeZeit = ende,
		Rush = false,
		Tuerme = z.n,
		EventName = "",
		EventStart = 0,
		EventEnde = 0,
		EventWinkel = 0,
		Fuehrer = 0,
		Gewinner = "",
		Checkpoint1 = "",
		Checkpoint2 = "",
		})
		Arena.checkpointZuruecksetzen()
		
		local ereignisNr = 1
	local ereignisZeiten = Config.Ereignisse.Breeze.Zeiten
	local breeze = nil
	local letzteMessung = 0
	local letzterTick = 0
	local abbruch = false

	while true do
		local dt = task.wait()
		local now = jetzt()
		local nowOs = os.clock()
		local t = now - start

		-- Final Rush
		if not z.rush and (t >= R.FinalRush or z.gewinner) then
			z.rush = true
			setInfo({ Rush = true })
			for _, T in pairs(z.tuerme) do
				setzeSpeed(T, R.KranSpeed * R.RushFaktor)
			end
			ereignis("rush")
			nachricht("FINAL RUSH! Cranes are faster, gusts hit without protection.", "info")
		end

		-- Mega Gust (v1.2): alle Tuerme gleichzeitig
		if not z.mega and t >= M.MegaGustZeit then
			megaStarten()
		end
		if z.megaStart and not z.megaWind and now >= z.megaStart + M.MegaGustWarnung then
			z.megaWind = true
			ereignis("mega")
		end
		if z.megaStart and not z.megaGeloggt and now >= z.megaStart + M.MegaGustWarnung + M.GustDauer + 3 then
			z.megaGeloggt = true
			local teile = {}
			for _, T in pairs(z.tuerme) do
				local vor = z.megaHoehen[T.slot] or 0
				table.insert(teile, string.format("%s %.1f->%.1f", T.name, vor, T.hoehe))
				if T.bot and T.bot.id == "kip" and vor - T.hoehe >= 2 then
					botEmote(T, "oops")
				end
			end
			print(string.format("[Mega] Runde %d: Hoehen vor/nach: %s", rundenNummer, table.concat(teile, "; ")))
		end
		tickerPumpe()

		-- Breeze (Ereignis fuer alle Tuerme)
		local ez = ereignisZeiten[ereignisNr]
		local E = Config.Ereignisse.Breeze
		if ez and not breeze and t >= ez - E.Warnung then
			breeze = { start = start + ez, ende = start + ez + E.Dauer, winkel = rng:NextNumber(0, 2 * math.pi), faktor = rng:NextNumber(0.9, 1.1) }
			setInfo({ EventName = "Breeze", EventStart = breeze.start, EventEnde = breeze.ende, EventWinkel = breeze.winkel })
			for _, T in pairs(z.tuerme) do
				Arena.pfeil(T.slot, breeze.winkel, true, T.topAbs + 9)
			end
			ereignis("breeze_warnung")
		end
		if breeze then
			if now >= breeze.start and now < breeze.ende then
				local ist = now - breeze.start
				for _, T in pairs(z.tuerme) do
					windAnwenden(T, breeze.winkel, E.Staerke * breeze.faktor * pulsFaktor(ist, E.Dauer), dt, Config.Wind.TempoMax[1], Config.Wind.Band[1])
				end
			elseif now >= breeze.ende then
				for _, T in pairs(z.tuerme) do
					Arena.pfeil(T.slot, 0, false, 0)
				end
				setInfo({ EventName = "", EventStart = 0, EventEnde = 0 })
				breeze = nil
				ereignisNr += 1
			end
		end

		-- Gusts, Anchor, Bots
		for _, T in pairs(z.tuerme) do
			local g = T.gust
			if g then
				if g.botBrace and g.brace == nil and now >= g.start - 0.35 and now < g.start then
					braceAnwenden(T, g.botBrace)
				end
				if now >= g.start and now < g.ende then
					windAnwenden(T, g.winkel, M.GustStaerke * g.faktor * (g.brace or 1) * g.staerke * pulsFaktor(now - g.start, M.GustDauer), dt, M.GustTempoMax, M.GustBand)
					Arena.pfeil(T.slot, g.winkel, true, T.topAbs + 9)
				elseif now >= g.ende then
					T.gust = nil
					T.immunBis = z.rush and 0 or (now + M.Immun)
					attr(T, "GustMega", false)
					attr(T, "WarnBis", 0)
					attr(T, "GustBis", 0)
					attr(T, "ImmunBis", T.immunBis)
					Arena.pfeil(T.slot, 0, false, 0)
					if T.spieler then
						T.gustUeberstanden = (T.gustUeberstanden or 0) + 1
					end
				end
			end
			if T.anker and now >= T.anker.bis then
				ankerLoesen(T)
			end
			if T.curveOffen and not T.curveOffen.angewandt and now >= T.curveOffen.bis then
				curveAnwenden(T)
			end
			if T.bot then
				botTick(T, now, nowOs)
			end
		end

		-- Messen (alle 0,2 s)
		if nowOs - letzteMessung > 0.2 then
			letzteMessung = nowOs
			local maxH = 0
			for _, T in pairs(z.tuerme) do
				messen(T)
				if T.hoehe > maxH then
					maxH = T.hoehe
				end
				for _, mp in ipairs(MESSPUNKTE) do
					if t >= mp and T.messung[mp] == nil then
						T.messung[mp] = T.hoehe
					end
				end
				for i, h in ipairs(z.cpHoehen) do
					if not T.cp[i] and T.hoehe >= h then
						T.cp[i] = true
						if not z.cpErster[i] then
							z.cpErster[i] = T
							leisteGeben(T, M.CheckpointLeiste, true)
							Arena.checkpointErster(i, T.name, T.farbe)
							setInfo({ ["Checkpoint" .. i] = T.name })
							ereignis("checkpoint", T.slot, i)
							nachricht(string.format("%s is first at checkpoint %d (+%d wind)!", T.name, i, M.CheckpointLeiste), T.spieler and "gut" or "info")
						end
					end
				end
				if T.hoehe >= R.Ziel and not T.zielZeit then
					T.zielZeit = t
					attr(T, "ZielZeit", math.floor(t * 10 + 0.5) / 10)
					if not z.gewinner then
						z.gewinner = T
						local neuEnde = now + R.ZielNachSieg
						if neuEnde < ende then
							ende = neuEnde
							setInfo({ EndeZeit = ende })
						end
						setInfo({ Gewinner = T.name })
						nachricht(T.name .. " reached the Cloud Line! Final Rush for 10 s.", T.spieler and "gut" or "info")
					end
					ereignis("ziel", T.slot)
				end
			end
			Arena.stimmung(maxH / R.Ziel)
			local liste = rangliste()
			for platz, T in ipairs(liste) do
				attr(T, "Platz", platz)
				if t >= 60 and not z.rang60 then
					T.platz60 = platz
				end
			end
			if t >= 60 then
				z.rang60 = true
			end
			setInfo({ Fuehrer = liste[1] and liste[1].slot or 0 })
		end

		-- Ende
		if t >= R.Zeit or now >= ende then
			break
		end
		if nowOs - letzterTick > 1 then
			letzterTick = nowOs
			local mensch = false
			for _, T in pairs(z.tuerme) do
				if T.spieler and not T.weg then
					mensch = true
				end
			end
			if not mensch then
				abbruch = true
				break
			end
		end
	end

	-- Aufraeumen: Wind aus
	for _, T in pairs(z.tuerme) do
		T.gust = nil
		Arena.pfeil(T.slot, 0, false, 0)
		ankerLoesen(T)
	end
	setInfo({ Phase = "Ende", PauseBis = jetzt() + M.ErgebnisZeit, EventName = "" })
	ergebnisAuswerten(start, abbruch)
	for _, T in pairs(z.tuerme) do
		attr(T, "RivalSlot", 0) -- Revenge gilt nur bis Rundenende
		attr(T, "RivalName", "")
	end
	if not abbruch then
		-- Bot-Emotes zum Rundenende
		local rangEins = rangliste()[1]
		for _, T in pairs(z.tuerme) do
			if T.bot and T.bot.id == "rakel" then
				botEmote(T, "gg")
			elseif T.bot and T.bot.id == "kip" then
				botEmote(T, (rangEins and rangEins.bot) and "catch" or "wow")
			end
		end
		do
			local teile = {}
			for id, n in pairs(z.botEmotes) do
				table.insert(teile, id .. "=" .. n)
			end
			table.sort(teile)
			print(string.format("[Emote] Runde %d: Bot-Emotes: %s", rundenNummer, table.concat(teile, " ")))
		end
		Analytics.messung(rundenNummer, z.tuerme, MESSPUNKTE)
		print(string.format("[Brace] Runde %d: Bots wehrten %d von %d Boeen ab", rundenNummer, z.botBraces, z.botBoeen))
	end
	if not abbruch and z.tuerme then
		local liste = rangliste()
		local sieger = liste[1]
		if sieger then
			nachricht(sieger.name .. " wins the race!", sieger.spieler and "gut" or "info")
		end
	end
	if abbruch then
		task.wait(1)
	else
		ergebnisPhase()
	end
end

local function lobby()
	-- Rematch-Mehrheit: Lobby ueberspringen, sofort Countdown (solange ein Mensch da ist)
	local schnell = schnellStart
	schnellStart = false
	if not schnell then
		setInfo({ Phase = "Warten", Ergebnis = "", Rush = false, Gewinner = "", Fuehrer = 0, EventName = "", WarteBis = 0 })
	end
	-- auf den ersten Menschen warten, dann Lobby-Zeit
	local t0 = nil
	while true do
		local n = #teilnehmerListe()
		if schnell and n > 0 then
			break
		end
		if n == 0 then
			if schnell then
				schnell = false
				naechsteFolge = nil
				setInfo({ Phase = "Warten", Ergebnis = "", Rush = false, Gewinner = "", Fuehrer = 0, EventName = "", WarteBis = 0 })
			end
			t0 = nil
			info:SetAttribute("WarteBis", 0)
		else
			t0 = t0 or os.clock()
			local rest = R.Lobby - (os.clock() - t0)
			info:SetAttribute("WarteBis", jetzt() + math.max(0, rest))
			if rest <= 0 then
				break
			end
		end
		task.wait(0.25)
	end
	setInfo({ Phase = "Countdown", WarteBis = 0, EndeZeit = jetzt() + R.Countdown, RematchBis = 0, RematchEntscheid = "" })
	rundeAufbauen()
	task.wait(R.Countdown)
end

-- Spieler ----------------------------------------------------------------------------------

local function profilAttribute(player)
	local d = Profil.hole(player)
	if not d then
		return
	end
	local level, imLevel, noetig = Fortschritt.levelAusXp(d.xp)
	player:SetAttribute("Level", level)
	player:SetAttribute("Xp", d.xp)
	player:SetAttribute("XpImLevel", imLevel)
	player:SetAttribute("XpNoetig", noetig or 0)
	player:SetAttribute("Titel", Fortschritt.titelFuerLevel(level))
	player:SetAttribute("Siege", d.siege)
	player:SetAttribute("RekHoehe", d.rekorde.hoehe)
	player:SetAttribute("RekCombo", d.rekorde.combo)
	player:SetAttribute("RekPerfekt", d.rekorde.perfects)
	player:SetAttribute("RekZeit", d.rekorde.zeit)
	local f = Fortschritt.hole(d.farbe)
	if not f or f.level > level then
		f = Fortschritt.freigeschaltet(level)[1]
	end
	player:SetAttribute("Gewaehlt", f.id)
end

-- Freund-Tag (C1): Roblox-Freundschaft pruefen, beide Seiten bekommen die UserId; Client zeigt das Symbol.
local function freundePruefen(neu)
	for _, p in ipairs(Players:GetPlayers()) do
		if p ~= neu and p.Parent and neu.Parent then
			local ok, fr = pcall(function()
				return neu:IsFriendsWith(p.UserId)
			end)
			if ok and fr then
				remotes.Ereignis:FireClient(neu, "freund", p.UserId, p.DisplayName, false)
				remotes.Ereignis:FireClient(p, "freund", neu.UserId, neu.DisplayName, true)
			end
		end
	end
end

function Rennen.spielerBeitritt(player)
	Analytics.beitritt(player)
	Profil.laden(player)
	if not player.Parent then
		Profil.vergiss(player)
		return
	end
	profilAttribute(player)
	task.spawn(freundePruefen, player)
	Gruppe.beitritt(player) -- ohne Config.Party.Aktiv ohne Wirkung
	if z and info:GetAttribute("Phase") == "Bau" then
		nachrichtAn(player, "A race is running. You join the next round, watch the towers!", "info")
	end
end

function Rennen.spielerAbgang(player)
	letzterWurf[player] = nil
	letzteAktion[player] = nil
	letzteEmote[player] = nil
	stimmen[player] = nil
	do
		local key = "u" .. player.UserId
		if serie[key] then
			serie[key] = nil -- beim Verlassen entfaellt der Serien-Eintrag
			serieVeroeffentlichen()
		end
	end
	if z and z.nachSpieler[player] then
		local T = z.nachSpieler[player]
		T.weg = true
		T.spieler = nil
		T.name = T.name .. " (left)"
		T.teil:SetAttribute("Besitzer", T.name)
		z.nachSpieler[player] = nil
	end
	Analytics.weg(player)
	Profil.speichern(player)
	Profil.vergiss(player)
end

function Rennen.alleSpeichern()
	for _, p in ipairs(Players:GetPlayers()) do
		task.spawn(Profil.speichern, p)
	end
end

function Rennen.start(infoOrdner, remoteOrdner, refsIn)
	info, remotes, refs = infoOrdner, remoteOrdner, refsIn
	info:SetAttribute("Modus", "rennen")
	remotes.Wurf.OnServerEvent:Connect(werfen)
	remotes.Emote.OnServerEvent:Connect(emoteSpieler)
	remotes.Rematch.OnServerEvent:Connect(function(player, wahl)
		if not abstimmungOffen or (wahl ~= "same" and wahl ~= "new") then
			return
		end
		stimmen[player] = wahl
	end)
	remotes.Aktion.OnServerEvent:Connect(function(player, art, zielSlot, extra)
		if art ~= "gust" and art ~= "anchor" and art ~= "curveball" and art ~= "swap" and art ~= "brace" then
			return
		end
		aktion(player, art, zielSlot, extra)
	end)
	local letzteFarbwahl = {}
	remotes.FarbeWaehlen.OnServerEvent:Connect(function(player, id)
		if type(id) ~= "string" or info:GetAttribute("Phase") == "Bau" then
			return
		end
		if os.clock() - (letzteFarbwahl[player] or 0) < 0.4 then
			return
		end
		letzteFarbwahl[player] = os.clock()
		local d = Profil.hole(player)
		local e = Fortschritt.hole(id)
		if not d or not e then
			return
		end
		local level = Fortschritt.levelAusXp(d.xp)
		if e.level > level then
			return
		end
		d.farbe = id
		player:SetAttribute("Gewaehlt", id)
	end)

	-- Vorschau-Plattformen in der Lobby
	local plan = {}
	for k = 1, R.MinTuerme do
		plan[k] = { cf = (Arena.turmRahmen(k, R.MinTuerme)), farbe = Color3.fromRGB(210, 218, 230) }
	end
	Arena.bauePlattformen(plan)

	task.spawn(function()
		while true do
			local ok, err = pcall(function()
				lobby()
				spieleRunde()
			end)
			if not ok then
				warn("[Rennen] Fehler: " .. tostring(err))
				z = nil
				setInfo({ Phase = "Warten" })
				task.wait(3)
			end
		end
	end)
end

-- Test-Haken (nur fuer Studio-Tests per execute_luau: require(...Rennen).test), ohne Wirkung im Spiel
Rennen.test = {
	zustand = function()
		return z
	end,
	gust = function(vonSlot, zielSlot)
		local T, ziel = z.tuerme[vonSlot], z.tuerme[zielSlot]
		if T and ziel and not ziel.gust then
			return gustSenden(T, ziel)
		end
	end,
	curve = function(vonSlot, zielSlot)
		local T, ziel = z.tuerme[vonSlot], z.tuerme[zielSlot]
		if T and ziel and curveGueltig(ziel) then
			curveSenden(T, ziel)
			return true
		end
		return false
	end,
	leiste = function(slot, wert)
		local T = z.tuerme[slot]
		T.leiste = wert
		leisteGeben(T, 0)
	end,
	-- v1.2
	mega = function()
		if z and not z.mega then
			megaStarten()
		end
	end,
	awards = function(liste)
		return awardsBerechnen(liste)
	end,
	emote = function(player, id)
		emoteSpieler(player, id)
	end,
	botEmote = function(slot, id)
		botEmote(z.tuerme[slot], id)
	end,
	serie = function()
		return serie
	end,
	stimme = function(player, wahl)
		if abstimmungOffen then
			stimmen[player] = wahl
		end
	end,
	ticker = ticker,
}
if Config.TestHaken then
	shared.SkyRaceTest = Rennen.test -- TEST-HAKEN: vor Veroeffentlichung entfernen (und Config.TestHaken)
end

return Rennen
