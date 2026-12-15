--!nonstrict
-- v1.2 (AUSGESCHALTET): Datenmodell fuer Kosmetik. Config.Shop.Aktiv = false, Liste leer.
-- Eintrag: { id, kategorie, name, quelle } mit quelle "level" (Gratis-Freischaltung) oder "shop".
-- Bewusst KEINE Preise, KEINE Produkt-IDs, KEIN Aufruf eines Bezahldienstes. Spaeter nur nach Freigabe durch Harun.
-- Regeln aus KONZEPT-v1.2 6.1: nur Optik, nie Spielwerte; keine Zufallsgegenstaende; keine zeitlich begrenzten Angebote.
local Kosmetik = {}

Kosmetik.Kategorien = { "blockskin", "kranskin", "trail", "pose", "emoteset", "turmthema", "rahmen" }
Kosmetik.Liste = {} -- leer

function Kosmetik.neu(id, kategorie, name, quelle)
	assert(type(id) == "string" and type(name) == "string", "Kosmetik.neu: id und name noetig")
	assert(table.find(Kosmetik.Kategorien, kategorie), "Kosmetik.neu: unbekannte Kategorie")
	assert(quelle == "level" or quelle == "shop", "Kosmetik.neu: quelle ist level oder shop")
	return { id = id, kategorie = kategorie, name = name, quelle = quelle }
end

function Kosmetik.hole(id)
	for _, e in ipairs(Kosmetik.Liste) do
		if e.id == id then
			return e
		end
	end
	return nil
end

return Kosmetik
