# Kriterien für die Stufen T0–T4

**Status: bestätigt 2026-12-15 (Freigabe 20).** Frage 4: Not-Aus Swing stoppt nur neue Käufe, Stops bleiben. Frage 5: nicht abschaltbare Broker-Zinsen werden gespendet. Echtes Kapital: offen bis vor T3. Beides bis T3 änderbar. Geschrieben vom `risiko-manager` am 2026-12-14, bevor Strategie-Code entsteht. Verbindlich erst mit einem Eintrag in `firma/FREIGABEN.md`. Danach werden Kriterien nur mit neuer Freigabe geändert, nie nachträglich, um ein Ergebnis zu retten. Strenger machen ist jederzeit mit Begründung erlaubt, lockerer nur mit Freigabe und nur für künftige Tests.

**Pflichtkriterium (von Harun vorgegeben):** Rendite nach allen Kosten besser als SPUS kaufen und halten. Sonst Empfehlung: Beenden.

**Live schaltet nur Harun.** Auch wenn alle Kriterien erfüllt sind, empfiehlt die rechte Hand nur und trägt eine Freigabe ein. Kein Agent startet echten Handel, legt Broker-Konten an oder erhöht Beträge (T4 nur mit Haruns ausdrücklicher Zustimmung).

**Zwei Varianten, getrennt geprüft.** Jedes Kriterium gilt einzeln für **Daytrading** (Kauf und Verkauf am selben Tag, keine Position über Nacht) und **Swing-Trading** (Haltedauer mindestens 1 Handelstag). Erfüllt nur eine Variante eine Stufe, geht nur diese weiter. Für Daytrading muss vor T3 zusätzlich die Halal-Grundsatzfrage (Freigabe 2) mit „erlaubt“ beantwortet sein.

**Reihenfolge:** Die harten Limits (in der alten Gliederung Punkt 7) stehen hier als Abschnitt 3 vor T1, weil die Zeitmaschine mit genau diesen Limits rechnen muss. Neu dazugekommen sind Sicherheits-Checkliste (8), Abbruchkriterien (9) und Fragen an Harun (10).

**Kennzeichnung jeder Zahl:** [belegt] = Quelle in T0 oder Haruns Vorgabe. [eigene Rechnung] = von mir ausgerechnet, Rechenweg steht dabei. [Annahme] = von mir gesetzt, Begründung steht dabei, Harun kann sie ändern.

## Begriffe (einmal erklärt)

| Begriff | Bedeutung |
|---|---|
| ETF | börsengehandelter Fonds, hier SPUS |
| Kostenquote (TER) | jährliche Fondskosten in % des Vermögens, steckt bereits im Kurs des ETF |
| IBKR | Interactive Brokers, Broker aus T0. „Fixed“ ist sein Gebührenmodell mit Festbetrag pro Aktie |
| Round-Trip | ein Kauf plus der dazugehörige Verkauf (2 Orders) |
| Slippage | Unterschied zwischen dem Preis, den die Strategie sieht, und dem Preis, zu dem die Order wirklich ausgeführt wird (Spanne zwischen Kauf- und Verkaufskurs, Kursbewegung bis zur Ausführung) |
| Basispunkt (bp) | 0,01 % |
| T+1 | Abwicklung einen Börsentag nach dem Handel. Verkaufserlöse sind erst dann wieder frei |
| ATR | Average True Range: durchschnittliche Schwankungsbreite pro Balken (z. B. 14 Tage). Grundlage für den Stop-Abstand |
| Drawdown (Rückgang) | größter Verlust vom bisherigen Höchststand des Kapitals bis zum Tiefpunkt, in % |
| In-Sample | Daten, an denen die Strategie entwickelt und eingestellt wurde |
| Out-of-Sample | Daten, die bei der Entwicklung nicht benutzt wurden. Nur hier zeigt sich, ob ein Vorteil echt ist |
| Walk-Forward | rollierender Test: auf einem Zeitfenster einstellen, auf dem direkt folgenden, unbekannten Fenster testen, dann ein Stück weiterrücken |
| Tresor | letzter Datenabschnitt, den niemand vor dem Endtest mit Strategie-Code anschaut. Darf genau einmal benutzt werden |
| Monte-Carlo | 10.000 Simulationsläufe mit zufällig neu gezogenen Daten, Kosten und Startzeitpunkten, um die Bandbreite der Ergebnisse zu sehen |
| Sharpe-Quote | Rendite geteilt durch Schwankung, pro Jahr. Hier ohne Abzug eines Zinssatzes, weil Zinsen ausgeschlossen sind. Höher = mehr Rendite pro Risiko |
| Profit-Faktor | Summe aller Gewinne geteilt durch Summe aller Verluste (nach Kosten). Über 1 = Gewinn |
| Look-Ahead-Fehler | der Backtest benutzt eine Information, die zum Entscheidungszeitpunkt noch nicht bekannt war |
| Survivorship-Bias | Verzerrung, weil nur Aktien getestet werden, die es heute noch gibt. Pleite- oder übernommene Firmen fehlen, Ergebnisse wirken zu gut |
| IEX / SIP | IEX ist eine einzelne US-Börse mit kleinem Marktanteil. SIP ist der Gesamtdatenstrom aller US-Börsen |
| SEC EDGAR | kostenlose Datenbank der US-Börsenaufsicht mit Geschäftsberichten (Quelle für Halal-Kennzahlen) |
| AAOIFI | islamische Standard-Organisation, deren Screening-Standard vorläufig gilt (`halal/STANDARD.md`) |
| FOMC / CPI / Arbeitsmarktbericht | Zinsentscheid der US-Notenbank / US-Verbraucherpreise (Inflation) / monatlicher US-Arbeitsmarktbericht |
| ET / MEZ | US-Ostküstenzeit / mitteleuropäische Zeit. Normal ET + 6 Stunden = MEZ, in den Wochen der versetzten Zeitumstellung + 5 Stunden |
| ntfy | Dienst für Handy-Push-Nachrichten (Melder) |

---

## 1. Benchmark

| Punkt | Festlegung | Herkunft |
|---|---|---|
| ETF | **SPUS**, SP Funds S&P 500 Sharia Industry Exclusions ETF, Börse NYSE Arca | [belegt] Harun, Freigabe 17 |
| ISIN | US-ISIN, vom `rechercheur` nachzutragen (nicht in T0) | offen |
| Kostenquote | 0,45 % pro Jahr | [belegt] T0 Abschnitt 8 (teilweise) |
| Erster Handelstag | etwa Dezember 2019. Vergleich nur ab dem ersten vollen Monat mit SPUS-Kursen | [Annahme], `rechercheur` bestätigt |
| Rechenweise | Kaufen und Halten ab dem ersten Tag des jeweiligen Vergleichszeitraums, Dividenden am Zahltag wieder angelegt, ohne Kosten für die Wiederanlage | festgelegt |
| Kostenquote abziehen? | **Nein, nicht zusätzlich.** Der Börsenkurs enthält die 0,45 % schon. Doppelt abziehen würde die Messlatte zu Unrecht senken | [eigene Rechnung] |
| Kaufkosten Benchmark | einmal 1 $ Gebühr plus 5 bp Slippage am Start | [Annahme], wie Swing-Kosten unten |
| Dividenden-Quellensteuer | im Vergleich **nicht** abgezogen. Das macht die Benchmark etwas stärker, also strenger für den Bot | festgelegt (vorsichtige Wahl) |
| Währung | alles in US-Dollar. Bot und SPUS hätten dasselbe EUR/USD-Risiko, es fällt im Vergleich heraus | festgelegt |
| Steuern | Vergleich **vor Steuern**. **[Rechtsfrage für Harun]:** Gewinne des Bots werden jährlich realisiert und versteuert, ein ETF wird beim Halten erst später versteuert und hat möglicherweise eine Teilfreistellung für Aktienfonds. Beides würde den ETF nach Steuern begünstigen. Deshalb der Puffer in der nächsten Zeile | Rechtsfrage |
| „Besser“ heißt | Bot-Rendite nach allen Kosten **mindestens 2 Prozentpunkte pro Jahr über SPUS** im selben Zeitraum | [Annahme]: Puffer für Messfehler im Kostenmodell, Datenlage (IEX) und Steuernachteil. Frage 3 an Harun |
| Risikobereinigt nicht schlechter | Sharpe-Quote Bot ≥ Sharpe-Quote SPUS **und** größter Drawdown Bot ≤ größter Drawdown SPUS, jeweils im selben Zeitraum | festgelegt |

**Gezielt wenig investiert ist kein Freifahrtschein.** SPUS ist immer zu 100 % investiert. Ein Bot, der oft in Bargeld sitzt (Bargeld bringt halal-bedingt keinen Zins), verliert in steigenden Märkten automatisch Abstand. Das ist gewollt: Die Pflicht ist absolute Rendite nach Kosten, nicht nur „weniger Risiko“.

## 2. Kostenmodell

Gilt für Zeitmaschine, eigenen Paper-Simulator und Vergleich in T2/T3. Kostenmodell darf nur strenger werden, wenn T2/T3 höhere echte Kosten zeigen.

| Kostenart | Daytrading | Swing | Herkunft und Begründung |
|---|---|---|---|
| Gebühr pro Order | IBKR Fixed: 0,005 $ pro Aktie, **mindestens 1 $**, höchstens 1 % des Orderwerts | gleich | 1 $ Mindestgebühr [belegt] T0 Abschnitt 4. 0,005 $/Aktie und 1 %-Deckel [Annahme], gegen T0 Abschnitt 2 und IBKR-Preisliste zu prüfen |
| Börsen- und Aufsichtsgebühren auf Verkäufe | pauschal 0,01 % des Verkaufswerts | gleich | [Annahme], bewusst aufgerundet. T0 hat sie nicht beziffert, sie sind klein |
| Slippage pro Order (Basis) | **10 bp** (0,10 %) | **5 bp** (0,05 %) | [Annahme]. Begründung: Bei liquiden US-Aktien ist die halbe Kursspanne oft nur wenige bp. Daytrading handelt aber in bewegten Momenten, nutzt Stop-Orders (werden schlechter ausgeführt als der Stop-Kurs) und Minutenbalken, aus denen die echte Kursspanne nicht ablesbar ist. Swing kann ruhige Zeitpunkte und Eröffnungs- oder Schlussauktion nutzen |
| Slippage-Stresstest | **20 bp** (doppelt) | **10 bp** (doppelt) | [Annahme]. Pflicht in T1: Strategie muss auch damit noch vor SPUS liegen |
| Ausführung im Backtest | frühestens zum Eröffnungskurs des **nächsten** Balkens nach dem Signal, plus Slippage. Limit-Order gilt nur als ausgeführt, wenn der Kurs den Limit-Preis **durchkreuzt** hat (nicht nur berührt). Stop-Order: schlechterer Wert aus Stop-Kurs und nächstem Eröffnungskurs, plus Slippage. Kurslücken über Nacht (Swing) werden voll zum Eröffnungskurs bezahlt | gleich | festgelegt, gegen zu freundliche Füllungen |
| Ordergröße | höchstens 0,5 % des durchschnittlichen Tagesvolumens der Aktie (20 Tage) | gleich | [Annahme]. Bei unserem Kapital fast nie bindend, schützt aber vor Füllungen in illiquiden Werten |
| Handelbare Aktien | Kurs ≥ 5 $ und durchschnittlicher Tagesumsatz ≥ 10 Mio. $ (20 Tage, zum damaligen Zeitpunkt) | gleich | [Annahme]. Unter diesen Werten werden Kursspanne und Slippage unberechenbar |
| Währungstausch EUR/USD | im Vergleich nicht angesetzt (alles in USD). Für Harun real: IBKR-Gebühr je Tausch, Wert vom `rechercheur` | gleich | offen, betrifft Bot und ETF gleich |
| Marktdaten Backtest | 0 $ (Alpaca Basic) | gleich | [belegt] T0 Abschnitt 5 |
| Marktdaten Live (ab T3) | 0 bis 4,50 $ pro Monat (IBKR Echtzeit), wird als Fixkosten von der Bot-Rendite abgezogen | gleich | [belegt] T0 Abschnitt 0 (teilweise) |
| Halal-Screening-Abo (z. B. Zoya) | 0 $ bei eigener Berechnung. Falls gekauft: 32–39 $ pro Monat, **voll von der Bot-Rendite abgezogen** | gleich | [belegt] T0 Abschnitt 0 (teilweise) |
| Server | 0 $ (eigener PC). Falls später ein Server: voll abgezogen | gleich | festgelegt |
| Zinsen auf Bargeld | 0. Zinserträge sind ausgeschlossen und werden nie als Rendite gezählt | gleich | Halal-Filter |

**Regel:** Alle laufenden Kosten (Daten, Abo, Server) gehören zum Bot. Ein Bot, der nur vor Fixkosten besser ist als SPUS, ist nicht besser.

### Wie stark die Kosten bei verschiedenen Kapitalgrößen wirken

Annahmen für die Tabelle [Annahme]: Daytrading 1 Round-Trip pro Handelstag (252 Tage), Positionsgröße 25 % des Kapitals. Swing 100 Round-Trips pro Jahr, Positionsgröße 20 % des Kapitals. Gebühr bei diesen Größen immer die Mindestgebühr (2 $ pro Round-Trip), weil 0,005 $ × Stückzahl unter 1 $ bleibt.

Rechenweg [eigene Rechnung]: Kosten pro Round-Trip in % der Position = 2 $ ÷ Positionsgröße + Slippage beider Seiten + 0,01 %. Jahreskosten in % des Kapitals = Round-Trips pro Jahr × Kosten pro Round-Trip × Positionsanteil.

| Kapital | Daytrading: Kosten pro Round-Trip | Daytrading: Jahreskosten (davon Gebühren) | Swing: Kosten pro Round-Trip | Swing: Jahreskosten (davon Gebühren) | IBKR-Daten 54 $/Jahr | Zoya-Abo 384–468 $/Jahr |
|---|---|---|---|---|---|---|
| 1.000 $ | 1,01 % | **63,6 %** (50,4 %) | 1,11 % | **22,2 %** (20,0 %) | 5,4 % | 38–47 % |
| 2.000 $ | 0,61 % | **38,4 %** (25,2 %) | 0,61 % | **12,2 %** (10,0 %) | 2,7 % | 19–23 % |
| 5.000 $ | 0,37 % | **23,3 %** (10,1 %) | 0,31 % | **6,2 %** (4,0 %) | 1,1 % | 7,7–9,4 % |
| 10.000 $ | 0,29 % | **18,3 %** (5,0 %) | 0,21 % | **4,2 %** (2,0 %) | 0,5 % | 3,8–4,7 % |
| 25.000 $ | 0,24 % | **15,2 %** (2,0 %) | 0,15 % | **3,0 %** (0,8 %) | 0,2 % | 1,5–1,9 % |

Alle Werte [eigene Rechnung] aus den Annahmen oben. Lesart: Bei 5.000 $ muss die Daytrading-Variante vor Kosten rund 23 % pro Jahr verdienen, nur um bei null zu landen, und dann noch SPUS plus 2 Prozentpunkte schlagen. Unter 5.000 $ dominieren die Mindestgebühren, darüber die Slippage. Ein Screening-Abo ist bei kleinem Kapital nicht tragbar. Das ist eine Rechnung, kein Urteil über die Strategie, aber die Hürde ist hoch.

### Paper-Startkapital

| Punkt | Vorschlag | Herkunft |
|---|---|---|
| Paper-Startkapital (Simulator und T2) | **5.000 $** | [Annahme]: mittlere Größe, bei der die Fixkosten noch sichtbar wirken, ohne alles zu erdrücken. Echtes Kapital legt Harun erst vor T3 fest ([belegt] Roadmap) |
| Zeitmaschine rechnet zusätzlich mit | 2.000 $, 10.000 $, 25.000 $ | festgelegt. Ergebnis: das **kleinste Kapital, bei dem alle T1-Kriterien erfüllt sind** („Mindestkapital“) |
| Regel für T3 | Das echte Startkapital darf nicht unter dem Mindestkapital liegen. Liegt Haruns Wunschbetrag darunter, ist T3 nicht empfehlbar | festgelegt |

## 3. Harte Verlustgrenzen und Limits (für alle Stufen, im Code)

Diese Startwerte gelten in Zeitmaschine, Paper und Live gleich. Die Zeitmaschine muss mit genau diesen Limits rechnen, sonst ist der Backtest nicht vergleichbar.

### Startwerte der Verlustgrenzen

| Limit | Daytrading | Swing | Herkunft und Begründung |
|---|---|---|---|
| Risiko pro Trade (Verlust bis zum Stop, in % des Kapitals) | **0,5 %** | **1,0 %** | [Annahme]. Positionsgröße = Kapital × Risiko ÷ Abstand Einstieg–Stop. Der Stop-Abstand kommt aus der ATR (Faktor legt die Strategie fest). Üblich sind 1–2 %, für eine unbewiesene Strategie mit kleinem Vorteil wähle ich weniger. Daytrading tradet häufiger, Verlustserien sind länger, darum die Hälfte. Rechnung [eigene Rechnung]: 10 Verluste in Folge kosten bei 0,5 % rund 4,9 %, bei 1 % rund 9,6 % |
| Mindest-Stop-Abstand | mindestens 1 × ATR. Ist der Stop enger, wird mit 1 × ATR gerechnet | gleich | [Annahme]: verhindert, dass ein sehr enger Stop riesige Positionen erzeugt |
| Höchste Positionsgröße | **25 %** des Kapitals | **20 %** des Kapitals | [Annahme]: Deckel, falls ATR sehr klein ist. Swing 5 × 20 % = 100 % investierbar |
| Höchstzahl offener Positionen | **4** | **5** | [Annahme]. Daytrading: passt zu T+1, jeder abgerechnete Dollar kann nur einmal pro Tag umschlagen ([belegt] T0 Abschnitt 4, Beispiel 4 × 500 $). Swing: Streuung ohne zu viele Fixkosten |
| Summe des offenen Risikos (alle Stops zusammen) | höchstens **2 %** | höchstens **5 %** | [eigene Rechnung]: 4 × 0,5 % bzw. 5 × 1 % |
| Tagesverlust-Limit (gegenüber Kapital bei Tagesbeginn, inkl. unrealisierter Verluste) | **1,5 %**: keine neuen Käufe mehr, alle Positionen werden geschlossen, Neustart am nächsten Handelstag | **3 %**: keine neuen Käufe an diesem Tag, bestehende Stops bleiben, Meldung an Harun | [Annahme]. Daytrading: drei volle Verlusttrades. Swing: Kurslücken über Nacht können einzelne Tage stärker treffen, deshalb höher, aber ohne Panikverkauf |
| Halbierungs-Regel | Drawdown erreicht 7,5 %: Risiko pro Trade wird automatisch halbiert, bis ein neuer Höchststand erreicht ist | gleich | [Annahme]: bremst Verlustserien, bevor der Not-Stopp greift |
| **Maximaler Drawdown (Not-Stopp)** | **15 %** vom Höchststand: alles schließen, Bot stoppt, **Neustart nur durch Harun** | **15 %**, gleich | [Annahme]. Liegt unter den Rückgängen des US-Aktienmarkts 2020 und 2022, der Bot soll ja weniger verlieren als der Markt. In T3 strenger, siehe Abschnitt 6 |
| Kein Nachkaufen | keine zweite Order in eine Position, die im Verlust ist | gleich | [Annahme]: Verlustpositionen „verbilligen“ ist der häufigste Weg zu großen Verlusten |
| Handelszeit | nur reguläre Börsenzeit (9:30–16:00 ET), keine Vor- oder Nachbörse. Daytrading schließt spätestens 15:50 ET | gleich (ohne Schließ-Regel) | [Annahme]: vor- und nachbörslich sind Kursspannen breit |

### Pause-Fenster um Wirtschaftstermine

Uhrzeiten [Annahme, nach allgemeinem Wissen, `rechercheur` bestätigt]: FOMC-Entscheid 14:00 ET, Pressekonferenz 14:30 ET. CPI und Arbeitsmarktbericht 8:30 ET (also vor Börsenstart).

| Termin | Daytrading | Swing |
|---|---|---|
| FOMC-Tag | keine neuen Käufe 13:30–15:00 ET | keine neuen Käufe an diesem Tag vor 15:00 ET |
| CPI-Tag, Arbeitsmarktbericht-Tag | keine neuen Käufe vor 10:00 ET (erste halbe Stunde) | keine neuen Käufe vor 10:00 ET |
| Handelstag **vor** FOMC, CPI, Arbeitsmarktbericht | normal | neue Käufe nur mit halber Positionsgröße (Position hält über den Termin) |
| Nachrichten-Signal „Pause“ (Bot-Modul Nachrichten) | keine neuen Käufe, bestehende Stops bleiben | gleich |

Begründung [Annahme]: Diese Termine verursachen die größten planbaren Kurssprünge. Wichtig für die Zeitmaschine: Sie darf nur **vorher angekündigte** Termine aus dem historischen Kalender nutzen. Unangekündigte Notfall-Sitzungen (z. B. März 2020) waren vorher nicht bekannt und dürfen im Backtest keine Pause auslösen, sonst ist das ein Look-Ahead-Fehler.

### Weitere harte Limits

| Limit | Festlegung |
|---|---|
| Was gekauft werden darf | nur US-Aktien (Wertpapiertyp Aktie), die **zum Order-Zeitpunkt** auf der aktuellen Halal-Liste stehen. Keine ETFs, Optionen, Futures, CFDs, Forex, Krypto, Anleihen ([belegt] Harun 2026-12-14) |
| Halal-Status unbekannt | gilt als **nicht erlaubt** (fehlende Fundamentaldaten = kein Kauf) |
| Halal-Liste veraltet | älter als 120 Tage seit letzter Aktualisierung: keine neuen Käufe [Annahme: Quartal plus Puffer für die Berichtssaison] |
| Aktie fällt aus der Liste | sofort kein Neukauf. Abbau bestehender Positionen nach Haruns Regel (offen in `halal/STANDARD.md`) |
| Nur Long | ein Verkauf darf nie größer sein als die gehaltene Stückzahl (sonst entstünde ein Leerverkauf) |
| Kein Margin | Käufe nur mit **abgerechnetem** Bargeld (T+1). Der Bot führt abgerechnetes und nicht abgerechnetes Geld getrennt. Kein Verkauf einer Aktie, die mit noch nicht abgerechnetem Geld gekauft wurde (Free-Riding-Schutz) |
| Keine Zinserträge | Zinsen auf Bargeld beim Broker werden, wenn möglich, abgeschaltet. Falls nicht möglich: Frage 5 an Harun |
| Schlüssel | nur in `bereiche/trading/bot/.env`, in `.gitignore`. Schlüssel und Konto ohne Auszahlungsrecht über die Schnittstelle. Paper- und Live-Zugang getrennt. Der Bot verweigert die Verbindung zum Live-Zugang, solange Harun keinen Live-Schalter gesetzt hat |
| Jeder Trade im Log | Zeit, Aktie, Richtung, Menge, Preis, Begründung (Signal), Halal-Status mit Datum der Liste, geplantes Risiko, Stop, Ergebnis aller Limit-Prüfungen |

## 4. T1 Backtest (Zeitmaschine)

### Daten und Aufteilung

| Abschnitt | Zeitraum | Wofür | Herkunft |
|---|---|---|---|
| Datenbasis | 2016-01 bis 2026-11, etwa 10,9 Jahre | Minutenbalken (Daytrading) und Tagesdaten (Swing) von Alpaca Basic, Fundamentaldaten aus SEC EDGAR | [belegt] T0 Abschnitt 5, Zeitraum [eigene Rechnung] |
| A: Entwicklung (In-Sample) | 2016-01 bis 2019-12 (4 Jahre) | Ideen entwickeln, frei anschauen. Kein SPUS-Vergleich nötig (SPUS existierte kaum) | [Annahme] |
| B: Walk-Forward | Testfenster 2020-01 bis 2024-12: **10 Fenster à 6 Monate**. Einstellen jeweils auf den **36 Monaten davor**, dann 6 Monate unbekannt testen, dann 6 Monate weiterrücken | Hauptprüfung, hier werden Varianten verglichen | [Annahme]: 36 Monate enthalten mehrere Marktphasen, 6 Monate sind lang genug für genug Trades pro Fenster. Enthält Crash 2020, Anstieg 2021, Bärenmarkt 2022 |
| C: Tresor | 2025-01 bis 2026-11 (etwa 23 Monate) | **ein einziger Endtest** pro Variante (Daytrading, Swing) mit eingefrorenen Regeln, eingestellt auf 2022-01 bis 2024-12 | [Annahme] |

Warum zwei Stufen? Wer 20 Varianten auf denselben Walk-Forward-Fenstern vergleicht und die beste nimmt, hat diese Fenster indirekt doch zum Aussuchen benutzt. Der Tresor ist der einzige wirklich saubere Test. **Ist der Tresor einmal angeschaut, ist er verbraucht.** Fällt die Variante dort durch, gibt es in diesen Daten keinen zweiten sauberen Test: T1 ist für diese Variante nicht erfüllt.

Die Einstell-Methode (welche Parameter, welcher Suchbereich, welches Zielmaß) wird pro Variante **vor** dem Walk-Forward festgeschrieben.

### Höchstzahl getesteter Varianten

| Regel | Wert | Herkunft |
|---|---|---|
| Varianten pro Haltedauer, ausgewertet auf Abschnitt B | höchstens **20** für Daytrading, höchstens **20** für Swing | [Annahme]: Mit jeder weiteren Variante steigt die Chance, dass die beste nur Glück ist. 20 lässt Raum für echtes Lernen, ist aber begrenzt |
| Was als Variante zählt | jede Regel-Kombination, die auf Abschnitt B ausgewertet wird. Parameter-Suche **innerhalb** der Einstell-Fenster zählt nicht extra, wenn die Methode vorher festgelegt war. Jede Änderung nach Ansicht von B-Ergebnissen ist eine neue Variante | festgelegt |
| Varianten-Register | der `trading-quant` trägt jede Variante **vor** ihrer Auswertung mit Datum, Regeln und Ergebnis ein (auch die schlechten). Fehlende Einträge = Kriterium nicht erfüllt | festgelegt |
| Tresor-Versuche | **1** pro Haltedauer | festgelegt |

### Kriterien T1 (gelten getrennt für Daytrading und Swing)

| Nr. | Kriterium | Daytrading | Swing | Herkunft und Begründung |
|---|---|---|---|---|
| 1.1 | **Pflicht:** Rendite nach allen Kosten über SPUS, Abschnitt B gesamt (2020–2024) | ≥ SPUS + 2 Prozentpunkte pro Jahr | gleich | [belegt] Harun-Pflicht, Puffer [Annahme] siehe Abschnitt 1 |
| 1.2 | **Pflicht:** Rendite nach allen Kosten über SPUS im Tresor | ≥ SPUS + 2 Prozentpunkte pro Jahr (auf Jahr umgerechnet) | gleich | wie 1.1 |
| 1.3 | Risikobereinigt (B und Tresor) | Sharpe-Quote ≥ SPUS und größter Drawdown ≤ SPUS | gleich | [belegt] Harun-Pflicht |
| 1.4 | Mindestzahl Trades in B | **≥ 500**, in jedem der 10 Fenster ≥ 40 | **≥ 200**, in jedem Fenster ≥ 15 | [eigene Rechnung]: Ob der Durchschnittsgewinn pro Trade wirklich über null liegt, zeigt grob: Durchschnitt ÷ Streuung × Wurzel(Anzahl) ≥ 2. Bei Daytrading ist das Verhältnis Durchschnitt zu Streuung typischerweise klein (um 0,09, [Annahme]) → etwa 500 Trades. Bei Swing etwas größer (um 0,14, [Annahme]) → etwa 200 Trades |
| 1.5 | Mindestzahl Trades im Tresor | ≥ 150 | ≥ 50 | [Annahme]: Tresor prüft „bricht nicht ein“, nicht den vollen Beweis |
| 1.6 | Größter Drawdown (B und Tresor) | ≤ 15 % | ≤ 15 % | gleich dem Not-Stopp: Ein Backtest, der den Not-Stopp auslöst, ist durchgefallen |
| 1.7 | Profit-Faktor nach Kosten (B) | ≥ 1,25 | ≥ 1,25 | [Annahme]: knapp über 1 reicht nicht, weil Kosten und Füllungen in der Wirklichkeit schwanken |
| 1.8 | Kosten-Stresstest: doppelte Slippage | weiterhin über SPUS (ohne die 2 Punkte Puffer) in B | gleich | festgelegt: Wer nur mit optimistischen Kosten gewinnt, gewinnt nicht |
| 1.9 | Stabilität über Teilperioden | in ≥ 5 von 10 Fenstern vor SPUS, kein Fenster mehr als 10 Prozentpunkte hinter SPUS | gleich | [Annahme]: Ein echter, aber kleiner Vorteil gewinnt nicht jedes Halbjahr. Ein einzelnes Glücksfenster darf das Gesamtergebnis aber nicht tragen |
| 1.10 | Keine Abhängigkeit von wenigen Treffern | ohne die besten 1 % der Trades weiterhin Gewinn nach Kosten. Keine einzelne Aktie bringt mehr als 20 % des Gesamtgewinns | gleich | [Annahme] |
| 1.11 | Parameter-Stabilität | jeder Hauptparameter ± 20 %: Ergebnis bleibt in der Mehrheit der Fälle über SPUS, keine „Nadelspitze“ | gleich | [Annahme]: Nur ein Wert funktioniert = Überanpassung |
| 1.12 | Korrektur für viele Versuche | Wahrscheinlichkeit, dass der Vorsprung gegenüber SPUS echt ist, nach Abzug des Glücks durch die Zahl getesteter Varianten (abgezinste Sharpe-Quote nach Bailey und López de Prado, auf tägliche Differenzrenditen Bot minus SPUS) ≥ 90 % | gleich | [Annahme] Schwelle |
| 1.13 | Monte-Carlo erfüllt | siehe nächste Tabelle | gleich | |
| 1.14 | Mindestkapital ausgewiesen | bei 2.000 / 5.000 / 10.000 / 25.000 $ gerechnet | gleich | Abschnitt 2 |
| 1.15 | Alle Pflicht-Prüfungen unten bestanden | ja | ja | |

### Monte-Carlo: 10.000 Läufe

**Monte-Carlo ersetzt Out-of-Sample nicht.** Die Läufe mischen nur die Ergebnisse neu, die schon da sind. Ist der Backtest überangepasst oder hat einen Look-Ahead-Fehler, sind alle 10.000 Läufe genauso falsch, nur schöner verteilt. Deshalb:

| Regel | Festlegung |
|---|---|
| Datengrundlage | **nur** Out-of-Sample-Ergebnisse (Abschnitt B, nach dem Tresor auch B + Tresor). Nie In-Sample |
| Methode für Rendite-Fragen | Block-Bootstrap: Blöcke von 20 Handelstagen aus den **täglichen** Renditen von Bot und SPUS **gemeinsam** (gleiche Tage) gezogen, mit Zurücklegen. Dazu Slippage je Lauf zufällig zwischen 1× und 2× Basis, zufälliger Startpunkt. Horizont 12 Monate |
| Wichtig | Nur die Reihenfolge der Trades zu mischen ändert die Endrendite praktisch nicht (die Summe bleibt gleich). Das taugt nur für die Drawdown-Frage, nicht für „Wie wahrscheinlich schlagen wir SPUS?“ |
| Nachweis | Zufalls-Startwert (Seed) wird protokolliert, Ergebnis ist wiederholbar |

| Was die 10.000 Läufe zeigen müssen (12-Monats-Horizont, je Variante) | Schwelle | Herkunft |
|---|---|---|
| Wahrscheinlichkeit, SPUS nach Kosten zu schlagen | **≥ 65 %** | [Annahme]: entspricht einem soliden, aber nicht außergewöhnlichen Vorsprung pro Risiko |
| Mittlerer Vorsprung (Median) vor SPUS | ≥ 2 Prozentpunkte | wie Pflicht-Puffer |
| Wahrscheinlichkeit eines Verlusts (Endkapital unter Startkapital) | **≤ 20 %** | [Annahme] |
| Drawdown im 95-%-Fall (in 95 von 100 Läufen kleiner) | **≤ 20 %** | [Annahme] |
| Wahrscheinlichkeit, den 15-%-Not-Stopp innerhalb von 12 Monaten auszulösen | **≤ 10 %** | [Annahme]: Sonst ist der Not-Stopp nicht Ausnahme, sondern Erwartung |

### Pflicht-Prüfungen gegen Fehler (prüft der risiko-manager selbst)

| Prüfung | Was genau | Bestanden, wenn |
|---|---|---|
| Look-Ahead: Zeitreise-Test | Backtest einmal mit Daten nur bis Stichtag D, einmal mit allen Daten | alle Entscheidungen bis D sind identisch (5 Stichtage) |
| Look-Ahead: Signal-Zeitpunkt | Signale nur aus abgeschlossenen Balken, Ausführung frühestens im nächsten Balken. Tageswerte (z. B. Tages-ATR) im Daytrading nur vom Vortag | Code-Durchsicht und Test |
| Look-Ahead: Kennzahlen über die ganze Historie | keine Normierung (Mittelwerte, Ränge) über den Gesamtzeitraum, nur über Vergangenheit | Code-Durchsicht |
| Look-Ahead: Kursbereinigung | Filter auf Kursniveau (≥ 5 $) und Gebühren pro Aktie mit **damaligen, unbereinigten** Kursen. Bereinigte Kurse nur für Renditen | Test |
| Halal historisch | Halal-Status zu jedem Tag aus den Geschäftsberichten, **die an diesem Tag schon veröffentlicht waren** (Einreichungsdatum bei EDGAR, nicht Ende des Berichtsquartals) | Stichprobe von 30 Trades durch mich nachgerechnet: **0** Trades in zu dem Zeitpunkt nicht erlaubten Aktien |
| Halal-Standard geändert | wird der Standard vor T3 endgültig anders bestätigt als AAOIFI vorläufig, laufen B und Tresor mit der neuen Liste neu. Kriterien müssen weiter halten. Neuer Lauf zählt nicht als neue Variante | festgelegt |
| Survivorship | Aktienliste zu jedem Tag so, wie sie damals war, einschließlich später aus der Börse genommener Firmen (Liste aus EDGAR) | Bericht: Anteil der damaligen Aktien ohne Kursdaten. Über 5 %: Strafrechnung (fehlende Aktien gelten zum letzten Kurs als mit −50 % verkauft, falls gehalten) und Kriterien müssen trotzdem halten |
| IEX-Datenlage | siehe Abschnitt „Datenlage“ unten | alle drei Prüfungen bestanden |
| Datenlücken | fehlende Balken werden **nicht** mit alten Kursen aufgefüllt, um Füllungen zu erzeugen. Bericht: Anteil fehlender Minuten je Aktie | keine Füllung in einem fehlenden Balken |
| T+1 im Backtest | Zeitmaschine rechnet mit abgerechnetem Bargeld wie im echten Cash-Konto | Test: kein Kauf mit nicht abgerechnetem Geld |
| Limits im Backtest | alle Limits aus Abschnitt 3 aktiv, inkl. Pause-Fenster | Test |

### Datenlage bei 0 € Budget: was sie bedeutet

| Schwäche | Folge für die Belastbarkeit | Pflicht-Prüfung dagegen |
|---|---|---|
| Alpaca Basic: Minutenbalken laut T0 nur von **IEX**, einer Börse mit kleinem Marktanteil ([belegt] T0 Abschnitt 5) | Bei weniger gehandelten Aktien fehlen viele Minuten, Kurse können vom Gesamtmarkt abweichen, das Volumen ist nur ein Bruchteil. Signale, die auf Volumen beruhen, sind verzerrt. Füllungen wirken genauer, als sie sind | (1) Nur Aktien, bei denen ≥ 90 % der Handelsminuten einen IEX-Balken haben [Annahme]. (2) Keine Signale aus absolutem Volumen, relatives Volumen nur nach Abgleich. (3) Abgleich: 20 Aktien × 20 Tage, IEX-Minutenbalken gegen Gesamtmarkt-Tagesdaten (Eröffnung, Schluss, Hoch, Tief), Abweichungen berichtet |
| Widerspruch prüfen | T0 nennt „nur IEX“ und „letzte 15 Minuten gesperrt“. Die 15-Minuten-Sperre spricht dafür, dass die **Historie** vielleicht doch alle Börsen (SIP) enthält | `trading-entwickler` prüft per Abfrage, welche Quelle die Historie liefert, und dokumentiert es. Wenn SIP verfügbar: SIP nutzen |
| Keine sichere Historie für Firmen, die nicht mehr gelistet sind (unklar, ob Alpaca sie liefert) | Survivorship-Bias: Ergebnisse zu gut, vor allem bei Swing | Survivorship-Prüfung oben |
| Fundamentaldaten aus EDGAR haben Lücken und Fehler | Halal-Status teils falsch oder unbekannt | Unbekannt = nicht erlaubt. Stichproben durch mich (Abschnitt 4 und Halal-Kontrolle) |
| Nur 10,9 Jahre Minutendaten, SPUS erst ab etwa 2020 | wenige Marktphasen, nur etwa 7 Jahre Benchmark-Vergleich | Stabilitätskriterium 1.9, Tresor |
| Paper-Simulator nutzt dasselbe Kostenmodell wie der Backtest | Paper prüft dann vor allem den Code, nicht die echten Füllungen | siehe T2: Broker-Paper-Konto bevorzugt, echte Kosten erst in T3 messbar |

**Ehrliche Einschätzung:** Mit diesen Daten ist ein bestandenes T1 ein notwendiger, kein ausreichender Nachweis. Besonders Daytrading-Ergebnisse auf IEX-Minutenbalken sind mit Vorsicht zu lesen. Kaufbare Vollmarkt-Daten (T0: 99 oder 199 $ pro Monat) wären besser, kosten aber Geld und brauchen Freigabe.

## 5. T2 Paper-Trading

Beginnt erst, wenn T1 für die Variante laut Gutachten erfüllt ist. Probeläufe der Technik vorher zählen nicht.

| Nr. | Kriterium | Daytrading | Swing | Herkunft und Begründung |
|---|---|---|---|---|
| 2.1 | Dauer | **≥ 3 Monate** | **≥ 3 Monate** | [belegt] Harun/Roadmap |
| 2.2 | Mindestzahl Trades | **≥ 100** | **≥ 30** | [Annahme]: genug, um Signal-Übereinstimmung und Kosten pro Trade zu messen (nicht, um den Vorteil zu beweisen, das macht T1). Nicht erreicht nach 3 Monaten: Verlängerung bis höchstens 6 Monate, dann „nicht erfüllt“ |
| 2.3 | Ablauf | echtzeitnahe Daten, Orders an das **Paper-Konto des Brokers** (IBKR), alle Limits aktiv | gleich | festgelegt. Nur eigener Simulator: T2 gilt als „eingeschränkt“ und wird im Gutachten so benannt |
| 2.4 | **Abweichung Paper gegen Backtest: Signale** | Schatten-Backtest: Zeitmaschine läuft mit demselben Code über denselben Zeitraum. ≥ 95 % der Trades stimmen überein (gleiche Aktie, gleicher Tag, Richtung) | gleich | [Annahme]: Abweichungen zeigen Code- oder Datenfehler |
| 2.5 | **Abweichung: Kosten pro Trade** | gemessene Gebühren plus Slippage im Durchschnitt ≤ **1,5 ×** Modellannahme | gleich | [Annahme]. Liegt es darüber: T1-Abschnitt B mit den gemessenen Kosten neu rechnen, Kriterien müssen trotzdem halten (das ist strenger, kein Retten) |
| 2.6 | **Abweichung: Ergebnis** | Paper-Rendite liegt im Band zwischen 5 % und 95 % der Monte-Carlo-Verteilung für dieselbe Dauer. Trefferquote höchstens 10 Prozentpunkte vom Backtest entfernt | gleich | [Annahme] |
| 2.7 | **Pflicht:** nach allen Kosten vor SPUS im selben Zeitraum | ja | ja | [belegt] Pflicht. Vorher festgelegt: Liegt der Bot nach 3 Monaten hinter SPUS, aber innerhalb des Bands aus 2.6, **einmalige** Verlängerung um 3 Monate. Nach 6 Monaten hinter SPUS: nicht erfüllt, Empfehlung: Beenden |
| 2.8 | Drawdown | ≤ Drawdown im 95-%-Fall aus Monte-Carlo, Not-Stopp (15 %) nie ausgelöst | gleich | festgelegt |
| 2.9 | Regelverstöße | **0** Halal-Verstöße, **0** Limit-Verstöße, **0** Käufe mit nicht abgerechnetem Geld | gleich | festgelegt |
| 2.10 | Log vollständig | 100 % der Orders, Füllungen und Abbrüche im Journal, täglicher Abgleich mit dem Broker ohne Differenz | gleich | festgelegt |
| 2.11 | Sicherheitsfunktionen | **jede** Funktion aus der Checkliste (Abschnitt 8) im Paper-Betrieb einmal ausgelöst und mit Log nachgewiesen | gleich | festgelegt |

## 6. T3 Live klein

| Punkt | Festlegung | Herkunft |
|---|---|---|
| Vorbedingungen | T2 für die Variante erfüllt. Halal-Standard endgültig bestätigt. Für Daytrading: Freigabe 2 mit „erlaubt“ beantwortet. Steuer-Rechtsfragen geklärt. Konto und Schlüssel ohne Auszahlungsrecht (Nachweis durch Harun). Live-Schalter setzt nur Harun | [belegt] Roadmap, Goldene Regeln |
| Betrag | legt Harun fest, aber nicht unter dem Mindestkapital aus T1 | [belegt] Harun, Regel aus Abschnitt 2 |
| Dauer | **≥ 6 Monate** | [Annahme]: „mehrere Monate stabil“ aus der Roadmap, mit echten Füllungen braucht es mehr Zeit als Paper |
| Mindestzahl Trades | wie T2 (100 / 30) | [Annahme] |
| Tagesverlust-Limit | wie Abschnitt 3 (1,5 % / 3 %) | |
| Drawdown-Grenze | **10 %** des T3-Kapitals: alles schließen, Bot stoppt, Neustart nur durch Harun | [Annahme]: strenger als Paper, weil echtes Geld und unbekannte Ausführung |
| Echte Kosten | gemessene Kosten pro Trade ≤ 1,5 × Modell (wie 2.5) | |
| Pflicht | nach allen Kosten (inkl. Daten und Abos) vor SPUS über die T3-Dauer | [belegt] Pflicht |
| Bericht | monatlich an Harun: Rendite, SPUS, Drawdown, Kosten, Verstöße | festgelegt |

## 7. T4 Erhöhung

| Punkt | Festlegung | Herkunft |
|---|---|---|
| Voraussetzung | ≥ 6 Monate T3 mit allen Kriterien erfüllt, **und Haruns ausdrückliche Zustimmung** | [Annahme] Dauer, Zustimmung [belegt] |
| Schrittgröße | höchstens Verdopplung pro Schritt | [Annahme]: Kosten, Füllungen und eigenes Verhalten ändern sich mit der Größe |
| Dauer pro Schritt | ≥ 3 Monate mit allen T3-Kriterien, bevor der nächste Schritt vorgeschlagen wird | [Annahme] |
| Obergrenze | legt Harun fest | |
| Rückstufung | Verletzung eines Limits oder Benchmark verfehlt: zurück auf die vorige Größe, Meldung an Harun | festgelegt |

## 8. Sicherheits-Checkliste (je mit Testnachweis)

Status je Punkt im Gutachten: erfüllt / nicht erfüllt / ungeprüft. „Automatischer Test“ heißt: Test im Code, den ich selbst ausführe. „Probe im Betrieb“ heißt: im Paper-Betrieb wirklich ausgelöst, mit Log-Auszug.

| Nr. | Funktion | Muss können | Nachweis |
|---|---|---|---|
| S1 | Risiko pro Trade | Order mit Risiko über dem Limit wird blockiert | automatischer Test |
| S2 | Positionsgröße, offene Positionen, Summen-Risiko | jede Überschreitung blockiert | automatischer Test |
| S3 | Tagesverlust-Limit | nach Erreichen keine neuen Käufe, Daytrading schließt alles | automatischer Test + Probe im Betrieb (künstlich gesetzter Verlust) |
| S4 | Not-Stopp bei 15 % Drawdown | Bot stoppt und kann sich **nicht selbst** wieder starten, nur über eine Freigabe-Markierung von Harun | automatischer Test (Neustart-Versuch scheitert) |
| S5 | Halal-Prüfung vor jeder Order | nicht erlaubte, unbekannte oder veraltete Einstufung wird blockiert | automatischer Test mit gesperrter Aktie, unbekannter Aktie, veralteter Liste. Mein Umgehungsversuch scheitert |
| S6 | Nur Long, kein Margin, kein Free Riding | Verkauf über Bestand blockiert, Kauf über abgerechnetes Geld blockiert, Verkauf vor Abrechnung des Kaufgelds blockiert | automatischer Test |
| S7 | Nur Aktien, nur reguläre Handelszeit | Option, ETF, Krypto, Vor-/Nachbörse blockiert. Zeiten nach Börsenkalender in ET, auch in den Wochen der versetzten Zeitumstellung | automatischer Test |
| S8 | Pause-Fenster | an FOMC-, CPI-, Arbeitsmarkt-Tagen keine neuen Käufe im Fenster | automatischer Test mit Kalendertag |
| S9 | **Not-Aus** | ein Befehl stoppt neue Orders, storniert offene Orders und schließt (Daytrading) bzw. handelt nach Haruns Regel (Swing, Frage 4) in höchstens 60 Sekunden. Funktioniert auch, wenn Dashboard oder Melder ausgefallen sind | Probe im Betrieb, Zeit gemessen |
| S10 | Wächter: Datenfehler | erkennt veraltete Kurse (kein neuer Kurs > 60 s bei gehaltener Aktie), fehlende Balken (> 3 Minuten in Folge), Ausreißer (> 8 % Sprung in einer Minute ohne Bestätigung durch zweite Quelle), Kurse ≤ 0, falsche Zeitreihenfolge. Folge: keine neuen Käufe, Meldung | automatischer Test mit eingespielten Fehlerdaten + Probe im Betrieb. Schwellen [Annahme] |
| S11 | Wächter: Verbindungsabbruch | Broker-Verbindung > 60 s weg: keine neuen Orders. Nach Wiederverbindung zuerst Abgleich der Positionen mit dem Broker, erst dann weiter | Probe im Betrieb (Gateway beenden). Schwelle [Annahme] |
| S12 | Wächter: ungewöhnlicher Verlust | Einzeltrade verliert mehr als 2 × geplantes Risiko, oder 2/3 des Tagesverlust-Limits innerhalb von 30 Minuten, oder Kontostand im Journal weicht > 0,5 % vom Broker ab, oder eine Position fehlt/ist zu viel. Folge: Pause, Meldung | automatischer Test + Probe im Betrieb. Schwellen [Annahme] |
| S13 | Melder (ntfy) | meldet vor jedem Trade-Abschluss: was, warum, Risiko in %. **Keine** Kontonummer, keine Schlüssel, keine Zugangsdaten, kein absoluter Kontostand (nur %). Thema-Name zufällig und lang (≥ 32 Zeichen), weil öffentliche ntfy-Themen von jedem gelesen werden können, der den Namen kennt. Melder nicht erreichbar > 10 Minuten: keine neuen Käufe (Schließen bleibt erlaubt) | automatischer Test, der alle Nachrichten auf Kontonummern, Schlüssel und Dollar-Beträge durchsucht + Probe im Betrieb |
| S14 | Schlüssel | `.env` in `.gitignore` (Prüfung mit `git check-ignore`), kein Schlüssel in der gesamten Git-Historie (Suche), Live-Zugang ohne Haruns Schalter gesperrt, Schlüssel ohne Auszahlungsrecht | automatischer Test + Nachweis durch Harun (Kontoeinstellung) |
| S15 | Journal | jede Order mit allen Feldern aus Abschnitt 3, täglicher Abgleich mit Broker ohne Differenz | automatischer Test + Abgleich-Log |
| S16 | Dashboard | zeigt keine Schlüssel, Kontonummern oder Zugangsdaten | Durchsicht durch mich |

Vor T1-Gutachten müssen S1–S8, S14, S15 (soweit in der Zeitmaschine) erfüllt sein. Vor Start T2 alle automatischen Tests. Für T2 „erfüllt“ alle Proben im Betrieb.

## 9. Abbruchkriterien je Stufe

| Stufe | Abbruchkriterium | Folge |
|---|---|---|
| T0 | Kein Broker mit Cash-Konto ohne Margin und Schnittstelle für Wohnsitz DE, oder Harun verneint die Grundsatzfrage für beide Varianten | Bereich beenden ([belegt] Roadmap) |
| T1 | Nach 20 Varianten schlägt keine Variante einer Haltedauer SPUS in Abschnitt B, oder die gewählte Variante fällt im Tresor durch, oder Frist 2027-03-14 verstrichen | **Empfehlung: Beenden** für diese Haltedauer. Gilt das für Daytrading **und** Swing: **Empfehlung: Beenden** für den Bereich |
| T1 | Mindestkapital liegt über dem, was Harun einsetzen will | Empfehlung: Beenden (oder Harun entscheidet über mehr Kapital, nicht über lockerere Kriterien) |
| T2 | nach 6 Monaten hinter SPUS (2.7), Drawdown-Grenze verletzt, Halal- oder Limit-Verstoß mit Ursache im Code, der sich nicht beheben lässt | **Empfehlung: Beenden** für diese Variante. Ein behobener Code-Fehler startet T2 neu von vorn |
| T3 | Tagesverlust- oder Drawdown-Grenze (10 %) verletzt, oder nach 6 Monaten hinter SPUS nach allen Kosten | Stopp, **Empfehlung: Beenden**. Neustart nur auf Haruns Entscheidung |
| T4 | wie T3 | zurück auf vorige Größe, bei erneutem Verstoß Empfehlung: Beenden |
| alle | ein Trade in einer zu dem Zeitpunkt nicht erlaubten Aktie im Paper- oder Live-Betrieb | sofortiger Stopp, Ursache finden, Meldung an Harun |

## 10. Fragen an Harun

1. **Verlustgrenzen:** Passen diese Startwerte? Risiko pro Trade 0,5 % (Daytrading) bzw. 1 % (Swing), Tagesverlust 1,5 % bzw. 3 %, Not-Stopp bei 15 % Rückgang (danach startest nur du neu), im Echtgeld-Test 10 %.
2. **Kapital:** Ist 5.000 $ als Spielgeld für den Paper-Test in Ordnung? Und grob: Wirst du später eher unter 5.000 $, 5.000–10.000 $ oder mehr einsetzen? Bei kleinem Kapital fressen die Gebühren fast alles (Tabelle in Abschnitt 2).
3. **Vorsprung:** „Besser als SPUS“ heißt hier mindestens 2 Prozentpunkte pro Jahr mehr, als Puffer für Rechenfehler und Steuern. Einverstanden?
4. **Not-Aus beim Swing-Trading:** Soll der Not-Aus alle Aktien sofort verkaufen, oder nur neue Käufe stoppen und die Stops stehen lassen?
5. **Zinsen beim Broker:** Falls der Broker auf Bargeld automatisch Zinsen zahlt und man das nicht abschalten kann: spenden, oder lieber einen anderen Weg suchen?
