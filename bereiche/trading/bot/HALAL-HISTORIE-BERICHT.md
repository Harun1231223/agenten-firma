# Echte Halal-Historie für die Zeitmaschine: Bericht des trading-entwicklers (2026-12-16)

Nur lesende Abrufe von `data.sec.gov` / `www.sec.gov`. Keine Strategie-Logik, kein Walk-Forward, Abschnitt B/Tresor und Register nicht berührt. Nicht committet.

## 1. Ergebnis in Kürze

Die Historie ist gebaut (`D:\Firma\trading-daten\edgar\halal-historie.json`, 11.017 Einreichungen von 190 Symbolen), **aber im strengen Standard (fehlende Kennzahl = unbekannt = gesperrt) bleiben nur rund 30 % der Wertpapier-Tage entschieden**. Das ist kein Abruf-Fehler, sondern Datenlage plus Regel:

| 2020-01 bis 2024-12 (die Testfenster), 191 Kandidaten, 239.020 Wertpapier-Tage | erlaubt | nicht erlaubt | unbekannt = gesperrt |
|---|---|---|---|
| **streng (Standard, Datei `halal-historie.json`)** | 45.181 (18,9 %) | 25.929 (10,8 %) | 167.910 (70,2 %) |
| streng, ohne Ersatz-Aktienzahl (siehe 3.4) | 43.561 (18,2 %) | 23.948 (10,0 %) | 171.511 (71,8 %) |
| Szenario „Zinsertrag vortragen“ (lockerer, Schätzung, Datei `halal-historie-zins-vortragen.json`) | 88.214 (36,9 %) | 44.010 (18,4 %) | 106.796 (44,7 %) |
| Obergrenze (nur Statistik: zusätzlich fehlende Zinsschulden/-anlagen = 0) | 138.092 (57,8 %) | 52.505 (22,0 %) | 48.423 (20,3 %) |

Zeitraum 2016 bis 2026 insgesamt (streng): 15,2 % erlaubt, 8,6 % nicht erlaubt, 76,2 % gesperrt. Momentaufnahmen streng (erlaubt / nicht erlaubt / gesperrt von 190): 2019-01-02: 40/20/130, 2020-01-02: 33/25/132, 2022-01-03: 37/19/134, 2024-01-02: 33/19/138, 2026-11-30: 50/13/127.

Ursachen der Sperre (streng, 2020 bis 2024, Tage): „Kennzahl fehlt“ 134.916; Einreichung älter als 120 Tage 11.265; Branche unklar (Restaurants/Alkohol 5.032, Medien 3.774, Hotels 3.774, Luftfahrt/Rüstung 2.516, Getränke 2.491); keine Einreichung 4.030. Von den 191 Kandidaten sind im Fenster 2020 bis 2024 **98 mindestens einen Tag entschieden, 51 an mehr als der Hälfte der Tage, 92 nie**. Die 92 nie entschiedenen: bei 70 ist die Kennzahl lückenhaft (u. a. MSFT, META, AMD, MU, GE, CAT, TGT), bei 15 die Branche unklar (darunter vermutlich SBUX, MCD, NFLX: nicht einzeln geprüft), der Rest hat veraltete oder fehlende Einreichungen.

**Folge für die Strategie:** Der Kandidaten-Pool im Test ist mit der strengen Datei deutlich kleiner und anders zusammengesetzt als die 191 Namen (Große wie MSFT und META fehlen). Das verändert das Ergebnis und gehört in jeden Bericht. Wie locker die Datenlücken behandelt werden dürfen, entscheidet Harun, nicht der Entwickler (siehe Abschnitt 5).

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

1. **Einreichungsdatum, nicht Periodenende:** `veroeffentlicht` = `filed` der 10-K/10-Q. Je Tag D zählt die jüngste Einreichung mit Datum ≤ D, höchstens 120 Tage alt (bestehende `HalalHistorie`). Test: vor dem Einreichungstag unbekannt, am Tag erlaubt, nach 121 Tagen unbekannt.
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

`D:\Programme\python312\python.exe bereiche\trading\bot\pytest_lauf.py -q`: **427 passed** in 210 s (vorher 406, neu 21 in `tests/test_halal_historie_bau.py`, alle offline: Marktkap-Splits, Ersatz-Aktienzahl, Bau zeitpunktgerecht, Zwischenspeicher, Wiederholung, 404, Host-Sperre, User-Agent nie in Dateien, Szenarien, Statistik, nur lesende Kurs-DB).

**Befund Testlaufzeit:** Ein voller Lauf dauert ca. 3 bis 3,5 Minuten (188 s und 210 s) und ist reine Rechenzeit, **keine Datenbank-Sperre**: `test_zeitreise_zukunft_aendert_nichts` 103 bis 119 s und die Einrichtung von `test_keine_luecken_aufgefuellt` 40 s (erzeugen synthetische Minutendaten, parallel lief der Download auf 8 Threads), `test_ohne_referenzminuten_wird_nicht_gehandelt` 15 s. Alle Zeitmaschinen-Tests nutzen eigene tmp-Datenbanken; die echten Kurse (`D:\Firma\trading-daten\kurse`) werden von keinem Test geöffnet. Einzige Berührung echter Dateien: `test_zeitmaschine.py` liest lesend `D:\Firma\trading-daten\terminkalender.json` (Datei muss vorhanden sein, sonst schlagen die Tests fehl; keine Sperre). Die neuen Tests brauchen eine Sekunde.

## 7. Was der risiko-manager prüfen soll

1. **Look-Ahead:** `veroeffentlicht` = `filed`; Kurse streng vor dem Einreichungstag; Splits nur mit Ex-Datum ≤ Stichtag (`marktkap_werte`, `baue_symbol`); Stichprobe: 5 Einreichungen (z. B. AAPL 2020-10-30, GOOGL 2022-07-26) von Hand aus den Rohdaten nachrechnen (`D:\Firma\trading-daten\edgar\roh`).
2. **Änderungen an `edgar.py` und `marktkap.py`** (Tag-Listen, Split-Anpassung, Ersatz-Aktienzahl) und ob sie den Standard nur genauer machen, nicht lockern.
3. **Entscheidung zu Abschnitt 5, Punkt 1** (welche Datei die Zeitmaschine nimmt) und ob eine Walk-Forward-Freigabe mit dem kleinen, zufällig zusammengesetzten Universum sinnvoll ist.
4. SEC-Regeln und User-Agent: Abruf-Log (`halal-bau.log`), nur Hosts `data.sec.gov`/`www.sec.gov`.
5. Die CIK-Tabelle der 15 Delistete/Umbenannten (Namen im Log) und XOM-Zusatz.
