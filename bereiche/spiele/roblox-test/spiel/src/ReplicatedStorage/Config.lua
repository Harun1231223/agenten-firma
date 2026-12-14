--!nonstrict
-- Alle Stellschrauben an einem Ort. Zahlen hier ändern = Spielgefühl ändern.
local Config = {}

Config.Titel = "Gemeinsam hoch"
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

Config.Formen = {
	wuerfel = { name = "Würfel", groesse = Vector3.new(3, 3, 3) },
	balken = { name = "Balken", groesse = Vector3.new(7, 2, 3) },
	platte = { name = "Platte", groesse = Vector3.new(4, 2, 4) },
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
	-- darunter passiert nichts (v0.1 mit 26/50 war wirkungslos). v0.2: 130 wackelt/verschiebt, 280 = Sturm.
	WindStaerke = { 130, 280 },
	SchlussNachSturm = 5,
	Pause = 12,
	EinsturzAbgefallen = 6, -- so viele Turm-Blöcke (vorher ruhend) von der Plattform = Einsturz; Fehlwürfe zählen nicht
	BotAbstand = { 8, 12 }, -- Sekunden zwischen zwei Bot-Blöcken pro Bot-Kran (v0.1: 3.5-6.5)
	BotFenster = 6, -- Bot wirft nur, wenn Kran weniger als so weit von der Mitte ist (v0.1: 3.5), mehr Fehlwürfe
	ZeitFaktor = 1, -- zum Testen z. B. 0.4 (Windzeiten schrumpfen)
}

-- Zum Testen in Studio (vor Veröffentlichung auf false lassen):
Config.DebugZweiterTag = false -- true = Spieler gilt als am 2. Besuchstag (Gratisfarbe)

Config.Emotes = {
	{ id = "daumen", text = "Daumen hoch!" },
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
