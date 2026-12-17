# Konzept: Rangliste (Variante A) und Rangliste mit ML (Variante B)

Stand 2026-12-17, `trading-quant`. Nur Text: kein Code, kein Lauf, nichts registriert. Vorgesehene Nummern: S06 (A) und S07 (B). Prüfen muss der `risiko-manager`.

## Für Harun in einfachen Worten

Die Idee: Zweimal im Monat werden alle erlaubten Aktien nach einer festen Regel sortiert, und der Bot hält die besten. Eine zweite Version lässt ein einfaches ML-Modell sortieren, sonst ist alles gleich, so sieht man sauber, ob ML etwas bringt. Wichtig: 8 bis 10 Aktien gehen nicht, deine bestätigten Sicherheitsregeln erlauben höchstens 5. Dieselben Regeln sorgen dafür, dass der Bot im Schnitt nur etwa zwei Drittel des Geldes in Aktien hat, der ETF aber immer alles. Deshalb halte ich „2 Punkte pro Jahr besser als der ETF“ und zugleich „nie mehr als 15 % Rückgang“ praktisch für nicht erreichbar. Meine Schätzung: 3 bis 5 % Chance, den ETF um 2 Punkte zu schlagen, und unter 1 %, alle Prüfungen zu bestehen. Ich empfehle, zuerst nur zu zählen, ob genug Aktien und Trades zusammenkommen; das kostet keinen Versuch. Vorher brauche ich zwei Antworten von dir (Abschnitt 10).

## 0. Befunde, die den Plan bestimmen

1. **Höchstens 5 Positionen, je höchstens 20 %, 1 % Risiko je Trade, 5 % Summenrisiko** (KRITERIEN 3, fest in `konstanten.py`). „8 bis 10 Aktien“ wäre eine Lockerung und wird hier nicht vorausgesetzt. Ich plane mit 5.
2. **Die Stop-Regel deckelt die Investitionsquote:** Quote = 5 × min(20 %, 1 % ÷ Stop-Abstand). Ein Stop bei 5 % erlaubt 100 %, bei 8 % noch 62 %, bei 10 % nur 50 %. Ab 7,5 % Rückgang gilt halbes Risiko bis zum neuen Höchststand, also etwa die halbe Quote für neue Käufe.
3. **Eine ruhige Monats-Rangliste schafft die Mindest-Trades nicht** (Abschnitt 5). Deshalb zwei Termine je Monat.
4. **Die eigentliche Hürde ist 1.12, nicht 1.1.** Bei 7 Versuchen verlangt 1.12 (≥ 90 %) über 5 Jahre einen Vorsprung von rund 1,2 × Abweichungs-Schwankung zu SPUS pro Jahr. Bei geschätzt 10 % Schwankung [Annahme, Abschnitt 9] sind das etwa 12 Punkte pro Jahr statt 2.
5. **Dividenden fehlen dem Bot:** SPUS wird mit Dividenden gerechnet, im Bot-Code (`engine`, `simulator`, `zm_lauf`) finde ich keine Gutschrift. Bei dauerhaft gehaltenen Aktien benachteiligt das den Bot, geschätzt unter 1 Punkt pro Jahr [Annahme].

## 1. Hypothesen und Abgrenzung

- **A (S06):** Große erlaubte Aktien mit gutem 12-Monats-Verlauf, hoher Ertragskraft und ruhigem Kurs laufen im Schnitt besser als die übrigen erlaubten. Der Vorteil entsteht aus dem **Vergleich untereinander**, nicht aus einem Einstiegssignal. Ruhige Aktien erlauben unter der Stop-Regel zugleich eine höhere Quote.
- **B (S07):** Die besten Gewichte der drei Merkmale lassen sich aus den letzten 36 Monaten lernen. Alles andere ist identisch mit A. B − A misst also nur den Nutzen von ML.

| Bisher | Ähnlichkeit, ehrlich |
|---|---|
| S05 / S02 (Ausbruch) | **Am nächsten dran.** Sie sortieren Signale bereits nach Halbjahres-Momentum ÷ Schwankung. Neu in A: kein Auslöser, kein 200-Tage-Filter, fester Kalender, Verkauf nach Rang, Bilanz-Merkmal |
| S01, S04, S03 (Rücksetzer) | Gegenteilige Idee (kurzfristige Schwäche kaufen) |

A und S05 teilen den Momentum-Effekt, und das Anheben des Stops an den Terminen (Abschnitt 2) ähnelt dem Nachzieh-Stop von S05. A ist eine andere Bauart, aber keine unabhängige Idee. Außerdem kenne ich die B-Ergebnisse von S05. A ist also nicht unvoreingenommen entstanden. Dafür steigt N auf 6 bzw. 7. Ob das „grundlegend anders“ genug ist, entscheidet der risiko-manager **vor** der Registrierung.

## 2. Genaue Regeln (A und B gleich, außer der Punktzahl)

**Auswahlmenge am Entscheidungstag D:** Halal `erlaubt` ∩ damaliges S&P-500-Mitglied ∩ frischer Schlusskurs von D ∩ Kurs ≥ 5 $ ∩ 20-Tage-Umsatz ≥ 10 Mio. $ ∩ ≥ 253 Tagesschlüsse.

| Merkmal | Formel (C = split-bereinigter Schluss, nur bis D) | Historie |
|---|---|---|
| M Momentum 12-1 | C[D−21] ÷ C[D−252] − 1 | 253 Tage |
| V Schwankung (niedrig = gut) | Standardabweichung der täglichen log-Renditen über 126 Tage | 127 Tage |
| Q Ertragskraft | Bruttogewinn ÷ Bilanzsumme, letzter 10-K, gültig ab dem Handelstag nach Einreichung, höchstens 460 Tage alt. Fehlt `GrossProfit`: Umsatz − Umsatzkosten | 1 Jahresbericht |

- **Rang:** Je Merkmal Prozentrang 0 bis 1 nur innerhalb der Auswahlmenge von D. Fehlt Q: neutraler Wert 0,5 (wird gezählt). Fehlt M oder V: nicht wählbar.
- **Punktzahl A** = (Rang M + Rang Q + Rang −V) ÷ 3. **Punktzahl B** = Modell aus Abschnitt 6. Gleichstand: höherer Umsatz.
- **Termine:** zweimal im Monat. Kauftag K = erster Handelstag ab dem 6. bzw. 16. Handelstag, an dem weder K noch K+1 ein FOMC-, CPI- oder Arbeitsmarkttermin ist (nur vorab Bekanntes, Kalenderfunktion wie bisher). So greifen Kaufsperre und halbe Position nicht. Findet sich binnen 5 Handelstagen kein Tag, entfällt der Termin.
- **Ablauf:** Rang nach Schluss K−2, Verkäufe K−1 (9:32), Geld abgerechnet (T+1), Käufe K (9:32) mit der Rangliste vom Schluss K−1.
- **Haltepuffer:** Kaufen aus Rang 1 bis 5 (bei Nichtbezahlbarkeit weiter bis höchstens Rang 10). Verkaufen erst bei Rang > 10.
- **Gewicht:** min(20 %, 1 % ÷ Stop-Abstand), berechnet vom Risiko-Modul. Kein Nachkaufen, kein Teilverkauf, Gewichte dürfen laufen.
- **Stop:** Einstieg − k × ATR(14). An jedem Termin wird er auf max(alter Stop, Schluss − k × ATR) angehoben, nie gesenkt. Dadurch beginnt jede Periode mit begrenztem Verlust ab dem **aktuellen** Wert.
- **Nach einem Stop bleibt der Platz bis zum nächsten Termin Bargeld.** Das ist die Crash-Bremse. Die Aktie darf dann nur mit Rang 1 bis 5 wieder gekauft werden.
- **Halal-Status verloren:** nie Neukauf. Die Abbauregel ist offen (`halal/STANDARD.md`). Vorschlag zur Bestätigung: „nicht erlaubt“ = Verkauf am nächsten Handelstag, „unbekannt“ (z. B. Bericht älter als 120 Tage) = Verkauf am nächsten Termin, falls dann noch unbekannt. **Ohne Haruns Antwort keine Registrierung.**
- **Fehlende Kurse:** kein Rang, kein Kauf. Eine gehaltene Aktie behält den Stop. Keine Kurse über 5 Handelstage oder Delisting: Regel der Zeitmaschine (Abschnitt 8).

Funktioniert mit 40 und 100 Aktien unverändert. **Unter 30 Aktien im Median oder unter 25 an einem Termin rate ich ab:** Bei 25 umfasst der Haltebereich 10 schon 40 % der Liste, es wird kaum noch ausgewählt.

| Aktien N | mittlerer Auswahl-Vorsprung der Top 5 (Standardabweichungen) | erwarteter Vorteil pro Jahr vor Kosten, voll investiert |
|---|---|---|
| 25 | 1,34 | 2,6 Punkte |
| 40 | 1,59 | 3,1 Punkte |
| 100 | 2,01 | 3,9 Punkte |

Rechnung: Vorhersagekraft 0,02 × 8 % Monatsstreuung zwischen Aktien × Vorsprung × 12. 0,02 und 8 % sind [Annahme], eher freundlich.

## 3. Zielkonflikt: investiert bleiben und höchstens 15 % Rückgang

**Urteil: 1.1 und 1.6 sind zusammen mit den Limits aus Abschnitt 3 der KRITERIEN praktisch nicht erreichbar.** Nicht logisch unmöglich, aber dafür müssten drei Dinge zugleich gelingen:

1. **Rendite je Rückgang:** SPUS + 2 heißt 19,5 % pro Jahr bei höchstens 15 % Rückgang. SPUS schaffte 17,5 % bei 32 %. In einer vereinfachten Simulation (Normalverteilung, 1.500 Läufe je Fall, keine Marktdaten) braucht man dafür eine Sharpe-Quote von etwa 1,35 bis 1,55, um 1.6 in 40 bis 70 % der Fälle zu halten. SPUS hatte 0,87.
2. **Quote:** Bei 65 % Investition und 2,2 % Kosten müssen die Aktien (19,5 + 2,2) ÷ 0,65 = **33 % pro Jahr** bringen, fast doppelt so viel wie SPUS.
3. **Belege:** Die Recherche findet bei großen Aktien nach Kosten keinen gesicherten Vorteil dieser Größe.

| Option | Wirkung auf Rückgang | Kosten an Rendite gegen SPUS pro Jahr |
|---|---|---|
| O1 voll investiert, kein Schutz | Bei −32 % im Markt rund −30 %: Not-Stopp | ca. 0, aber 1.6 sicher verletzt |
| O2 feste Quote 47 % (15 ÷ 32) | hält knapp, bei Gleichlauf mit SPUS | ca. 9 Punkte |
| **O3 Stop-Budget, Nachkauf nur an Terminen** | je Runde rund −5 %, ab 7,5 % Rückgang rund −2,5 %, plus Kurslücken | ca. 6 Punkte bei 65 % Quote |
| O4 O3 plus Trendfilter (200 Tage) | besser in langen Abstürzen, kaum in schnellen | weitere 2 bis 4 Punkte [Annahme: 10 bis 25 % mehr Bargeldzeit], weniger Trades |
| O5 Schwankungs-Steuerung auf 12 % | Quote im Mittel 12 ÷ 21 = 57 % | ca. 7,5 Punkte, laut Recherche in Echtzeit nicht robust |

Rechnung: (1 − Quote) × 17,5 %, ohne den Nutzen vermiedener Verluste.

**Empfehlung O3.** Die Stops sind ohnehin Pflicht und leisten die Absicherung schon. Ein zweiter Filter kostet Quote und Trades und bringt einen weiteren Parameter. Schwachstelle: Nach 7,5 % Rückgang halbiert sich das Risiko bis zum neuen Hoch, die Erholung wird also nur etwa halb mitgemacht. Dass O3 unter 15 % bleibt, ist wahrscheinlich, aber nicht sicher (zwei bis drei schlechte Runden plus Kurslücken).

**Planwert Quote 65 %** [Annahme]: bei ATR 2 % des Kurses und k = 3 rechnerisch 83 %, abzüglich Stop-Lücken, Umschichtungstagen, ganzer Aktien und Halbierungsphasen.

## 4. Kosten

Annahmen: 40 Rundreisen pro Jahr (Abschnitt 5), Position 13 % des Kapitals (65 % ÷ 5), 1 $ je Order, 5 bp Slippage, 0,01 % auf Verkäufe.

| Kapital | Position | Kosten pro Jahr | doppelte Slippage (1.8) | höchster bezahlbarer Kurs | bei halbiertem Risiko |
|---|---|---|---|---|---|
| 2.000 $ | 260 $ | **4,6 %** | 5,1 % | ca. 255 $ | ca. 127 $ |
| 5.000 $ | 650 $ | **2,2 %** | 2,7 % | ca. 637 $ | ca. 318 $ |
| 10.000 $ | 1.300 $ | **1,4 %** | 1,9 % | ca. 1.274 $ | ca. 637 $ |
| 25.000 $ | 3.250 $ | **0,9 %** | 1,4 % | ca. 3.185 $ | ca. 1.590 $ |

**Ganze Aktien:** Im Mittel bleibt rund eine halbe Aktie je Position Bargeld. Bei 5.000 $ und 200 $ Kurs sind das etwa 100 von 650 $ (15 %), bei 2.000 $ etwa 100 von 260 $ (38 %), bei 25.000 $ etwa 3 %. Es zählen die **damaligen, unbereinigten** Kurse, teure Aktien fallen also auch im Backtest weg. Bei 2.000 $ rate ich ab: Kosten und Rundung fressen den erwarteten Vorteil (ca. 3 Punkte × 65 % = 2 Punkte) mehr als auf. Bei 5.000 $ zehren sie ihn etwa auf. Erst ab 10.000 $ bleibt rechnerisch etwas übrig.

## 5. Mindest-Tradezahl

Jedes Testfenster startet mit Bargeld und endet mit Verkauf. Trades je Fenster = 5 + (weitere Termine × Wechsel je Termin).

| | nötig bei 1 Termin/Monat | nötig bei 2 Terminen/Monat |
|---|---|---|
| 1.4 gesamt ≥ 200 (20 je Fenster im Mittel) | 5 + 5x ≥ 20: **3,0 von 5** | 5 + 11x ≥ 20: **1,4 von 5** |
| 1.4 je Fenster ≥ 15 | 2,0 | 0,9 |
| Z8, 120 in 36 Monaten | 5 + 35x ≥ 120: **3,3 von 5** | 5 + 71x ≥ 120: **1,6 von 5** |
| Z8 in F1 (59 bei Anteil 0,484) | ca. 3,4 | ca. 1,6 |

Erwartete Wechsel je Termin = Stops + Rangverluste. Stop-Anteil gerechnet ohne Kurstrend mit ATR = 1,4 × Tagesschwankung [Annahme]. Rangverluste 0,4 bis 0,8 je Termin bei zwei Terminen, 0,8 bis 1,6 bei einem [Annahme].

| k (Stop in ATR) | 1 Termin/Monat (nötig 3,3) | 2 Termine/Monat (nötig 1,6) |
|---|---|---|
| 2,5 | 2,2 + Rang = 3,0 bis 3,8 | 1,35 + Rang = **1,75 bis 2,15, reicht** |
| 3,0 | 1,8 + Rang = 2,6 bis 3,4 | 0,9 + Rang = 1,3 bis 1,7, Grenzfall |
| 3,5 | 1,4 + Rang = 2,2 bis 3,0 | 0,6 + Rang = 1,0 bis 1,4, zu wenig |

**Antwort:** Monatlich reicht es wahrscheinlich nicht. Ohne Stops, nur mit etwa 1 Rangwechsel im Monat, wären es 5 + 5 × 1 = 10 je Fenster und 100 gesamt. Zweimal im Monat ist es mit engem Stop knapp möglich, aber ein großer Teil der Trades sind dann Stop-Ausstiege, keine Auswahl-Entscheidungen. Das ist eine echte Schwäche: Die Regel 1.4 passt schlecht zu einer Rangliste, gilt aber. Gibt es keinen gültigen Punkt, wird das Fenster Bargeld wie bei S02. Deshalb zuerst zählen (Stufe 0).

## 6. ML-Teil (Variante B)

| Punkt | Festlegung |
|---|---|
| Modell | Ridge mit denselben 3 Rang-Merkmalen, linear, **geschrumpft auf gleiche Gewichte**. Gewichte = argmin Fehler² + λ × Abstand² zu β0 = (0,02; 0,02; 0,02). λ so, dass β0 so viel zählt wie **48 Monatstermine** (fest). Ohne klare Daten wird B damit zu A. Keine Bäume, keine Netze, reines Python genügt |
| Zielgröße | Prozentrang (minus 0,5) der Rendite von Schluss K bis Schluss K+21 innerhalb der Trainingsmenge des Tages |
| Training | je Testfenster einmal auf den 36 Monaten davor, ein Termin je Monat (keine überlappenden Zielzeiträume), jeder Termin zählt gleich. Im Testfenster eingefroren |
| Sperrabstand | letzter Trainingstermin ≥ 26 Handelstage vor Fensterende (21 Zielgröße + 5 Puffer), also ca. 35 Termine |
| Normierung | nur Ränge innerhalb eines Tages, nichts über die Zeit |
| Trainingsmenge | fachlich besser: **alle** damaligen S&P-500-Mitglieder, gehandelt werden nur erlaubte. Grund: Erlaubte Aktien gibt es erst ab 2018-07-19, F1 hätte sonst nur ca. 16 Termine mit rund 40 Aktien. **Frage für Harun** (Abschnitt 10). Bis zur Antwort: nur erlaubte |

**Effektiv unabhängige Beobachtungen: etwa 35, nicht 16.000.** 35 Termine × 450 Aktien sehen nach viel aus, aber die Aktien eines Tages bewegen sich gemeinsam. Bei mittlerer Vorhersagekraft 0,02 und Streuung 0,12 von Monat zu Monat [Annahme] ergibt sich nach 35 Monaten t = 0,02 ÷ (0,12 ÷ √35) ≈ 1,0. Für t = 2 bräuchte man rund 144 Monate, also 12 Jahre. ML kann hier vor allem Rauschen lernen, deshalb die starke Schrumpfung.

**„Klar besser“, vorab festgelegt. B bleibt nur, wenn alle vier Punkte gelten** (Abschnitt B, nach Kosten, gleiche Fenster, gleiches k wie A):
1. B ≥ A + 2,0 Prozentpunkte pro Jahr.
2. Block-Bootstrap (20 Tage, 10.000 Läufe) der täglichen Differenz B − A: in ≥ 95 % über null.
3. B vor A in ≥ 6 von 10 Fenstern.
4. Größter Rückgang von B höchstens 1 Punkt größer als bei A, auch mit doppelter Slippage B > A.

Ehrlich dazu: Schwanken B und A um 8 % pro Jahr auseinander [Annahme], braucht Punkt 2 etwa 6 Punkte Vorsprung pro Jahr. Ein kleiner echter ML-Nutzen von 1 Punkt würde fast immer durchfallen. „Fliegt raus“ heißt dann „nicht nachweisbar“, nicht „bewiesen nutzlos“.

## 7. Raster, Versuche, Reihenfolge, Abbruch

- **Raster:** nur k ∈ {2,5; 3,0; 3,5}. Alles andere ist fest (5 Plätze, Puffer 10, 2 Termine, 3 Merkmale, gleiche Gewichte, λ). Zielmaß, Auswahl (Maximin) und Z8 wie bisher. B übernimmt das von A gewählte k je Fenster.
- **Versuche:** höchstens 2 Swing-Plätze, also 7 von 20. Tresor bleibt zu.

| Stufe | Was | Abbruch, wenn |
|---|---|---|
| 0 Zählen | Anzahl erlaubter Aktien, Abdeckung von Q, bezahlbarer Anteil je Kapital. Auf Abschnitt A (2018-07 bis 2019-12) nur Trades und Quote, **ohne Rendite** | N-Median < 30 oder Minimum < 25. Kein k schafft die F1-Mindestzahl. Mittlere Quote bei jedem k < 60 %. Q-Abdeckung < 70 %: Q entfällt, Rest gleich gewichtet (vor der Registrierung entschieden) |
| 1 Technik | Abschnitt A mit Rendite, Eintrag unter `abschnitt_a_ansichten`. Dient der Fehlersuche, 17 Monate beweisen nichts | Alle drei k mit Not-Stopp oder Rückgang > 15 %. **Kein Nachbessern der Regeln** |
| 2 Prüfung | risiko-manager prüft Konzept und Code, dann A und B **gleichzeitig** registrieren | Ablehnung |
| 3 B-Lauf A | 10 Fenster, alle Kapitalgrößen | A verfehlt SPUS um mehr als 3 Punkte pro Jahr oder > 2 Bargeld-Fenster: **B wird nicht gelaufen** |
| 4 B-Lauf B | Vergleich gegen A (Abschnitt 6) und gegen SPUS | „klar“ nicht erfüllt: ML raus |
| 5 Schluss | Besteht keine 1.1, ist die Rangliste **beendet** | Keine Nachfolger mit anderem k, Puffer, Merkmal oder Termin |

## 8. Auftrag an den `trading-entwickler`

1. Zeitpunktgenaue S&P-500-Mitgliedschaft im Kontext der Strategie, Halal-Historie für alle damaligen Mitglieder. Behandlung delisteter Aktien (Verkauf zum letzten Kurs, Strafrechnung nach KRITERIEN) und von Übernahmen.
2. **Dividenden** gehaltener Aktien am Zahltag gutschreiben, wie beim Benchmark ohne Quellensteuer. Das hebt das Ergebnis, deshalb vorher Zustimmung des risiko-managers.
3. `stop_anheben` in Simulator und Engine: nur nach oben, nur zum Termin, im Journal.
4. Jahreswerte `GrossProfit`, Umsatzkosten und `Assets` aus EDGAR mit Einreichungsdatum, ohne spätere Korrekturen. Zugriff der Strategie nur über „bekannt am Tag D“.
5. Termin-Logik: Kauf erst am Tag nach dem Verkauf, Kalender nur mit damals Bekanntem. Grund „Halal-Abbau“ als eigenes Verkaufssignal.
6. Zählmodus für Stufe 0, der Renditen weder berechnet noch ausgibt. Zähler: Quote je Tag, nicht bezahlbar, Q fehlt, Verkauf durch Stop / Rang / Halal, Tage in Halbierung.
7. Für B: Trainingsschritt je Fenster mit Sperrabstand, Gewichte in der Ergebnisdatei, k von A übernehmen. Tests: Zeitreise-Test, Training mit verfälschter Zukunft ergibt identische Gewichte, sehr großes λ ergibt genau die Reihenfolge von A.
8. Paarvergleich B − A mit Block-Bootstrap.
9. 1.11, 1.14 und Rasterpunkt-Tabelle müssen fertig und geprüft sein (laut Arbeitsstand in Arbeit).

## 9. Ehrliche Einschätzung [Schätzung, keine Messung]

Rechenweg für 5.000 $ und rund 40 Aktien: Quote 65 % × (17,5 % Markt + 3,1 % Auswahlvorteil) − 2,2 % Kosten = **ca. 11 % pro Jahr, rund 6 Punkte hinter SPUS**. Schwankung der Differenz ca. 10 % pro Jahr (fehlende Quote 7 %, Einzelaktien-Risiko von 5 Werten 7 % bei 25 % je Aktie [Annahme]), über 5 Jahre also ±4,6 Punkte.

| Ereignis | Chance |
|---|---|
| A vor SPUS in Abschnitt B, ohne Puffer | ca. 5 bis 10 % |
| A erfüllt 1.1 (+2 Punkte) | ca. 3 bis 5 % |
| A erfüllt alle T1-Kriterien | unter 1 %, vor allem wegen 1.12, 1.9 und 1.13 |
| B schlägt A „klar“ | ca. 5 % |

100 statt 40 Aktien heben den Auswahlvorteil um knapp 1 Punkt, bei 65 % Quote also um ca. 0,5 Punkte. Das ändert das Bild nicht. Was trotzdem für einen Test spricht: Er ist klein (2 Versuche), beantwortet die ML-Frage sauber und läuft mit echter S&P-500-Historie. **Meine Empfehlung:** nur Stufe 0 beauftragen. Besteht sie nicht, nichts registrieren. Besteht sie, entscheidet Harun mit diesen Chancen vor Augen.

## 10. Fragen und Prüfpunkte

**Für Harun:**
1. Abbauregel: Was passiert mit einer gehaltenen Aktie, die nicht mehr erlaubt oder unbekannt ist? Vorschlag in Abschnitt 2.
2. Halal-Frage: Darf das ML-Modell aus den Kurs- und Bilanzdaten **nicht erlaubter** Aktien lernen, wenn diese nie gekauft werden? Bei „nein“ lernt es nur aus erlaubten.

**Für den risiko-manager:** Ist A neu genug gegenüber S05? Sind Stop-Anheben und Dividenden-Gutschrift zulässig? Stimmt die Rechnung zu 1.12 (N = 7)? Reicht Stufe 0 ohne Rendite als Zählung, die keinen Versuch verbraucht? Sind die Schwellen für „klar“ in Ordnung?
