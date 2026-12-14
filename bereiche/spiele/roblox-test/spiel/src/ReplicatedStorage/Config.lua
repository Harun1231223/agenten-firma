--!nonstrict
-- Alle Stellschrauben an einem Ort. Zahlen hier ändern = Spielgefühl ändern.
local Config = {}

Config.Titel = "Up Together"
Config.BlockLimit = 40 -- Blöcke pro Runde (Leistung)
Config.MaxSlots = 8 -- Kräne = Spieler
Config.WurfPause = 3 -- Sekunden zwischen zwei Blöcken eines Spielers

Config.Kran = {
	Amplitude = 8, -- wie weit der Kran vom Mittelpunkt ausschlägt (Studs)
	Geschwindigkeit = 1.0, -- Basis (rad/s), pro Kran leicht anders
}

Config.Karte = {
	BodenOben = -10,
	PlattformOben = 1,
	PlattformGroesse = 18,
	BalkenHoehe = 40,
	ZielHoehe = 20, -- Höhenlinie über der Plattform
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
}
Config.FormenListe = { "wuerfel", "balken", "platte" }

Config.Runde = {
	MinSpieler = 2,
	WarteAllein = 20, -- Sekunden, danach Start mit 2 Bot-Kränen
	Countdown = 8,
	WindZeiten = { 60, 120 }, -- Sekunden nach Rundenstart; der letzte ist der Sturm
	WindDauer = 5,
	WindWarnung = 3,
	-- Beschleunigung in Studs/s^2 (Gravitation = 196). Reibung 0.9 hält Blöcke bis ca. 100-180 fest,
	-- darunter passiert nichts (v0.1 mit 26/50 war wirkungslos). v0.2: 130/280 zu hart (Turm halbiert, Sturm zerstört alles).
	-- v0.3: knapp über der Haftgrenze, damit Stoß 1 wackelt und der Sturm überstehbar ist.
	-- v0.4: Spitzenwert der Beschleunigung für die OBERSTEN Blöcke (Faktor 1.0). Untere Blöcke bekommen laut
	-- Config.Wind nur einen Bruchteil. Haftgrenze (Reibung 0.9) liegt gemessen bei ca. 95-100 wirksam.
	-- Stoß 1: Spitze 125 -> nur Blöcke mit Faktor > ca. 0.76 (oberes Fünftel des Turms) rutschen.
	-- Sturm: Spitze 150 -> Faktor > ca. 0.65 (oberes Viertel/Drittel) rutscht, der Rest hält.
	WindStaerke = { 125, 150 },
	SchlussNachSturm = 5,
	Pause = 12,
	EinsturzAbgefallen = 8, -- v0.3 (v0.2: 6); so viele Turm-Blöcke (vorher ruhend) von der Plattform = Einsturz; Fehlwürfe zählen nicht
	BotAbstand = { 8, 12 }, -- Sekunden zwischen zwei Bot-Blöcken pro Bot-Kran (v0.1: 3.5-6.5)
	BotFenster = 6, -- Bot wirft nur, wenn Kran weniger als so weit von der Mitte ist (v0.1: 3.5), mehr Fehlwürfe
	ZeitFaktor = 1, -- zum Testen z. B. 0.4 (Windzeiten schrumpfen)
}

-- v0.4 Wind-Modell (Teil von Runde.windAnwenden). Wirkung auf Block = Staerke * Boe * Faktor(Hoehe).
-- Faktor = UntenFaktor + (1 - UntenFaktor) * rel^HoehenExponent, rel = Blockhöhe / aktuelle Turmhöhe (0..1).
-- Alles wirkt nur über der Haftgrenze (ca. 95-100): so verliert der Turm erst die obersten/freiliegenden Blöcke.
Config.Wind = {
	UntenFaktor = 0.1, -- Faktor am Boden (0 = unten völlig windstill)
	HoehenExponent = 1.5, -- >1: Wirkung konzentriert sich oben; 1 = linear
	MinBezugHoehe = 6, -- ein sehr niedriger Turm gilt als mindestens so hoch (sonst wäre jeder Block "oben")
	PulsPeriode = 1.25, -- Sekunden pro Böe
	PulsAnteil = 0.4, -- Anteil der Periode, in dem geblasen wird (Rest = Pause, Blöcke kommen zur Ruhe)
	TempoMax = { 10, 16 }, -- Studs/s in Windrichtung, darüber wird nicht weiter beschleunigt (Stoß 1, Sturm)
}

-- Zum Testen in Studio (vor Veröffentlichung auf false lassen):
Config.DebugZweiterTag = false -- true = Spieler gilt als am 2. Besuchstag (Gratisfarbe)

Config.Emotes = {
	{ id = "daumen", text = "Thumbs up!" },
	{ id = "wow", text = "Wow!" },
	{ id = "oops", text = "Oops!" },
}

-- Platzhalter-Hook für Geräusche. Leer = still. Hier später eine Roblox-Asset-ID
-- ("rbxassetid://123") eintragen, nur wenn die Lizenz in ASSETS.md steht.
Config.Sounds = {
	wurf = "",
	wind = "",
	sturm = "",
	ende_erfolg = "",
	ende_einsturz = "",
}

return Config
