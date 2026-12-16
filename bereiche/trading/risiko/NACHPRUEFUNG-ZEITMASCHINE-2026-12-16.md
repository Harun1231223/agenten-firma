# Nachprüfung Zeitmaschine vor Abschnitt B (risiko-manager, 2026-12-16)

Grundlage: `PRUEFUNG-ZEITMASCHINE-2026-12-16.md` (Mängel Z1–Z8), geprüft wurde nur, was sich seitdem geändert hat (Commits 4309fc6 bis 4b18765): `bot/MAENGEL-BEHOBEN-Z-2026-12-16.md`, `bot/HALAL-HISTORIE-BERICHT.md`, `FESTLEGUNGEN-VOR-B-2026-12-16.md`, `bot/VOR-B-BEREIT-2026-12-16.md`, Diffs von `edgar.py`, `halal.py`, `risiko.py`, `strategie_nachrichten.py`, `strategie_swing.py`, `strategie_daytrading.py`, `zm_walkforward.py`, `zm_register.py`, `zeitmaschine_lauf.py`, die Halal-Dateien und den Terminkalender.

Ich habe keinen Code und keine Strategie angefasst und keinen Lauf gestartet. Eine Rendite oder Kennzahl aus A oder B habe ich nicht angesehen. Ins Register kam nur der Eintrag aus Abschnitt 6.

## 0. Urteil

**Abschnitt B ist freigegeben für S01, S02, S03, S04, S05, D01, D02 und D03, je ein Lauf. Die Freigabe wird erst wirksam, wenn Z9 behoben und nachgewiesen ist (Abschnitt 4).**

Z1 bis Z8 sind behoben, und das habe ich selbst nachgerechnet. Ein Rest ist geblieben: Oracle meldet seine Anleihen unter einem Tag, den der Code nicht kennt. Dadurch gelten die Oracle-Jahresberichte 2019 bis 2022 als „erlaubt“, obwohl die echte Schuldenquote bei 30 bis 47 % liegt. Drei dieser Zeiträume (je etwa 58 Handelstage) liegen in den Testfenstern von B. Die Korrektur macht den Filter nur strenger und lässt sich maschinell nachweisen. Deshalb gebe ich unter dieser Bedingung frei und verlange keine weitere Prüfung durch mich.

## 1. Was ich selbst gemacht habe

| Prüfung | Ergebnis |
|---|---|
| Testsuite `pytest_lauf.py -q` | **463 passed** (171 s) |
| Z1: alle **1.515 erlaubten Einreichungen** in `halal-historie.json` gegen andere Schulden-Tags in den Rohdaten (`DebtLongtermAndShorttermCombinedAmount`, `DebtInstrumentCarryingAmount`, `LongTermNotesPayable`, `UnsecuredLongTermDebt`, Wandelanleihen u. a.) | **4 falsch erlaubt, alle ORCL** (Z9). Sonst 0 |
| Z1: Einreichungen ohne jede Langfrist-Schuld-Angabe (auch keine frühere): nach meiner Zählung 1.456 (der Entwickler zählt anders und kommt auf 315) | 1.435 unbekannt, 1 nicht erlaubt, **16 erlaubt (ADI 11, ORCL 5)**. ADI: Schuld unter `UnsecuredLongTermDebt`, echte Quote 9 bis 25 %, Status richtig, Wert falsch. ORCL: Status falsch |
| Z1: kurzfristige Schulden als Maximum (`ShortTermBorrowings` gegen `CommercialPaper`), wäre die Summe strenger? | 0 Statuswechsel |
| Z1: Zinsanlagen (Kasse + größtes Wertpapier-Tag) | kein falsch erlaubter Fall (PFE war ein Fehlalarm meiner eigenen Heuristik, die überlappende Tags doppelt zählte; der Code rechnet richtig mit 29,7 Mrd.) |
| Z1: alte gegen neue Halal-Datei, je Einreichung | 132 „nicht erlaubt (Zinsschulden)“ → erlaubt, fast alle mit genau halbierter Schuld (Doppelzählung entfernt). Stichproben INTC, MCHP, ON, LRCX, KLAC, AVGO, QCOM, BKNG, EBAY, NXPI passen zu den Rohdaten. 171 unbekannt → erlaubt (neue Tags). 107 erlaubt → nicht erlaubt/unbekannt (strenger) |
| Z2 auf der echten Datei: 5.555 Einreichungen an Handelstagen 2017–2024, Status am Einreichungstag um 10:00 Uhr | **0 Übergänge zu „erlaubt“ am Einreichungstag** (vorher 138). `naechster_handelstag` ist streng später |
| Z3 auf dem echten Kalender | 2020-03-02: keine Halbierung am Vortag. 2020-03-03 um 9:59 kein Termin, ab 10:00 FOMC. Kein unangekündigter Termin wirkt am Vortag (03-18, 03-20, 03-30, 08-26). Angekündigte Sitzung 2020-01-29 halbiert weiter am Vortag |
| Prüfsummen | Kalender `cb72df39…` und Halal `d213c275…` stimmen mit `VOR-B-BEREIT` überein. Die Halal-Prüfsumme ändert sich durch Z9 |

### Z1-Stichprobe von Hand (10 Einreichungen, Rohdaten `edgar\roh`)

| Einreichung | Rohdaten (Mrd. $) | Code | Befund |
|---|---|---|---|
| **ORCL 10-K 2020-06-22** | `LongTermNotesPayable` 69,226 + `NotesPayableCurrent` 2,371; `DebtLongtermAndShorttermCombinedAmount` 71,597 | **2,371** (nur `DebtCurrent`) | **Falsch erlaubt.** 71,6 / 166,9 = 42,9 %. Ebenso 2019-06-21 (30,3 %), 2021-06-21 (46,5 %), 2022-06-21 (42,2 %) |
| ADI 10-Q 2020-02-19 (ohne Langfrist-Tag) | `UnsecuredLongTermDebt` 4,745 + `DebtCurrent` 0,748 | 0,748 | Wert falsch, Status richtig (5,49 / 34,9 = 15,7 %) |
| ABBV 10-Q 2021-08-02 | 74,237 + 7,884 + 0,017 | 82,138, nicht erlaubt | richtig |
| XOM 10-K 2023-02-22 | 40,559 + 0,181 + (`DebtCurrent` 0,634 − 0,181) | 41,193 | richtig (mein „≈ 41,4“ von heute Morgen zählte 0,181 doppelt) |
| NVDA 10-Q 2021-08-20 | `LongTermDebt` 11,943 (= 10,943 + 1,0), `DebtCurrent` 1,0 | 11,943 | richtig, keine Doppelzählung |
| TSLA 10-Q 2020-07-28 | `LongTermDebt` 9,247 + `DebtCurrent` 3,317 | 12,564 | richtig (18,9 %) |
| TMO 10-Q 2022-08-05 | `LongTermDebt` 30,06, `DebtCurrent` 1,01 | 31,07 | leicht doppelt (strenger), 17 % |
| PANW 10-Q 2023-05-24 | `LongTermDebt` = `ConvertibleDebtCurrent` 3,682 | 3,682 | richtig, Wandelanleihe nicht doppelt |
| ECL 10-Q 2024-05-02 | 7,529 + 0,002 + (0,011 − 0,002) | 7,540 | richtig |
| WMT 10-K 2024-03-15 | `LongTermDebt` 39,579 + `ShortTermBorrowings` 0,878 | 40,457 | richtig (ohne Leasing, siehe K10) |

8 von 10 richtig. ADI hat einen falschen Wert, aber den richtigen Status. ORCL hat einen falschen Status (Z9).

**Neue Halal-Statistik (21,8 % erlaubte Tage, im Mittel 38 bis 44 Aktien gleichzeitig): plausibel.** Dass es mehr erlaubte Tage sind als vorher, hat zwei Ursachen: Die entfernte Doppelzählung (die Schuld halbiert sich genau) und neue Tags, die vorhandene Werte finden. Beides habe ich an den Rohdaten bestätigt. Nach Z9 fallen etwa 170 Wertpapier-Tage weg (0,3 %).

## 2. Z2 bis Z6 und die Änderung des quant

| Nr. | Status | Befund |
|---|---|---|
| Z2 | **erfüllt** | Die Einreichung gilt ab dem nächsten Handelstag, die 120-Tage-Frist zählt weiter ab der Einreichung (strenger). Auf der echten Datei geprüft (Abschnitt 1) |
| Z3 | **erfüllt** | Das Feld `bekanntgabe` wird beim Laden geprüft (Bekanntgabe nach dem Termin oder ohne passenden Termin ergibt `KalenderFehler`). `arten(tag, ab)` und `arten_vortag(tag)` sind richtig, das Risiko-Modul prüft S8 mit der Uhrzeit der Order. Vier Termine ohne Uhrzeit (2020-03-19, 03-23, 03-31, 08-27) wurden vor Börsenbeginn bekannt gegeben, deshalb ist „ab 0:00 Uhr“ hier eine gute Näherung. Hinweis K11 |
| Z4 | **erfüllt** | Ein Fenster ohne Einstellung zählt als Bargeld an den SPUS-Tagen des Testfensters. Es geht in die Kette, den Stresstest, Monte-Carlo und die DSR ein. `je_fenster` enthält `vorsprung_gesamt_pp` und `bargeld: true`. Ein Bargeld-Fenster hat 0 Trades und fällt damit immer durch 1.4 (≥ 40/15 je Fenster). Ein Bargeld-Fenster kann also nie zu einem Bestehen führen, auch nicht in einem fallenden Halbjahr |
| Z5 | **erfüllt** | `rohreihen` enthält Tagesrenditen (Bot, Stress, SPUS, Slippage), Fenster-Nr. und die vollständige Trade-Liste mit Symbol und Zeiten. Das reicht für die DSR mit dem endgültigen N, die Survivorship-Rechnung und die Halal-Stichprobe ohne zweiten Lauf. Kleiner Hinweis: `fenster_nr` wird aus den SPUS-Tagen gebildet, `tage` bei Handelsfenstern aus der Bot-Kurve. Die Längen müssen gleich sein (Abschnitt 5, Punkt 6) |
| Z6 | **erfüllt** | Eine Wiederholung bricht vor dem Rechnen ab, wenn es keinen Eintrag „Wiederholung + Grund“ gibt. Der B-Eintrag verlangt `lauf_einstellungen`, ein erstes Ergebnis wird nie überschrieben, Ergebnisdateien auch nicht (`-lauf2`). **Lücke:** Stürzt der Lauf zwischen dem Schreiben der Ergebnisdatei und `b_eintragen` ab, steht B nicht im Register. Ein neuer Start gälte dann nicht als Wiederholung. Und `arbeitsstand_sauber: false` hält den Lauf nicht an. Beides regelt die Anweisung (Abschnitt 5, Punkte 2 und 7), eine Code-Änderung ist dafür nicht nötig |
| Z7 | **erfüllt** | 191 Symbole mit Minutendaten, SPY als Referenz, SPUS als Tagesreihe. Die Liste steht über `symbole_sha256` im B-Eintrag |
| quant: Terminabfrage | **zulässig ohne neue Variante** | Swing: `arten_vortag(Signaltag)` beseitigt einen echten Look-Ahead im Prinzip (unangekündigte Termine wirkten schon am Vorabend). Daytrading fragt mit der Uhrzeit. Beides setzt nur die schon registrierte Absicht „nur Bekanntes“ um und ändert keine Parameter, kein Raster und kein Zielmaß. Es gibt noch kein B-Ergebnis, also kann die Änderung nicht vom Ergebnis beeinflusst sein. Der Code-Stand steht ohnehin im B-Eintrag. Nur so ist der Backtest überhaupt zulässig (KRITERIEN Abschnitt 3) |

## 3. Z8: Einstell-Mindestzahl anteilig

**Bestätigt. Die Regel ist nie lockerer als die Rate eines vollen Fensters, und die Aussagekraft von B bleibt.**
- Die Rate je Handelstag mit Daten bleibt gleich (300/120 auf 36 Monate). Aufgerundet wird sie eher strenger. Anlauftage mit nur wenigen erlaubten Aktien zählen voll, auch das ist strenger.
- Die Regel betrifft nur die Auswahl der Einstellung im Einstellfenster, also In-Sample. Was über Bestehen entscheidet (1.1 bis 1.14 auf den Testfenstern, besonders 1.4), ist unverändert. Eine Auswahl auf weniger Trades ist verrauschter. Das verschlechtert das Ergebnis außerhalb der Stichprobe eher, als dass es es schönt. Ein falscher Freispruch wird dadurch nicht wahrscheinlicher.
- Sie wurde vor jedem B-Ergebnis festgelegt, gilt für alle Varianten und Fenster gleich und steht im Register. Der Trockenlauf trifft die Erwartung des quant in allen 10 Fenstern genau (F1 0,484 bis F4 0,983, kein Fenster unter 0,25).
- **Hinweis zum Anteil (Kursdaten am Tag werden nicht geprüft):** Dadurch fällt der Anteil höchstens zu hoch aus. Die Mindestzahl steigt, und es gibt eher keine gültige Einstellung, also Bargeld. Bargeld besteht 1.4 nie (Abschnitt 2, Z4). Der Fehler wirkt also nur strenger. Er wird nicht vor B behoben, steht aber im Bericht.
- K8 (keine Zusatzpunkte Stop 2,4/3,6) nehme ich an. Wird eine Einstellung am Rasterrand gewählt, bewerte ich 1.11 dort nur einseitig und schreibe das ins Gutachten.

## 4. Z9: Bedingung für die Freigabe (Muss vor dem ersten B-Lauf)

| | |
|---|---|
| **Mangel** | ORCL 10-K 2019-06-21, 2020-06-22, 2021-06-21 und 2022-06-21 gelten als erlaubt mit 2,4 bis 8,3 Mrd. Schuld. Echt sind es 56 bis 84 Mrd. (`LongTermNotesPayable` + `NotesPayableCurrent`, Gesamt-Tag `DebtLongtermAndShorttermCombinedAmount`), eine Quote von 30 bis 47 %. Dieselbe Lücke betrifft ADI (`UnsecuredLongTermDebt`), dort ohne Wirkung auf den Status |
| **Was der trading-entwickler ändert** | In `_schulden_wert`: Die Schuld ist das **Maximum** aus dem bisherigen Wert und diesen Kandidaten: `DebtLongtermAndShorttermCombinedAmount`, `DebtAndCapitalLeaseObligations`, `DebtInstrumentCarryingAmount`, `LongTermNotesPayable` + `NotesPayableCurrent`, `UnsecuredLongTermDebt` + `UnsecuredDebtCurrent`. Nur Maximum, nie zusätzlich addieren. Jedes dieser Tags zählt als Langfrist-Angabe (für die Regel „früher vorhanden, jetzt fehlt = unbekannt“). Danach `zeitmaschine_halal.py bauen`, die alte Datei als `halal-historie.vor-Z9.json` daneben legen |
| **Nachweis (automatisch, Test im Repo)** | (a) ORCL 2020-06-22: Schuld ≥ 71,5 Mrd., Status nicht erlaubt. Ebenso ORCL 2019-06-21, 2021-06-21 und 2022-06-21 nicht erlaubt. (b) ADI 2020-02-19: Schuld ≈ 5,49 Mrd., erlaubt. (c) **Vergleich der neuen Datei mit `d213c275…` je Einreichung: 0 Einreichungen werden lockerer** (keine wechselt von nicht erlaubt oder unbekannt zu erlaubt). Wechsel zu strenger werden gezählt und berichtet. (d) Die ganze Suite ist grün. (e) Neue `halal_sha256` und neue Z8-Anteile aus `vor_b_trockenlauf.py` in `VOR-B-BEREIT` nachtragen, dann committen |
| **Warum ohne erneute Prüfung durch mich** | Die Änderung kann die Schuld nur erhöhen. Punkt (c) schließt jede Lockerung maschinell aus. Ändern sich die Z8-Anteile, wird das zur Laufzeit neu gerechnet. Das verändert die Regel nicht |

## 5. Anweisung an den trading-entwickler für Abschnitt B

1. **Vorher:** Z9 umsetzen und nachweisen (Abschnitt 4). Danach muss alles committet sein. `git status --porcelain -- bereiche/trading/bot` ist leer.
2. **Start nur mit `arbeitsstand_sauber: true`.** Ist der Wert im B-Eintrag `false`, ist der Lauf ungültig. Er zählt trotzdem als ausgewertet, und das ist zu melden.
3. **Halal-Datei:** ausschließlich `D:\Firma\trading-daten\edgar\halal-historie.json` (streng, Stand nach Z9). Nie `halal-historie-zins-vortragen.json` (Haruns Entscheidung H1). Kalender `D:\Firma\trading-daten\terminkalender.json`.
4. **Prüfsummen im B-Eintrag (schreibt `zeitmaschine_lauf.py walkforward` selbst):** `kalender_sha256` = `cb72df3988821313de04ed483646df54b2b378fd32cdf8b9c37be4f7faf51893`, `symbole_sha256` = `ffed310e4540fc9c5315e10a489d54cdd78af526eea8301b272e79b9f4ca4ea5` (191 Symbole), `halal_sha256` = der neue Wert nach Z9. **In allen 8 Läufen müssen diese drei Werte gleich sein.** Weicht einer ab: anhalten und melden, nicht weiterrechnen.
5. **Reihenfolge, je ein Lauf:** S03, S01, S02, S04, S05, dann D01, D02, D03 (Swing zuerst, weil schneller, S03 als kürzester Lauf zur Kontrolle der Technik). **Es werden alle 8 gerechnet, auch wenn frühe Ergebnisse gut oder schlecht aussehen.** Keine neue Variante, keine Wiederholung und keine Änderung an Code, Halal-Datei, Kalender oder Symbolliste zwischen den Läufen. Geht etwas schief: anhalten und melden.
6. **Inhalt jeder Ergebnisdatei:** `gesamt`, `stress`, `fenster` (je Fenster `einstell` mit `anteil`, `min_trades`, `tage_mit_handelbarer_aktie`, `tage_gesamt`, dazu `bargeld`, `trades`, `vorsprung_gesamt_pp`, `notstopp`), `dsr`, `monte_carlo`, `benchmark_tage_ohne_kurs`, `zaehler`, `n_versuche`, `kriterien_rechnerisch`, `rohreihen` (inklusive Trade-Liste). Prüfen: `len(rohreihen.tage) == len(rohreihen.bot) == len(rohreihen.spus) == len(rohreihen.fenster_nr)`. Stimmen die Längen nicht, melden.
7. **Absturz:** Liegt eine Ergebnisdatei vor, ohne dass B im Register steht, gilt die Variante als ausgewertet. Der Entwickler meldet das, die rechte Hand trägt es nach, ein neuer Start nur mit `wiederholung_vormerken` und Grund. Stürzt der Lauf vor der Ergebnisdatei ab, darf er ohne Eintrag neu starten, die Ursache steht im Bericht.
8. **Bericht:** Er nennt je Variante nur den technischen Stand (fertig, Dauer, Prüfsummen, Zahl der Bargeld-Fenster, Speicher). Kennzahlen werden nicht bewertet und keine Rangfolge gebildet. Die Bewertung nach KRITERIEN 1.1 bis 1.14 mache ich in einem eigenen Gutachten, mit N = 5 (Swing) bzw. 3 (Daytrading) für die DSR.
9. Höchstens 3 Prozesse und den Speicher beobachten (8 GB).

## 6. Register-Eintrag

`zm_register.py` verlangt für `freigabe_b` keinen Eintrag des risiko-managers. Das Tor ist der Schalter `--bestaetigt-durch-risiko-manager` zusammen mit dieser Datei. Damit die Freigabe trotzdem im Register nachvollziehbar ist, habe ich dort nur einen Schlüssel `freigaben_risiko_manager` angelegt, mit Datum, Varianten, Bedingung Z9 und Verweis auf diese Datei. Den Code liest dieser Schlüssel nicht, alles andere im Register ist unverändert.

## 7. Kann später (vor dem T1-Urteil, nicht vor B)

| Nr. | Punkt |
|---|---|
| K1 bis K7, K9 | wie im Gutachten vom Vormittag. Zu K6: AAPL 2019-01-30 wäre mit langfristigen Zinspapieren nicht erlaubt (33,6 %). Das liegt im Einstellfenster, nicht in einem Testfenster. In B bleibt die Wirkung 0 |
| K10 | Leasingverbindlichkeiten (Finance Leases, z. B. WMT etwa 6 Mrd.) zählen nicht als Zinsschuld. Ob sie nach AAOIFI dazugehören, ist eine Standardfrage für Harun und wird später als Frage vorgelegt |
| K11 | Kalender 2020-08-27 (Jackson Hole) war vorher angekündigt. Als „unangekündigt“ geführt, fällt die Halbierung am Vortag weg. Das ist etwas lockerer und für den Crash ohne Bedeutung. Der `rechercheur` soll die Uhrzeiten und die Ankündigung der sechs Termine belegen. Der Sonntagstermin 2020-03-15 wirkt auf keinen Handelstag (wie vorher) |
| K12 | Den Anteil (Z8) künftig mit „Kursdaten am Tag vorhanden“ zählen. Wirkt heute nur strenger |

## 8. Kriterien-Status (Pflicht-Prüfungen T1, Technik)

| Prüfung | Status |
|---|---|
| Look-Ahead Kurse, Signale, Normierung, Kursbereinigung | **erfüllt** (unverändert) |
| Look-Ahead Halal-Zeitpunkt (Z2) | **erfüllt** |
| Look-Ahead Terminkalender (Z3, R4) | **erfüllt** |
| Halal historisch | **erfüllt nach Z9**, bis dahin nicht erfüllt (ORCL). Stichprobe 30 Trades nach B |
| Limits im Backtest inkl. Pause-Fenster | **erfüllt** |
| Survivorship | **nicht erfüllt** (K1). Ein Bestehen in B gilt nur vorläufig |
| B-Wiederholung gesperrt, Lauf-Einstellungen im Register (Z6) | **erfüllt** |
| 1.1 bis 1.14 | **ungeprüft** (kein B-Lauf) |
