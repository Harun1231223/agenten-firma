--!nonstrict
-- v1.2 (AUSGESCHALTET): persoenliche Bestwerte und Freundes-Board ueber OrderedDataStore.
-- Nur aktiv bei Config.Boards.Aktiv = true. Bei Aktiv = false wird KEIN DataStore angefasst (nicht einmal GetOrderedDataStore).
-- Alle Aufrufe in pcall, Fehler werden nur mit warn gemeldet und stoeren das Spiel nie.
-- Schluessel = UserId (RTBF-faehig). Braucht ein veroeffentlichtes Spiel und die Registrierung im Creator Hub; in Studio nicht pruefbar.
-- Best Practice (Stand 2026-12): GetFriendsWhoPlayedAsync + BatchGetAsync fuer das Freundes-Board.
local Config = require(game:GetService("ReplicatedStorage").Shared.Config)

local Bestenliste = {}

local stores = nil -- { hoehe = OrderedDataStore, zeit = OrderedDataStore }
local gewarnt = false

local function melde(was, fehler)
	if not gewarnt then
		gewarnt = true
		warn("[Bestenliste] " .. was .. " fehlgeschlagen (Spiel laeuft weiter): " .. tostring(fehler))
	end
end

local function holeStores()
	if stores then
		return stores
	end
	local ok, res = pcall(function()
		local DataStoreService = game:GetService("DataStoreService")
		return {
			hoehe = DataStoreService:GetOrderedDataStore("SkyRace_BestHoehe_v1"), -- Wert = Hoehe in 0,1 Studs (Ganzzahl)
			zeit = DataStoreService:GetOrderedDataStore("SkyRace_BestZeit_v1"), -- Wert = schnellste Cloud Line in 0,1 s, nur Ziel erreicht
		}
	end)
	if ok then
		stores = res
	else
		melde("GetOrderedDataStore", res)
	end
	return stores
end

-- Freunde-Hoechstwerte lesen (nur Hoehe), gibt { [userId] = wert } zurueck oder nil
local function freundeWerte(player)
	local s = holeStores()
	if not s then
		return nil
	end
	local ok, ids = pcall(function()
		return player:GetFriendsWhoPlayedAsync()
	end)
	if not ok or type(ids) ~= "table" or #ids == 0 then
		if not ok then
			melde("GetFriendsWhoPlayedAsync", ids)
		end
		return nil
	end
	local keys = {}
	for i = 1, math.min(#ids, 100) do
		table.insert(keys, tostring(ids[i]))
	end
	local ok2, res = pcall(function()
		return s.hoehe:BatchGetAsync(keys)
	end)
	if not ok2 then
		melde("BatchGetAsync", res)
		return nil
	end
	return res
end

-- Nach jeder Runde aufrufen. Schreibt den Bestwert und meldet per Toast den Vergleich mit Freunden.
function Bestenliste.nachRunde(player, spitze, zielZeit, remotes)
	if not Config.Boards.Aktiv then
		return
	end
	task.spawn(function()
		local s = holeStores()
		if not s or not player.Parent then
			return
		end
		local neu = math.floor(spitze * 10 + 0.5)
		local alt = 0
		local ok, err = pcall(function()
			s.hoehe:UpdateAsync(tostring(player.UserId), function(a)
				alt = tonumber(a) or 0
				return math.max(alt, neu)
			end)
		end)
		if not ok then
			melde("UpdateAsync Hoehe", err)
			return
		end
		if zielZeit then
			pcall(function()
				local z10 = math.floor(zielZeit * 10 + 0.5)
				s.zeit:UpdateAsync(tostring(player.UserId), function(a)
					a = tonumber(a)
					if a == nil or a == 0 or z10 < a then
						return z10
					end
					return a
				end)
			end)
		end
		local fw = freundeWerte(player)
		if fw and player.Parent then
			local bestFreund, bestId = 0, nil
			for key, wert in pairs(fw) do
				if type(wert) == "number" and wert > bestFreund then
					bestFreund, bestId = wert, key
				end
			end
			if bestId then
				local satz
				if neu > bestFreund then
					satz = string.format("You beat a friend's record (%.0f studs)!", bestFreund / 10)
				else
					satz = string.format("A friend beat you: %.0f vs %.0f studs.", bestFreund / 10, neu / 10)
				end
				remotes.Nachricht:FireClient(player, satz, neu > bestFreund and "gut" or "info")
			end
		end
	end)
end

return Bestenliste
