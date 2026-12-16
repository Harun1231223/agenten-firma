# Übergabe an die nächste Sitzung

Stand: 2026-12-16. Die rechte Hand liest diese Datei zuerst, arbeitet sie ab und verschiebt sie danach nach `archiv/firma/`. Vorgänger: `archiv/firma/NAECHSTE-SITZUNG-2026-12-15-abend.md`.

**Fokus: Trading-Bot (Spiele pausiert bis Haruns Startsignal, YouTube pausiert).** Opus-Budget der Woche 14.12. ist mit 5 Trading-Opus-Läufen überschritten (von Harun genehmigt). Weitere Opus-Läufe erst ab 21.12.

## Zuerst prüfen
1. **Kursdaten-Download (Z7): fertig** (192 Symbole Minutendaten, SPUS nur Tagesdaten).
2. **H1 entschieden (Harun 16.12.): streng bleiben.** B läuft mit `D:\Firma\trading-daten\edgar\halal-historie.json`; `zins-vortragen` wird nicht benutzt.
3. Tests: `D:\Programme\python312\python.exe bereiche\trading\bot\pytest_lauf.py -q` → 450 passed (ca. 3,5 min, reine Rechenzeit).

## Trading: Abschnitt B läuft (Stand 16.12. mittags)
- Erledigt 16.12. zusätzlich: Z8 (quant, `bereiche/trading/FESTLEGUNGEN-VOR-B-2026-12-16.md`), Einbau Z8, Nachprüfung risiko-manager (`risiko/NACHPRUEFUNG-ZEITMASCHINE-2026-12-16.md`: **B für alle 8 Varianten freigegeben**, je ein Lauf), Z9 (Oracle u. a., nur strenger, Nachweis `bot/z9_nachweis.py`). Halal-Datei streng, Prüfsumme `4ee0fa4d…`. 484 Tests grün. Commit 17e846c.
- **B-Läufe geplant:** Windows-Aufgabe „Firma-Trading-B-Laeufe“, einmalig 16.12. 16:00 (Haruns Wunsch), startet `D:\Firma\trading-daten\b-laeufe\start-b.cmd` → `bot/b_laeufe.py --start`. Reihenfolge S03, S01, S02, S04, S05, D01, D02, D03, grob 13 h. Logs und Ergebnisse unter `D:\Firma\trading-daten\b-laeufe\` und `...\ergebnisse\`. Läuft nur, solange Harun angemeldet ist.
- **Als Erstes prüfen:** `D:\Firma\trading-daten\b-laeufe\gesamt.log` und den Statusbericht des Skripts: Alle 8 fertig? Prüfsummen gleich? Abbruch? Bei Absturz gilt Abschnitt 5 Punkt 7 des Nachprüfungs-Gutachtens (mit Ergebnisdatei = ausgewertet, ohne = Neustart erlaubt). Danach `bereiche/trading/varianten-register.json` committen.
- **Dann:** `risiko-manager` (Opus) bewertet die 8 Ergebnisse nach KRITERIEN 1.1–1.14 (N = 5 Swing, 3 Daytrading für DSR). Niemand sonst bewertet oder bildet eine Rangfolge. Harun das Ergebnis einfach erklären.
- Kann später: K1–K9 aus `risiko/PRUEFUNG-ZEITMASCHINE-2026-12-16.md` (Survivorship u. a.).

## Spiele (pausiert)
Unverändert, siehe Vorgänger-Übergabe: Crane Clash v1.3 (Balance, Umbenennung, pruefer-Vorschläge) erst bei Haruns Startsignal.

## Nicht drängen / nicht vorschlagen
- Speicher C: Harun will keine Aufräumaktion (16.12.). Ursachen stehen in `firma/ERKENNTNISSE.md`.
- Stimmen (YouTube), Dashboard-„Erledigt“-Knopf, Freigaben 2, 4, 6: wie bisher.
