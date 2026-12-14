--!nonstrict
-- Denkmal des besten Turms vom Vortag (Lobby). Datenquelle: DataStore (mit Fallback).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Tagesfolge = require(ReplicatedStorage.Shared.Tagesfolge)
local Daten = require(script.Parent.Daten)
local Welt = require(script.Parent.Welt)

local Denkmal = {}
local ordner
local angezeigterTag = nil
local X = 45

local function leeren()
	for _, c in ipairs(ordner:GetChildren()) do
		c:Destroy()
	end
end

local function bauen(bester)
	leeren()
	local sockel = Welt.neuerTeil(ordner, "Sockel", Vector3.new(12, 1, 12), Vector3.new(X, -9.5, 0), Color3.fromRGB(150, 150, 160))
	local text
	local hoehe = 6
	if bester then
		local anzahl = math.clamp(math.floor(bester.hoehe / 3 + 0.5), 1, 14)
		hoehe = anzahl * 3
		for i = 1, anzahl do
			local breite = (i % 2 == 0) and 4.5 or 3.5
			local gold = Color3.fromRGB(212 - (i % 3) * 14, 175 - (i % 3) * 12, 55)
			Welt.neuerTeil(ordner, "Stein", Vector3.new(breite, 3, breite), Vector3.new(X, -9 + 1.5 + (i - 1) * 3, 0), gold)
		end
		local namen = table.concat(bester.namen or {}, ", ")
		if #namen > 70 then
			namen = string.sub(namen, 1, 67) .. "..."
		end
		text = string.format("Best tower of yesterday\nHeight %.0f\n%s", bester.hoehe, namen)
	else
		text = "No tower from yesterday yet.\nBuild the first one today!"
	end
	local bg = Instance.new("BillboardGui")
	bg.Size = UDim2.fromOffset(300, 90)
	bg.StudsOffsetWorldSpace = Vector3.new(0, hoehe + 6, 0)
	bg.MaxDistance = 300
	bg.Parent = sockel
	local tl = Instance.new("TextLabel")
	tl.Size = UDim2.fromScale(1, 1)
	tl.BackgroundColor3 = Color3.fromRGB(30, 30, 40)
	tl.BackgroundTransparency = 0.3
	tl.TextColor3 = Color3.fromRGB(255, 230, 140)
	tl.Font = Enum.Font.GothamBold
	tl.TextSize = 16
	tl.TextWrapped = true
	tl.Text = text
	tl.Parent = bg
end

function Denkmal.init(karte)
	ordner = Instance.new("Folder")
	ordner.Name = "Denkmal"
	ordner.Parent = karte
	bauen(nil)
end

-- ruft DataStore auf (kann dauern): in task.spawn aufrufen
function Denkmal.aktualisiereWennNoetig()
	local gestern = Tagesfolge.schluessel(-1)
	if angezeigterTag == gestern then
		return
	end
	angezeigterTag = gestern
	bauen(Daten.holeBester(gestern))
end

return Denkmal
