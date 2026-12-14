--!nonstrict
-- DataStore-Zugriffe. Jeder Zugriff läuft über pcall; bei Fehler (z. B. Studio ohne
-- "Studio Access to API Services") arbeitet das Spiel mit Speicher-Fallback weiter.
local DataStoreService = game:GetService("DataStoreService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Katalog = require(ReplicatedStorage.Shared.Katalog)

local Daten = {}
Daten.Online = nil -- nil = unbekannt, true = DataStore geht, false = Fallback

local spielerStore, tagStore
pcall(function()
	spielerStore = DataStoreService:GetDataStore("GemeinsamHoch_Spieler_v1")
	tagStore = DataStoreService:GetDataStore("GemeinsamHoch_Tag_v1")
end)

local cache = {}
local lokaleTage = {}
local gewarnt = false

local function versuche(fn)
	local anzahl = (Daten.Online == false) and 1 or 3
	local ok, res
	for i = 1, anzahl do
		ok, res = pcall(fn)
		if ok then
			Daten.Online = true
			return true, res
		end
		if i < anzahl then
			task.wait(1)
		end
	end
	Daten.Online = false
	if not gewarnt then
		gewarnt = true
		warn("[Daten] DataStore nicht verfügbar, Fallback im Speicher. (Studio: Game Settings > Security > 'Enable Studio Access to API Services'.) Grund: " .. tostring(res))
	end
	return false, res
end

local function standard()
	return { v = 1, besuchstage = 0, letzterTag = "", inventar = {}, gewaehlt = "", runden = 0 }
end

function Daten.laden(player)
	local d = standard()
	local ok, res = false, nil
	if spielerStore then
		ok, res = versuche(function()
			return spielerStore:GetAsync("p_" .. player.UserId)
		end)
	end
	if ok then
		if type(res) == "table" then
			for k, v in pairs(res) do
				d[k] = v
			end
		end
		if type(d.inventar) ~= "table" then
			d.inventar = {}
		end
		d._offline = false
	else
		d._offline = true -- Ladefehler: nie speichern, sonst würden echte Daten überschrieben
	end
	cache[player] = d
	return d
end

function Daten.hole(player)
	return cache[player]
end

function Daten.speichern(player)
	local d = cache[player]
	if not d or d._offline or not spielerStore then
		return
	end
	local kopie = {
		v = d.v,
		besuchstage = d.besuchstage,
		letzterTag = d.letzterTag,
		inventar = d.inventar,
		gewaehlt = d.gewaehlt,
		runden = d.runden,
	}
	versuche(function()
		spielerStore:SetAsync("p_" .. player.UserId, kopie)
	end)
end

function Daten.vergiss(player)
	cache[player] = nil
end

-- Besuchstage: zählt jeden neuen UTC-Kalendertag einmal
function Daten.besuchZaehlen(d, heute)
	if d.letzterTag ~= heute then
		d.besuchstage += 1
		d.letzterTag = heute
	end
	if Config.DebugZweiterTag then
		d.besuchstage = math.max(d.besuchstage, 2)
	end
end

-- Inventar --------------------------------------------------------------

function Daten.hat(d, id)
	for _, x in ipairs(d.inventar) do
		if x == id then
			return true
		end
	end
	return false
end

-- gibt true zurück, wenn der Eintrag neu hinzugekommen ist.
-- Auch der Einstiegspunkt für spätere Quellen (z. B. "kauf").
function Daten.gebe(d, id)
	if Daten.hat(d, id) then
		return false
	end
	table.insert(d.inventar, id)
	return true
end

-- Freischalt-Quellen. Eine neue Quelle = ein neuer Eintrag hier.
local quellen = {
	gratis = function(_d, _e)
		return true
	end,
	besuchstag = function(d, e)
		return d.besuchstage >= (e.ab or 2)
	end,
}

-- gibt die neu freigeschalteten Katalog-Einträge zurück
function Daten.pruefeFreischaltungen(d)
	local neu = {}
	for _, e in ipairs(Katalog.Eintraege) do
		local pruefe = quellen[e.quelle]
		if pruefe and pruefe(d, e) and Daten.gebe(d, e.id) then
			table.insert(neu, e)
		end
	end
	return neu
end

-- Bester Turm eines Tages (Denkmal) --------------------------------------

function Daten.holeBester(tag)
	if tagStore then
		local ok, res = versuche(function()
			return tagStore:GetAsync("best_" .. tag)
		end)
		if ok and type(res) == "table" then
			return res
		end
	end
	return lokaleTage[tag]
end

function Daten.meldeBester(tag, hoehe, namen)
	local neu = { hoehe = hoehe, namen = namen, tag = tag }
	local alt = lokaleTage[tag]
	if not alt or alt.hoehe < hoehe then
		lokaleTage[tag] = neu
	end
	if tagStore then
		versuche(function()
			tagStore:UpdateAsync("best_" .. tag, function(vorher)
				if type(vorher) == "table" and vorher.hoehe >= hoehe then
					return nil
				end
				return neu
			end)
		end)
	end
end

return Daten
