--!nonstrict
-- v1.2 (AUSGESCHALTET): Party-Vorbereitung. Nur aktiv bei Config.Party.Aktiv = true.
-- Bei Aktiv = false ruft nichts hier SocialService oder TeleportService auf und liest auch Player.PartyId nicht.
-- Best Practice (Stand 2026-12): PartyId nur auf dem Server lesen ("" ausserhalb einer Party), Mitglieder ueber
-- SocialService:GetPlayersByPartyId, andere Server ueber GetPartyAsync (pcall), Teleport in EINEM TeleportAsync-Aufruf
-- mit ReservedServerId (GUID). Nicht TeleportPartyAsync, keine Gruppierung ueber Freundeslisten.
-- Erst im veroeffentlichten Spiel testbar (Studio: Party Simulator). Noch nicht an das Rennen angeschlossen.
local Config = require(game:GetService("ReplicatedStorage").Shared.Config)

local Gruppe = {}

-- Mitglieder meiner Party in diesem Server (leer ausserhalb einer Party oder bei Aktiv = false)
function Gruppe.mitglieder(player)
	if not Config.Party.Aktiv then
		return {}
	end
	local ok, res = pcall(function()
		local id = player.PartyId
		if id == nil or id == "" then
			return {}
		end
		return game:GetService("SocialService"):GetPlayersByPartyId(id)
	end)
	if not ok then
		warn("[Gruppe] Party-Abfrage fehlgeschlagen: " .. tostring(res))
		return {}
	end
	return res
end

-- Wird beim Beitritt aufgerufen. Bei Aktiv = false sofort zurueck.
function Gruppe.beitritt(player)
	if not Config.Party.Aktiv then
		return
	end
	-- Spaeter: Party-Mitglieder gemeinsam einer privaten Runde zuordnen (siehe privatStarten).
end

-- Teleportiert die Party gemeinsam auf einen reservierten Server dieses Erlebnisses (nur wenn aktiv und veroeffentlicht).
function Gruppe.privatStarten(player)
	if not Config.Party.Aktiv or game.PlaceId == 0 then
		return false
	end
	local liste = Gruppe.mitglieder(player)
	if #liste == 0 then
		return false
	end
	local ok, err = pcall(function()
		local TeleportService = game:GetService("TeleportService")
		local optionen = Instance.new("TeleportOptions")
		-- TODO (erst im veroeffentlichten Spiel, mit Doku pruefen): reservierten Server ueber ReservedServerId (GUID,
		-- HttpService:GenerateGUID) setzen, damit die Party unter sich bleibt. Hier bewusst noch nicht belegt.
		optionen:SetTeleportData({ privat = true })
		TeleportService:TeleportAsync(game.PlaceId, liste, optionen)
	end)
	if not ok then
		warn("[Gruppe] Teleport fehlgeschlagen: " .. tostring(err))
	end
	return ok
end

return Gruppe
