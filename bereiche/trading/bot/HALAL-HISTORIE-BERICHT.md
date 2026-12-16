# Echte Halal-Historie für die Zeitmaschine: Bericht des trading-entwicklers (2026-12-16)

Nur lesende Abrufe von `data.sec.gov` / `www.sec.gov`. Keine Strategie-Logik, kein Walk-Forward, Abschnitt B/Tresor und Register nicht berührt. Nicht committet.

## 1. Ergebnis in Kürze (Stand 2026-12-16 nach Behebung von Z1 und Z2)

**Nachtrag 2026-12-16:** Die Halal-Historie wurde nach dem Gutachten des risiko-managers neu gebaut (Z1: Schulden und Zinsanlagen per Tag-Rangfolge statt Summe, fehlende Langfrist-Angabe trotz früherer Angabe = unbekannt; Z2: Status gilt erst ab dem nächsten Handelstag nach der Einreichung). Details und Tests: `MAENGEL-BEHOBEN-Z-2026-12-16.md`. Die alte Fassung steht als `*.vor-Z1.json` neben den neuen Dateien (nicht im Repo). Die Zahlen unten ersetzen die vom 2026-12-16 vormittags.

**Nachtrag 2026-12-16 (Z9, nach Nachprüfung des risiko-managers):** Weitere Schulden-Tags (`DebtLongtermAndShorttermCombinedAmount`, `DebtAndCapitalLeaseObligations`, `DebtInstrumentCarryingAmount`, `LongTermNotesPayable` + `NotesPayableCurrent`, `UnsecuredLongTermDebt` + `UnsecuredDebtCurrent`) gehen nur als **Maximum** in die Zinsschuld ein, nie addiert, und nur dort, wo die Einreichung schon nach den Z1-Tags eine Angabe hatte (sonst bleibt sie unbekannt: das hält die Datei nachweislich nie lockerer). Das Teilpapier-Tag `DebtInstrumentCarryingAmount` zählt nicht als belastbare Langfrist-Angabe (ORCL 2022-12: 7 Mrd. von rund 90 Mrd.). Die Datei wurde neu gebaut (streng). Alte Dateien: `D:\Firma\trading-daten\edgar\archiv\*.vor-Z9.json` (Prüfsumme der alten `halal-historie.json` `d213c275...`, unverändert).
Neue Prüfsumme `halal-historie.json`: `4ee0fa4d10599a3af8e1b2af1a71397bcd219a358e459525e25b1c331291826a` (zweimal gebaut, gleich).
Nachweis `z9_nachweis.py` (Exit 0): ORCL 10-K 2019-06-21 / 2020-06-22 / 2021-06-21 / 2022-06-21 nicht erlaubt, ORCL 2020-06-22 Schuld 71,8 Mrd.; ORCL an 0 erlaubten Tagen 2019 bis 2022; ADI 2020-02-19 erlaubt mit rund 5,49 Mrd.; **0 von 11.017 Einreichungen lockerer, 0 von 540.930 Wertpapier-Tagen lockerer**; strenger: 10 Einreichungen (7 erlaubt -> nicht erlaubt, 2 erlaubt -> unbekannt, 1 nicht erlaubt -> unbekannt), 622 Wertpapier-Tage, nur die Symbole ORCL (7 Einreichungen), TMUS (2) und MCHP (1).
Neue Statistik 2020 bis 2024, streng, 239.020 Wertpapier-Tage: erlaubt 51.821 (21,7 %; vorher 52.120), nicht erlaubt 25.819 (10,8 %; vorher 25.520), unbekannt 161.380 (67,5 %, unverändert). Ohne Ersatz-Aktienzahl: 50.202 / 23.840 / 164.978. 2016 bis 2026: 90.967 / 45.094 / 385.109. Momentaufnahmen (erlaubt / nicht erlaubt / unbekannt) 2019-01-02: 47/20/123, 2020-01-02: 41/20/129, 2022-01-03: 41/21/128, 2024-01-02: 39/20/131, 2025-12-01: 49/21/120, 2026-11-30: 54/17/119. Klassen 2020 bis 2024: nie erlaubt 114, teils erlaubt 37, mehr als die Hälfte der Tage erlaubt 39. Die Tabellen oben (Stand vor Z9) gelten sonst unverändert; die Z8-Anteile je Fenster sind gleich geblieben (F1 0,4841 bis F10 1,0).

Im strengen Standard (fehlende Kennzahl = unbekannt = gesperrt) sind rund **ein Drittel** der Wertpapier-Tage entschieden. Das ist kein Abruf-Fehler, sondern Datenlage plus Regel:

| 2020-01 bis 2024-12 (die Testfenster), 190 Symbole mit Daten, 239.020 Wertpapier-Tage | erlaubt | nicht erlaubt | unbekannt = gesperrt |
|---|---|---|---|
| **streng (Standard, Datei `halal-historie.json`)** | 52.120 (21,8 %) | 25.520 (10,7 %) | 161.380 (67,5 %) |
| streng, ohne Ersatz-Aktienzahl (siehe 3.4) | 50.501 (21,1 %) | 23.541 (9,8 %) | 164.978 (69,0 %) |
| Szenario „Zinsertrag vortragen“ (lockerer, Schätzung, Datei `halal-historie-zins-vortragen.json`) | 100.281 (42,0 %) | 47.875 (20,0 %) | 90.864 (38,0 %) |
| Obergrenze (nur Statistik: zusätzlich fehlende Zinsschulden/-anlagen = 0) | 133.121 (55,7 %) | 57.420 (24,0 %) | 48.479 (20,3 %) |
| zum Vergleich: streng vor Z1 (alte Daten, neue Z2-Regel) | 45.174 (18,9 %) | 25.926 (10,8 %) | 167.920 (70,3 %) |

Warum es mit Z1 **mehr** erlaubte Tage gibt, nicht weniger: Die Teilsummen-Fehler (ABBV, INTC, QCOM, EBAY, CVS, WMT, LOW u. a.) sind weg, die Heuristik des risiko-managers (erlaubt, Schuld unter halb so groß wie in einer höchstens 400 Tage älteren Einreichung, die die 30-%-Grenze riss) findet in 2020 bis 2024 statt **35 jetzt 0 Treffer** (ABBV ist 2020-09 bis 2023 durchgehend nicht erlaubt). Gleichzeitig zählt die Rangfolge nicht mehr doppelt (`LongTermDebt` neben `…Noncurrent` + `…Current`, Zinsanlagen mit überlappenden Wertpapier-Tags) und findet über die neuen Tags (`DebtCurrent`, `LongTermDebtAndCapitalLeaseObligations…`, `CashCashEquivalentsAndShortTermInvestments`) für Firmen Werte, die vorher „fehlt“ waren. Netto kommen mehr erlaubte Tage heraus. Das ist die korrekte Richtung der Messung, aber ein Lockern gegenüber dem vorherigen Stand der Zahlen: der risiko-manager soll die Stichprobe neu ziehen (Abschnitt 7).

**Aktien je Halbjahr (streng, 2020 bis 2024):** gleichzeitig erlaubt im Mittel / verschiedene Aktien, die mindestens einen Tag erlaubt waren:

| Halbjahr | streng | zins-vortragen |
|---|---|---|
| 2020-H1 | 43,1 / 57 | 72,7 / 85 |
| 2020-H2 | 39,6 / 47 | 72,8 / 80 |
| 2021-H1 | 44,0 / 56 | 78,4 / 88 |
| 2021-H2 | 42,0 / 48 | 84,4 / 89 |
| 2022-H1 | 43,9 / 58 | 85,9 / 96 |
| 2022-H2 | 39,4 / 46 | 85,2 / 90 |
| 2023-H1 | 43,2 / 54 | 81,3 / 88 |
| 2023-H2 | 38,5 / 46 | 78,3 / 85 |
| 2024-H1 | 42,6 / 55 | 78,7 / 87 |
| 2024-H2 | 38,5 / 43 | 79,5 / 86 |

(Vor Z1 streng: 31 bis 40 gleichzeitig, 38 bis 54 verschiedene; zins-vortragen 63 bis 78.)

Zeitraum 2016 bis 2026 insgesamt (streng): 91.507 erlaubt (19,3 %), 44.743 nicht erlaubt (9,4 %), 384.920 gesperrt (71,3 %). Momentaufnahmen streng (erlaubt / nicht erlaubt / gesperrt von 190): 2019-01-02: 47/21/122, 2020-01-02: 41/20/129, 2022-01-03: 42/20/128, 2024-01-02: 39/20/131, 2025-12-01: 49/21/120, 2026-11-30: 54/17/119.

Ursachen der Sperre (streng, 2020 bis 2024, Tage): „Kennzahl fehlt“ 128.337; Einreichung älter als 120 Tage 11.316; Branche unklar (Restaurants/Alkohol 5.032, Medien 3.774, Hotels 3.774, Luftfahrt/Rüstung 2.516, Getränke 2.485, Film 1.258, Navigation 112); keine Einreichung bis zu diesem Tag 2.776. Klassen der 190 Symbole 2020 bis 2024: nie erlaubt 113, teils erlaubt 38, mehr als die Hälfte der Tage erlaubt 39.

**Folge für die Strategie:** Der Kandidaten-Pool im Test ist mit der strengen Datei deutlich kleiner und anders zusammengesetzt als die 191 Namen (Große wie MSFT und META fehlen weiterhin, wo die Kennzahl lückenhaft ist). Das verändert das Ergebnis und gehört in jeden Bericht. Wie locker die Datenlücken behandelt werden dürfen, entscheidet Harun, nicht der Entwickler (siehe Abschnitt 5). Offen (Z1): 315 von 11.017 Einreichungen haben **gar keine** bekannte Langfrist-Schuld-Angabe, auch nicht in einer früheren Einreichung; dort gilt nur der kurzfristige Teil (oder unbekannt). Das ist die einzige verbleibende Lockerung dieser Art. Eine Firma, die ihre Langfrist-Schuld von Anfang an unter einem unbekannten Tag meldet, würde so zu niedrig erscheinen.

## 2. Aufbau

| Datei | Aufgabe |
|---|---|
| `tradingbot/zm_halal_bau.py` | CIK-Zuordnung, Zwischenspeicher (gz) mit Wiederholung bei 429/5xx, Kurse und Splits **nur lesend** (SQLite `mode=ro`), Bau je Symbol, Szenarien, Statistik |
| `zeitmaschine_halal.py` | Aufrufer: `abrufen` (setzt fort), `bauen` (kein Netz), `alles`; `--grenze N` für Tests |
| `tradingbot/edgar.py` (geändert) | HTTP-Statuscode im Fehler (`EdgarFehler.code`), gzip, Host-Sperre (nur `https://data.sec.gov/` und `https://www.sec.gov/`, geprüft vor jedem Zugriff), `ticker_liste()`, mehr Tags (3.5) |
| `tradingbot/marktkap.py` (geändert) | Split-Anpassung, Ersatz-Aktienzahl, schneller (3.3, 3.4) |
| `tests/test_halal_historie_bau.py` | 21 neue Tests, alle offline |

Ablage (nicht im Repo, 59 MB): `D:\Firma\trading-daten\edgar\` mit `roh\` (submissions und companyfacts je CIK, gz), `company_tickers.json`, `abruf-status.json`, `halal-historie.json`, `halal-historie-zins-vortragen.json`, `halal-statistik.json` (je Symbol, Gründe, Momentaufnahmen), `halal-bau.log`.

Start: `D:\Programme\python312\python.exe bereiche\trading\bot\zeitmaschine_halal.py abrufen` (Abruf, ca. 6 Minuten bei 5 Anfragen/s) und `... bauen` (ca. 45 Sekunden). Für die Zeitmaschine: `zeitmaschine_lauf.py walkforward ... --halal-datei D:\Firma\trading-daten\edgar\halal-historie.json` (Format wie `zm_halal.laden`, geprüft).

## 3. Wie zeitpunktgerecht gebaut wurde (und Grenzen)

1. **Einreichungsdatum, nicht Periodenende:** `veroeffentlicht` = `filed` der 10-K/10-Q. Je Tag D zählt die jüngste Einreichung, die an D schon **gilt**: frühestens ab dem **nächsten Handelstag** nach dem Einreichungsdatum (Z2, seit 2026-12-16; die meisten Berichte kommen nach Börsenschluss), höchstens 120 Tage alt ab Einreichung. Test: am Einreichungstag unbekannt (auch 10:00 Uhr), am nächsten Handelstag erlaubt, nach 121 Tagen unbekannt. `acceptanceDateTime` wird nicht benutzt (steht nicht in companyfacts, nur in submissions-Detailseiten).
2. **Marktkapitalisierung** je Einreichung (Stichtagswert und 36-Monats-Mittel, der kleinere zählt, bestehende Regel) aus den **Roh-Kursen** der Zeitmaschine mit Kursen **streng vor dem Einreichungstag** (Schlusskurs des Tages selbst gäbe es erst nach der Veröffentlichung; Test mit Kurs 1e9 am Einreichungstag).
3. **Split-Bereinigung in `marktkap.py` (Offener Punkt aus der Übergabe): das Problem war real.** Kurse sind roh, die Aktienzahl steht auf der Basis des Einreichungsdatums. Liegt ein Split zwischen Einreichung und Kursdatum, war die Marktkapitalisierung um den Splitfaktor zu klein (AAPL 4:1 am 2020-08-31: 36-Monats-Mittel der Einreichung vom 2020-10-30 statt 1.091 Mrd. nur 1.004 Mrd.; allgemein bis zum Faktor, bei Reverse-Splits zu groß). Behoben: neuer Parameter `splits`, Aktienzahl × Faktor für Splits mit Ex-Datum nach der Einreichung und ≤ Kursdatum (nur Ex-Datum ≤ Stichtag, kein Look-Ahead). Gemessen an den 32 Symbolen mit Split (1.875 Einreichungen): 129 Einreichungen (7 %) weichen um mehr als 5 % ab, **der Halal-Status ändert sich dadurch bei keiner** (die Fehlrichtung war die strengere). Tests: Vorwärts-, Reverse-Split, Split vor der Einreichung (kein zweites Mal), Split nach dem Stichtag. Die Alpaca-Liste enthält auch Spin-off-Faktoren (HON 1,0053, DHR 1,319, HLT 0,487 …); nur saubere Verhältnisse (Nenner/Zähler ≤ 10, `echte_splits`) werden als Aktiensplit behandelt, die übrigen nicht (dort ändert sich die Aktienzahl nicht).
4. **Ersatz-Aktienzahl:** Firmen mit mehreren Aktiengattungen (Alphabet, Snap, Pinterest, Palantir, Datadog, Dell, Roku) haben in companyfacts keine Deckblatt-Aktienzahl. Für Einreichungen ohne sie wird die us-gaap-Zahl `CommonStockSharesOutstanding` zum Berichtsende benutzt (5 Monate älter, aber veröffentlicht). Betrifft 191 Einreichungen (7 Symbole); ohne Ersatz wären sie gesperrt. Abschaltbar (`ersatz_aktien=False`); Wirkung siehe Tabelle (45.181 gegen 43.561 erlaubte Tage).
5. **Mehr Tags in `edgar.py`:** Umsatz um `RevenueFromContractWithCustomerIncludingAssessedTax` (VLO, CRWD hatten sonst keine Daten), Zinsertrag um vier weitere **Brutto**-Tags (u. a. `InvestmentIncomeInterestAndDividend`). Netto-Tags und Tags mit Kursgewinnen bleiben draußen. Das lockert den Standard nicht, es findet nur mehr Werte; der risiko-manager soll die Tag-Liste prüfen.
6. **XOM:** die Holding-Umstellung 2026 hat eine neue CIK; die Historie unter der alten (34088) wird dazugenommen (`ZUSATZ_CIK`, Namensprüfung „exxon“).

### Grenzen (ehrlich)
- **Marktkapitalisierung fehlt vor Mitte 2018:** die 36-Monats-Mittel braucht mindestens 30 Monatsenden Kurse, die Zeitmaschine hat Kurse ab 2016-01. Alle Einreichungen davor haben `marktkap` leer, also Status unbekannt (5.443 von 11.017 Einreichungen). Die Einstell-Zeiträume des ersten Walk-Forward-Fensters (ab 2017-01) sind deshalb bis etwa Mitte 2018 ohne jede erlaubte Aktie. Nur mit älteren Kursen (Alpaca liefert nicht vor 2016) oder einer Regeländerung (Harun) zu beheben.
- **SIC ist der heutige**, nicht der damalige (submissions kennt keinen historischen Code). Branchenwechsel einer Firma sind nicht abgebildet.
- **Auslandsfirmen** mit 20-F/40-F haben keine us-gaap-10-K/10-Q: SPOT ohne jede Daten; SHOP erst ab 10-K 2025 (8 Einreichungen), TEAM ab 2022 (17), PLTR/ABNB/SNOW ab Börsengang.
- **CIK-Zuordnung:** aktuelle SEC-Kürzelliste; für 15 Symbole, die dort fehlen (ROKU und 14 Delistete), feste Tabelle mit CIK aus dem Gedächtnis des Entwicklers, **jede mit Namensprüfung gegen submissions** (Name oder frühere Namen). Zwei CIK waren falsch und wurden von der Prüfung abgefangen (RTN: war die der RTX Corp, jetzt Raytheon Co 1047122; WYN: frühere Namen). Symbol-Wiederverwendung (z. B. `CA` nach 2018): die Halal-Daten enden mit der alten Firma, nach 120 Tagen gesperrt, also sicher.
- **Bewertung der Kennzahlen** ist unverändert die bestehende `halal.bewerte` (30 % / 30 % / 5 %, kleinste Marktkap.). Der Forderungstest wird weiter nicht angewendet (offene Frage an Harun), Reinigung (Purification) nicht.
- Unerlaubte Einnahmen = nur Zinsertrag laut Tags. Umsatz aus verbotenen Geschäftsfeldern innerhalb einer Firma ist nicht erfasst (die Branchenfilter greifen nur auf SIC-Ebene).

## 4. SEC Fair Access, Schlüssel

- 5 Anfragen/s (`MIN_ABSTAND_SEKUNDEN` 0,2), sequentiell, rund 400 Anfragen für den ganzen Lauf (2 je Symbol, dazu die Kürzelliste), keine 429, keine Wiederholung nötig, gzip an, nur lesend, keine anderen Hosts (Test prüft im Quelltext, dass `edgar.py` nur `data.sec.gov` und `www.sec.gov` nennt, und dass andere Hosts vor dem Zugriff abgelehnt werden).
- Der User-Agent kommt nur aus `.env`, wird nie ausgegeben, geloggt oder gespeichert. Prüfung nach dem Lauf: der Wert wurde in allen Dateien unter `D:\Firma\trading-daten\edgar\` (auch in den entpackten gz), im Repo-Ordner `bot`, in `firma/` und `data/` gesucht: **0 Fundstellen**. Fehlermeldungen enthalten nur Typ und HTTP-Code.
- Vorversuch: Für die 15 Symbole ohne Eintrag in der Kürzelliste habe ich einmalig je einen Abruf der Seite `browse-edgar` versucht (CIK-Suche); alle endeten mit einem HTTP-Fehler und wurden nicht wiederholt.

## 5. Offene Punkte und Entscheidungen

1. **Entscheidung Harun/risiko-manager (wichtigster Punkt):** Sollen fehlende Kennzahlen (a) gesperrt bleiben (Standard, `halal-historie.json`), (b) beim Zinsertrag aus der letzten Einreichung vorgetragen werden (Szenario `zins_vortragen`, Schätzung, 10-Qs nennen den Zinsertrag oft nicht), (c) fehlende Zinsschulden/-anlagen als 0 gelten (`obergrenze`, nur Statistik, hier ohne Datei, weil „keine Schulden getaggt“ nicht „keine Schulden“ beweist)? Ich habe nichts gelockert; die Zeitmaschine bekommt auf Wunsch die Datei des gewählten Szenarios.
2. Die 15 Delistete/Umbenannte und die 14 weiteren Namen sind **nicht** die Aktienliste „wie sie damals war“ (Survivorship, Punkt 2 des Zeitmaschinen-Berichts, weiter offen).
3. Marktkap fehlt vor Mitte 2018 (siehe Grenzen). Auswirkung auf die ersten Einstell-Zeiträume dem quant mitteilen.
4. NEE, DUK, SO: letzte Einreichung mit Umsatz-Tag 2026-04/05 (spätere Berichte ohne passendes Umsatz-Tag); XOM, SHOP, TEAM kurze Historie. Einzeln nicht nachgeprüft.
5. Pflichtprüfung „Halal historisch“ (30 Trades nachrechnen) bleibt für den risiko-manager, nach dem ersten Lauf.
6. Kennzahlen nach `data/trading.json`: nicht eingetragen (kein Ergebnis, nur Datenbestand).

## 6. Tests

`D:\Programme\python312\python.exe bereiche\trading\bot\pytest_lauf.py -q`: **450 passed** (Stand 2026-12-16 nach Z1 bis Z6; vorher 427). Die 21 Tests in `tests/test_halal_historie_bau.py` (alle offline: Marktkap-Splits, Ersatz-Aktienzahl, Bau zeitpunktgerecht, Zwischenspeicher, Wiederholung, 404, Host-Sperre, User-Agent nie in Dateien, Szenarien, Statistik, nur lesende Kurs-DB).

**Befund Testlaufzeit:** Ein voller Lauf dauert ca. 3 bis 3,5 Minuten (188 s und 210 s) und ist reine Rechenzeit, **keine Datenbank-Sperre**: `test_zeitreise_zukunft_aendert_nichts` 103 bis 119 s und die Einrichtung von `test_keine_luecken_aufgefuellt` 40 s (erzeugen synthetische Minutendaten, parallel lief der Download auf 8 Threads), `test_ohne_referenzminuten_wird_nicht_gehandelt` 15 s. Alle Zeitmaschinen-Tests nutzen eigene tmp-Datenbanken; die echten Kurse (`D:\Firma\trading-daten\kurse`) werden von keinem Test geöffnet. Einzige Berührung echter Dateien: `test_zeitmaschine.py` liest lesend `D:\Firma\trading-daten\terminkalender.json` (Datei muss vorhanden sein, sonst schlagen die Tests fehl; keine Sperre). Die neuen Tests brauchen eine Sekunde.

## 7. Was der risiko-manager prüfen soll

1. **Look-Ahead:** `veroeffentlicht` = `filed`; Kurse streng vor dem Einreichungstag; Splits nur mit Ex-Datum ≤ Stichtag (`marktkap_werte`, `baue_symbol`); Stichprobe: 5 Einreichungen (z. B. AAPL 2020-10-30, GOOGL 2022-07-26) von Hand aus den Rohdaten nachrechnen (`D:\Firma\trading-daten\edgar\roh`).
2. **Änderungen an `edgar.py` und `marktkap.py`** (Tag-Listen, Split-Anpassung, Ersatz-Aktienzahl) und ob sie den Standard nur genauer machen, nicht lockern.
3. **Entscheidung zu Abschnitt 5, Punkt 1** (welche Datei die Zeitmaschine nimmt) und ob eine Walk-Forward-Freigabe mit dem kleinen, zufällig zusammengesetzten Universum sinnvoll ist.
4. SEC-Regeln und User-Agent: Abruf-Log (`halal-bau.log`), nur Hosts `data.sec.gov`/`www.sec.gov`.
5. Die CIK-Tabelle der 15 Delistete/Umbenannten (Namen im Log) und XOM-Zusatz.
6. **Z1/Z2 (2026-12-16):** Stichprobe mit 10 Einreichungen neu ziehen (Tag-Rangfolge in `edgar._schulden_wert` / `_anlagen_wert`, Gültigkeit ab nächstem Handelstag in `halal.HalalHistorie`). Besonders die 315 Einreichungen ohne jede Langfrist-Schuld-Angabe (siehe Abschnitt 1) und die Rangfolge bei `DebtCurrent`.
