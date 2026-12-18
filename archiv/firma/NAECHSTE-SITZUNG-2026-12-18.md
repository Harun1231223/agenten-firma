# Übergabe an die nächste Sitzung

Stand: 2026-12-17 abends. Die rechte Hand liest diese Datei zuerst, arbeitet sie ab und verschiebt sie danach nach `archiv/firma/`. Vorgänger: `archiv/firma/NAECHSTE-SITZUNG-2026-12-17.md`.

## Zuerst: Paper-Probelauf S05 und S04
Gebaut und getestet (571 Tests grün, Bericht `bereiche/trading/bot/PAPER-PROBELAUF-2026-12-17.md`). Zwei getrennte Konten, je 5.000 $ Spielgeld, erster Handelstag 18.12., zählt nicht als T2. Am 17.12. um 21:10 noch kein Tag gerechnet (Börse offen).
1. **Harun startet am 18.12. nach 22:30 selbst** (Doppelklick auf `bereiche/trading/bot/paper-lauf-starten.cmd`). Danach Ergebnis ansehen: `paper_lauf.py status`, erster echter Lauf ist zugleich die erste Probe mit echten Orders im Simulator.
2. Dashboard: S05-Kurve und Trades erscheinen von selbst, für S04 und offene Positionen (`paperKonten`) fehlt die Anzeige noch (dashboard-entwickler).
3. risiko-manager prüft den Code (Bericht Abschnitt 5), noch nicht geschehen. Opus, daher ab 21.12.
4. Harun fragen, ob der Lauf täglich automatisch starten soll (Befehl steht im Bericht) und ob Handy-Meldungen gewünscht sind.
5. Mitgliederliste des S&P 500 ab und zu abgleichen (`paper_lauf.py mitglieder`), sie wird nicht automatisch nachgeführt.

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
