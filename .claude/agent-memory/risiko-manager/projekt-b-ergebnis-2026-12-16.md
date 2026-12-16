---
name: projekt-b-ergebnis-2026-12-16
description: Abschnitt B (Walk-Forward 2020-2024) am 2026-12-16 für S01-S05, D01-D03 bewertet: alle verfehlen Pflicht 1.1, Empfehlung Beenden; offene Mängel der Zeitmaschine
metadata:
  type: project
---

B-Bewertung 2026-12-16 (`bereiche/trading/risiko/BEWERTUNG-B-2026-12-16.md`): T1 für keine Variante erreicht. SPUS 2020-2024 +17,54 %/Jahr; beste Variante S05 −10,1 Pp/Jahr, S02 und D01-D03 10/10 Fenster Bargeld (0 Trades). Empfehlung: Beenden (Daytrading und Swing), formal Abbruchkriterium noch nicht erreicht (Swing 5/20, Day 3/20 verbraucht, Frist 2027-03-14). Tresor unberührt.

**Why:** Pflicht nach allen Kosten über SPUS + 2 Pp; Abstand ≥ 12 Pp, In-Sample-Diagnose F1 zeigte D03 Not-Stopp in 2-3 Monaten, D01/D02 kaum Trades wegen Kostenhürde.

**How to apply:** Bei neuen Varianten zuerst prüfen, ob die Mängel behoben sind: Rasterpunkt-Tabelle (`punkte`) nicht in Ergebnisdatei, `nachbar_stabilitaet` (1.11) und `kapital_staffel` (1.14) werden in `walkforward()` nicht aufgerufen, `n_versuche` in Dateien ist laufende Zählung (DSR selbst mit endgültigem N rechnen), DSR mit identischen Versuchsreihen degeneriert (SR0=0). Meine F1-Diagnose (Abschnitt A) muss unter `abschnitt_a_ansichten` nachgetragen werden. Siehe [[kriterien-t1]].

**Haruns Entscheidung 16.12. abends:** Trading wird NICHT beendet. Die Testläufe sollen Erkenntnisse liefern, daraus werden neue Varianten verbessert, bis eine Strategie die Kriterien erfüllt. Schutzregeln bleiben: Vorab-Registrierung, Varianten-Zähler (DSR), Tresor zu. Beenden nicht erneut empfehlen, solange das formale Abbruchkriterium (20 Varianten je Art oder Frist 2027-03-14) nicht erreicht ist; dann sachlich darauf hinweisen.
