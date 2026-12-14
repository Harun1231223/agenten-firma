--!nonstrict
-- Einstiegspunkt (Server): baut Karte, startet Rundenablauf, verwaltet Spieler und Inventar.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Katalog = require(ReplicatedStorage.Shared.Katalog)
local Tagesfolge = require(ReplicatedStorage.Shared.Tagesfolge)

local Module = script.Parent:WaitForChild("Module")
local Welt = require(Module.Welt)
local Kraene = require(Module.Kraene)
local Daten = require(Module.Daten)
local Analytics = require(Module.Analytics)
local Denkmal = require(Module.Denkmal)
local Emotes = require(Module.Emotes)
local Runde = require(Module.Runde)

-- Remotes und Info-Ordner (Attribute = Zustand für die Clients)
local remotes = Instance.new("Folder")
remotes.Name = "Remotes"
for _, name in ipairs({ "Wurf", "Emote", "Nachricht", "FarbeWaehlen" }) do
	local r = Instance.new("RemoteEvent")
	r.Name = name
	r.Parent = remotes
end
remotes.Parent = ReplicatedStorage

local info = Instance.new("Folder")
info.Name = "RundenInfo"
info:SetAttribute("Phase", "Warten")
info.Parent = ReplicatedStorage

local refs = Welt.bauen()
Kraene.init(refs.Kraene)
Denkmal.init(refs.Karte)
Emotes.start(remotes.Emote)
Runde.start(info, remotes, refs)

-- Spieler ---------------------------------------------------------------------

local function setzeKollisionsgruppe(char)
	for _, d in ipairs(char:GetDescendants()) do
		if d:IsA("BasePart") then
			d.CollisionGroup = "Spieler"
		end
	end
	char.DescendantAdded:Connect(function(d)
		if d:IsA("BasePart") then
			d.CollisionGroup = "Spieler"
		end
	end)
end

local function inventarAttribut(player, d)
	player:SetAttribute("Inventar", table.concat(d.inventar, ","))
end

local function beitritt(player)
	player.CharacterAdded:Connect(setzeKollisionsgruppe)
	if player.Character then
		setzeKollisionsgruppe(player.Character)
	end

	Analytics.beitritt(player)
	local slot = Kraene.weise(player)
	if not slot then
		remotes.Nachricht:FireClient(player, "Alle 8 Kräne sind besetzt. Du schaust zu.", "info")
	end

	-- vorläufige Werte, bis der DataStore geantwortet hat
	local gratis = Katalog.gratisFarben()
	local standardFarbe = gratis[((slot or 1) - 1) % #gratis + 1].id
	local ids = {}
	for _, e in ipairs(gratis) do
		table.insert(ids, e.id)
	end
	player:SetAttribute("Inventar", table.concat(ids, ","))
	player:SetAttribute("Gewaehlt", standardFarbe)
	Kraene.setzeFarbe(slot, Katalog.hole(standardFarbe).farbe)

	local d = Daten.laden(player)
	if not player.Parent then
		Daten.vergiss(player)
		return
	end
	Daten.besuchZaehlen(d, Tagesfolge.schluessel(0))
	local neu = Daten.pruefeFreischaltungen(d)
	inventarAttribut(player, d)
	player:SetAttribute("Besuchstage", d.besuchstage)
	if d.gewaehlt ~= "" and Daten.hat(d, d.gewaehlt) then
		player:SetAttribute("Gewaehlt", d.gewaehlt)
		Kraene.setzeFarbe(Kraene.slotVon(player), Katalog.hole(d.gewaehlt).farbe)
	end
	for _, e in ipairs(neu) do
		if e.quelle ~= "gratis" then
			remotes.Nachricht:FireClient(player, "Neue Blockfarbe freigeschaltet: " .. e.name .. "! Danke fürs Wiederkommen.", "gut")
		end
	end
	Daten.speichern(player)
end

local letzteFarbwahl = {}
remotes.FarbeWaehlen.OnServerEvent:Connect(function(player, id)
	if type(id) ~= "string" then
		return
	end
	if os.clock() - (letzteFarbwahl[player] or 0) < 0.5 then
		return
	end
	letzteFarbwahl[player] = os.clock()
	local eintrag = Katalog.hole(id)
	local d = Daten.hole(player)
	if not eintrag or eintrag.art ~= "blockfarbe" or not d or not Daten.hat(d, id) then
		return
	end
	d.gewaehlt = id
	player:SetAttribute("Gewaehlt", id)
	Kraene.setzeFarbe(Kraene.slotVon(player), eintrag.farbe)
end)

local function zuschauerNachruecken()
	for _, p in ipairs(Players:GetPlayers()) do
		if not Kraene.slotVon(p) and p.Parent then
			local slot = Kraene.weise(p)
			if slot then
				local e = Katalog.hole(p:GetAttribute("Gewaehlt"))
				if e then
					Kraene.setzeFarbe(slot, e.farbe)
				end
				remotes.Nachricht:FireClient(p, "Ein Kran ist frei, du spielst jetzt mit.", "gut")
			end
		end
	end
end

local function abgang(player)
	letzteFarbwahl[player] = nil
	Kraene.gib(player)
	task.defer(zuschauerNachruecken)
	Analytics.weg(player)
	Emotes.weg(player)
	Daten.speichern(player)
	Daten.vergiss(player)
end

Players.PlayerAdded:Connect(beitritt)
Players.PlayerRemoving:Connect(abgang)
for _, p in ipairs(Players:GetPlayers()) do
	task.spawn(beitritt, p)
end

game:BindToClose(function()
	for _, p in ipairs(Players:GetPlayers()) do
		task.spawn(Daten.speichern, p)
	end
	task.wait(2)
end)
