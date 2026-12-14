# Projekt: Gemeinsam hoch (Arbeitstitel)

**Status:** Prototyp gebaut (S1), wartet auf Haruns Studio-Test
**Gestartet:** 2026-12-14
**Bereich:** spiele
**Plattform:** Roblox (Harun-Entscheidung 2026-12-14). Begründung: 0 € Fixkosten, einziger belegter Median im vierstelligen Bereich (Recherche `2026-12-14-spiele-gewinn-vergleich.md`), Studio laut Roblox auf 8 GB RAM empfohlen.
**Konzept:** `KONZEPT.md` (game-designer)
**Scorecard:** offen (rechte Hand)

## Experiment
- **Zielgruppe:** Roblox-Spieler (viele unter 13), TikTok-Clips erreichen 13+.
- **Problem der Zielgruppe:** Kurze, sofort verständliche Runde mit anderen, ohne Aufwand.
- **Monetarisierung (Halal-Filter beachten):** im Test keine. Später nur Festpreis-Kosmetik, keine Zufallsbelohnung, nach Haruns Antwort zu Freigabe 12.
- **Hypothese:** Wenn wir ein kurzes Koop-Turmspiel mit Tagesturm auf Roblox veröffentlichen und mit 3-5 TikTok-Clips begleiten, kommen innerhalb von 2 Wochen mindestens 100 echte Besucher und mindestens 15 % kehren am Tag 1 zurück.
- **Kleinster Test:** Prototyp laut KONZEPT, 1-2 Wochen Bau, danach 1-2 Wochen Messung.
- **Messgröße:** Besucher, Rückkehr D1 (mit Rohzahl), Spielzeit, Runden pro Besucher, Abbruchpunkt.
- **Frist:** offen, setzt die rechte Hand nach Baubeginn
- **Abbruchkriterium:** unter 100 echten Besuchern nach 2 Wochen Messung oder D1 unter 15 % mit mindestens 30 Besuchern: Ergebnis auswerten, kein stilles Weitermachen.

## Aktueller Stand
Prototyp-Code in `spiel/` (Rojo, Luau): Kran je Spieler, 3 Blockformen, Server-Physik (Limit 40), Wind alle 60 s (Sturm bei 120 s), Höhenlinie, Rundenablauf mit Bot-Kränen, Tagesturm per Datums-Seed, Denkmal und Besuchstage im DataStore (mit Fallback), Gratis-Farbe am 2. Besuchstag, Emotes, Analytics-Events, Kosmetik-Katalog (ohne Kauf). `rojo build` und Luau-Syntaxprüfung sind sauber. Noch nie in Studio gelaufen: Physik-Gefühl, Wind-Stärke und Touch sind ungetestet. Start: `STARTEN.md`.

## Bekannte Lücken / TODO
- Geräusche: KONZEPT nennt "selbst erzeugte Geräusche", der Prototyp ist stumm (ohne Asset keine Sounds möglich, nur Hook in `Config.Sounds`). Später mit geprüfter Lizenz nachziehen.
- TODO nach dem Studio-Test: `SetAsync` in `Daten.speichern` durch `UpdateAsync` ersetzen.

## Nächste Schritte
1. rechte Hand: Scorecard, Frist, Eintrag `data/projekte.json`.
2. game-entwickler: Rojo-Projekt, Kran plus Block-Physik, nach 3 Tagen Physik-Gefühl prüfen.
3. Harun: Roblox-Konto/Veröffentlichung (nur er).

## Store-Texte und Seiten
Roblox-Beschreibung später in `store/` (game-designer), Prüfung durch `pruefer`, Veröffentlichung Harun. KI-Inhalte nach Roblox-Regeln kennzeichnen, falls zutreffend.

## Ausbau-Ideen (von der rechten Hand, erst wenn Zahlen da sind)

## Log
- 2026-12-14: Projekt angelegt, Konzept geschrieben
- 2026-12-14: Prototyp gebaut (game-entwickler), Build und Syntax geprüft, Studio-Test durch Harun offen
