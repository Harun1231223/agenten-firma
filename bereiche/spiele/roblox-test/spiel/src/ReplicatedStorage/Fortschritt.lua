--!nonstrict
-- v1.0-a: XP, Level, Titel, Freischaltungen. Rein rechnerisch (Server und Client nutzen dasselbe).
-- Alles deterministisch und vorab sichtbar: kein Zufall, keine Kaeufe.
local Config = require(script.Parent.Config)

local F = {}

-- XP, um von Level n auf n+1 zu kommen: 100 + 40 * n
function F.xpFuerLevel(n)
	return 100 + 40 * n
end

-- liefert level (1..30), xp im aktuellen Level, benoetigte xp fuer das naechste Level (nil bei Maximum)
function F.levelAusXp(xp)
	xp = math.max(0, math.floor(xp or 0))
	local level = 1
	while level < Config.Fortschritt.MaxLevel do
		local noetig = F.xpFuerLevel(level)
		if xp < noetig then
			return level, xp, noetig
		end
		xp -= noetig
		level += 1
	end
	return level, xp, nil
end

F.Titel = {
	{ level = 1, name = "Rookie Stacker" },
	{ level = 5, name = "Crane Cadet" },
	{ level = 10, name = "Sky Builder" },
	{ level = 15, name = "Wind Rider" },
	{ level = 20, name = "Cloud Architect" },
	{ level = 30, name = "Tower Legend" },
}

function F.titelFuerLevel(level)
	local t = F.Titel[1]
	for _, e in ipairs(F.Titel) do
		if level >= e.level then
			t = e
		end
	end
	return t.name
end

-- Freischaltungen (Blockfarben = Turmfarbe). Reihenfolge = Anzeige.
F.Freischaltungen = {
	{ id = "farbe_coral", level = 1, name = "Coral", farbe = Color3.fromRGB(232, 93, 117) },
	{ id = "farbe_sun", level = 1, name = "Sun", farbe = Color3.fromRGB(242, 208, 59) },
	{ id = "farbe_mint", level = 2, name = "Mint", farbe = Color3.fromRGB(90, 210, 160) },
	{ id = "farbe_lime", level = 3, name = "Lime", farbe = Color3.fromRGB(163, 217, 74) },
	{ id = "farbe_candy", level = 5, name = "Candy", farbe = Color3.fromRGB(255, 143, 199) },
	{ id = "farbe_gold", level = 8, name = "Gold", farbe = Color3.fromRGB(212, 175, 55) },
	{ id = "farbe_snow", level = 12, name = "Snow", farbe = Color3.fromRGB(235, 240, 250) },
	{ id = "farbe_night", level = 16, name = "Night", farbe = Color3.fromRGB(58, 72, 130) },
}

function F.hole(id)
	for _, e in ipairs(F.Freischaltungen) do
		if e.id == id then
			return e
		end
	end
	return nil
end

function F.freigeschaltet(level)
	local liste = {}
	for _, e in ipairs(F.Freischaltungen) do
		if level >= e.level then
			table.insert(liste, e)
		end
	end
	return liste
end

-- was kommt bei diesem Level neu dazu (Farben und Titel), fuer die Anzeige "Level up"
function F.neuBei(level)
	local liste = {}
	for _, e in ipairs(F.Freischaltungen) do
		if e.level == level then
			table.insert(liste, "Color: " .. e.name)
		end
	end
	for _, t in ipairs(F.Titel) do
		if t.level == level then
			table.insert(liste, "Title: " .. t.name)
		end
	end
	return liste
end

-- naechste Freischaltung ab einem Level (fuer "Level 8: Gold")
function F.naechste(level)
	for _, e in ipairs(F.Freischaltungen) do
		if e.level > level then
			return e
		end
	end
	return nil
end

-- XP einer Runde. platz = 1..n. Liefert Summe und Einzelposten
function F.xpRunde(hoehe, perfects, platz)
	local c = Config.Fortschritt
	local platzBonus = c.XpPlatz[platz] or c.XpPlatzSonst
	local posten = {
		teilnahme = c.XpTeilnahme,
		hoehe = math.floor(hoehe) * c.XpProStud,
		perfects = perfects * c.XpProPerfekt,
		platz = platzBonus,
	}
	return posten.teilnahme + posten.hoehe + posten.perfects + posten.platz, posten
end

return F
