# Übergabe an die nächste Sitzung

Stand: 2026-12-18 abends. Die rechte Hand liest diese Datei zuerst, arbeitet sie ab und verschiebt sie danach nach `archiv/firma/`. Vorgänger: `archiv/firma/NAECHSTE-SITZUNG-2026-12-18.md`.

## Zuerst: erster Paper-Lauf ansehen
Der Paper-Probelauf S04/S05 (je 5.000 $ Spielgeld, zählt nicht als T2) läuft seit 18.12. „wie live“ (Harun):
- Windows-Aufgabe „PaperProbelauf“, täglich 23:00, nur wenn der PC an und Harun angemeldet ist. Verpasste Tage holt der nächste Lauf nach.
- Handy-Meldungen per ntfy (Bericht `bereiche/trading/bot/MELDUNGEN-PAPER-2026-12-18.md`), nur Prozent, keine Beträge. Testmeldung am 18.12. gesendet, Empfang bei Harun noch nicht bestätigt.
1. `paper_lauf.py status` und `melder.log` beider Konten ansehen: Ist der Lauf vom 18.12. gelaufen, kamen Meldungen an, steht weder Topic noch Schlüssel im Log?
2. `npm run check-data` mit echten Paper-Daten. Der Dashboard-Bereich „Paper-Probelauf“ ist mit gefüllten Kurven noch nicht getestet. Danach den pruefer (Sonnet) auf Mobilansicht und echte Daten ansetzen.
3. Ab 21.12. (Opus-Budget neue Woche): Prüfung durch den risiko-manager = Abschnitt 5 aus `PAPER-PROBELAUF-2026-12-17.md` plus die Punkte im Meldungen-Bericht. Dazu: Korrektur 18.12. in `tradingbot/paper_daten.py` (`Abruf._ende`, Abfrage-Ende höchstens jetzt minus 16 Min., Test `tests/test_paper_sip_ende.py`) gegenlesen. Die rechte Hand hat sie direkt gemacht, weil der Lauf am 18.12. mit 403 abbrach. Nachgeholter Lauf 18.12. 23:10 lief durch (S04 kaufte ACN, S05 kaufte A; CSCO vom Wächter S1 geblockt, Risiko 1,03 % > 1 %).
4. Mitgliederliste S&P 500 ab und zu abgleichen (`paper_lauf.py mitglieder`).

## Stand Trading
Unverändert seit 17.12.: Ranglisten-Konzept S06/S07 nicht zugelassen, T1 realistisch nicht erreichbar (risiko-manager, Schätzung unter 1 %). Swing 5/20, Daytrading 3/20, Tresor zu, Frist 2027-03-14. Offen, falls Trading weiterläuft: Dividenden-Gutschrift, Ertragskraft-Fehler Q (GIS, HAL, TMO), zwei Test-Auflagen aus Gutachten Abschnitt 8, Daytrading pausieren ja/nein.

## Spiele (pausiert)
Crane Clash v1.3 erst bei Haruns Startsignal. Am 18.12. vorgeschlagen (Trading hat in den nächsten Tagen wenig Arbeit), Harun hat noch nicht geantwortet.

## Nicht drängen / nicht vorschlagen
- Speicher C: keine Aufräumaktion (16.12.).
- Stimmen (YouTube), Dashboard-„Erledigt“-Knopf, Freigaben 2, 4, 6: wie bisher.
- GitHub: Am 18.12. alles gepusht.
