--!nonstrict
-- Kran-Slots: Spieler und Bot-Kräne. Die Kran-Teile im Workspace sind unsichtbar und
-- tragen nur Attribute; der Client zeichnet Wagen und Block-Vorschau und bewegt sie lokal.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Kran = require(ReplicatedStorage.Shared.Kran)

local Kraene = {}
local teile = {} -- slot -> Part
local belegung = {} -- slot -> {typ="spieler", spieler=Player} | {typ="bot"}
local von = {} -- Player -> slot

local function aktualisiere(slot)
	local teil = teile[slot]
	local b = belegung[slot]
	teil:SetAttribute("Aktiv", b ~= nil)
	if b == nil then
		teil:SetAttribute("Besitzer", "")
	elseif b.typ == "bot" then
		teil:SetAttribute("Besitzer", "Bot Crane")
		teil:SetAttribute("BlockFarbe", Color3.fromRGB(150, 150, 160))
	else
		teil:SetAttribute("Besitzer", b.spieler.DisplayName)
	end
end

function Kraene.init(ordner)
	for slot = 1, Config.MaxSlots do
		local achse, versatz, hoehe = Kran.slotDaten(slot)
		local p = Instance.new("Part")
		p.Name = "Kran_" .. slot
		p.Anchored = true
		p.Transparency = 1
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.Size = Vector3.new(1, 1, 1)
		p.Position = Vector3.new(0, hoehe, 0)
		p:SetAttribute("Slot", slot)
		p:SetAttribute("Achse", achse)
		p:SetAttribute("Versatz", versatz)
		p:SetAttribute("Hoehe", hoehe)
		p:SetAttribute("Amp", Config.Kran.Amplitude)
		p:SetAttribute("Speed", Config.Kran.Geschwindigkeit + 0.07 * ((slot - 1) % 4))
		p:SetAttribute("Phase", slot * 1.3)
		p:SetAttribute("Aktiv", false)
		p:SetAttribute("Besitzer", "")
		p:SetAttribute("BlockFarbe", Color3.fromRGB(200, 200, 200))
		p.Parent = ordner
		teile[slot] = p
	end
end

function Kraene.weise(player)
	if von[player] then
		return von[player]
	end
	local frei
	for i = 1, Config.MaxSlots do
		if not belegung[i] then
			frei = i
			break
		end
	end
	if not frei then
		for i = Config.MaxSlots, 1, -1 do
			if belegung[i] and belegung[i].typ == "bot" then
				frei = i
				break
			end
		end
	end
	if not frei then
		return nil
	end
	belegung[frei] = { typ = "spieler", spieler = player }
	von[player] = frei
	aktualisiere(frei)
	player:SetAttribute("Slot", frei)
	return frei
end

function Kraene.gib(player)
	local slot = von[player]
	if slot then
		belegung[slot] = nil
		von[player] = nil
		aktualisiere(slot)
	end
end

function Kraene.slotVon(player)
	return von[player]
end

function Kraene.anzahlSpieler()
	local n = 0
	for _ in pairs(von) do
		n += 1
	end
	return n
end

function Kraene.spielerListe()
	local liste = {}
	for p in pairs(von) do
		table.insert(liste, p)
	end
	return liste
end

-- n Bot-Kräne (von Slot 8 abwärts), ersetzt vorhandene Bots
function Kraene.setzeBots(n)
	for i = 1, Config.MaxSlots do
		if belegung[i] and belegung[i].typ == "bot" then
			belegung[i] = nil
			aktualisiere(i)
		end
	end
	local gesetzt = 0
	for i = Config.MaxSlots, 1, -1 do
		if gesetzt >= n then
			break
		end
		if not belegung[i] then
			belegung[i] = { typ = "bot" }
			aktualisiere(i)
			gesetzt += 1
		end
	end
end

function Kraene.botSlots()
	local liste = {}
	for i = 1, Config.MaxSlots do
		if belegung[i] and belegung[i].typ == "bot" then
			table.insert(liste, i)
		end
	end
	return liste
end

function Kraene.setzeFarbe(slot, farbe)
	if slot and teile[slot] then
		teile[slot]:SetAttribute("BlockFarbe", farbe)
	end
end

-- Position des Wagens zum (Server-)Zeitpunkt t; liefert Position, Balkenhöhe, Achse
function Kraene.position(slot, t)
	local teil = teile[slot]
	local achse = teil:GetAttribute("Achse")
	local versatz = teil:GetAttribute("Versatz")
	local hoehe = teil:GetAttribute("Hoehe")
	local pos = Kran.position(achse, versatz, hoehe, teil:GetAttribute("Amp"), teil:GetAttribute("Speed"), teil:GetAttribute("Phase"), t)
	return pos, hoehe, achse
end

return Kraene
