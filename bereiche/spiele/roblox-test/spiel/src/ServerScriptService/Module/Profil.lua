--!nonstrict
-- v1.0-a: Spielerprofil fuer Sky Race (XP, Level, Rekorde, Perfekt-Quote, Farbwahl).
-- DataStore-Schluessel "User_<UserId>" (RTBF-faehig, UserIds werden mitgegeben). Alle Zugriffe in pcall,
-- ohne DataStore (z. B. Studio ohne API-Zugriff) arbeitet das Profil im Speicher weiter.
local DataStoreService = game:GetService("DataStoreService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Fortschritt = require(ReplicatedStorage.Shared.Fortschritt)

local Profil = {}
Profil.Online = nil -- nil unbekannt, true DataStore geht, false Fallback

local store
pcall(function()
	store = DataStoreService:GetDataStore("SkyRace_Profil_v1")
end)

local cache = {}
local gewarnt = false

local function versuche(fn)
	local anzahl = (Profil.Online == false) and 1 or 2
	local ok, res
	for i = 1, anzahl do
		ok, res = pcall(fn)
		if ok then
			Profil.Online = true
			return true, res
		end
		if i < anzahl then
			task.wait(1)
		end
	end
	Profil.Online = false
	if not gewarnt then
		gewarnt = true
		warn("[Profil] DataStore nicht verfuegbar, Fallback im Speicher (Studio: Game Settings > Security > Enable Studio Access to API Services). Grund: " .. tostring(res))
	end
	return false, res
end

local function standard()
	return {
		v = 1,
		xp = 0,
		runden = 0,
		siege = 0,
		rekorde = { hoehe = 0, combo = 0, perfects = 0, zeit = 0 }, -- zeit = schnellste Cloud Line (s), 0 = noch nie
		quoten = {}, -- Perfekt-Quote der letzten 5 Runden
		farbe = "",
		-- nur Sitzung (nicht gespeichert)
		_zuwachsXp = 0,
		_zuwachsRunden = 0,
		_zuwachsSiege = 0,
		_offline = false,
	}
end

local function schluessel(player)
	return "User_" .. player.UserId
end

local function zusammenfuehren(d, res)
	if type(res) ~= "table" then
		return
	end
	d.xp = tonumber(res.xp) or 0
	d.runden = tonumber(res.runden) or 0
	d.siege = tonumber(res.siege) or 0
	if type(res.rekorde) == "table" then
		for k in pairs(d.rekorde) do
			d.rekorde[k] = tonumber(res.rekorde[k]) or d.rekorde[k]
		end
	end
	if type(res.quoten) == "table" then
		d.quoten = {}
		for i = math.max(1, #res.quoten - 4), #res.quoten do
			table.insert(d.quoten, tonumber(res.quoten[i]) or 0)
		end
	end
	if type(res.farbe) == "string" then
		d.farbe = res.farbe
	end
end

function Profil.laden(player)
	local d = standard()
	if store then
		local ok, res = versuche(function()
			return store:GetAsync(schluessel(player))
		end)
		if ok then
			zusammenfuehren(d, res)
		else
			d._offline = true -- Ladefehler: nie speichern, sonst wuerden echte Daten ueberschrieben
		end
	else
		d._offline = true
	end
	cache[player] = d
	return d
end

function Profil.hole(player)
	return cache[player]
end

function Profil.vergiss(player)
	cache[player] = nil
end

function Profil.level(player)
	local d = cache[player]
	return Fortschritt.levelAusXp(d and d.xp or 0)
end

-- Perfekt-Quote (Mittel der letzten 5 Runden); nil, wenn noch keine Daten
function Profil.quote(player)
	local d = cache[player]
	if not d or #d.quoten == 0 then
		return nil
	end
	local s = 0
	for _, q in ipairs(d.quoten) do
		s += q
	end
	return s / #d.quoten
end

-- Rundenergebnis eintragen. r = {hoehe, perfects, combo, bloecke, platz, zielZeit (nil), xp}
-- Liefert Tabelle fuer die Anzeige: {xpGewonnen, levelVorher, levelNachher, rekorde = {...}}
function Profil.rundeEintragen(player, r)
	local d = cache[player]
	if not d then
		return nil
	end
	local levelVorher = Fortschritt.levelAusXp(d.xp)
	local rek = {}
	local R = d.rekorde
	if r.hoehe > R.hoehe + 0.05 then
		R.hoehe = math.floor(r.hoehe * 10 + 0.5) / 10
		table.insert(rek, "Height")
	end
	if r.combo > R.combo then
		R.combo = r.combo
		table.insert(rek, "Combo")
	end
	if r.perfects > R.perfects then
		R.perfects = r.perfects
		table.insert(rek, "Perfects")
	end
	if r.zielZeit and (R.zeit == 0 or r.zielZeit < R.zeit) then
		R.zeit = math.floor(r.zielZeit * 10 + 0.5) / 10
		table.insert(rek, "Cloud Line time")
	end
	d.xp += r.xp
	d._zuwachsXp += r.xp
	d.runden += 1
	d._zuwachsRunden += 1
	if r.platz == 1 then
		d.siege += 1
		d._zuwachsSiege += 1
	end
	if r.bloecke > 0 then
		table.insert(d.quoten, r.perfects / r.bloecke)
		while #d.quoten > 5 do
			table.remove(d.quoten, 1)
		end
	end
	local levelNachher, imLevel, noetig = Fortschritt.levelAusXp(d.xp)
	return {
		xpGewonnen = r.xp,
		levelVorher = levelVorher,
		levelNachher = levelNachher,
		xpImLevel = imLevel,
		xpNoetig = noetig or 0,
		rekorde = rek,
	}
end

function Profil.speichern(player)
	local d = cache[player]
	if not d or d._offline or not store then
		return
	end
	local zx, zr, zs = d._zuwachsXp, d._zuwachsRunden, d._zuwachsSiege
	local kopie = { rekorde = d.rekorde, quoten = d.quoten, farbe = d.farbe }
	local ok = versuche(function()
		store:UpdateAsync(schluessel(player), function(alt)
			local n = (type(alt) == "table") and alt or {}
			local rek = (type(n.rekorde) == "table") and n.rekorde or {}
			local neuRek = {}
			for k, v in pairs(kopie.rekorde) do
				local a = tonumber(rek[k]) or 0
				if k == "zeit" then
					neuRek[k] = (a == 0 or (v ~= 0 and v < a)) and v or a
				else
					neuRek[k] = math.max(a, v)
				end
			end
			return {
				v = 1,
				xp = (tonumber(n.xp) or 0) + zx,
				runden = (tonumber(n.runden) or 0) + zr,
				siege = (tonumber(n.siege) or 0) + zs,
				rekorde = neuRek,
				quoten = kopie.quoten,
				farbe = kopie.farbe,
			}, { player.UserId }
		end)
	end)
	if ok then
		d._zuwachsXp -= zx
		d._zuwachsRunden -= zr
		d._zuwachsSiege -= zs
	end
end

return Profil
