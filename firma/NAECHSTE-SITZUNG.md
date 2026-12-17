# Übergabe an die nächste Sitzung

Stand: 2026-12-17 abends. Die rechte Hand liest diese Datei zuerst, arbeitet sie ab und verschiebt sie danach nach `archiv/firma/`. Vorgänger: `archiv/firma/NAECHSTE-SITZUNG-2026-12-17.md`.

## Zuerst: Paper-Probelauf S05 und S04
Harun (17.12.): nicht pausieren, mindestens eine Version soll mit Spielgeld laufen. Der trading-entwickler baut den täglichen Lauf, Bericht: `bereiche/trading/bot/PAPER-PROBELAUF-2026-12-17.md`. Zwei getrennte Konten (S05 und S04, je 5.000 $ Spielgeld). Zählt nicht als T2. Danach: Anzeige auf der Trading-Seite (dashboard-entwickler), Code prüfen lassen, Start, automatischer Tagesstart nur mit Haruns OK. Keine weiteren Varianten registrieren. **Harun startet den Lauf am 18.12. selbst** (Doppelklick auf `bereiche/trading/bot/paper-lauf-starten.cmd`). Vorher prüfen: Bericht vorhanden, volle Testsuite grün, Code committet. Ist der Bau am 17.12. nicht fertig geworden, zuerst zu Ende bauen und Harun Bescheid geben.

## Stand Trading
- Ranglisten-Konzept S06 (feste Regel) und S07 (ML): **nicht zugelassen** (`bereiche/trading/risiko/PRUEFUNG-RANGLISTE-2026-12-17.md`). Kein Versuch verbraucht: Swing 5/20, Daytrading 3/20, Tresor zu, Frist 2027-03-14.
- risiko-manager: T1 ist für Long-only-Swing unter den jetzigen Limits realistisch nicht erreichbar (Schätzung unter 1 %). Keine Lockerung empfohlen.
- S&P-500-Universum fertig (im Mittel 74 statt 41 erlaubte Aktien), Daten in `D:\Firma\trading-daten\sp500\`. Zeitmaschine um 1.11 (Näherung), 1.14 und Rasterpunkt-Tabelle ergänzt. 542 Tests grün.
- Haruns Entscheidungen vom 17.12. stehen in `firma/ENTSCHEIDUNGEN.md` (Abbauregel, „unbekannt“ = warten bis zum nächsten Termin, ML darf aus allen Aktien lernen).
- Nur falls Trading weiterläuft, offen: Dividenden-Gutschrift für den Bot, Fehler bei der Ertragskraft Q (GIS, HAL, TMO), zwei Test-Auflagen aus dem Gutachten Abschnitt 8, Daytrading pausieren ja/nein.

## Dashboard
Trading-Seite zeigt die 8 Varianten, vom pruefer geprüft, Mängel behoben. Ansicht auf einem echten Handy noch nicht geprüft.

## Spiele (pausiert)
Crane Clash v1.3 (Balance, Umbenennung, pruefer-Vorschläge) erst bei Haruns Startsignal. Wäre bei Pause von Trading der naheliegende Fokus.

## Nicht drängen / nicht vorschlagen
- Speicher C: keine Aufräumaktion (16.12.).
- Stimmen (YouTube), Dashboard-„Erledigt“-Knopf, Freigaben 2, 4, 6: wie bisher.
- GitHub: Die Commits vom 17.12. sind nur lokal, `git push` macht Harun oder nach seinem OK.
