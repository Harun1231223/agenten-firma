# Bewertung Abschnitt B (Walk-Forward 2020–2024), 8 Varianten (risiko-manager, 2026-12-16)

Grundlage: `KRITERIEN.md` Abschnitt 4 (bestätigt, Freigabe 20), `NACHPRUEFUNG-ZEITMASCHINE-2026-12-16.md`, `FESTLEGUNGEN-VOR-B-2026-12-16.md`, `D:\Firma\trading-daten\b-laeufe\` (STATUS, gesamt.log, 8 Einzel-Logs), die 8 Ergebnisdateien `D:\Firma\trading-daten\ergebnisse\B-*-2026-12-16.json`, `varianten-register.json` (Commit dbe9879). Ich habe keinen Strategie- oder Bot-Code geändert, keinen B-Lauf gestartet und den Tresor nicht berührt (`tresor_versuche` 0/0). Eigene Rechnungen: Nachrechnung aller Kennzahlen aus `rohreihen`, DSR mit endgültigem N, Halal-Abgleich aller Trades, und eine Diagnose des Einstellfensters F1 (2017-01 bis 2019-12, nur Abschnitt A, siehe 2.3).

## 0. Urteil

**T1 ist für keine der 8 Varianten erreicht. Die Pflicht 1.1 (SPUS + 2 Punkte pro Jahr nach Kosten) verfehlen alle, die beste (S05) um 12 Punkte pro Jahr (−10,1 statt +2), die übrigen um 18 bis 23 Punkte.**

**Empfehlung: Beenden** für alle 8 Varianten (kein Tresor, kein T2). **Empfehlung: Beenden** für die Haltedauer Daytrading. Für Swing ebenfalls **Empfehlung: Beenden**. Formal ist das Abbruchkriterium aus KRITERIEN Abschnitt 9 noch nicht erreicht (5 von 20 Swing- und 3 von 20 Daytrading-Varianten verbraucht, Frist 2027-03-14). Ob die restlichen Plätze genutzt werden, entscheidet Harun (Abschnitt 5). Lockerere Kriterien kommen dafür nicht in Frage.

## 1. Sind die Läufe vollständig? (Laufzeit 2 h 15 min statt ca. 13 h)

**Ja, die Hauptrechnung ist vollständig und die kurze Laufzeit ist plausibel. Zwei angekündigte Zusatzrechnungen fehlen aber (1.11 und 1.14).**

| Prüfung | Befund |
|---|---|
| Prüfsummen, Code | In allen 8 Register-Einträgen gleich: halal `4ee0fa4d…` (nach Z9, gegen die Datei nachgerechnet), kalender `cb72df39…` (nachgerechnet), symbole `ffed310e…` (191 Symbole), Commit `fb07fa44`, `arbeitsstand_sauber: true`. Rückgabewert 0 in allen 8 Läufen |
| Fenster | je Variante 10 Fenster, jedes mit Einstellung oder als Bargeld ausgewiesen, mit `einstell.anteil` und `min_trades` genau wie in Z8 festgelegt (F1 0,484 / 59 bzw. 146 … F5–F10 1,0 / 120 bzw. 300) |
| Tage | `rohreihen`: 1.258 Tage in allen Reihen (Bot, Stress, SPUS, Slippage, Fenster-Nr.). Das sind genau die US-Handelstage 2020–2024 (253 + 252 + 251 + 250 + 252). `benchmark_tage_ohne_kurs` = 0 |
| Trades | Trade-Liste in `rohreihen` = `gesamt.trades` (S01 492, S03 132, S04 413, S05 102). Summe je Fenster stimmt |
| Monte-Carlo | 10.000 Läufe, Seed 20261215, Horizont 252 Tage, Blöcke 20 Tage, in allen 8 Dateien |
| Nachrechnung | Rendite pro Jahr, Sharpe, Drawdown, Profit-Faktor, Vorsprung je Fenster und gesamt habe ich aus den Rohreihen nachgerechnet: alle Werte gleich den Dateiwerten |
| Warum so schnell | Die Schätzung (VOR-B-BEREIT Abschnitt 4) kam aus einem Rauchtest, in dem **alle 191 Aktien als erlaubt** galten. Mit der strengen Halal-Liste sind im Mittel nur 38 bis 44 Aktien gleichzeitig erlaubt, und vor 2018-07-19 gar keine. Gemessen in meiner F1-Diagnose: D01 drei Rasterpunkte über 754 Tage in 78 s (Rauchtest: 1,1 s je Tag und Punkt), S02 neun Punkte in 48 s. Hochgerechnet auf 10 Fenster passt das zu 11–21 min je Lauf. Die Simulation lief also wirklich über alle Tage (`tage_gehandelt` 754, `aufrufe_strategie` 29.688–41.029 Minutenaufrufe bei Daytrading) |
| **Fehlt: 1.11 und 1.14** | `walkforward()` ruft `nachbar_stabilitaet` und `kapital_staffel` nicht auf, obwohl VOR-B-BEREIT sie ankündigt. Gerechnet wurde nur mit 5.000 $. Am Urteil ändert das nichts (Abschnitt 4), es muss aber vor jedem künftigen B-Lauf behoben werden |
| **Fehlt: Tabelle je Rasterpunkt** | `einstellen` berechnet je Rasterpunkt Trades und Zielwert (`punkte`), die Ergebnisdatei speichert sie aber nicht. Deshalb lässt sich aus den Dateien nicht ablesen, **warum** ein Fenster Bargeld wurde (zu wenige Trades, Drawdown über 15 % oder Not-Stopp) |
| `n_versuche` in den Dateien | 1, 2, 3 … (laufende Zählung). Die DSR habe ich mit dem endgültigen N neu gerechnet (1.12) |

## 2. Was die Bargeld-Fenster bedeuten

### 2.1 Zählung

| Variante | Bargeld-Fenster | Fenster mit Einstellung, aber 0 Trades im Test |
|---|---|---|
| S01 | 0 | F6 |
| S02 | **10 von 10** | – |
| S03 | 1 (F4) | F2, F3 |
| S04 | 0 | – |
| S05 | 5 (F5, F7–F10) | – |
| D01, D02, D03 | **10 von 10** | – |

### 2.2 Folge für die Bewertbarkeit

Ein Bargeld-Fenster heißt: Im Einstellfenster davor war **kein einziger Rasterpunkt gültig**, also hatte jeder zu wenige Trades (Z8-Mindestzahl), mehr als 15 % Drawdown oder einen Not-Stopp. Nach der vorab festgelegten Methode handelt die Variante dann ein halbes Jahr nicht (Z4).

- **S02, D01, D02, D03 (10 von 10):** Diese vier Varianten haben in B **keinen einzigen Trade** gemacht. Ihr Ergebnis (−17,54 Punkte pro Jahr) ist genau „Bargeld gegen SPUS“. Über die Handelsregel selbst sagt B damit nichts. Gezeigt wird nur, dass die Regel in diesem Universum mit 5.000 $ **nach den eigenen Einstellregeln nie handelbar** war. Die Kriterien, die Trades brauchen (Sharpe in 1.3, 1.7, 1.10, ein sinnvoller Wert für 1.12), sind deshalb **nicht prüfbar**. Die Pflicht 1.1 ist trotzdem **nicht erfüllt**, denn sie misst, was der Bot tatsächlich verdient, und Bargeld verdient 0 %. Die vier Varianten zählen voll als ausgewertet (N), so wie es vor B festgelegt war.
- **Die Bargeld-Regel verschiebt das Urteil nicht.** Hätte man in diesen Fenstern trotzdem gehandelt, dann mit Einstellungen unter der Mindest-Rate. Die wären an 1.4 gescheitert. Die Regel nachträglich zu ändern, wäre eine neue Variante, ausgesucht nach dem Ergebnis.
- **Bargeld macht Fenster scheinbar gut.** Das einzige Fenster, in dem fast alle Varianten vor SPUS liegen, ist F5 (2022-01 bis 2022-06, SPUS −22,8 %). Dort lagen sie vorne, weil sie kaum oder gar nicht investiert waren, nicht wegen eines Vorteils der Regel.

### 2.3 Eigene Diagnose auf Abschnitt A (F1-Einstellfenster 2017-01 bis 2019-12)

F1 liegt vollständig in Abschnitt A (In-Sample, frei einsehbar, ohne Register-Freigabe). Für die anderen Fenster hätte ich B-Daten neu rechnen müssen, das habe ich nicht getan. Skript: `C:\Users\Omran\AppData\Local\Temp\claude\s\504287138452\scratchpad\diag_f1.py` (temporärer Ordner, rechnet nur, schreibt nichts ins Repo oder Register; nachvollziehbar mit `zm_walkforward._job` je Rasterpunkt auf F1). **Hinweis an rechte Hand/quant:** Das ist eine Ansicht von Abschnitt A (Rasterpunkt-Ergebnisse F1 für D01, D02, D03, S02), bitte im Register unter `abschnitt_a_ansichten` nachtragen.

| Variante | nötig (Z8) | Trades je Rasterpunkt | Drawdown | Sharpe | Grund für „ungültig“ |
|---|---|---|---|---|---|
| D01 (or 5/15/30) | 146 | 23 / 20 / 23 | 1,5–1,9 % | −1,40 / −1,32 / −0,76 | zu wenige Trades: Die Kostenhürde lässt bei 5.000 $ fast nichts durch |
| D02 | 146 | 31 / 24 / 31 | 1,7–2,9 % | −2,10 / −1,72 / −0,77 | wie D01 |
| D03 (ohne Kostenhürde) | 146 | 216 / 236 / 238 | 14,7–14,9 % (Tagesschluss) | −2,58 / −2,64 / −2,62 | **Not-Stopp** am 2018-09-28 / 10-10 / 10-19, also 2 bis 3 Monate nach der ersten erlaubten Aktie (2018-07-19). Danach 3.600–4.472 Orders gesperrt (S4) |
| S02 (9 Punkte) | 59 | 33 bis 55 | 11,4–15,3 % | −0,33 bis −0,84 | zu wenige Trades, zwei Punkte mit Not-Stopp (2019-10-02). Alle Sharpe-Werte negativ |

Lesart: Mit Kostenhürde handelt das Daytrading kaum, ohne Hürde verliert es nach Kosten so schnell, dass der Not-Stopp in wenigen Wochen greift. Das ist ein **strukturelles** Ergebnis und kein Zufall eines einzelnen Fensters. Schon In-Sample zeigt sich kein Vorteil.

## 3. Kriterien 1.1 bis 1.14 je Variante

Kapital 5.000 $, B = 2020-01-02 bis 2024-12-31 (1.258 Tage). SPUS im selben Zeitraum: **+124,1 % gesamt, +17,54 % pro Jahr, Sharpe 0,874, größter Drawdown 31,97 %**. „ja“ = bestanden, „nein“ = nicht bestanden, „n. p.“ = nicht prüfbar, „ungeprüft“ = nicht gerechnet.

| Nr. | Kriterium (Schwelle) | S01 | S02 | S03 | S04 | S05 | D01 | D02 | D03 |
|---|---|---|---|---|---|---|---|---|---|
| | Bot pro Jahr nach Kosten | −3,88 % | 0 % (Bargeld) | +1,47 % | −2,67 % | +7,48 % | 0 % (Bargeld) | 0 % (Bargeld) | 0 % (Bargeld) |
| 1.1 | **Pflicht:** Vorsprung ≥ +2 Pp/Jahr | **nein** −21,42 | **nein** −17,54 | **nein** −16,08 | **nein** −20,21 | **nein** −10,06 | **nein** −17,54 | **nein** −17,54 | **nein** −17,54 |
| 1.2 | Pflicht Tresor | ungeprüft | ungeprüft | ungeprüft | ungeprüft | ungeprüft | ungeprüft | ungeprüft | ungeprüft |
| 1.3 | Sharpe ≥ 0,874 und DD ≤ 31,97 % (B-Teil) | **nein** −0,64 / 21,3 % | n. p. (keine Trades) / 0 % | **nein** 0,25 / 10,6 % | **nein** −0,50 / 18,0 % | **ja (nur B)** 0,90 / 8,9 %, Tresor offen | n. p. | n. p. | n. p. |
| 1.4 | Trades ≥ 200 (Swing) / 500 (Day), je Fenster ≥ 15 / 40 | **nein** 492, min. 0 (F6) | **nein** 0 | **nein** 132, min. 0 | **ja** 413, min. 27 | **nein** 102, min. 0 | **nein** 0 | **nein** 0 | **nein** 0 |
| 1.5 | Trades Tresor | ungeprüft | ungeprüft | ungeprüft | ungeprüft | ungeprüft | ungeprüft | ungeprüft | ungeprüft |
| 1.6 | größter DD ≤ 15 % (B) | **nein** 21,3 % | formal ja, 0 % (Bargeld) | **ja** 10,6 % | **nein** 18,0 % | **ja** 8,9 % | formal ja (Bargeld) | formal ja (Bargeld) | formal ja (Bargeld) |
| 1.7 | Profit-Faktor ≥ 1,25 | **nein** 0,79 | n. p. | **nein** 1,20 | **nein** 0,82 | **ja** 2,31 | n. p. | n. p. | n. p. |
| 1.8 | doppelte Slippage: Vorsprung > 0 | **nein** −22,23 | **nein** −17,54 | **nein** −16,40 | **nein** −21,39 | **nein** −10,20 | **nein** −17,54 | **nein** −17,54 | **nein** −17,54 |
| 1.9 | ≥ 5 von 10 Fenstern vor SPUS, keines > 10 Pp dahinter | **nein** 1, schlechtestes −28,0 | **nein** 1, −25,9 | **nein** 2, −22,0 | **nein** 1, −24,3 | **nein** 3, −25,9 | **nein** 1, −25,9 | **nein** 1, −25,9 | **nein** 1, −25,9 |
| 1.10 | ohne beste 1 % Gewinn > 0; keine Aktie > 20 % | **nein** −1.199 $ | n. p. | **nein** −159 $, eine Aktie 136 % | **nein** −923 $ | **ja** +1.428 $, 16,4 % | n. p. | n. p. | n. p. |
| 1.11 | Parameter ± 1 Rasterschritt | ungeprüft (nicht gerechnet) | n. p. (keine Einstellung) | ungeprüft | ungeprüft | ungeprüft | n. p. | n. p. | n. p. |
| 1.12 | DSR ≥ 90 % (N = 5 Swing, 3 Day) | **nein** 0,01 % | **nein** 0,09 % | **nein** 0,12 % | **nein** 0,02 % | **nein** 0,82 % | **nein** 0,27 % | **nein** 0,27 % | **nein** 0,27 % |
| 1.13 | Monte-Carlo, alle 5 Schwellen | **nein** | **nein** | **nein** | **nein** | **nein** | **nein** | **nein** | **nein** |
| 1.14 | Mindestkapital 2/5/10/25 Tsd. $ | ungeprüft (nur 5.000 $) | ungeprüft | ungeprüft | ungeprüft | ungeprüft | ungeprüft | ungeprüft | ungeprüft |

### Einzelheiten

**1.12 (abgezinste Sharpe, Bailey/López de Prado, auf täglichen Differenzrenditen Bot minus SPUS):** Die täglichen Differenz-Sharpe-Werte sind alle negativ (S01 −0,070, S02 −0,055, S03 −0,052, S04 −0,067, S05 −0,034, D01–D03 je −0,055). Mit der asymptotischen Varianz und N = 5 bzw. 3 ergeben sich die Werte der Tabelle. Gegenrechnung mit der Varianz über die Versuche (Swing SR0 = 0,0153): S05 4,1 %, alle anderen ≤ 0,9 %. Bei Daytrading sind die drei Reihen gleich (alles Bargeld), dadurch ist die Varianz 0 und SR0 = 0. Ich werte deshalb die strengere asymptotische Zahl (0,27 %). In jeder Rechenart liegen alle Werte weit unter 90 %.

**1.13 Monte-Carlo (12 Monate, Schwellen: Schlägt SPUS ≥ 65 %, Median-Vorsprung ≥ 2 Pp, Verlust ≤ 20 %, DD-95 ≤ 20 %, Not-Stopp ≤ 10 %):**

| Variante | schlägt SPUS | Median-Vorsprung | Verlust | DD im 95-%-Fall | Not-Stopp |
|---|---|---|---|---|---|
| S01 | 12,2 % | −23,2 Pp | 75,2 % | 16,5 % | 8,3 % |
| S02 / D01 / D02 / D03 (Bargeld) | 19,2 % | −19,2 Pp | 0 % | 0 % | 0 % |
| S03 | 21,3 % | −17,3 Pp | 44,0 % | 12,0 % | 1,0 % |
| S04 | 13,7 % | −21,8 Pp | 68,8 % | 13,7 % | 3,0 % |
| S05 | 28,5 % | −11,7 Pp | 20,7 % (knapp über 20 %) | 12,0 % | 1,1 % |

**S05 genauer, weil es die einzige Variante mit Anzeichen eines Vorteils ist:** Profit-Faktor 2,31, Drawdown 8,9 %, Sharpe 0,90 (SPUS 0,87), Gewinn nicht von einzelnen Trades oder Aktien getragen. Dagegen: Die Hälfte der Fenster ist Bargeld (F5, F7–F10), es gibt nur 102 Trades (nötig 200), und in 3 der 5 gehandelten Fenster liegt S05 hinter SPUS (F1 +3,3, F2 −9,2, F3 −13,0, F4 −3,3, F6 +2,0 Pp). Die gute Sharpe kommt zum Teil daher, dass das Kapital oft nicht investiert war. In absoluter Rendite liegt S05 bei 7,5 % pro Jahr gegen 17,5 % bei SPUS. DSR höchstens 4 %. **Kein Kandidat für den Tresor.**

**1.11 an den Rasterrändern:** S01 wählte in 8 von 10 Fenstern `rsi_schwelle` 15 (Rand), S04 in 6 von 10 `rsi` 5 (Rand), S03 immer `stop_atr` 2,5 (Rand). Selbst gerechnet wäre die Prüfung dort nur einseitig möglich (wie in der Nachprüfung angekündigt).

### Pflicht-Prüfungen (1.15), soweit hier prüfbar

| Prüfung | Status |
|---|---|
| Halal historisch | **Alle 1.139 Trades** (S01, S03, S04, S05) am Einstiegstag laut strenger Halal-Datei (`4ee0fa4d…`) „erlaubt“: **0 Verstöße**. Das ist ein Abgleich gegen die Datei, keine unabhängige Nachrechnung aus EDGAR. Die Stichprobe von 30 Trades gegen die Rohdaten entfällt, weil kein Kandidat weitergeht |
| Survivorship | weiter **nicht erfüllt** (K1). Survivorship schönt Ergebnisse eher, also wären die echten Zahlen eher noch schlechter |
| Not-Stopp-Logik | Jedes Fenster startet neu mit 5.000 $. Dadurch erreicht die **verkettete** Kurve von S01 21,3 % Drawdown, ohne dass in einem Fenster der Not-Stopp auslöst. Live hätte der Bot vorher angehalten. 1.6 fängt das ab, im Gutachten vermerkt |
| Kapital-Effekt | 171 (S01) bzw. 58 (S03) Kauforders kamen nicht zustande, weil bei 5.000 $ nicht einmal eine Aktie ins Limit passte. Das gehört zu 1.14 und ist nicht gerechnet |

## 4. Kann ein fehlendes Kriterium das Urteil drehen?

Nein.
- **1.14 (mehr Kapital):** Laut Kostentabelle (Abschnitt 2) sinken die Jahreskosten beim Swing von 5.000 $ auf 25.000 $ um rund 3 Punkte (6,2 % auf 3,0 %). Der Abstand zur Pflicht beträgt mindestens 12 Punkte (S05), sonst 18 bis 23. Beim Daytrading verliert D03 schon In-Sample 15 % in 2 bis 3 Monaten. Die Kosten je Round-Trip sinken mit mehr Kapital nur von etwa 0,37 % auf 0,24 % der Position, Slippage bleibt. Formal ist 1.14 ungeprüft, ein Bestehen ist nach diesen Zahlen nicht zu erwarten. Außerdem gilt: Mehr Kapital ist Haruns Entscheidung, lockerere Kriterien sind es nicht.
- **1.11:** kann nur zusätzlich scheitern, nie retten.
- **1.2/1.5 (Tresor):** Der Tresor darf nur mit einer Variante geöffnet werden, die B besteht. Er bleibt zu.

## 5. Was folgt laut ROADMAP und KRITERIEN Abschnitt 9

| Regel | Stand |
|---|---|
| T1-Abbruch: „nach 20 Varianten schlägt keine Variante einer Haltedauer SPUS in B“ | **noch nicht formal erreicht**: Swing 5 von 20, Daytrading 3 von 20 |
| T1-Abbruch: Frist 2027-03-14 | läuft noch (rund 3 Monate) |
| T1-Abbruch: Mindestkapital über Haruns Betrag | ungeprüft |

**Meine Empfehlung (Harun entscheidet):**

1. **Daytrading: Empfehlung: Beenden.** Zu den Gründen in den Abschnitten 2.3 und 4 kommt hinzu, dass die Halal-Grundsatzfrage (Freigabe 2) noch offen ist. Die restlichen 17 Plätze würden nur N erhöhen.
2. **Swing: Empfehlung: Beenden.** Die beste Variante liegt 12 Punkte pro Jahr unter der Pflicht. In fünf Jahren mit +17,5 % pro Jahr für einen voll investierten, breit gestreuten Halal-ETF muss ein Long-only-Bot mit etwa 40 gleichzeitig erlaubten Aktien und vielen Bargeld-Phasen über 19,5 % pro Jahr nach Kosten schaffen. Jede weitere Variante, die nach Ansicht dieser Ergebnisse entsteht, ist auf B ausgesucht, und die DSR-Hürde steigt mit N.
3. **Falls Harun Swing trotzdem weiterführen will** (nicht meine Empfehlung), dann nur so: (a) jede neue Variante mit grundlegend anderer Hypothese, vorab registriert, keine Feinjustierung von S01–S05, (b) vor dem nächsten B-Lauf behebt der `trading-entwickler`: Tabelle je Rasterpunkt in der Ergebnisdatei speichern, 1.11 (`nachbar_stabilitaet`) und 1.14 (`kapital_staffel`) im Lauf aufrufen, Zähler je Fenster speichern, Survivorship (K1), (c) die Frist 2027-03-14 bleibt, (d) die Kriterien bleiben unverändert.
4. **Tresor bleibt verschlossen.** Kein T2, kein Paper-Betrieb mit diesen Varianten.

**Für `data/trading.json` (Feld `kriterien`, Pflege durch den `buero`):** T1 je Variante: 1.1 nicht erfüllt (alle 8), 1.2/1.5 ungeprüft, 1.3 nicht erfüllt (S01, S03, S04), nur B-Teil erfüllt (S05), nicht prüfbar (S02, D01–D03), 1.4 erfüllt nur S04, 1.6 erfüllt S03/S05 (S02/D formal), 1.7 erfüllt nur S05, 1.8 nicht erfüllt (alle), 1.9 nicht erfüllt (alle), 1.10 erfüllt nur S05, 1.11 ungeprüft, 1.12 nicht erfüllt (alle), 1.13 nicht erfüllt (alle), 1.14 ungeprüft. Gesamt T1: **nicht erfüllt**, Empfehlung: Beenden.

## Für Harun in einfachen Worten

Wir haben acht Bot-Ideen an den Kursen der Jahre 2020 bis 2024 ausprobiert, mit allen Gebühren und allen Sicherheitsregeln. Keine einzige hätte mehr verdient als der Halal-ETF, den man einfach gekauft und liegen gelassen hätte. Der ETF brachte in dieser Zeit etwa 17 % pro Jahr, die beste Bot-Idee etwa 7 %, zwei Ideen haben sogar Geld verloren. Vier der acht Ideen haben nie gehandelt, weil sie nach ihren eigenen Regeln nie gut genug waren, um überhaupt loszulegen. Die schnelle Rechenzeit war kein Fehler, es gab einfach viel weniger erlaubte Aktien als im Probelauf. Das schnelle Handeln innerhalb eines Tages verliert mit unserem Geldbetrag so schnell, dass die Notbremse nach wenigen Wochen greifen würde. Meine Empfehlung ist deshalb, den Trading-Bot zu beenden, es sei denn, du willst bewusst noch einmal neue Ideen testen lassen. Das Geld einfach in den Halal-ETF zu legen, hätte in diesen fünf Jahren deutlich mehr gebracht.
