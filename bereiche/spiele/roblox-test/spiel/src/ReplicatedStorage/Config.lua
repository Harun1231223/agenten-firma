--!nonstrict
-- Alle Stellschrauben an einem Ort. Zahlen hier ändern = Spielgefühl ändern.
local Config = {}

Config.Titel = "Up Together" -- Arbeitstitel (Vision: "Sky Race")
-- v1.0-a: "rennen" = Sky Race (eigene Tuerme, Wettkampf), "koop" = Storm Tower (gemeinsamer Turm, alter Modus)
Config.Modus = "rennen"
Config.BlockLimit = 70 -- Blöcke pro Runde (Leistung); v0.6 (v0.5: 40)
Config.MaxSlots = 8 -- Kräne = Spieler
Config.WurfPause = 1.2 -- Sekunden zwischen zwei Blöcken eines Spielers; v0.6 (v0.5: 3)

Config.Kran = {
	Amplitude = 8, -- wie weit der Kran vom Mittelpunkt ausschlägt (Studs)
	Geschwindigkeit = 1.7, -- Basis (rad/s), pro Kran leicht anders; v0.6 (v0.5: 1.0)
}

Config.Karte = {
	BodenOben = -10,
	PlattformOben = 1,
	PlattformGroesse = 18,
	BalkenHoehe = 40,
	ZielHoehe = 26, -- Höhenlinie über der Plattform; v0.6 (v0.5: 20)
	Fallgrenze = -4, -- Block darunter = von der Plattform gefallen
}

-- Block-Physik. Reibung 0.9: Blöcke haften bis ca. 100 Studs/s² Wind (siehe Config.Wind).
Config.Block = {
	Dichte = 0.7,
	Reibung = 0.9, -- höher = Turm hält mehr Wind aus (Haftgrenze steigt), niedriger = Blöcke rutschen früher
}

Config.Formen = {
	wuerfel = { name = "Cube", groesse = Vector3.new(3, 3, 3) },
	balken = { name = "Beam", groesse = Vector3.new(7, 2, 3) },
	platte = { name = "Slab", groesse = Vector3.new(4, 2, 4) },
	-- v1.1 Curveball-Bloecke (nicht in FormenListe, kommen nur ueber Curveball)
	keil = { name = "Wedge", groesse = Vector3.new(4, 3, 4), klasse = "WedgePart", curve = true },
	schwer = { name = "Heavy", groesse = Vector3.new(4, 3, 4), dichte = 1.6, curve = true },
}
Config.FormenListe = { "wuerfel", "balken", "platte" }

Config.Runde = {
	MinSpieler = 2,
	WarteAllein = 10, -- v0.6 (v0.5: 20); -- Sekunden, danach Start mit 2 Bot-Kränen
	Countdown = 5, -- v0.6 (v0.5: 8)
	WindZeiten = { 35, 75 }, -- v0.6 (v0.5: 60/120); Sekunden nach Rundenstart; der letzte ist der Sturm
	WindDauer = 4, -- v0.6 (v0.5: 5)
	WindWarnung = 2, -- v0.6 (v0.5: 3)
	-- Beschleunigung in Studs/s^2 (Gravitation = 196). Reibung 0.9 hält Blöcke bis ca. 100-180 fest,
	-- darunter passiert nichts (v0.1 mit 26/50 war wirkungslos). v0.2: 130/280 zu hart (Turm halbiert, Sturm zerstört alles).
	-- v0.3: knapp über der Haftgrenze, damit Stoß 1 wackelt und der Sturm überstehbar ist.
	-- v0.4: Spitzenwert der Beschleunigung für die OBERSTEN Blöcke (Faktor 1.0). Untere Blöcke bekommen laut
	-- Config.Wind nur einen Bruchteil. Haftgrenze (Reibung 0.9) liegt gemessen bei ca. 95-100 wirksam.
	-- Stoß 1: Spitze 125 -> nur Blöcke mit Faktor > ca. 0.76 (oberes Fünftel des Turms) rutschen.
	-- Sturm: Spitze 150 -> Faktor > ca. 0.65 (oberes Viertel/Drittel) rutscht, der Rest hält.
	WindStaerke = { 145, 160 }, -- v0.5 (v0.4: 125/150), Wirkung jetzt nur auf die obersten Studs (Config.Wind.Band)
	SchlussNachSturm = 5,
	Pause = 7, -- v0.6 (v0.5: 12)
	TurmRuhe = 2, -- v0.5: Sekunden ruhig auf der Plattform, bevor ein Block als Teil des Turms zaehlt
	TurmRand = 9.5, -- ... und innerhalb dieses Abstands von der Mitte (Plattform +-9)
	EinsturzAbgefallen = 8, -- v0.3 (v0.2: 6); so viele Turm-Blöcke (vorher ruhend) von der Plattform = Einsturz; Fehlwürfe zählen nicht
	BotAbstand = { 4, 6 }, -- v0.6 (v0.5: 8/12); -- Sekunden zwischen zwei Bot-Blöcken pro Bot-Kran (v0.1: 3.5-6.5)
	BotFenster = 6, -- Bot wirft nur, wenn Kran weniger als so weit von der Mitte ist (v0.1: 3.5), mehr Fehlwürfe
	ZeitFaktor = 1, -- zum Testen z. B. 0.4 (Windzeiten schrumpfen)
}

-- v0.5 Wind-Modell (Teil von Runde.windAnwenden). Wirkung auf Block = Staerke * Boe * Faktor.
-- Faktor = UntenFaktor + (1 - UntenFaktor) * (1 - Abstand zur Turmspitze / Band)^HoehenExponent, begrenzt auf 0..1.
-- Absolut statt relativ zur Turmhoehe: gleicher Wind auf die obersten Band Studs, egal wie hoch der Turm ist.
-- Wirkt nur ueber der Haftgrenze (ca. 95-100): so rutschen die obersten 1-3 Bloecke, der Rest bleibt.
Config.Wind = {
	UntenFaktor = 0.1, -- Faktor weiter als Band unter der Spitze
	HoehenExponent = 1, -- 1 = linear abfallend ab der Spitze
	Band = { 7, 10 }, -- Studs unter der Spitze, die Wind spueren (Stoss 1, Sturm)
	PulsPeriode = 0.9, -- Sekunden pro Boe; v0.6 (v0.5: 1.25)
	PulsAnteil = 0.4, -- Anteil der Periode, in dem geblasen wird (Rest = Pause, Bloecke kommen zur Ruhe)
	TempoMax = { 7, 14 }, -- waagerechte Studs/s, darueber wird nicht weiter beschleunigt (Stoss 1, Sturm)
}


-- ======================= v1.0-a "Sky Race" =======================
Config.Rennen = {
	MinTuerme = 4, -- mit Bots auf so viele Tuerme auffuellen
	MaxTuerme = 8,
	Radius = 60, -- Halbkreis der Plattformen (Studs)
	BogenSchritt = 0.35, -- Winkelabstand der Tuerme (rad, ca. 20 Grad)
	Plattform = 18,
	Zeit = 120, -- Rundenzeit (s)
	Ziel = 30, -- Cloud Line (Studs ueber der Plattform); v1.1: 30 (v1.0-a2: 22, v1.0-a: 60), spieltester kalibriert (Konzept v1.1 Abschnitt 3: bei < 15 Studs/60 s auf 24 senken)
	Checkpoints = { 1 / 3, 2 / 3 }, -- v1.1: Wolkenbanner bei diesem Anteil von Ziel (= 10 und 20 Studs)
	RuheZeit = 1.0, -- v1.1 (v1.0-a: 1.2); so lange muss ein Block ruhen, um zur Hoehe zu zaehlen
	KranAufschlag = 18, -- Kran-Hoehe = Turmspitze + Aufschlag
	KranSpeed = 1.3, -- rad/s (v1.0-a: 1.5, v0.6: 1.7), bei allen Tuermen gleich (Fairness)
	FinalRush = 100, -- ab dieser Sekunde Final Rush
	RushFaktor = 1.25, -- Kran schneller im Final Rush
	ZielNachSieg = 10, -- Sekunden Final Rush fuer die anderen, nachdem jemand die Cloud Line hat
	Lobby = 8,
	Countdown = 3,
	Ende = 8, -- (v1.2: ersetzt durch Config.Meter.ErgebnisZeit, bleibt als Rueckfall)
	FolgeLaenge = 240, -- Bloecke in der Seed-Reihenfolge (Tagesfolge)
	TurmRand = 9.5, -- Block zaehlt zum Turm, wenn seine Mitte innerhalb dieser lokalen Distanz liegt
	-- Foundation Lock
	LockAbstand = 14, -- ruhende Bloecke tiefer als Spitze - 14 werden verankert
	BlockLimitTurm = 28, -- unverankerte Bloecke pro Turm
	-- Perfect
	PerfektVersatz = 0.8, -- v1.1 (v1.0-a: 0.6); Studs zum Block darunter
	PerfektVersatzPlatte = 1.5, -- erster Block auf der Plattform (Abstand zur Mitte)
	PerfektNeigung = 5, -- Grad
	PerfektRuhe = 0.5, -- Sekunden ruhig, danach wird bewertet
	-- Einsturz
	EinsturzBloecke = 5, -- so viele Bloecke innerhalb von EinsturzFenster Sekunden von der Plattform = Einsturz
	EinsturzFenster = 4,
	Hitstop = 0.25,
	RebuildBloecke = 4, -- danach: Cubes mit hoher Reibung
	RebuildReibung = 1.2,
	RebuildLeiste = 30,
	-- Kamera (Client)
	KameraAbstand = 46,
	FOV = 70,
}

Config.Meter = {
	Perfekt = 20,
	Solide = 6,
	ComboStufe = 5, -- zusaetzlich je Combo-Stufe ab Stufe 2
	ComboMax = 5,
	Voll = 100,
	AufholSchwelle = 0.15, -- mehr als 15 % unter dem Fuehrenden
	AufholFaktor = 1.5,
	GustWarnung = 3, -- s
	GustDauer = 2.5,
	GustStaerke = 145,
	GustBand = 7, -- Studs unter der Spitze (siehe Config.Wind.Band)
	GustTempoMax = 7,
	Immun = 6, -- s nach dem Gust
	Anchor = 6, -- s
	AnchorBloecke = 4,
	BotGustAbstand = 25, -- Bots hoechstens alle 25 s
	-- v1.1
	CheckpointLeiste = 25, -- Leiste fuer den ersten Turm an einem Checkpoint
	TauschCooldown = 10, -- Hold/Swap
	BraceFenster = 0.6, -- s vor Windbeginn, in denen Brace wirkt
	BracePerfekt = 0.3, -- Perfekt-Fenster (Mitte des Brace-Fensters)
	BraceFaktor = 0.5, -- Wirkung der Boe bei normalem Brace
	BraceReflekt = 0.5, -- Staerke der zurueckgeworfenen Boe
	BraceCooldown = 20,
	BraceSperre = 1, -- s Sperre nach zu fruehem Druecken
	BraceTouch = 1.5, -- Fenster x1,5 bei Touch
	CurveWarnung = 3,
	CurveImmun = 6, -- s nach Anwendung, kein weiterer Curveball auf diesen Turm
	-- v1.2
	MegaGustZeit = 100, -- Rundenzeit (s), ab der die Warnung laeuft; Wind kommt MegaGustWarnung s spaeter
	MegaGustWarnung = 3,
	MegaGustFaktor = 0.7, -- Staerke relativ zu GustStaerke (Startwert, spieltester kalibriert)
	MegaGustLeiste = 15, -- Leiste fuer Perfect-Brace gegen die Mega Gust
	RivalLeiste = 15, -- Revenge-Bonus, einmal je Runde und Turm
	EmoteCooldown = 3, -- s je Spieler (serverseitig)
	EmoteDauer = 2, -- s Anzeige ueber dem Turm
	ErgebnisZeit = 10, -- s Ergebnisfenster (v1.1: 8)
	RematchAbstimmung = 8, -- s fuer die Abstimmung
	RematchStart = 2, -- s von der Mehrheit bis zum Start der naechsten Runde
	TickerAbstand = 1, -- s, hoechstens 1 Ticker-Zeile je Sekunde
	TickerDauer = 2, -- s Anzeige im Client
	ClientRueckdatierung = 0.15, -- s, Obergrenze fuer die Lag-Korrektur der Client-Zeit (Wurf, Brace); zusaetzlich Ping + 0,05
}

-- Ereignisse (Paket A: nur Breeze). Zeiten in Sekunden nach Rundenstart.
Config.Ereignisse = {
	Breeze = { Zeiten = { 40, 80 }, Warnung = 3, Dauer = 4, Staerke = 100 },
}

-- Bots: Namen und Farben aus universum/BIBEL.md. fenster = Treffer-Fenster (Studs um das Ziel), pause = Sekunden
-- zwischen zwei Wuerfen. Das Fenster wird mit der Perfekt-Quote des Spielers skaliert (Config.BotSkala).
Config.Bots = {
	{ id = "kip", name = "Kip", farbe = Color3.fromHex("#F28C28"), fenster = 1.7, pause = 1.4, brace = 0.2, curve = 0.25, beschreibung = "fast and sloppy" },
	{ id = "nubo", name = "Nubo", farbe = Color3.fromHex("#5BC0EB"), fenster = 0.7, pause = 2.0, brace = 0.4, curve = 0.2, beschreibung = "slow and clean" },
	{ id = "rakel", name = "Rakel", farbe = Color3.fromHex("#7B4FD6"), fenster = 0.8, pause = 1.5, brace = 0.5, curve = 0.4, beschreibung = "precise and tactical" },
}
Config.BotSkala = { Min = 0.6, Max = 1.4, QuoteStandard = 0.35 } -- skala = Max - (Max-Min) * quote/0.7, begrenzt

Config.Fortschritt = { MaxLevel = 30, XpTeilnahme = 20, XpProStud = 1, XpProPerfekt = 2, XpPlatz = { 40, 25, 15 }, XpPlatzSonst = 10 }

-- Zum Testen in Studio (vor Veröffentlichung auf false lassen):
Config.DebugZweiterTag = false -- true = Spieler gilt als am 2. Besuchstag (Gratisfarbe)
Config.TestHaken = true -- TEST-HAKEN: stellt shared.SkyRaceTest bereit (nur Studio-Tests). VOR VEROEFFENTLICHUNG auf false und Rennen.test entfernen

-- v1.2 Quick Emotes (Sky Race): feste Texte, kein Freitext. Taste 1 bis 6.
Config.QuickEmotes = {
	{ id = "gg", text = "GG!" },
	{ id = "wow", text = "Wow!" },
	{ id = "oops", text = "Oops!" },
	{ id = "nice", text = "Nice one!" },
	{ id = "catch", text = "Catch me!" },
	{ id = "whoosh", text = "Whoosh!" },
}

-- v1.2 Schalter fuer vorbereitete Strukturen. ALLE AUS, nichts davon ruft in v1.2 eine Plattformfunktion auf.
Config.Boards = { Aktiv = false } -- Bestwerte + Freundes-Board (OrderedDataStore), braucht veroeffentlichtes Spiel
Config.Party = { Aktiv = false } -- Player.PartyId / SocialService / TeleportService mit ReservedServerId
Config.Shop = { Aktiv = false, Produkte = {} } -- Kosmetik-Gerueest, leer, ohne Preise
Config.Einladen = { Aktiv = true } -- "Invite friends"-Knopf (nur Roblox-Einladungsfenster, ohne Belohnung)

Config.Emotes = {
	{ id = "daumen", text = "Thumbs up!" },
	{ id = "wow", text = "Wow!" },
	{ id = "oops", text = "Oops!" },
}

-- v0.6 Sound-Geruest. Leer = still (Code spielt nur, wenn eine ID gesetzt ist).
-- Nach Haruns Upload (Creator Hub) hier "rbxassetid://123" eintragen. Quelldateien: roblox-test/sounds/*.wav
-- (selbst erzeugt, siehe sounds/LIZENZ.md). Lautstaerke gesamt 0.5, Schalter im HUD.
Config.Sounds = {
	wurf = "",
	landung = "",
	perfekt = "",
	wackeln = "",
	boe_kommt = "",
	boe = "",
	einsturz = "",
	meilenstein = "",
	sieg = "",
	niederlage = "",
	countdown = "",
	countdown_start = "",
	-- v1.0-a (alle leer bis Upload)
	combo_ping = "",
	gust_senden = "",
	gust_warnung = "",
	anchor = "",
	quake = "",
	thunder = "",
	finish_tick = "",
	levelup = "",
	ui_klick = "",
	podest = "",
	-- v1.1 (alle leer bis Upload)
	brace = "",
	reflect = "",
	curveball = "",
	checkpoint = "",
	swap = "",
	-- v1.2 (alle leer bis Upload)
	emote = "",
	mega_warnung = "",
	mega = "",
	award = "",
	rematch = "",
}
Config.SoundLautstaerke = 0.5
Config.LandungMinTempo = 12 -- Studs/s Aufprall, darunter kein Landegeraeusch
Config.LandungMinAbstand = 0.08 -- Sekunden zwischen zwei Landegeraeuschen
return Config
