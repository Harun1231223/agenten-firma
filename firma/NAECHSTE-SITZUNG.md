# Übergabe an die nächste Sitzung

Stand: 2026-12-16 abends. Die rechte Hand liest diese Datei zuerst, arbeitet sie ab und verschiebt sie danach nach `archiv/firma/`. Vorgänger: `archiv/firma/NAECHSTE-SITZUNG-2026-12-16.md`.

**Fokus: Trading-Bot (Spiele pausiert bis Haruns Startsignal, YouTube pausiert).** Opus-Budget der Woche 14.12. mit 6 Trading-Opus-Läufen überschritten (von Harun genehmigt). Weitere Opus-Läufe erst ab 21.12., außer Harun genehmigt es.

## Stand Trading
- B-Läufe 16.12. 16:00–18:15: 8/8 fertig, Prüfsummen gleich, Logs in `D:\Firma\trading-daten\b-laeufe\`, Ergebnisse in `...\ergebnisse\`.
- Bewertung risiko-manager: `bereiche/trading/risiko/BEWERTUNG-B-2026-12-16.md`. **Keine Variante erreicht T1**, alle verfehlen 1.1 (SPUS +17,5 %/Jahr, beste S05 ca. +7 %/Jahr). Vier Varianten (S02, D01–D03) haben nie gehandelt. Daytrading scheitert mit 5.000 $ an den Kosten. Halal 0 Verstöße.
- Lücken in der Zeitmaschine: 1.11 (Parameter ± 20 %), 1.14 (Kapital 2.000/5.000/10.000/25.000 $) fehlen, Rasterpunkt-Tabelle wird nicht gespeichert.
- **Harun hat entschieden: weitermachen, nicht beenden.** Die Läufe sind Erkenntnisquelle, daraus werden neue Varianten entwickelt. Schutzregeln bleiben (Vorab-Registrierung, höchstens 20 Varianten je Art, Tresor zu). Verbraucht: Swing 5/20, Daytrading 3/20, Frist 2027-03-14. Nicht erneut „Beenden“ vorschlagen, solange das Abbruchkriterium nicht erreicht ist.

## Morgen (17.12.) als Erstes mit Harun festlegen
Vorschlag der rechten Hand (noch nicht bestätigt):
1. Sofort, ohne Opus: `trading-entwickler` baut 1.11, 1.14 und die Rasterpunkt-Tabelle in die Zeitmaschine ein, Tests grün.
2. Ab 21.12. (Opus): `trading-quant` entwickelt aus den Erkenntnissen neue Swing-Varianten (z. B. S05 mit mehr Handelsgelegenheiten, Einstiegsregeln passend zu ca. 40 Aktien), vorab registriert. `risiko-manager` prüft vor dem Lauf.
3. Daytrading pausieren, bis mehr Startkapital da ist.
Offen aus dem Gutachten: buero überträgt Kriterienwerte aus Abschnitt 5 nach `data/trading.json` (falls heute nicht erledigt); F1-Diagnose des risiko-managers als Ansicht unter `abschnitt_a_ansichten` ins Register.

## Spiele (pausiert)
Crane Clash v1.3 (Balance, Umbenennung, pruefer-Vorschläge) erst bei Haruns Startsignal.

## Nicht drängen / nicht vorschlagen
- Speicher C: keine Aufräumaktion (16.12.).
- Stimmen (YouTube), Dashboard-„Erledigt“-Knopf, Freigaben 2, 4, 6: wie bisher.

## Nachtrag 2026-12-17 (laufende Sitzung, gesichert falls das Limit greift)
Harun hat entschieden: S&P-500-Universum laden und erlaubte Aktien zählen, Zeitmaschine um 1.11, 1.14 und Rasterpunkt-Tabelle ergänzen. Weltweit erst, wenn eine Strategie in den USA funktioniert (Vorschlag der rechten Hand, Harun nicht widersprochen). Harun will das Kontingent vor dem Reset ausnutzen.
Gestartete Läufe und ihre Ergebnisdateien (fehlt eine Datei, wurde der Lauf nicht fertig, dann neu starten):
- trading-entwickler: `bereiche/trading/bot/SP500-UND-ZEITMASCHINE-2026-12-17.md` (Code noch nicht committet, erst Tests prüfen)
- rechercheur: `firma/recherche/2026-12-17-rangliste-und-ml-belege.md`
- rechercheur: `firma/recherche/2026-12-17-halal-etf-und-globale-daten.md`
- dashboard-entwickler: T1-Ergebnisse in `data/trading.json` und auf der Trading-Seite
- buero: `data/bereiche.json`, `data/aufgaben.json`, `data/aktivitaet.json`
Danach: trading-quant schreibt das Konzept für zwei neue Swing-Varianten (A Rangliste mit fester Regel, B dieselbe Rangliste mit einfachem ML). Keine Feinjustierung von S01–S05 (Vorgabe risiko-manager). Kein B-Lauf ohne Vorab-Registrierung und Prüfung.
Noch offen bei Harun: Daytrading pausieren ja/nein.

### Stand 17.12. abends
- Erledigt und committet: Dashboard-Trading-Seite, beide Recherchen, data-Pflege.
- Konzept fertig: `bereiche/trading/KONZEPT-RANGLISTE-2026-12-17.md` (S06 feste Regel, S07 Ridge-ML, nichts registriert). Schätzung des quant: 1.1 ca. 3–5 %, ganzes T1 unter 1 %. Höchstens 5 Positionen laut Limits, nicht 8–10. Empfehlung: zuerst Stufe 0 (nur zählen, kein Versuch).
- Nachgeprüft (Suche im Code): Dem Bot werden keine Dividenden gutgeschrieben, SPUS rechnet mit Dividenden (`adjustment=all`). Benachteiligt den Bot, vor dem nächsten B-Lauf mit dem risiko-manager klären. Am Urteil zu S01–S05 ändert es bei mindestens 12 Punkten Abstand zur Pflicht voraussichtlich nichts (nicht nachgerechnet).
- Fragen an Harun: (1) Abbauregel, wenn eine gehaltene Aktie den Halal-Status verliert. (2) Darf ML aus Daten nicht erlaubter Aktien lernen, wenn sie nie gekauft werden? (3) Stufe 0 ja/nein.
- trading-entwickler fertig (`bot/SP500-UND-ZEITMASCHINE-2026-12-17.md`, 512 Tests grün): S&P 500 bringt im Mittel 73,6 statt 41,2 gleichzeitig erlaubte Aktien (2020–2024), am 30.11.2026 86 statt 54. Größter Sperrgrund: nur der Zinsertrag fehlt (30,5 % der Mitglieder-Tage, Obergrenze +89 Aktien, wenn man ihn aus den Berichten ausliest).
- Offen: (4) Minutendaten für 547 Aktien laden (6–7 GB auf D:, 6–8 h, kostenlos) oder Swing-Ausführung auf Tagesbasis umbauen. (5) Echte ±20-%-Prüfung für 1.11 braucht eine Änderung an `strategie_varianten.py`.
- Danach risiko-manager (Opus): Konzept Abschnitt 10, Bericht Abschnitt 8 (u. a. geänderte Tests), Dividenden-Frage.
- Harun hat geantwortet: nicht mehr halal = direkt verkaufen (nächster Handelstag); ML darf aus allen Aktien lernen; Stufe 0 starten. Bei „unbekannt“ bis zum nächsten Umschichtungstermin warten, dann verkaufen, falls noch unbekannt.
- Läuft: Stufe 0 (trading-entwickler), Ergebnis in `bereiche/trading/bot/STUFE-0-ZAEHLUNG-2026-12-17.md`. Danach risiko-manager.
- Stufe 0 fertig (`bot/STUFE-0-ZAEHLUNG-2026-12-17.md`, 542 Tests grün): Auswahlmenge Median 74; Minimum 7 am ersten Termin 24.07.2018 (Regel „unter 25“ nach Wortlaut nicht bestanden); Trades 62/59/58 bei nötigen 59; Investitionsquote 55–70 % ohne, 25–36 % mit dauerhafter Halbierung.
- Läuft: risiko-manager (Opus, von Harun im Ablauf bestätigt), Gutachten `bereiche/trading/risiko/PRUEFUNG-RANGLISTE-2026-12-17.md`. Nichts registrieren, bevor das Gutachten da ist und Harun entschieden hat.
