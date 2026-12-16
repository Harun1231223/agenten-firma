# Prüfung Zeitmaschine und echte Halal-Historie (risiko-manager, 2026-12-16)

Geprüft: `bot/ZEITMASCHINE-BERICHT.md` (Prüfpunkte 1–7), `bot/HALAL-HISTORIE-BERICHT.md`, Code `tradingbot/zm_*.py`, `zeitmaschine_lauf.py`, `zeitmaschine_halal.py`, `edgar.py`, `marktkap.py` (Commit 2996fd5), Engine-Änderungen, Terminkalender. Grundlage: `risiko/KRITERIEN.md` (bestätigt, Freigabe 20), `halal/STANDARD.md` (AAOIFI vorläufig). Nicht erneut geprüft: was in `PRUEFUNG-GERUEST-2026-12-15.md` und `NACHPRUEFUNG-GERUEST-2026-12-15.md` schon abgenommen war.

Kein Code, keine Strategie, kein Register, kein Tresor angefasst. Kein Walk-Forward gestartet. Keine Rendite, keine Kennzahl aus Abschnitt A oder B angesehen.

## 0. Urteil

**Walk-Forward nicht freigegeben, vorher: Z1 bis Z8 (Abschnitt 5).**

Die Zeitmaschine selbst ist sauber gebaut: kein Look-Ahead in Kursen, Splits, Signalen und Füllungen. Das habe ich auf echten Daten nachgewiesen (Abschnitt 1). Der Fehler sitzt in den Eingaben: Die Halal-Historie stuft Firmen mit hohen Schulden als erlaubt ein, weil fehlende Schulden-Angaben als null gelten (AbbVie mit 82 Mrd. $ Schulden steht 2020 bis 2022 als „erlaubt“ drin). Dazu kommen zwei kleine Zeitfehler (Halal und Fed-Notfalltermine) und eine Auswertung, die Fenster ohne Einstellung still weglässt. Ein Lauf auf diesem Stand würde einen Varianten-Platz verbrauchen und ein Ergebnis liefern, das ich nicht abnehmen könnte.

## 1. Was ich selbst gemacht habe

| Prüfung | Ergebnis |
|---|---|
| Testsuite `pytest_lauf.py -q` | **427 passed**, 0 xfail (207 s). Meine Umgehungstests N1–N3 laufen jetzt als normale Tests grün: N1–N3 sind behoben |
| **Zeitreise auf echten SIP-Daten** (Abschnitt A, 15 Symbole, Halal = Testdaten): Lauf mit allen Daten gegen Lauf mit Daten, die nach Stichtag D enden. Bei Daytrading zusätzlich **innerhalb des Tages abgeschnitten** (ab Minute M am Tag D fehlt alles) | **10 von 10 identisch.** S01: 5 Stichtage 2017-05-15 bis 2018-05-15, 32 bis 174 Füllungen vor der Grenze gleich, Eigenkapital jeden Tag vor D gleich. D03: Schnitt um 9:50, 10:05, 10:20, 10:40 und ein ganzer Tag, 78 bis 442 Füllungen gleich. Damit sind auch der Daytrading-Vorfilter (liest den ganzen Tag, um Aufrufe zu sparen) und jede Normierung über den Gesamtzeitraum ausgeschlossen. Skript: Scratchpad, wiederholbar |
| Halal-Stichprobe von Hand aus `edgar\roh` und `kurse.sqlite` (eigene Rechnung der Marktkapitalisierung, unabhängig vom Code) | 6 Einreichungen, Tabelle in Abschnitt 3 |
| Schulden-Lücken über alle 11.017 Einreichungen (eigene Heuristik) | 50 Einreichungen, 11 Symbole in B betroffen (Abschnitt 3) |
| Rückprüfung des Szenarios „Zins vortragen“ an Berichten mit bekanntem Zinsertrag | 2 von 1.189 zu locker (Abschnitt 4) |
| Wirkung langfristiger Zinspapiere (nicht in `ANLAGEN_TAGS`) | 0 Statuswechsel 2020–2024 |
| Download-Log nach Schlüsseln durchsucht, Host-Sperre `daten._get` | 0 Fundstellen, nur Marktdaten-Host |

## 2. Teil A: Zeitmaschine (Prüfpunkte 1–6)

| Nr. | Prüfpunkt | Status | Befund |
|---|---|---|---|
| 1 | Look-Ahead Kurse und Signale: Wachhund, Zeitreise, `Verlauf.stelle`, Vorfilter, Tageswerte nur Vortag | **erfüllt** | Code: `stelle(bars_bis, splits_bis)` bereinigt nur mit Ex-Datum ≤ Stichtag, Daytrading `stelle(vor, tag)`, `TagMinuten.bis(m+1)` gibt nur abgeschlossene Balken, `TagesTracker.daten(heute)` nur Tage davor. Zeitreise auf echten Daten siehe Abschnitt 1 |
| 1a | Look-Ahead Halal-Zeitpunkt | **nicht erfüllt** (Z2) | `HalalHistorie.pruefe`: Einreichung gilt ab 0:00 Uhr des Einreichungstags (`x[0] <= heute`). Die meisten 10-Q/10-K gehen nach Börsenschluss ein. 2020–2024 gibt es **138 Übergänge zu „erlaubt“ am Einreichungstag (55 Symbole)**: an diesen Tagen kann Daytrading eine Aktie kaufen, deren Freigabe erst abends bekannt wurde |
| 1b | Look-Ahead Terminkalender (Restauflage R4) | **nicht erfüllt** (Z3) | `terminkalender.json` führt die unangekündigten Fed-Aktionen 2020-03-03 (Bekanntgabe 10:00), 2020-03-15 (Sonntag), 03-19, 03-23, 03-31, 08-27 und 2019-10-04 als ganztägige FOMC-Tage. Folge im Backtest: Swing pausiert schon am Vorabend, das Risiko-Modul halbiert am Vortag, Daytrading halbiert ab 9:30. Das ist Wissen, das es damals nicht gab, und es fällt genau in den Crash März 2020. KRITERIEN Abschnitt 3 verbietet das ausdrücklich |
| 2 | Engine-Änderungen | **erfüllt** | `split_anwenden`: Stückzahl × Faktor, Preise ÷ Faktor, Bruchteil zum Kurs nach dem Split als abgerechnetes Bargeld, richtig. `markt.daten` mit 35 Tagen gleichwertig (ATR 15, Volumen 20, offener Tag wird angehängt). `hoechststand_datei_nur_bei_aenderung` schreibt weiter bei Abweichung, defekte Datei setzt weiter `hoechststand_defekt`. Uhr läuft nur vorwärts, Balken in falscher Reihenfolge werden trotzdem verarbeitet |
| 3 | Ausführungsregeln | **erfüllt** | Swing füllt frühestens 9:32/9:33 statt Eröffnungsauktion, Daytrading einen Balken später als KRITERIEN verlangt. Beides strenger. **Zusätze ×0,98 und 2 $ Reserve bestätige ich als zulässig** (wirken nur senkend). Sie müssen dann auch im Paper-Betrieb gelten, sonst sinkt die Übereinstimmung im Schatten-Backtest (2.4). Fensterende verkauft mit Kosten, ungefüllte Orders werden verworfen und im Journal protokolliert |
| 4 | Register und Tresor | **teilweise** (Z6) | Tresor richtig: nur nach B, Bestätigungstext, Versuch wird vor dem Lauf verbraucht, Zugriff nur mit Freigabe C. Lücke bei B: `freigabe_b` gibt eine schon ausgewertete Variante erneut frei. `walkforward` rechnet dann, **schreibt die Ergebnisdatei** und scheitert erst danach an `b_eintragen`. Wer Halal-Datei, Universum oder Kalender ändert und neu startet, sieht B ein zweites Mal, ohne dass es gezählt wird. Die Lauf-Einstellungen (Halal-Datei, Symbolliste, Kalender, Code-Stand) stehen nicht im Register |
| 5 | Monte-Carlo und abgezinste Sharpe | **Formeln erfüllt**, Eingaben nicht (Z4, Z5) | Block-Bootstrap: Bot und SPUS auf denselben Tagen, Blöcke 20, mit Zurücklegen, Slippage-Faktor 1–2× je Lauf, Horizont 252, Seed 20261215, alles richtig. DSR-Formeln stimmen mit Bailey/López de Prado 2014 überein. Aber: `trial_sharpes` wird nie übergeben (immer asymptotische Varianz), und N ist die Zahl **zum Zeitpunkt des Laufs** statt beim Urteil (K2) |
| 6 | Daten und Download | **erfüllt** | Nur `data.alpaca.markets`, Schlüssel nur im Header, Log ohne Schlüssel. Symbol-Wiederverwendung `CA`: Halal-Daten enden mit der alten Firma, nach 120 Tagen gesperrt, also nicht kaufbar. Universum hängt aber vom Download-Stand ab (heute 126 von 193 fertig), siehe Z7 |
| – | Neubewertung S1, S2, S3, S6 (automatische Tests) | **erfüllt** | N1 (Zukunftszeit), N2 (Kurs-Fälschung), N3 (Aufstocken) behoben, meine Tests grün. Die Zeitmaschine übergibt Tagesschlusskurse mit `vertraut=True`. Sie kommen aus den Daten, nicht vom Aufrufer, also zulässig. „Probe im Betrieb“ für S3 bleibt T2 |
| – | **Kriterium 1.9, Lesart** | **bestätigt** | „mehr als 10 Pp hinter SPUS“ = Differenz der Gesamtrenditen des 6-Monats-Fensters, nicht auf das Jahr hochgerechnet. Das ist die wörtliche Lesart. Ich lege sie hiermit vor jedem B-Ergebnis fest. Aber: ein Fenster ohne Einstellung wird heute als 0 gezählt und besteht damit (Z4) |
| – | **Kriterium 1.11, Raster-Näherung** | **akzeptiert** | ± ein Rasterschritt statt ± 20 %: RSI 50 % und ORB-Spanne 67/100 % sind härter als 20 %, Stop 17 % etwas weicher. Als Prüfung zulässig, im Gutachten als Näherung zu benennen. Wer genauer will: der quant registriert die Punkte Stop 2,4/3,6 **vor** B (K8) |

## 3. Teil B: Halal-Historie

### Zeitpunkt
- `veroeffentlicht` = `filed` aus companyfacts: richtig. Marktkapitalisierung nur mit Kursen **vor** dem Einreichungstag: im Code geprüft und in der Stichprobe bestätigt (AAPL: Kurs vom 29.10. für die Einreichung vom 30.10.). Splits nur mit Ex-Datum ≤ Stichtag: richtig (NVDA unten).
- Offen: Gültigkeit ab Einreichungstag 0:00 Uhr (Z2).

### Stichprobe von Hand (Rohdaten `edgar\roh`, Kurse `kurse.sqlite`, eigene Rechnung)

| Einreichung | Marktkap. eigene Rechnung (Stichtag / 36-M-Mittel) | Code | Schulden roh | Schulden in der Datei | Befund |
|---|---|---|---|---|---|
| AAPL 10-K 2020-10-30 | 1.960,6 / 1.090,9 Mrd. (17,0018 Mrd. Aktien × 115,32 $; Split 4:1 vom 31.08. richtig) | identisch | 98,667 + 8,773 + 4,996 (CP) = 112,436 | 112,436 | **richtig.** Zinsanlagen 38,016 + 52,927 = 90,943, Zins 3,763 / Umsatz 274,5 = 1,4 %. Quoten 10,3 % / 8,3 % / 1,4 % → erlaubt |
| GOOGL 10-Q **2022-07-27** (nicht 07-26) | 1.373,5 / 1.315,3 Mrd. (Ersatz-Aktienzahl 13,078 Mrd. alle Gattungen × 105,02 $, nach Split 20:1) | identisch | `LongTermDebtAndCapitalLease…IncludingCurrentMaturities` 14,966 | **0** (nur CommercialPaper = 0 gefunden) | Marktkap. richtig, **Schulden falsch**. Status bleibt erlaubt (1,1 %) |
| NVDA 10-Q 2021-08-20 | 494,95 / 213,58 Mrd. (623 Mio. Aktien vom Mai × 4 wegen Split 20.07.) | identisch | `LongTermDebt` 11,943 (= Noncurrent 10,943 + Current 1,0) | **23,886** | **doppelt gezählt** (strenger). Status bleibt erlaubt |
| ABBV 10-Q 2021-08-02 | Datei: 205,5 / 143,9 Mrd. | – | `LongTermDebtAndCapitalLeaseObligations` 74,237 + Current 7,884 = 82,1 | **0,017** (nur ShortTermBorrowings) | **Falsch erlaubt.** Echte Quote 82,1 / 143,9 = 57 % → nicht erlaubt. Ebenso die 10-Qs 2020-08 bis 2022-11 (8 Einreichungen) |
| XOM 10-K 2023-02-22 (alte CIK 34088) | Datei: 452,6 / 277,7 Mrd. | – | 40,559 + 0,634 + 0,181 ≈ 41,4 | **0,255** | Teilsumme. Status zufällig richtig (14,9 % < 30 %) |
| CELG 10-K 2019-02-26 | Datei: 63,5 / 78,9 Mrd. | – | – | 39,5 (Vorquartal 20,2) | vermutlich doppelt gezählt (strenger) |

**Ursache (Z1):** `edgar.parse_companyfacts` summiert alle vorhandenen Tags aus `SCHULDEN_TAGS`. Fehlt das Haupt-Tag, weil die Firma `LongTermDebtAndCapitalLeaseObligations` oder `DebtCurrent` nutzt, gilt die Summe der übrigen (oft 0 $ Commercial Paper) als vollständige Schuld. Das lockert den Standard. Umgekehrt zählt `LongTermDebt` zusammen mit `…Noncurrent` + `…Current` doppelt. Bei den Zinsanlagen gibt es dasselbe Muster (ABBV 3 Einreichungen).

**Ausmaß (eigene Heuristik, Untergrenze):** Erlaubte Einreichungen, bei denen die Schuld unter der Hälfte des Werts einer höchstens 400 Tage älteren Einreichung liegt und der ältere Wert die 30-%-Grenze reißt: **50 Einreichungen, davon in B: ABBV 8, INTC 4, QCOM 4, UBER 3, EBAY 3, CVS 2, AVGO, NTAP, ABT, WMT, TMUS je 1.** Rund 1.800 erlaubte Wertpapier-Tage 2020–2024 (3,9 %) wären fraglich. Firmen, die **nie** das Haupt-Tag nutzen (XOM), fängt die Heuristik nicht. Die Zahl ist also eine Untergrenze. ABBV ist ein großer Pharmawert, ein Treffer in der 30-Trades-Stichprobe ist wahrscheinlich.

### Neue Tags, Split-Anpassung, Ersatz-Aktienzahl (lockern sie den Standard?)
| Änderung | Urteil |
|---|---|
| Zinsertrag: 4 weitere Brutto-Tags | **lockert nicht.** Alle brutto, `…AndDividend` und `InterestAndOtherIncome` enthalten mehr als Zins (strenger). Mehrere Tags derselben Einreichung werden addiert (strenger). Grenze 5 % war in der Stichprobe nie knapp |
| Umsatz `…IncludingAssessedTax` | lockert minimal (Verbrauchsteuern erhöhen den Umsatz, Zinsquote sinkt). Betrifft VLO, CRWD, ohne Wirkung auf den Status. Hinnehmbar |
| Split-Anpassung `_kap` | **richtig.** Nur `filed < ex ≤ Kursdatum ≤ Stichtag`. `echte_splits` verwirft 7 krumme Faktoren (Abspaltungen APD, DELL, DHR, HLT, HON). Bei HLT steckt ein 1:3-Reverse-Split darin (Marktkap. Anfang 2017 zu groß, also lockerer). HLT ist wegen Branche „Hotels“ ohnehin gesperrt: ohne Wirkung |
| Ersatz-Aktienzahl (`CommonStockSharesOutstanding` zum Berichtsende) | **lockert den Standard nicht.** Die Zahl ist mit der Einreichung veröffentlicht, also kein Look-Ahead. Bei GOOGL ist sie die Summe aller Gattungen, für die Marktkapitalisierung üblich. 1.620 erlaubte Tage mehr (45.181 statt 43.561), 7 Symbole |
| Zinsanlagen ohne langfristige Wertpapiere (`MarketableSecuritiesNoncurrent`) | lockert im Prinzip (AAPL hat 100,9 Mrd. langfristige Anleihen). Nachgerechnet: **0 Statuswechsel** 2020–2024. Kann später ergänzt werden (K6) |

### CIK-Tabelle und XOM
Alle 15 Namen im `halal-bau.log` passen zur gemeinten Firma und Zeit: ROKU, TWTR, XLNX, ATVI, CERN, ALXN, CELG; AGN = Allergan plc (ab 2015 unter AGN, richtig für 2016–2020); ESRX, CA; RTN = Raytheon Co 1047122; LLTC; MYL = Mylan N.V. (heute Mylan II B.V.); WYN = Wyndham Worldwide (heute Travel + Leisure); DISCA = Discovery (heute WBD). XOM: Die SEC-Kürzelliste führt XOM heute unter CIK 2115436 „ExxonMobil Holdings Corp“. Die Historie unter der alten CIK 34088 dazuzunehmen ist richtig. XOM hat aber dasselbe Schulden-Problem (Teilsumme 0,255 statt 41,4 Mrd.), und viele 10-Qs haben keine Schulden-Angabe (unbekannt).

## 4. Teil C: 70 % gesperrt, Marktkap. vor Mitte 2018 leer. Ist ein Walk-Forward aussagekräftig?

**Zahlen (eigene Rechnung auf `halal-historie.json`, Stand vor Behebung von Z1):** Die erste erlaubte Aktie gibt es am **2018-07-19**. In den Testfenstern sind im Mittel **31 bis 40 Aktien gleichzeitig erlaubt** (38 bis 54 verschiedene je Halbjahr). In den Einstellfenstern gibt es erlaubte Aktien nur in **F1 17, F2 23, F3 29 von 36 Monaten**, ab F4 voll. Große Werte wie MSFT, META und AMD sind fast nie dabei, SPUS hält sie aber.

**Was das bedeutet:**
1. Für die Testfenster (2020–2024) reicht die Datenlage technisch. Die Mindest-Tradezahlen (1.4) sind der eingebaute Schutz: Ein zu kleines Universum fällt dort durch, statt Glück zu zeigen.
2. Die Auswahl ist **nicht zufällig**. Gesperrt ist, wer bestimmte XBRL-Tags nicht nutzt, nicht, wer unsauber wirtschaftet. Der Bot tritt gegen eine Benchmark an, die Werte hält, die er nicht kaufen darf. Das ist **streng**: Ein Bestehen wäre belastbar (bis auf Survivorship, K1), ein Durchfallen ist mehrdeutig (Strategie schlecht oder nur Daten zu dünn).
3. **F1 bis F3 sind das eigentliche Problem.** Mit der heutigen Einstell-Methode (Swing ≥ 120, Daytrading ≥ 300 Trades in 36 Monaten) bekommen F1 bis F3 bei 17 bis 29 Monaten Daten wahrscheinlich keine gültige Einstellung. Nach Behebung von Z4 zählen sie dann als Bargeld mit 0 Trades. 1.4 („in jedem Fenster ≥ 15/40 Trades“) fällt damit für **jede** Variante durch, egal wie gut sie ist. Ein B-Lauf auf diesem Stand verbraucht einen Varianten-Platz für ein vorhersehbares Daten-Ergebnis. Deshalb Z8.

**Optionen nach Risiko für die Aussagekraft (niedrig zuerst):**

| Option | Wirkung | Risiko für die Aussagekraft | Wer entscheidet |
|---|---|---|---|
| **A. Streng lassen + Einstell-Mindestzahl für F1–F3 anteilig** (z. B. Mindest-Trades × Monate mit erlaubten Aktien ÷ 36), vom quant vor B festgelegt und registriert | Keine Halal-Änderung. Universum ~35 Aktien | gering für einen falschen Freispruch, mittel für ein falsches Durchfallen. Weniger Monate zum Einstellen in F1–F3 heißt unsicherere Parameter, aber das zeigt der Test ehrlich | quant (Methode), ich prüfe. Zulässig, weil noch kein B-Ergebnis existiert |
| **B. „Zins vortragen“** | erlaubte Tage 2020–24: 18,9 % → 36,9 %. Erlaubt je Testfenster im Mittel 31–40 → **63–78**. Einstellfenster F1 18 → 30 | gering bis mittel: Rückprüfung an 1.189 Berichten mit bekanntem Zinsertrag: **1.186 gleich, 2 zu locker** (BKNG Q1/2023 wirklich 6,0 % statt geschätzt 1,3 %; ATVI Q1/2023 5,3 % statt 2,2 %), 1 zu streng. Fehler entstehen bei schnell steigenden Zinsen. Universum viel näher an SPUS, B also aussagekräftiger | **nur Harun** (Lockerung des Standards), Frage H1 |
| **C. Ältere Kurse holen** (vor 2016) | hilft nur den Einstellfenstern F1–F3, nicht den Testfenstern | gering, aber neue Datenquelle (Alpaca liefert nicht vor 2016): Lizenz und Kosten prüfen, Aufwand ohne Wirkung auf B-Testfenster. Kürzeres 36-M-Mittel wäre eine Lockerung der internen Regel (Harun) | rechte Hand/Harun |
| **D. Fenster verschieben** (z. B. B ab 2021) | ändert die bestätigten KRITERIEN, weniger Out-of-Sample-Fenster, Crash 2020 fällt heraus | **hoch**: weniger und günstigere Testzeit. Nicht empfohlen | Harun (Freigabe) |
| (Obergrenze: fehlende Schulden = 0) | – | **abzulehnen**: Z1 zeigt, dass fehlende Schulden-Tags echte Schulden verstecken (ABBV 82 Mrd. $) | – |

**Empfehlung zur Messung (nicht zur Halal-Frage):** Erst Z1 beheben und die Statistik neu rechnen. Danach Option A für den ersten B-Lauf. Sagt Harun bei H1 „ja“, kommt Option B dazu. Dieselbe Halal-Methode muss dann auch im Paper- und Live-Betrieb gelten, sonst passt der Backtest nicht zum Betrieb.

### Frage an Harun (H1, bitte in `firma/FREIGABEN.md`)
> **Halal: Darf ein fehlender Zinsertrag geschätzt werden?** Viele Quartalsberichte (10-Q) nennen den Zinsertrag nicht. Heute gilt dann „unbekannt = gesperrt“. Vorschlag: Fehlt er, gilt der Anteil Zinsertrag/Umsatz aus dem letzten Bericht (höchstens 400 Tage alt) mal dem neuen Umsatz. Schulden- und Zinsanlagen-Grenze bleiben unverändert.
> **Folgen:** Erlaubte Aktien je Halbjahr 2020–2024 im Mittel 31–40 → 63–78. In der Rückprüfung an 1.189 Berichten lag die Schätzung 2-mal zu locker (Booking und Activision im 1. Quartal 2023: 6,0 % und 5,3 % statt unter 5 %). Das ist etwa 1 von 600 Einstufungen, jeweils für bis zu ein Quartal. Die Regel gilt dann auch im Paper- und Live-Betrieb.
> **Antwort:** ja / nein / ja, aber nur aus Jahresberichten (10-K).
> (Zahlen vor Behebung des Schulden-Fehlers Z1. Sie werden danach neu gerechnet, die Grundsatzfrage bleibt.)

## 5. Mängel mit Priorität

### Muss vor B
| Nr. | Mangel | Was behoben sein muss | Nachweis |
|---|---|---|---|
| **Z1** | Schulden und Zinsanlagen: Teilsumme gilt als vollständig (lockerer, ABBV/INTC/QCOM/UBER/CVS u. a.). Dazu Doppelzählung `LongTermDebt` + `…Noncurrent` + `…Current` (strenger, NVDA/CELG) | Tag-Rangfolge statt Summe aller Tags: Gesamt-Tag zuerst (`LongTermDebt`, `LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities`), sonst Teile (`…Noncurrent` + `…Current`, `…AndCapitalLeaseObligations` + `…Current`, `DebtCurrent`), dazu kurzfristige Kredite und CP ohne Doppelung. Fehlt jede Langfrist-Angabe, obwohl die letzte Einreichung eine hatte: **unbekannt**, nicht 0. Gleiches Muster für Zinsanlagen | Tests mit den Rohdaten: ABBV 2021-08-02 nicht erlaubt (82,1 Mrd.), NVDA 2021-08-20 = 11,943, GOOGL 2022-07-27 = 14,966, XOM 2023-02-22 ≈ 41,4. Statistik neu, danach meine Stichprobe |
| **Z2** | Halal gilt ab 0:00 Uhr des Einreichungstags (138 Übergänge zu „erlaubt“ in B) | gültig ab dem **nächsten Handelstag** (oder ab `acceptanceDateTime` aus submissions) | Test: am Einreichungstag 10:00 Uhr unbekannt |
| **Z3** | Unangekündigte Fed-Aktionen wirken im Backtest ganztägig und am Vortag (Restauflage R4 nicht erfüllt) | Feld „Bekanntgabe“ je Termin. Unangekündigte Termine wirken erst ab der Bekanntgabe, nie am Vortag. Haruns Wunsch, an solchen Tagen zu pausieren, bleibt so erfüllt, nur nicht rückwirkend | Test 2020-03-02 (keine Halbierung), 2020-03-03 vor 10:00 (keine Sperre) |
| **Z4** | Fenster ohne gültige Einstellung fallen aus der B-Reihe und aus SPUS-Vergleich, Monte-Carlo und DSR. 1.9 zählt sie als 0 (besteht) | Fenster ohne Einstellung = Bargeld (Rendite 0, 0 Trades) gegen SPUS an denselben Tagen. 1.9 und 1.4 werten es so | Test mit einem leeren Fenster |
| **Z5** | Ergebnisdatei ohne Tagesrenditen (Bot, SPUS, Slippage) und ohne Trade-Liste | beides speichern. Sonst brauchen DSR mit endgültigem N, die Survivorship-Strafrechnung und die Halal-Stichprobe (30 Trades) einen zweiten Blick auf B | Feld in der Datei |
| **Z6** | B-Wiederholung nicht gesperrt, Lauf-Einstellungen nicht im Register | Wiederholung nur mit Eintrag „Wiederholung + Grund“ im Register **vor** dem Lauf. Im B-Eintrag Prüfsumme der Halal-Datei, Symbolliste, Kalender und Code-Stand (Commit) | Test: zweiter Start ohne Eintrag bricht vor dem Rechnen ab |
| **Z7** | Universum = was beim Start fertig geladen ist (heute 126/193) | Start erst nach vollständigem Download, Liste in Z6 festhalten | Abfrage `--stand` |
| **Z8** | Entscheidungen vor B: Halal-Datei (H1, Harun) und Einstell-Mindestzahl für F1–F3 (quant, Option A) | beides schriftlich festgelegt und im Register, **bevor** B läuft | Eintrag |

### Kann später (vor dem T1-Urteil, nicht vor B)
| Nr. | Punkt |
|---|---|
| K1 | Survivorship und Auswahl-Verzerrung der Kandidatenliste (heutige Sicht, z. B. NVDA und TSLA bekannt als Gewinner): weiter offen. Ein **Bestehen** in B ist bis dahin nur vorläufig, ein Durchfallen gilt |
| K2 | DSR (1.12): beim Urteil mit dem **endgültigen** N aller B-Varianten rechnen, Varianz = max(empirisch aus allen Varianten, asymptotisch). Braucht Z5 |
| K3 | Marktkap. bleibt bis zu 120 Tage auf dem Wert vom Einreichungstag. Bei einem Kurssturz (März 2020) steigt die echte Schuldenquote, der Status bleibt. Strenger wäre: täglich der kleinere Wert aus Tageskurs-Marktkap. und 36-M-Mittel. Wirkung messen |
| K4 | Swing-Signal vor einem Split-Ex-Tag: Der Stop steht in alter Basis, die Order wird verworfen. Streng und selten, im Bericht zählen |
| K5 | SIC ist der heutige. Branchen-Zweifelsfälle (Restaurants, Medien, Hotels, Getränke, Luftfahrt) bleiben Fragen an Harun |
| K6 | Langfristige Zinspapiere in die Zinsanlagen aufnehmen (heute ohne Wirkung) |
| K7 | Kalender 2025 (Tresor): verschobene BLS-Termine nach Datum der Ankündigung prüfen |
| K8 | 1.11: Wer die exakten ±20 % will, registriert Stop 2,4/3,6 vor B |
| K9 | ×0,98 und 2 $ Reserve auch im Paper-Simulator, sonst sinkt die Übereinstimmung (2.4) |

## 6. Kriterien-Status (Pflicht-Prüfungen T1, Stand Technik, keine Ergebnisse)

| Prüfung (KRITERIEN Abschnitt 4) | Status |
|---|---|
| Look-Ahead Zeitreise, 5 Stichtage | **erfüllt** (10/10 auf echten Daten, Swing und Daytrading) |
| Look-Ahead Signal-Zeitpunkt, Tageswerte nur Vortag | **erfüllt** |
| Look-Ahead Normierung über die Gesamtzeit | **erfüllt** (Zeitreise mit gestutzten Daten identisch) |
| Look-Ahead Kursbereinigung | **erfüllt** |
| Halal historisch | **nicht erfüllt** (Z1, Z2). Stichprobe 30 Trades erst nach B |
| Survivorship | **nicht erfüllt** (K1, offen) |
| IEX-Datenlage | Historie SIP. Schatten-Abgleich IEX gegen SIP: **ungeprüft** (T2) |
| Datenlücken nicht aufgefüllt | **erfüllt** |
| T+1 im Backtest | **erfüllt** |
| Limits im Backtest inkl. Pause-Fenster | **nicht erfüllt** wegen Z3, sonst erfüllt |
| S1, S2, S3, S6 automatisch | **erfüllt** |
| 1.1–1.14 | **ungeprüft** (kein B-Lauf) |

Nach Behebung von Z1 bis Z7 und den Entscheidungen Z8 prüfe ich nach. Gezielt: Z1-Stichprobe mit 10 Einreichungen, Z2/Z3/Z4/Z6 per Test, neue Halal-Statistik. Danach gebe ich den Walk-Forward je registrierter Variante frei, einmal pro Variante.
