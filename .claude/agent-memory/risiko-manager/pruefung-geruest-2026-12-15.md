---
name: pruefung-geruest-2026-12-15
description: Stand der Trading-Prüfungen: Gerüst 15.12. (N1-N3 inzwischen behoben), Zeitmaschine + Halal-Historie 16.12. (Walk-Forward nicht freigegeben, Mängel Z1-Z.. muss vor B)
metadata:
  type: project
---

Gerüst-Prüfung 2026-12-15 + Nachprüfung: `bereiche/trading/risiko/PRUEFUNG-GERUEST-2026-12-15.md`, `NACHPRUEFUNG-GERUEST-2026-12-15.md`. N1–N3 wurden bis 16.12. behoben (Marker `@mangel` entfernt, 427 passed, 0 xfail). Meine Testdateien: `bot/tests/test_risiko_pruefung.py`, `test_risiko_pruefung_2.py`.

Prüfung Zeitmaschine + echte Halal-Historie 2026-12-16: `bereiche/trading/risiko/PRUEFUNG-ZEITMASCHINE-2026-12-16.md`. Urteil: Walk-Forward NICHT freigegeben. Schwerster Befund: `edgar.parse_companyfacts` summiert nur vorhandene Schulden-Tags; fehlt das Haupt-Tag (z. B. `LongTermDebtAndCapitalLeaseObligations`), gilt eine Teilsumme als vollständig -> ABBV 2020-22 mit 17 Mio. statt 82 Mrd. Schulden "erlaubt" (INTC, QCOM, UBER, CVS u. a.). Umgekehrt Doppelzählung LongTermDebt + Noncurrent + Current (NVDA, CELG). Weitere Muss-Punkte: Fenster ohne Einstellung fallen still aus der B-Reihe (1.9 zählt sie als 0), Tagesrenditen nicht gespeichert, B-Wiederholung nicht gesperrt/protokolliert, Halal gilt schon am Einreichungstag selbst (Intraday-Look-Ahead, 138 Übergänge).

**Why:** Nächste Prüfung ist die Nachprüfung dieser Mängel vor dem ersten B-Lauf; Harun-Frage zu "Zins vortragen" ist offen.

**How to apply:** Bei Nachprüfung meine Skripte-Logik wiederholen (Vortrag-Heuristik der Schulden gegen Vorwerte, Rückprüfung Zins-Vortrag 2/1189 zu locker, Zeitreise auf echten A-Daten mit gestutztem Speicher). Bewährte Fehlerklassen: Teilsumme als Gesamtwert; zwei Quellen derselben Größe; Ausfälle werden still ausgelassen statt als Ergebnis gezählt; Eingaben vom Aufrufer ungeprüft.
