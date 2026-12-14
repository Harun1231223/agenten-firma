--!nonstrict
-- Kosmetik-Katalog (datengetrieben).
-- quelle: "gratis" | "besuchstag" (ab = Besuchstag-Nummer)
-- Vorbereitet, NICHT gebaut: quelle = "kauf". Ein späterer Kauf wäre nur eine weitere
-- Freischalt-Quelle: nach erfolgreichem Kauf ruft der Server Daten.gebe(daten, id) auf.
-- In diesem Prototyp gibt es keinen Shop und keinen MarketplaceService-Code.
local Katalog = {}

Katalog.Eintraege = {
	{ id = "farbe_koralle", name = "Koralle", art = "blockfarbe", farbe = Color3.fromRGB(240, 98, 87), quelle = "gratis" },
	{ id = "farbe_sonne", name = "Sonne", art = "blockfarbe", farbe = Color3.fromRGB(250, 200, 60), quelle = "gratis" },
	{ id = "farbe_himmel", name = "Himmel", art = "blockfarbe", farbe = Color3.fromRGB(80, 160, 240), quelle = "gratis" },
	{ id = "farbe_mint", name = "Mint", art = "blockfarbe", farbe = Color3.fromRGB(90, 210, 160), quelle = "gratis" },
	{ id = "farbe_gold", name = "Gold", art = "blockfarbe", farbe = Color3.fromRGB(212, 175, 55), quelle = "besuchstag", ab = 2 },
}

function Katalog.hole(id)
	for _, e in ipairs(Katalog.Eintraege) do
		if e.id == id then
			return e
		end
	end
	return nil
end

function Katalog.gratisFarben()
	local liste = {}
	for _, e in ipairs(Katalog.Eintraege) do
		if e.art == "blockfarbe" and e.quelle == "gratis" then
			table.insert(liste, e)
		end
	end
	return liste
end

return Katalog
