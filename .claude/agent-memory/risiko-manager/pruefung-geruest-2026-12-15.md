---
name: pruefung-geruest-2026-12-15
description: Stand der Trading-Prüfungen: Gerüst 15.12. ok, Zeitmaschine 16.12. Z1-Z8 behoben, B bedingt freigegeben (Z9 ORCL-Schulden-Tags vorher), Reihenfolge und Prüfsummen festgelegt
metadata:
  type: project
---

Gerüst 2026-12-15 (`risiko/PRUEFUNG-GERUEST-2026-12-15.md`, `NACHPRUEFUNG-GERUEST-...`): N1–N3 behoben. Zeitmaschine 2026-12-16 (`risiko/PRUEFUNG-ZEITMASCHINE-2026-12-16.md`): Z1–Z8 Muss-Mängel. Nachprüfung gleicher Tag (`risiko/NACHPRUEFUNG-ZEITMASCHINE-2026-12-16.md`): Z1–Z8 erfüllt, 463 Tests grün. **B freigegeben für S03, S01, S02, S04, S05, D01–D03 (je 1 Lauf), wirksam erst nach Z9**: ORCL meldet Schulden als `LongTermNotesPayable`/`DebtLongtermAndShorttermCombinedAmount`, 10-Ks 2019–2022 falsch erlaubt. Z9-Nachweis ist automatisch (0 Einreichungen lockerer als halal_sha256 d213c275…), keine erneute Opus-Prüfung nötig. Eintrag im Register unter `freigaben_risiko_manager` (zm_register verlangt selbst keinen; Gate ist CLI-Flag).

**Why:** Nächster Schritt ist mein Gutachten über die 8 B-Ergebnisse (KRITERIEN 1.1–1.14, DSR mit N=5 Swing / 3 Daytrading, Halal-Stichprobe 30 Trades aus `rohreihen.trades`, Survivorship K1 offen = Bestehen nur vorläufig).

**How to apply:** Vor dem B-Gutachten prüfen: alle 8 Läufe gleiche halal/kalender/symbole-Prüfsummen, arbeitsstand_sauber true, Z9-Nachweis vorhanden, keine Wiederholung ohne Eintrag. Bewährte Prüfmethode Halal: alle erlaubten Einreichungen gegen alternative Schulden-Tags in `edgar\roh` (Maximum statt Summe, sonst Fehlalarm durch überlappende Tags wie bei PFE). Bewährte Fehlerklassen: Teilsumme als Gesamtwert; unbekanntes Tag = 0; Ausfälle still ausgelassen; Eingaben ungeprüft.
