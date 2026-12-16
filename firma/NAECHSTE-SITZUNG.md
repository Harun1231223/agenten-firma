# Übergabe an die nächste Sitzung

Stand: 2026-12-16. Die rechte Hand liest diese Datei zuerst, arbeitet sie ab und verschiebt sie danach nach `archiv/firma/`. Vorgänger: `archiv/firma/NAECHSTE-SITZUNG-2026-12-15-abend.md`.

**Fokus: Trading-Bot (Spiele pausiert bis Haruns Startsignal, YouTube pausiert).** Opus-Budget der Woche 14.12. ist mit 5 Trading-Opus-Läufen überschritten (von Harun genehmigt). Weitere Opus-Läufe erst ab 21.12.

## Zuerst prüfen
1. **Kursdaten-Download (Z7):** lief am 16.12. im Hintergrund (153 von 193 Symbolen mit Minutendaten, 2,6 GB). Stand: `cd bereiche\trading\bot` und `D:\Programme\python312\python.exe zeitmaschine_download.py --stand`. Unvollständig → `--threads 8` (wiederaufnehmbar). Ziel: alle 193 fertig, erst dann B.
2. **Freigabe 26 / H1 (Harun):** Fehlenden Zinsertrag aus dem letzten Bericht weiterverwenden? Antwort abwarten, nicht drängen vor 22.12.
3. Tests: `D:\Programme\python312\python.exe bereiche\trading\bot\pytest_lauf.py -q` → 450 passed (ca. 3,5 min, reine Rechenzeit).

## Trading: Weg zum ersten Walk-Forward (Abschnitt B)
- Erledigt 16.12.: SEC-Kontakt, echte Halal-Historie (`bot/HALAL-HISTORIE-BERICHT.md`, Daten `D:\Firma\trading-daten\edgar\`), Prüfung risiko-manager (`risiko/PRUEFUNG-ZEITMASCHINE-2026-12-16.md`: Zeitmaschine sauber, nicht freigegeben), Z1–Z6 behoben (`bot/MAENGEL-BEHOBEN-Z-2026-12-16.md`), Commits 2996fd5, 4309fc6, 5c166ef.
- Halal streng 2020–2024: 21,8 % erlaubt, 10,7 % nicht erlaubt, 67,5 % unbekannt; 38–44 Aktien je Halbjahr; vor 2018-07 nichts (36-M-Mittel).
- **Reihenfolge ab 21.12.:**
  1. `trading-quant` (Opus): Z8 Mindest-Trades für verkürzte Einstellfenster F1–F3 festlegen und registrieren. Dazu Befund des Entwicklers: Daytrading-Strategie ruft `arten(tag)` ohne Uhrzeit auf (Vorsicht-Faktor 2020-03-03 greift erst über das Risiko-Modul ab 10:00): bewerten.
  2. `risiko-manager` (Opus): Nachprüfung Z1–Z6 (10 Einreichungen neu ziehen, die 315 Einreichungen ohne Langfrist-Schuld, Z3-Kalendereinträge), Z7/Z8 abhaken, Freigabe B je Variante.
  3. `trading-entwickler`: B-Läufe je freigegebener Variante (1–3 h je Swing-Variante).
- Kann später (K1–K9 im Gutachten): Survivorship, endgültiges N für DSR, Marktkap.-Kurssturz, SIC historisch, Kalender 2025.

## Spiele (pausiert)
Unverändert, siehe Vorgänger-Übergabe: Crane Clash v1.3 (Balance, Umbenennung, pruefer-Vorschläge) erst bei Haruns Startsignal.

## Nicht drängen / nicht vorschlagen
- Speicher C: Harun will keine Aufräumaktion (16.12.). Ursachen stehen in `firma/ERKENNTNISSE.md`.
- Stimmen (YouTube), Dashboard-„Erledigt“-Knopf, Freigaben 2, 4, 6: wie bisher.
