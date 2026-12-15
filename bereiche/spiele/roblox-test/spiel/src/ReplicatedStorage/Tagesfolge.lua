--!nonstrict
-- Tagesturm: Block- und Windfolge entstehen aus dem UTC-Datum (Seed). Alle Server und alle
-- Runden eines Tages bekommen dieselbe Folge.
local Config = require(script.Parent.Config)

local Tagesfolge = {}

function Tagesfolge.schluessel(offsetTage)
	return os.date("!%Y-%m-%d", os.time() + (offsetTage or 0) * 86400)
end

-- laenge: Anzahl Bloecke (Standard Config.BlockLimit); salz: macht die Folge je Runde anders (Sky Race), ohne = Tagesfolge
function Tagesfolge.holen(schluessel, laenge, salz)
	local j, m, t = string.match(schluessel, "^(%d+)-(%d+)-(%d+)$")
	local seed = tonumber(j) * 10000 + tonumber(m) * 100 + tonumber(t) + (salz or 0) * 7919
	local rng = Random.new(seed)

	local bloecke = {}
	for _ = 1, (laenge or Config.BlockLimit) do
		table.insert(bloecke, {
			form = Config.FormenListe[rng:NextInteger(1, #Config.FormenListe)],
			drehung = rng:NextInteger(0, 1) * 90,
		})
	end

	local wind = {}
	for i = 1, #Config.Runde.WindZeiten do
		wind[i] = {
			winkel = rng:NextNumber(0, 2 * math.pi),
			faktor = rng:NextNumber(0.85, 1.15),
		}
	end

	return { schluessel = schluessel, seed = seed, bloecke = bloecke, wind = wind }
end

return Tagesfolge
