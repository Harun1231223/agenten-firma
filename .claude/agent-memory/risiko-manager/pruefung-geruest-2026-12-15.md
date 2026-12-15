---
name: pruefung-geruest-2026-12-15
description: Stand der Gerüst-Prüfung Trading-Bot (Prüfung + Nachprüfung 2026-12-15): M1-M26 behoben außer M23, neue Mängel N1-N3 als xfail, Restauflagen R1-R4 vor T1
metadata:
  type: project
---

Gerüst-Prüfung 2026-12-15 und Nachprüfung am selben Tag. Gutachten `bereiche/trading/risiko/PRUEFUNG-GERUEST-2026-12-15.md` und `NACHPRUEFUNG-GERUEST-2026-12-15.md`. Urteil Nachprüfung: Basis für T1 „mit Restauflagen“. Meine Tests: `bot/tests/test_risiko_pruefung.py` (alle grün) und `bot/tests/test_risiko_pruefung_2.py` (N1–N3 als `xfail(strict=True)`, Gegenprobe `--runxfail`). Stand: 318 passed, 4 xfailed.

**Why:** Offen vor T1: N1 (Orderzeit in der Zukunft löst Tageswechsel aus: Tagesverlust und T+1 umgangen), N2 (`kurse`-Parameter bläst Kapital/Höchststand auf, S2-Umgehung 76 %), N3 (Aufstocken: Risiko mit neuem Stop, Position behält alten). Restauflagen R1 Aufwärmzeit-Sperre, R2 Marktkap, R3 nur HalalHistorie in T1, R4 historischer Terminkalender. Vor T2: M23, N5 (5-%-Test zählt nur Zinseinnahmen, gemischte Umsätze ungemessen), N9.

**How to apply:** Nächste Prüfung: nur die 4 `@mangel`-Zeilen dürfen fehlen. `bot/` ist nicht in Git, daher kein Diff möglich; auf Commit der Testdateien drängen. Bewährte Fehlerklassen: Zustand zählt offene Orders nicht; Eingaben vom Aufrufer (Kurs, ATR, Zeit, kurse-Dict) ungeprüft; Alterstest nur in eine Richtung; zwei Quellen derselben Größe (Order-Stop vs. Positions-Stop) laufen auseinander.
