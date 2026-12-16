# Festlegungen vor B (trading-quant, 2026-12-16)

Festgelegt ohne Blick auf Ergebnisse. Abschnitt B ist ungesehen, kein Walk-Forward, kein Tresor, Halal-Datei unverändert (H1 = streng). Eingetragen in `STRATEGIE-T1.md` Abschnitt 8 und im Register (`festlegungen_vor_b`). Fingerabdrücke aller 8 Varianten unverändert (Test). Tests: 457 grün.

## 1. Z8: Einstell-Mindestzahl anteilig (Option A)

**Regel:** Mindestzahl = aufgerundet(Basis × `anteil`). Basis: Daytrading 300, Swing 120, wie bisher. `anteil` = Handelstage im Einstellfenster mit mindestens einer handelbaren Aktie (Halal erlaubt und im Universum) ÷ alle Handelstage des Einstellfensters. Ist `anteil` kleiner als 0,25 (unter 9 von 36 Monaten), gibt es keine gültige Einstellung und das Fenster ist Bargeld. Die Regel gilt für alle 10 Fenster und alle Varianten einer Haltedauer gleich. Es gibt keine Werte je Variante, weil die zum Zurechtschneiden einladen würden.

**Erwartete Werte** (Halal-Datei vom 2026-12-16, beim Lauf neu aus den geprüften Dateien gerechnet):

| Fenster | Anteil | Daytrading | Swing |
|---|---|---|---|
| F1 (2017-01 bis 2019-12) | 365/754 = 0,484 | 146 | 59 |
| F2 | 490/754 = 0,650 | 195 | 78 |
| F3 | 618/756 = 0,817 | 246 | 99 |
| F4 | 742/755 = 0,983 | 295 | 118 |
| F5 bis F10 | 1 | 300 | 120 |

**Warum anteilig und warum gleiche Aussagekraft:**
- Die Mindestzahl war nie ein Signifikanz-Test, sondern eine Raten-Schranke. Sie ist aus 1.4 abgeleitet (500/200 in 60 Monaten, also 300/120 in 36). Sie wirft Einstellungen hinaus, die zu selten handeln, um 1.4 in B zu schaffen. Anteilig heißt: dieselbe Rate je Handelstag mit Daten (8,3 bzw. 3,3 Trades je Monat). Aufgerundet ist das nie lockerer.
- Würden die vollen 300/120 auch für 17 bis 29 Datenmonate gelten, müsste F1 doppelt so oft handeln. Das bevorzugt hektische Einstellungen oder führt zu Bargeld mit 0 Trades. Damit fiele 1.4 für jede Variante durch, ein vorhersehbares Ergebnis der Daten (Gutachten Teil C).
- Was die Regel nicht behebt und nicht verschleiert: Mit weniger Datenmonaten ist die Einstellung in F1 bis F3 unsicherer. Das zeigen die Testfenster ehrlich. 1.4 für die Testfenster (≥ 500/200 gesamt, ≥ 40/15 je Fenster) bleibt unverändert.
- Gezählt wird nach Tagen mit mindestens einer handelbaren Aktie, nicht nach Aktien-Tagen. Eine Bezugsgröße für Aktien-Tage müsste aus dem B-Universum kommen. Das Universum steigt von 0 (2018-07-19) auf etwa 40 Aktien (Ende September 2018). Die etwa 25 Anlauftage mit weniger Aktien zählen voll, das macht die Regel etwas strenger.

**Code:** `tradingbot/strategie_varianten.py` → `min_trades_einstellen(haltedauer, anteil)` und `MIN_ANTEIL_EINSTELLFENSTER = 0.25`. Tests: `tests/test_festlegungen_vor_b.py`.

**Auftrag an den `trading-entwickler` (offen, Zeitmaschine):**
1. In `zm_walkforward.einstellen` den `anteil` je Einstellfenster aus `HalalHistorie` ∩ Universum am Tag berechnen (Handelstage `ist_handelstag`, `einstell_von` bis `einstell_bis`). An `bewerte_einstellung` `min_trades_einstellen(haltedauer, anteil)` statt `MIN_TRADES_EINSTELLFENSTER[haltedauer]` übergeben. Bei `None` gibt es keine gültige Einstellung (Bargeld, Z4).
2. `anteil` und Mindestzahl je Fenster in die Ergebnisdatei schreiben.
3. Test: Mit der echten Halal-Datei ergibt F1 146/59 (bei vollständigem Universum nach Z7, sonst den Wert dokumentieren).

## 2. K8: Stop 2,4/3,6 nicht registrieren

Entscheidung: **nein**. Begründung:
- Feste Punkte 2,4/3,6 sind nur um den Wert 3,0 genau ±20 %. Die Einstellung wird aber je Fenster neu gewählt (2,5, 3 oder 3,5). Ein genaues ±20 % bräuchte je Fenster die Punkte ×0,8 und ×1,2 des gewählten Werts. Das wäre ein Empfindlichkeitslauf, keine Variante. Zwei registrierte Punkte liefern die genaue Prüfung also gar nicht.
- Der Abstand ist klein. Die Nachbarn liegen bei ±16,7 % um 3,0, bei +20 % um 2,5 und bei −14,3 % um 3,5. RSI (±50 %) und ORB-Spanne (67/100 %) sind schon härter als ±20 %.
- Jede zusätzliche B-Auswertung erhöht N für die abgezinste Sharpe (1.12) und verbraucht Plätze (S01 bis S05 haben alle den Stop).
- Für die Beurteilung von 1.11 durch den risiko-manager: Wird an einem Rand gewählt (2,5 oder 3,5), ist die Prüfung dort einseitig. Bei Gleichstand bevorzugt die Auswahl die Rastermitte.

## 3. Befund `arten(tag)` ohne Uhrzeit

**Bewertung:**
- **Daytrading:** Vorher kein Look-Ahead, aber zu wenig Wissen. Ab 10:00 am 2020-03-03 war die Fed-Aktion bekannt, die Strategie sah sie nicht. Nicht so gewollt: Die Regel lautet „ab Bekanntsein halbes Risiko“. Auf Trades wirkt das nicht, denn das Risiko-Modul sperrt Käufe ab 10:00 bis 15:00, und die Strategie gibt nur bis 11:30 Signale.
- **Swing (zusätzlich gefunden):** Die Entscheidung fällt nach Schluss von D. Gefragt wurde aber `arten(D+1)` zum Beginn von D+1. Unangekündigte Termine ohne Uhrzeit (2019-10-04, 2020-03-19, 03-23, 03-31, 08-27) gelten ab 00:00 des Termintags. Die Strategie sah sie also schon am Vorabend und pausierte Käufe. Das ist **Look-Ahead im Prinzip** und widerspricht Z3 („nie am Vortag“). Verdeckt wurde er nur dadurch, dass das Risiko-Modul denselben Kauf um 9:32 am Termintag ohnehin sperrt. Die Trades sollten gleich bleiben, nur die Begründung im Journal ändert sich (abgelehnte Order statt Pause).

**Änderung (Strategie-Code, M26 eingehalten, kein Schutzmodul importiert):**
- `strategie_nachrichten.py`: Daytrading fragt `arten(tag, Uhrzeit des Aufrufs)`. Swing fragt mit `signal_tag` `arten_vortag(D)`, also nur Termine von D+1, die am Ende von D bekannt waren. Eine Prüfung stellt sicher, dass der Ausführungstag zum Signaltag passt.
- `strategie_daytrading.py` und `strategie_swing.py` übergeben Uhrzeit bzw. Signaltag. Der Test-Kalender in `test_strategie_t1.py` hat jetzt beide Methoden.
- Tests in `test_festlegungen_vor_b.py`: Am 2020-03-03 um 9:45 ist die Lage normal, ab 10:00 vorsichtig (0,5). Die Strategie übergibt die Uhrzeit. Am Fr 2020-03-20 ist die Fed-Aktion vom Mo 03-23 unbekannt. Eine angekündigte Sitzung am Folgetag pausiert weiter.
- **Fingerabdruck:** unverändert, denn er hängt an Parametern, Raster, Zielmaß und Auswahl, nicht am Code der Nachrichten. Keine Variante ist ausgewertet. Die Regel-Absicht („nur Bekanntes“) war schon registriert, die Änderung setzt sie richtig um. Deshalb gibt es keine neue Variante. Sie ist im Register unter `festlegungen_vor_b` vermerkt, der Code-Stand steht ohnehin im B-Eintrag (Z6). Der risiko-manager soll das bestätigen.
- Rest-Ungenauigkeit: `arten_vortag` rechnet mit 23:59 statt mit dem Entscheidungszeitpunkt (≥ 16:00). Im Kalender liegt keine Bekanntgabe in diesem Zeitraum an einem Handelstag (2020-03-15 17:00 ist ein Sonntag).

## Für den risiko-manager zu prüfen
- Z8-Regel und Werte (Abschnitt 1), auch dass sie nicht lockerer ist als die Rate eines vollen Fensters.
- Ob die Nachrichten-Änderung ohne neue Variante zulässig ist (Abschnitt 3).
- 1.11 mit der Raster-Näherung, einseitig an Rasterrändern (Abschnitt 2).
- Nach dem Einbau durch den trading-entwickler: `anteil` je Fenster in der Ergebnisdatei.
