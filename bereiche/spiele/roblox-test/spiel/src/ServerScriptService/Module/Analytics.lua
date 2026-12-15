--!nonstrict
-- Analytics-Events (AnalyticsService). Alles in pcall; ohne Verbindung passiert nichts.
local AnalyticsService = game:GetService("AnalyticsService")
local HttpService = game:GetService("HttpService")

local A = {}
local zust = {}
local FUNNEL = "Einstieg"

local function funnel(player, schritt, name)
	local z = zust[player]
	if not z then
		return
	end
	pcall(function()
		AnalyticsService:LogFunnelStepEvent(player, FUNNEL, z.sid, schritt, name)
	end)
end

function A.beitritt(player)
	zust[player] = { sid = HttpService:GenerateGUID(false), ersterBlock = false, fertig = 0, zweiteGemeldet = false }
	funnel(player, 1, "Beitritt")
end

function A.ersterBlock(player)
	local z = zust[player]
	if z and not z.ersterBlock then
		z.ersterBlock = true
		funnel(player, 2, "ErsterBlock")
	end
end

-- Beginn einer Runde, an der der Spieler teilnimmt
function A.rundeBegonnen(player)
	local z = zust[player]
	if z and z.fertig >= 1 and not z.zweiteGemeldet then
		z.zweiteGemeldet = true
		funnel(player, 4, "ZweiteRunde")
	end
end

-- Ende einer Runde (ergebnis: "sturm" | "einsturz")
function A.rundeFertig(player, hoehe, ergebnis, dauer)
	local z = zust[player]
	if not z then
		return
	end
	z.fertig += 1
	if z.fertig == 1 then
		funnel(player, 3, "ErsteRundeFertig")
	end
	pcall(function()
		AnalyticsService:LogCustomEvent(player, "RundeBeendet", math.floor(hoehe), {
			Ergebnis = ergebnis,
			Dauer = tostring(math.floor(dauer)),
			RundeNr = tostring(z.fertig),
		})
	end)
end

-- v1.1 Messung (T1): Hoehe je Turm nach 30/60/90/120 s in die Konsole. Fehlende Werte (Runde frueher
-- beendet) werden mit der Endhoehe gefuellt und mit * markiert.
function A.messung(runde, tuerme, punkte)
	local liste = {}
	for _, T in pairs(tuerme) do
		table.insert(liste, T)
	end
	table.sort(liste, function(a, b)
		return a.slot < b.slot
	end)
	for _, T in ipairs(liste) do
		local teile = {}
		for _, mp in ipairs(punkte) do
			local h = T.messung[mp]
			if h == nil then
				table.insert(teile, string.format("h%d=%.1f*", mp, T.hoehe))
			else
				table.insert(teile, string.format("h%d=%.1f", mp, h))
			end
		end
		print(string.format(
			"[Messung] Runde %d %s: %s ziel=%s perfects=%d spitze=%.1f",
			runde,
			T.name,
			table.concat(teile, " "),
			T.zielZeit and string.format("%.1fs", T.zielZeit) or "-",
			T.perfects,
			T.spitze
		))
	end
end

function A.weg(player)
	zust[player] = nil
end

return A
