# Prüfung Ranglisten-Konzept S06/S07 (risiko-manager, 2026-12-17)

## Urteil: NICHT ZULASSEN

S06 und S07 werden in dieser Fassung nicht registriert. Abbruchregel 1b ist nach Wortlaut gerissen, Regel 3 ist nicht belegt und wahrscheinlich gerissen. Das Konzept sagt selbst: „Besteht sie (Stufe 0) nicht, nichts registrieren.“ Es wurde kein Versuch verbraucht (Swing bleibt 5 von 20), der Tresor bleibt zu.

## Für Harun in einfachen Worten

Die Idee, zweimal im Monat die besten erlaubten Aktien zu halten, besteht schon die Vorprüfung nicht sauber. Am ersten Termin gab es nur 7 statt mindestens 25 Aktien. Lässt man diesen Termin weg, kommen zu wenige Käufe zusammen. Außerdem hätte der Bot wahrscheinlich zu wenig Geld in Aktien, weil die Schutzregeln ihn nach Verlusten bremsen. Das größere Problem: Mit deinen Schutzregeln (höchstens 15 % Rückgang) und dem Ziel „2 Punkte besser als der ETF“ hat nach meiner Schätzung keine Strategie dieser Art eine realistische Chance, denn der ETF selbst ist zwischendurch um 32 % gefallen. Ich rate davon ab, die Schutzregeln dafür zu lockern, denn dann könntest du deutlich mehr Geld verlieren, ohne dass ein Vorteil belegt ist. Den großen Daten-Download sparen wir uns vorerst. Du musst entscheiden, ob Trading als reines Lernprojekt bis zur Frist am 14.03.2027 weiterläuft oder ob die Zeit besser in andere Bereiche geht.

## Antworten auf die 10 Fragen

### 1. Regel 1b (Minimum < 25): gerissen
- Wortlaut: „Minimum < 25“, im Konzept Abschnitt 2 noch klarer „unter 25 **an einem Termin**“. Gemessen: 7 am 2018-07-24, danach 43, 60, 70.
- Der Datenbeginn 2018-07-19 war beim Schreiben bekannt (Konzept Abschnitt 6) und wurde nicht ausgenommen. Eine Ausnahme nach Ansicht der Zahl wäre eine **nachträgliche Lockerung**. Sachlich ist der Anlauf nachvollziehbar, deshalb ginge eine neue Konzeptfassung mit fester Anlaufregel, aber keine Umdeutung.
- **Die mildere Lesart rettet nichts.** Eigene Zählung mit `zaehle_variante_a` ohne diesen Termin (Start 2018-08-01): 56 / 53 / 52 Trades für k = 2,5 / 3,0 / 3,5. Nötig sind 57 (Anteil neu gerechnet) bzw. 59 (Anteil wie im Register). Dann schafft **kein k** die Mindestzahl, also reißt Regel 2.

### 2. Regel 3 (Quote < 60 %): unentschieden, wahrscheinlich nicht bestanden
- Die Obergrenze ist nicht der Messwert. Das Konzept definiert die Quote **nach** Halbierungsphasen (Abschnitt 3) und verlangt den Zähler „Tage in Halbierung“ (8.6). Er fehlt, Stufe 0 ist also unvollständig.
- Linear gerechnet bleibt die Quote nur über 60 %, wenn die Halbierung höchstens **29 % der Tage** (k = 2,5) bzw. **11 %** (k = 3,0) gilt. k = 3,5 scheitert immer.
- Modell ohne Marktdaten (Normalverteilung, Schwankung 12 bis 18 %, Sharpe 0,5 bis 1,5): Das gelingt bei k = 2,5 in 4 bis 50 %, bei k = 3,0 in 1 bis 34 % der Fälle. Im Fenster liegt zudem der Kursrutsch Ende 2018.
- Nötig wäre ein Zähllauf auf Abschnitt A mit internem Kontostand, der nur Quote und Halbierungstage ausgibt. Er lohnt nur, wenn ein neues Konzept kommt.

### 3. Trades und Bargeld-Fenster
- 62 / 59 / 58 bei nötigen 59 heißt: keine Reserve. Ein um zwei Wochen verschobener Start kippt es (Punkt 1).
- 36 Monate: Mittel 106 bis 124 je nach k und Start, Streuung rund ±12 [eigene Rechnung, Wechsel je Termin 1,3 bis 1,4 Standardabweichung]. Chance auf ≥ 120: k = 2,5 etwa 35 bis 65 %, k = 3,0 etwa 15 bis 45 %, k = 3,5 etwa 12 bis 38 %.
- Dazu muss jedes Einstellfenster unter 15 % Rückgang bleiben (Modell: 57 bis 83 % bei 15 bis 18 % Schwankung und Sharpe 0,75 bis 1,0). Ab F2 enthält jedes den Crash 2020 oder das Jahr 2022.
- **[Schätzung]** 5 bis 8 von 10 Fenstern werden Bargeld. Mehr als 2 (eigene Abbruchregel Stufe 3): rund 90 %. Schon **ein** Bargeld-Fenster verletzt 1.4 (≥ 15 Trades in jedem Fenster).

### 4. Neu genug gegenüber S05 und S02? Ja, knapp
Vergleich untereinander, fester Kalender, Ertragskraft und niedrige Schwankung sind eine eigene Hypothese, keine Feinjustierung. Zwei von drei Merkmalen sind neu. Aber: 62 bis 71 % der Ausstiege sind Stops, nur 19 bis 26 % Rangwechsel. In der Praxis ähnelt sie damit einer Momentum-Strategie mit Stop. Sie zählt voll als Versuch und darf nie als unabhängige Bestätigung von S05 gelten. S07 ist ein Ableger von S06 und braucht einen eigenen Platz.

### 5. Stop-Anheben und Dividenden
- **Stop-Anheben: zulässig.** Es senkt nur Risiko. Auflagen: nie senken, nur Daten bis Schluss K−1, wirksam ab K, über das Risiko-Modul, Journal-Eintrag, Test.
- **Dividenden fehlen dem Bot, bestätigt.** `engine.py`, `simulator.py` und `zm_lauf.py` buchen nur Splits. SPUS kommt aus `tag_gesamt` (`adjustment=all`), also mit Dividenden. Deren Anteil bei SPUS: 1,09 % pro Jahr (Faktorvergleich bereinigt gegen roh).
- **Gutschrift: zulässig und sachlich richtig.** Auflagen: nur wenn am Tag vor dem Ex-Tag gehalten, Geld erst am Zahltag, nie als Signal, für alle künftigen Varianten gleich, zusätzlich ein Ausweis mit Quellensteuer. Die Reinigung von Dividenden ist in `halal/STANDARD.md` offen: **Frage für Harun**.
- **S01 bis S05: Das Urteil bleibt.** Aus Haltedauer und Einstandswert der gespeicherten Trades, bei 1 bis 2 % Dividendenrendite:

| | mittlere Quote | fehlende Dividende pro Jahr | Abstand zu SPUS + 2 |
|---|---|---|---|
| S01 | 20 % | 0,2 bis 0,4 Punkte | 23,4 |
| S03 | 20 % | 0,2 bis 0,4 | 18,1 |
| S04 | 16 % | 0,2 bis 0,3 | 22,2 |
| S05 | 24 % | 0,2 bis 0,5 | **12,1** |

S02 war durchgehend Bargeld (0). D01 bis D03 halten nichts über Nacht (0). Ein neuer Lauf ist nicht nötig.

### 6. Rechnung zu 1.12 und Erreichbarkeit: beides bestätigt
- **1.12 mit N = 7:** (1,387 + 1,282) ÷ √1257 × √252 = **1,19 × Schwankung der Differenz**. Bei 10 % sind das **11,9 Punkte pro Jahr**. Mit der milderen Versuchsvarianz aus S01 bis S05 wären es etwa 8,6. Selbst beim allerersten Versuch (N = 1) wären es 5,7.
- **1.1 und 1.6 zusammen:** Für 19,5 % pro Jahr mit höchstens 15 % Rückgang über 5 Jahre (eigene Simulation, 1.000 Läufe je Fall):

| Sharpe | Chance bei SPUS + 2 | Chance bei SPUS + 12 (wegen 1.12) |
|---|---|---|
| 0,87 (SPUS) | 0 % | – |
| 1,35 | 40 bis 46 % | – |
| 1,55 | 73 bis 75 % | 23 bis 24 % |
| 2,0 | 96 bis 98 % | 74 bis 80 % |

**Klare Aussage: Unter den bestätigten Limits kann eine Long-only-Swing-Strategie T1 realistisch nicht bestehen** [Schätzung: unter 1 %]. Nötig wäre etwa die doppelte Sharpe von SPUS. SPUS selbst fiele mit 32 % Rückgang durch 1.6.

Ursachen nach Gewicht: (a) 1.12 bei nur 5 Jahren Daten und wachsendem N, (b) absolute 15-%-Grenze gegen einen ETF mit 32 % Rückgang, (c) 1 % Risiko je Trade, höchstens 5 × 20 % und Halbierung ab 7,5 %, dadurch viel Bargeld ohne Ertrag, (d) Mindest-Trades (1.4, Z8) erzwingen enge Stops und Kosten, (e) strenge Halal-Daten: MSFT, META und fast immer PG sind 2020 bis 2024 „unbekannt“, stecken aber als große Werte im Vergleichsmarkt.

**Worüber Harun entscheiden könnte** (ich ändere nichts, nur für künftige Tests):

| Hebel | Risiko |
|---|---|
| Rückgang relativ zu SPUS statt fest 15 % | reale Verluste um 30 % möglich |
| Halbierung oder 1-%-Regel lockern | mehr Ertrag nur, wenn es einen Vorteil gibt. Sonst schnellere Verluste |
| 8 bis 10 Positionen | weniger Einzelaktien-Risiko, aber mehr Gebühren und mehr unbezahlbare Aktien. Löst (a) und (b) nicht |
| 1.12 senken (z. B. 80 %) | nötiger Vorsprung sinkt nur auf etwa 10 Punkte, dafür geht eher Glück in den Echtbetrieb |
| „Weniger Risiko“ statt „mehr Rendite“ als Ziel | gibt die Pflicht „besser als der ETF“ auf |
| Zinsertrag aus den Berichten auslesen | keine Lockerung, mehr erlaubte Aktien, behebt aber nur (e) |

**Meine Empfehlung: keine Lockerung.** Sie käme nach Ansicht schlechter Ergebnisse und ersetzt keinen Vorteil.

### 7. Schwellen für „ML klar besser“: in Ordnung, drei Ergänzungen
Alle vier Punkte sind streng genug und vorab festgelegt. Ergänzen: (a) Beidseitige Bargeld-Fenster zählen nicht als Sieg von B. (b) „B besser als A“ ersetzt kein T1-Kriterium und öffnet keinen Tresor. (c) Festschreiben, dass Ränge beim Training über alle Mitglieder, beim Handeln aber nur über erlaubte Aktien gebildet werden, oder das angleichen.

### 8. Test-Änderungen (Commit 08cbc27): keine Schutzregel schwächer
- `zm_register.py` ist in diesem Commit unverändert. Die Regeln (ein B-Lauf, Tresor einmal, Höchstzahl 20) werden weiter geprüft, nur auf einer zurückgesetzten Kopie. Volle Suite selbst ausgeführt: **542 passed**. Register-Prüfsumme unverändert `eb01d79b…`.
- **Kleiner Verlust:** In `test_z8_…` behauptet der Kommentar, das Datum vor den Ergebnissen werde „über den Fingerabdruck“ geprüft. Das stimmt nicht. Auflage: Datum der Festlegung gegen `ausgewertet_b` testen.
- **1.11:** Randfenster übernehmen jetzt das Hauptergebnis, das zieht Nachbarn zum Hauptlauf hin. Auflage: zusätzlich die Zahl nur über Fenster mit echtem Nachbarn ausweisen. Für k = 2,5 / 3,0 / 3,5 liegen alle Schritte innerhalb ±20 %.

### 9. Stichproben
| Prüfung | Ergebnis |
|---|---|
| 10 Mitgliedschaften (TSLA, AMD, MRNA, TWTR, ATVI, SIVB, XLNX, ABMD, CELG, PLTR) | 10 von 10 Daten plausibel. Abgleich gegen mein Wissen und das Ende der Kursreihen, keine zweite amtliche Quelle |
| CIK derselben 10 | Firmenname passt überall |
| 5 Q-Werte (AAPL 2019, NVDA 2022, ADBE 2021, LLY 2020, MRK 2019) | 5 von 5 stimmen mit EDGAR-Rohdaten überein |
| **Suche nach Ausreißern bei Q** | **Mangel.** GIS 2021 bis 2024 negativ (−0,30 bis −0,37, richtig etwa +0,2), weil `Revenues` dort nur ein Teilbetrag ist. HAL 2018 (0,66) und TMO 2018 (0,21) nutzen wahrscheinlich nur Teilkosten (nicht gegen den Bericht geprüft). 25 Zeilen bei 12 Aktien haben widersprüchliche Umsatz- oder Kostenangaben, nicht alle davon sind falsch |
| Stufe-0-Ergebnis | Alle Feldnamen durchgesehen: keine Rendite, kein Gewinn, kein Rückgang. Prüfsummen vorher/nachher gleich |

### 10. Minutendaten: jetzt nicht laden
Ohne zugelassene Variante gibt es keine Verwendung. Erst nach Haruns Entscheidung **und** bestandener neuer Stufe 0. Tagesausführung wäre ein neues Füllmodell und müsste eigens geprüft werden.

## Was vor einer neuen Vorlage nötig wäre
1. Haruns Entscheidung, ob Swing trotz Punkt 6 weiterläuft.
2. Neue Konzeptfassung mit Anlaufregel, vorab festgelegt. Ergebnisse dürfen dafür nicht angesehen werden.
3. Stufe 0 neu und vollständig, mit Quote nach Halbierung. k, Termine und Puffer nicht so lange verändern, bis die Zählung passt.
4. Q-Fehler beheben (Teilumsatz, Teilkosten: bei Widerspruch „fehlt“). Dividenden und Stop-Anheben mit Tests.
5. Register `abschnitt_a_ansichten` nachtragen: meine F1-Diagnose vom 16.12. (fehlt noch), die Stufe-0-Zählung und meine Zählung mit verschobenen Startdaten (2018-08-01, 08-15, 09-01; nur Trades und Quote).

**Formal:** Das Abbruchkriterium für Swing ist nicht erreicht (5 von 20, Frist 2027-03-14). Meine Einschätzung in Punkt 6 heißt aber: Weitere Varianten unter denselben Limits bringen Erkenntnisse, voraussichtlich keine Zulassung.

Grenzen dieser Prüfung: kein B-Lauf, kein Tresor, keine Strategie-Renditen 2020 bis 2026. Code, Daten, Register und KRITERIEN unverändert, nichts committet. Modellrechnungen in 2, 3 und 6 sind vereinfacht und keine Messung. Rechenskripte nur im temporären Ordner.
