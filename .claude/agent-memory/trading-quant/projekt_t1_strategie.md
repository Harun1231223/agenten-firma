---
name: projekt-t1-strategie
description: Stand der T1-Strategie (Varianten S01-S05, D01-D03), Register mit Fingerabdruck, Datenlage SIP, offene Engine-Lücken für Swing
metadata:
  type: project
---

T1-Strategie am 2026-12-15 gebaut, Ergebnisse siehe unten. Register `bereiche/trading/varianten-register.json`: Ein Fingerabdruck pro Variante aus `strategie_varianten.py`, ein Test erzwingt den Abgleich. Jede Code-Änderung an Regeln oder Raster = neue Variante (zählt gegen 20).

**Why:** KRITERIEN Abschnitt 4 verlangt eine Registrierung vor der Auswertung. Strategie-Dateien müssen `strategie*.py` heißen, und Test M26 verbietet Importe der Schutzmodule sowie die Zeichenfolgen "os." und "open(" (auch in Variablennamen wie `pos.`!).

**How to apply:**
- Historie gibt es per Alpaca Basic nur mit `feed=sip` ab 2016. IEX erst ab 2020-07, im Paper nur IEX-Echtzeit.
- Offene Engine-Lücke: Swing auf Tagesbalken wird erst D+2 bzw. gar nicht gefüllt (Balkenbeginn 00:00 ET). Den trading-entwickler danach fragen, bevor Swing-Ergebnisse gedeutet werden.
- Ergebnisse erst nach B-Lauf in `ergebnis_b` eintragen.
- 2026-12-16: Harun H1 = Halal streng (erste erlaubte Aktie 2018-07-19). Z8 festgelegt: Einstell-Mindestzahl anteilig (`min_trades_einstellen`, min. Anteil 0,25), Register-Feld `festlegungen_vor_b` (vom Test geprüft). Code-Änderungen vor B ohne Fingerabdruck-Wirkung dort vermerken statt neue Variante. K8 (Stop 2,4/3,6) abgelehnt.
- Kalender in der Strategie nur mit Wissen zum Entscheidungszeitpunkt: Daytrading `arten(tag, uhr)`, Swing `arten_vortag(D)`.
- 2026-12-16 B-Läufe: alle 8 Varianten durchgefallen (Bewertung `risiko/BEWERTUNG-B-2026-12-16.md`). Harun macht weiter. Konzept Rangliste/ML (geplant S06/S07, nicht registriert): `bereiche/trading/KONZEPT-RANGLISTE-2026-12-17.md`.
- Merksatz für jede neue Swing-Idee zuerst rechnen: Investitionsquote = 5 x min(20 %, 1 % / Stop-Abstand), max. 5 Positionen; Z8 braucht ca. 3,3 Käufe je Monat; 1.12 braucht bei N=7 ein Information Ratio von ca. 1,2 gegen SPUS (bindender als 1.1). Bot bekommt im Simulator keine Dividenden, SPUS schon (Stand 17.12.). Kein numpy in D:/Programme/python312.
