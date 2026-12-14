# Übergabe an die nächste Sitzung

Geschrieben: 2026-12-14, vor dem Neustart von Claude Code (Wechsel von C: nach D:, Studio-MCP aktivieren).
Die rechte Hand liest diese Datei zu Beginn der nächsten Sitzung, arbeitet sie ab und verschiebt sie danach nach `archiv/` (nicht löschen).

## Stand
- Harun hat die Freigaben 11, 12, 14 und 15 beantwortet. Das ist eingetragen in `firma/ENTSCHEIDUNGEN.md`, in den Roadmaps und in `data/bereiche.json`. Noch nicht committet.
- Freigabe 2 (Halal-Grundsatzfrage Daytrading): Harun klärt das noch. T0 läuft, T1 wartet darauf.
- Roblox Studio läuft, „Enable Studio as MCP server“ ist eingeschaltet. In der alten Sitzung war der Server „Roblox_Studio“ nicht verbunden, weil sie vor dem Einschalten gestartet war.

## Zuerst prüfen
1. Arbeitsordner ist `D:\Firma\agenten-firma` (nicht C:).
2. Sind die Werkzeuge `mcp__Roblox_Studio__*` verbunden? Falls nicht: Harun bitten, Studio offen zu lassen und Claude Code noch einmal neu zu starten. Den Fehler nennen, nicht raten.
3. Die Änderungen der Vor-Sitzung committen (Freigaben-Antworten, Übergabe-Datei, Startknopf).

## Dann diese Etappe (alle drei parallel, danach kurz berichten und auf Haruns OK warten)
1. **Spiele: Prototyp-Test durch den `pruefer`**
   - Rojo-Server im Hintergrund starten: in `bereiche/spiele/roblox-test/spiel` `rojo serve` ausführen (falls nicht gefunden: `~/.rokit/bin/rojo serve`).
   - Harun bitten: in Studio nur das Testspiel (Baseplate) offen haben und Plugins > Rojo > Connect klicken.
   - `pruefer` testet nach `bereiche/spiele/roblox-test/STARTEN.md` (Abschnitt 5) über den Studio-MCP: Start ohne Fehler im Ausgabe-Fenster, Kran, Blöcke, Wind, Rundenende, Leistung. Urteil „bereit“ oder Mängelliste.
   - Bei Mängeln: `game-entwickler` behebt, `pruefer` prüft erneut. Erst bei „bereit“ spielt Harun 10 Minuten und bewertet den Spaß (1–5).
2. **YouTube: Serienbibel durch den `youtube-autor`** (Frist Y0: 2026-12-23)
   - Haruns Vorgaben (Nr. 15): Zielgruppe Jugendliche/Allgemein ab ca. 13, kein Kinder-Content. Roter Faden zwischen den Folgen, aber nicht immer dasselbe. Humor, der ankommt, und Spannung, sodass sich Folgen auf TikTok in mehrere Parts teilen lassen und indirekt für den Kanal werben.
   - Grundlage: `firma/recherche/2026-12-14-youtube-humor-formate.md`, Ziel: `universum/BIBEL.md` nach den Y0-Kriterien in `bereiche/youtube/ROADMAP.md`.
   - Danach Gutachten durch den `skript-doktor` (nicht der Autor selbst).
3. **Trading: T0-Bericht durch den `rechercheur`**
   - Ziel: `bereiche/trading/t0-recherche.md` nach den T0-Kriterien in `bereiche/trading/ROADMAP.md` (Markt US-Börse, Handelszeiten MEZ, ≥ 2 Broker mit API für Wohnsitz DE inkl. Gebühren, Cash-Konto ohne Margin, PDT/T+1/Free-Riding, Datenquellen mit Kosten, Vergleich Zoya/Musaffa/eigene Berechnung nach AAOIFI, Steuerfragen nur als Rechtsfragen).
   - Auftrag so formulieren: „bester Weg zu Gewinn, mit Belegen“ (Arbeitsregel 2). Waffen/Rüstung ausgeschlossen.
   - Zusammenfassung in `data/recherchen.json` (Dashboard „Recherchen“).

## Aufräumen (nur mit Haruns ausdrücklichem OK)
- Ordner `C:\Users\Omran\agenten-firma` ist wieder vollständig da (gleicher Git-Stand wie D:). Harun hatte das Löschen früher schon freigegeben, trotzdem vorher noch einmal fragen.
