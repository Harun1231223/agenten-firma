---
name: bereich
description: Zeigt den Stand eines Geschäftsbereichs (trading, spiele, youtube, tiktok, apps) mit Stufe, Zahlen, Fristen, offenen Aufgaben und Freigaben und schlägt den nächsten Schritt vor.
argument-hint: "<trading | spiele | youtube | tiktok | apps>"
disable-model-invocation: true
---

Bereich: **$ARGUMENTS** (falls leer oder unbekannt: frag Harun, welcher der fünf gemeint ist).

1. Lies `bereiche/$ARGUMENTS/ROADMAP.md` und `KENNZAHLEN.md`, den Eintrag in `data/bereiche.json`, den Anteil dieser Woche in `data/kontingent.json`, die Aufgaben und Freigaben dieses Bereichs aus `data/aufgaben.json` und `data/freigaben.json` sowie die passenden Zahlen (`data/kennzahlen.json`, bei Trading `data/trading.json`, bei YouTube und TikTok `data/content.json`, bei Spielen und Apps `data/projekte.json`).
2. Antworte Harun kompakt:
   - Stufe und Fortschritt gegenüber den Kriterien der Stufe, Frist, Abstand zum Abbruchkriterium
   - Zahlen dieser Woche gegen letzte Woche (fehlende als „fehlt“)
   - offene Aufgaben und was auf Harun wartet
   - Kontingent dieser Woche
   - dein Vorschlag für den nächsten Schritt in einem Satz, und ob der Bereich weiterlaufen, mehr Ressourcen bekommen oder beendet werden sollte, mit Begründung aus Zahlen
3. Nichts bauen oder ändern, außer Harun bittet darum.
