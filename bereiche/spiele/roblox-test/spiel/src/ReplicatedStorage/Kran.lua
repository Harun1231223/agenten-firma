--!nonstrict
-- Gemeinsame Kran-Mathematik: Server (Wurfposition) und Client (Anzeige) nutzen dieselbe Formel.
local Config = require(script.Parent.Config)

local Kran = {}

-- liefert Achse ("X"/"Z"), Versatz quer dazu, Balkenhöhe
function Kran.slotDaten(slot)
	local achse = (slot % 2 == 1) and "X" or "Z"
	local reihe = math.ceil(slot / 2) -- 1..4
	local versatz = (reihe - 2.5) * 3.5
	local hoehe = Config.Karte.BalkenHoehe + (achse == "Z" and 3 or 0)
	return achse, versatz, hoehe
end

function Kran.position(achse, versatz, hoehe, amp, speed, phase, t)
	local s = amp * math.sin(t * speed + phase)
	if achse == "X" then
		return Vector3.new(s, hoehe, versatz)
	end
	return Vector3.new(versatz, hoehe, s)
end

-- v1.0-a (Sky Race): Wagen pendelt entlang der Tangente des Turms. cx, cz = Turmmitte, tx, tz = Tangente (Einheitsvektor).
function Kran.positionBogen(cx, cz, tx, tz, hoehe, amp, speed, phase, t)
	local s = amp * math.sin(t * speed + phase)
	return Vector3.new(cx + tx * s, hoehe, cz + tz * s), s
end

return Kran
