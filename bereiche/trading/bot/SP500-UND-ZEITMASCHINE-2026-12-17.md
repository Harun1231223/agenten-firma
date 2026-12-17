# S&P-500-Universum und Zeitmaschine ergänzt (trading-entwickler, 2026-12-17)

Nicht committet. Kein Lauf auf Abschnitt B oder Tresor, `varianten-register.json` und `strategie_varianten.py` unverändert. Keine Renditen, keine Strategie-Kennzahlen, nur Datenzählungen. Gibt keine Stufe frei.

## 0. Was nicht fertig wurde oder anders ist als gedacht

1. **Die Mitgliederliste ist rekonstruiert, nicht amtlich.** Quelle ist Wikipedia (heutige Liste und Änderungstabelle), nicht S&P. Wie verlässlich sie ist, steht in 2.1. Ich habe 5 Kürzel-Umbenennungen zugeordnet (Belege in 2.1), 0 Widersprüche bleiben.
2. **Minutendaten: nicht geladen, wie verlangt.** Swing in der Zeitmaschine braucht sie heute trotzdem (Abschnitt 5). Die Swing-Varianten laufen also auf den neuen Aktien erst, wenn Minutendaten geladen oder die Ausführung auf Tagesbasis umgebaut wird. Das habe ich nicht eigenmächtig geändert.
3. **1.11 deckt „±20 %“ nicht ab** (Abschnitt 4.1). Funktion ist trotzdem eingebunden und beschriftet; Kriterium nicht umgedeutet.
4. **Neun bestehende Tests waren schon vor meiner Arbeit rot**, weil sie das echte Register als „unausgewertet“ erwarten und dort seit den B-Läufen die 8 Ergebnisse stehen (Abschnitt 6). Ich habe nur die Tests geändert, nicht das Register.

## 1. Zahlen: alt (191 Aktien) gegen neu (S&P 500)

Streng, mit exakt den Regeln des alten Baus (fehlende Kennzahl = unbekannt = gesperrt, kein Vortragen des Zinsertrags, Branchensperren vom 2026-12-15, Marktkapitalisierung = kleinerer Wert). Gezählt je Handelstag 2020-01 bis 2024-12 (1.258 Tage), gemittelt je Halbjahr. „Neu“ zählt nur Aktien, die an dem Tag Indexmitglied waren.

**Gleichzeitig erlaubt im Mittel (Anzahl Aktien):**

| Halbjahr | alt (191) | alt, nur Indexmitglieder | neu (S&P 500) | Vereinigung alt + neu |
|---|---|---|---|---|
| 2020-H1 | 42,5 | 39,0 | 77,1 | 80,6 |
| 2020-H2 | 39,2 | 35,2 | 70,5 | 74,5 |
| 2021-H1 | 43,9 | 41,5 | 82,2 | 84,6 |
| 2021-H2 | 41,2 | 38,6 | 75,6 | 78,2 |
| 2022-H1 | 43,6 | 39,6 | 75,5 | 79,5 |
| 2022-H2 | 39,0 | 35,6 | 63,9 | 67,3 |
| 2023-H1 | 43,2 | 40,3 | 76,0 | 78,9 |
| 2023-H2 | 38,5 | 36,5 | 69,7 | 71,6 |
| 2024-H1 | 42,6 | 41,6 | 76,8 | 77,8 |
| 2024-H2 | 38,5 | 37,2 | 69,1 | 70,4 |
| **Mittel 2020–2024** | **41,2** | 38,5 | **73,6** | **76,3** |

**Alle drei Klassen im Mittel je Tag, 2020–2024:** alt erlaubt 41,2 / nicht erlaubt 20,5 / unbekannt 129,3 (von 191). Neu erlaubt 73,6 / nicht erlaubt 94,1 / unbekannt 336,3 (von rund 503 Mitgliedern). Vereinigung 76,3 / 96,0 / 365,3.

**Momentaufnahme 2026-11-30:**

| | erlaubt | nicht erlaubt | unbekannt | Aktien |
|---|---|---|---|---|
| alt (191) | 54 | 17 | 120 | 191 |
| alt, nur Indexmitglieder | 54 | 15 | 96 | 165 |
| neu (S&P 500) | 86 | 83 | 334 | 503 |
| Vereinigung | 86 | 85 | 358 | 529 |

Der alte Wert 41,2 stimmt mit der Z9-Statistik überein (51.821 erlaubte Wertpapier-Tage / 1.258 Tage). Die Halbjahreswerte im alten HALAL-HISTORIE-BERICHT (43,1 / 39,6 …) stammen von vor Z9, deshalb weichen sie leicht ab.

Fazit der Zählung: Mit dem S&P 500 gibt es im Mittel etwa **1,8-mal so viele gleichzeitig erlaubte Aktien** (73,6 statt 41,2), die Vereinigung bringt nur 2,7 weitere. Die alten 191 bestehen zum größten Teil aus S&P-Werten (alt in Index: 38,5 von 41,2).

**Abgleich der Überschneidung:** Für Aktien, die in beiden Universen stehen, habe ich den Status an 39.655 Symbol-Tagen alt gegen neu verglichen (jeder 5. Tag): **0 Abweichungen**. Der neue Bau reproduziert den alten also genau, wo beide rechnen.

### Häufigste Sperrgründe (neu, Mitglieder-Tage 2020–2024, insgesamt 633.981 Mitglieder-Tage)

| Status | Grund | Tage | Anteil |
|---|---|---|---|
| unbekannt | Kennzahl fehlt: **nur Zinsertrag** | 193.140 | 30,5 % |
| nicht erlaubt | Zinsschulden ≥ 30 % | 51.041 | 8,1 % |
| unbekannt | Branche unklar: Holding/REIT/Blankoscheck | 34.726 | 5,5 % |
| nicht erlaubt | Branche verboten: „insurance“ | 29.217 | 4,6 % |
| unbekannt | Kennzahl fehlt: Zinsschulden + Zinsertrag | 22.690 | 3,6 % |
| unbekannt | Kennzahl fehlt: Zinsanlagen | 19.856 | 3,1 % |
| nicht erlaubt | Branche verboten: „bank“ | 17.661 | 2,8 % |
| unbekannt | Kennzahl fehlt: Zinsanlagen + Zinsertrag | 17.441 | 2,8 % |
| unbekannt | Kennzahl fehlt: Zinsschulden | 16.878 | 2,7 % |
| unbekannt | Branche unklar: Broker/Börsen/Anlageberatung | 14.332 | 2,3 % |
| unbekannt | keine Einreichung bis zu diesem Tag | 13.746 | 2,2 % |
| unbekannt | Kennzahl fehlt: Zinsertrag + Marktkap. | 13.046 | 2,1 % |
| unbekannt | jüngste Einreichung veraltet (> 120 Tage) | 12.048 | 1,9 % |

Erlaubt waren 92.588 Tage (14,6 %). Weitere Gründe (Flugzeugbau/Rüstung, Medien, Hotels, Restaurants, Getränke, Zeitungen, Fleisch) stehen in `D:\Firma\trading-daten\sp500\zaehlung.json` (Liste der 25 häufigsten).

### Wie viele Aktien scheitern NUR am Zinsertrag?

- **193.140 Mitglieder-Tage = 30,5 % aller Tage und 65 % aller „Kennzahl fehlt“-Tage.** Das ist der größte Einzelblock, größer als alles Erlaubte (14,6 %).
- **229 Aktien** hatten mindestens einen solchen Tag, bei **194** davon war es der Grund für mehr als die Hälfte ihrer gesperrten Tage (von 552 Aktien, die überhaupt gesperrte Tage hatten).
- **Obergrenze, nur Statistik:** Setzt man den Zinsertrag an diesen Tagen auf 0 und lässt alle anderen Prüfungen (Schulden, Zinsanlagen, Branche) gelten, wären im Mittel **89 Aktien je Tag zusätzlich erlaubt** (112.535 Wertpapier-Tage; je Halbjahr 70 bis 101). Das ist eine Obergrenze: Ein echter Wert kann ≥ 5 % Umsatz sein und die Aktie sperren. Es wurde nichts gespeichert oder gelockert. Beim alten Universum fiel die Lücke ähnlich aus (dort 2024-H2: streng 38,5, mit Zins-Vortrag 79,5).
- **Schluss:** Wer den Zinsertrag direkt aus den Berichten ausliest (statt über die wenigen XBRL-Tags), kann die erlaubte Menge theoretisch mehr als verdoppeln. Die Zahl sagt, wo das Potenzial liegt, nicht wie viel real herauskommt. Das Auslesen ist eine Regel- und Qualitätsfrage für Harun und den risiko-manager (Quellqualität, Prüfung per Stichprobe), nicht meine Entscheidung.

### Survivorship (K1): Anteil der damaligen Mitglieder ohne Kursdaten

Ein Mitglied gilt an einem Tag als „ohne Kursdaten“, wenn es an dem Tag und in den 7 Kalendertagen davor keinen Tagesbalken gibt (Handelspausen zählen nicht).

| Zeitraum | Mitglieder-Tage | ohne Kurs | Anteil |
|---|---|---|---|
| 2020–2024 | 633.981 | 2.471 | **0,39 %** (je Halbjahr 0,2 bis 0,6 %) |
| 2016-01 bis 2026-11 | 1.382.891 | 11.333 | **0,82 %** (höchstes Halbjahr 2016-H1: 2,8 %) |

**Weit unter 5 %: keine Strafrechnung nötig.** Von den 2020–2024 erlaubten Tagen (92.588) hatte **keiner** keinen Kurs (ohne Kurs keine Marktkapitalisierung, also nie erlaubt). Ursache der Lücken: 17 Symbole, bei denen Alpaca die Kurse erst ab dem heutigen Kürzel hat, z. B. BBWI (früher LB), VTRS (früher MYL), STI, CTRA, LIN, DAY (früher CDAY), APTV, ANDV, FTI; dazu SKYD (kein Kurs im Zeitraum). Die Kursdaten der Umbenannten fehlen für die Zeit vor dem Wechsel. Alle 727 Symbole haben Tagesdaten, auch die ausgeschiedenen.

## 2. Quellen, Lücken, Grenzen

### 2.1 Mitgliederliste (Schritt 1)

| | |
|---|---|
| Quelle | Wikipedia `List_of_S&P_500_companies` (503 heutige Mitglieder mit Beitrittsdatum und CIK, Seitenstand 2026-12-07) und `Historical_components_of_the_S&P_500` (Tabelle `changes`, 418 Zeilen seit 1976) |
| Abruf | 2026-12-17, je eine Seite, Rohdateien unter `D:\Firma\trading-daten\sp500\roh\` (SHA-256 in `mitglieder.json`) |
| Lizenz | CC BY-SA 4.0. Nur eigene Auswertung, ausserhalb des Repos, keine Weitergabe |
| Andere Quellen geprüft | Eine gesonderte Seite „company changes“ gibt es nicht (404). S&P selbst: Konstituentenlisten nur gegen Konto/Bezahlung. Daher Wikipedia |
| Methode | Von den heutigen Mitgliedern rückwärts alle Änderungen bis 2016-01-01 zurücknehmen, dann vorwärts Intervalle je Kürzel bauen. Jede Änderung wird gegen den Zustand geprüft |
| Ergebnis | 727 verschiedene Kürzel 2016-01 bis 2026-11, Größe 503 bis 505 (Soll: 500 Firmen mit einigen Doppelklassen) |
| Widersprüche | **0** nach 5 Zuordnungen von Umbenennungen (davor 5). Belege: SATS→ECHO, FLT→CPAY (gleiches Beitrittsdatum wie die Aufnahme), RE→EG (Namen), UA.C→UA (exakt gleicher Name „Under Armour (Class C)“). **CDAY→DAY ist aus dem Gedächtnis des Entwicklers** (Ceridian wurde Dayforce) und gekennzeichnet in `MANUELLE_UMBENENNUNGEN`; sie wird nur angewendet, weil DAY später in der Tabelle als entfernt erscheint (2026-02-09, Dayforce) |
| Stichtag-Regel | Aufnahme gilt am Wirksamkeitsdatum, Entfernung ebenfalls (Unsicherheit ±1 Handelstag, Wikipedia nennt kein „vor Eröffnung / nach Schluss“) |
| Zukünftige Änderungen | 2 Änderungen vom 2026-12-21 (+LNG −ARE, +ROIV −MOS) sind nicht angewendet |
| Gegenprobe | 16 heutige Mitglieder haben ein Beitrittsdatum seit 2016, das von der Änderungstabelle abweicht (meist ±1 bis 4 Tage, einige Umbenennungs- oder Fusionsfälle wie HWM, WTW, IQV). Die Listen widersprechen sich also in Einzelfällen, das ist die Fehlergrenze der Quelle. Vollständigkeit: Die Größenkurve stimmt über die ganze Zeit (503 bis 505), ein fehlender Eintrag würde sie verschieben |
| Grenze | Nicht eingetragene Änderungen kann ich nicht sehen. Doppelklassen (GOOG/GOOGL, FOX/FOXA, NWS/NWSA, UA/UAA) zählen als zwei Symbole |

Stammdateien: `D:\Firma\trading-daten\sp500\mitglieder.json` (Intervalle je Kürzel, Umbenennungen, Größenkurve, Abweichungen).

### 2.2 Kurse (Schritt 2)

- Alpaca, nur lesend, nur Tagesdaten (SIP) und Splits (`/v1/corporate-actions`), über den bestehenden `Herunterlader.phase_tage`, **eigene Datenbank** `D:\Firma\trading-daten\sp500\kurse\kurse.sqlite` (117 MB, 1.748.039 Tagesbalken, 135 Splits). Zeitraum 2016-01-04 bis 2026-11-30, inklusive Tresor-Zeitraum; er wurde nur für die Marktkapitalisierung der Halal-Zählung benutzt, **nicht ausgewertet**.
- 727 von 727 Symbolen fertig, 0 Fehler. Das Skript prüft per `assert`, dass der Zielordner nicht der alte Kurse-Ordner ist.
- **Minutendaten: keine geladen.** Schätzung für die Minutendaten der 547 Symbole des neuen Universums, die noch keine haben (180 der 727 haben sie schon): 1,28 Mio. Symbol-Tage × ca. 5 KB (Mittel des alten Bestands) = **rund 6 bis 7 GB** auf D:, **rund 6 bis 8 Stunden** reine Abrufzeit bei den 120 bis 150 Seiten pro Minute, die der alte Lauf erreichte (rechnerisch rund 55.000 bis 90.000 Seiten). Plus Splitkorrektur-Prüfung und Qualitätsbericht (wenige Minuten).

### 2.3 EDGAR (Schritt 3)

- **CIK:** (1) CIK-Spalte der heutigen Liste (503 Symbole, ohne Namensprüfung, weil sie aus derselben Zeile stammt), (2) SEC-Kürzelliste mit Namensprüfung (86), (3) feste Tabelle des alten Baus aus dem Gedächtnis des Entwicklers, mit Namensprüfung (12), (4) SEC-Namensliste `cik-lookup-data.txt` (einmaliger Abruf, 41 MB) bei gleichem normiertem Namen, mit Namensprüfung gegen Name oder frühere Namen und der Bedingung, dass in der Mitgliedschaft ±400 Tage mindestens ein 10-K/10-Q eingereicht wurde (105). Mehrdeutige oder unbelegte Kandidaten werden verworfen, nichts geraten.
- **Rohdaten:** 708 von 727 Symbolen mit companyfacts, 700 mit auswertbaren 10-K/10-Q, 37.532 Einreichungen. Was schon im alten Zwischenspeicher lag, wurde gelesen (nicht neu abgerufen) und in den neuen kopiert (alte Dateien unverändert). 5 Anfragen/s, keine 429. User-Agent nur aus `.env`, nie ausgegeben oder gespeichert.
- **Regeln:** `zm_halal_bau.baue_symbol` und `halal.bewerte` unverändert, keine neuen Tags. Kein Zins-Vortrag-Szenario gebaut.
- **Ohne Halal-Daten (27 Symbole, gelten als unbekannt = gesperrt):** BCR, DFS, DWDP, HAR, IPG, TFCF, TFCFA, TSS (keine CIK gefunden); AET, CVC, DNB, FRC, HOT, JEF, LEG, SBNY, SIG, TYC, CA (Kandidaten verworfen); ANDV, GS, MJN, PBCT, PCL, RKT, SYF, TFC (keine auswertbaren Berichte, z. B. Banken). Teils würde ein Status „nicht erlaubt“ (Banken) stimmen, ich zähle sie vorsichtig als „unbekannt“. Der Fehler geht nur in Richtung gesperrt. Statt ihnen eine CIK aus dem Gedächtnis zu geben, habe ich sie offen gelassen.
- **Bekannte Grenzen wie im alten Bau:** SIC ist der heutige. Marktkapitalisierung (36-Monats-Mittel) braucht Kurse seit 2016-01, also fehlt sie bis etwa Mitte 2018. Das gilt auch für alle neuen Aktien. Umbenannte Symbole ohne Kurse vor dem Wechsel (siehe oben) bekommen für die frühe Zeit keine Marktkap. und bleiben gesperrt.
- **Prüfsumme neue Halal-Datei:** `halal-historie-sp500.json` = `162d1d41a19c…` (vollständig in `halal-bau-sp500.json`).

## 3. Was geändert wurde (Paket 1)

Neu: `tradingbot/zm_sp500.py` (Tabellen lesen, Rekonstruktion, CIK-Kandidaten, Zählung), `zeitmaschine_sp500.py` (Schritte `liste`, `kurse`), `zeitmaschine_sp500_halal.py` (Schritte `abrufen`, `bauen`, `zaehlen`), `tests/test_sp500.py` (16 Tests). Start: `D:\Programme\python312\python.exe bereiche\trading\bot\zeitmaschine_sp500.py liste|kurse|abrufen|bauen|zaehlen`.
Neue Dateien alle unter `D:\Firma\trading-daten\sp500\` (340 MB): `mitglieder.json`, `kurse\kurse.sqlite`, `edgar\` (roh, cik-status.json, Namensliste), `halal-historie-sp500.json`, `halal-bau-sp500.json`, `zaehlung.json`, `sp500.log`, `pruefsummen-anfang.txt`.

**Prüfsummen vorher/nachher gleich:** `halal-historie.json` `4ee0fa4d…`, `kurse.sqlite` (alt) `62f486db…`, `strategie_varianten.py` `bb4a5a03…`, `varianten-register.json` `eb01d79b…`. Die Symbolliste (`ffed310e…`, 191 Symbole) ist durch die unveränderte Kandidatenliste und das unveränderte Register gesichert.

## 4. Paket 2: Zeitmaschine

### 4.1 Kriterium 1.11 `nachbar_stabilitaet`: bildet es „± 20 %“ ab? **Nein.**

Die Funktion nimmt den **nächsten Rasterpunkt**, nicht ± 20 %. Die Schrittweiten sind:

| Parameter | Raster | Schritt vom gewählten Wert |
|---|---|---|
| `rsi_schwelle` (S01, S04) | 5 / 10 / 15 | −50 % oder +50 % (von 5 nach 10: +100 %) |
| `ausbruch_tage` (S02, S05) | 20 / 50 / 100 | −50 % oder −60 % (50 nach 20), +100 % (50 nach 100), +150 % (20 nach 50) |
| `or_minuten` (D01–D03) | 5 / 15 / 30 | −50 % oder −67 %, +100 % (15 nach 30), +200 % (5 nach 15) |
| `stop_atr` (S01–S05) | 2,5 / 3,0 / 3,5 | −14 bis −17 % oder +17 bis +20 %: **nur dieser liegt innerhalb ±20 %** |

Weiter weicht die alte Fassung in zwei Punkten vom Wortlaut ab: (a) Fenster ohne Einstellung (Bargeld) wurden ausgelassen, die Nachbarzahl war also gegen SPUS nur auf einem Teil der Tage gerechnet und nicht mit dem Hauptlauf vergleichbar; (b) „keine Nadelspitze“ wurde nicht geprüft. **Änderung:** Bargeld-Fenster zählen jetzt wie im Hauptlauf (Rendite 0 an denselben Tagen), Fenster, in denen der gewählte Wert am Rand liegt und es in dieser Richtung keinen Nachbarn gibt, behalten ihr Hauptergebnis (gezählt in `fenster_ohne_nachbar`). Neu in der Ausgabe: `schritt_prozent` je Nachbar (min, max, ob innerhalb ±20 %), `bildet_20_prozent_ab` (nur wahr, wenn ALLE Nachbarn innerhalb 20 % liegen, z. B. S03 mit nur `stop_atr`), `referenz_vorsprung_pp` (Hauptlauf gleich gerechnet) und ein Hinweis „Näherung“. In der Kriterien-Tabelle steht 1.11 als `naeherung: true`.

**Vorschlag (nicht umgesetzt, braucht Änderung an `strategie_varianten.py`, das ich nicht anfasse):** Für eine echte ±20-%-Prüfung brauchen die Parameter Werte ausserhalb des Rasters (z. B. RSI 8/12, Stop 2,4/3,6, Ausbruch 40/60, Spanne 4/6 bzw. 12/18 bzw. 24/36). `Variante.baue` lehnt Werte ausserhalb des Rasters ab. Nötig wäre ein zusätzlicher Prüfpfad `baue(einstellung, streng_raster=False)` nur für diese Nachbarrechnung, oder bei künftigen neuen Varianten ein Raster mit 20-%-Schritten. Das ändert das Kriterium nicht, es setzt es genau um. Entscheidung quant und risiko-manager.

### 4.2 Kriterium 1.14 `kapital_staffel`

Wird im Walk-Forward-Lauf mit `KAPITAL_STAFFEL = (2.000, 5.000, 10.000, 25.000)` aufgerufen (die 5.000 sind eine Wiederholung des Hauptlaufs mit anderer Berechnungsweise der Kennzahlen und dienen als Gegenprobe). Die Einstellung der Fenster bleibt fest (nicht je Kapital neu gesucht), Bargeld-Fenster zählen mit, je Kapital zusätzlich `fenster_mit_notstopp` und `fenster_bargeld`. Ergebnis in der Datei unter `kapital_staffel` (Schlüssel „2000“, „5000“, „10000“, „25000“).

### 4.3 Tabelle je Rasterpunkt und Zähler je Fenster

- `fenster[i].rasterpunkte`: je Rasterpunkt `einstellung`, `ziel` (Sharpe oder `null`), `trades`, `min_trades` (Z8), `drawdown`, `notstopp` (Datum), `gueltig`, `ungueltig_grund` (Liste aus `zu_wenige_trades`, `drawdown_ueber_15_prozent`, `notstopp`, `zielwert_nicht_berechenbar`).
- `fenster[i].zaehler`: Zähler des Testlaufs (Signale, Orders, blockiert, ohne Füllung usw.), bei Bargeld-Fenstern `{}`.
- `fenster[i].bargeld_grund`: `zu_wenig_daten_im_einstellfenster` (Z8) oder `kein_gueltiger_rasterpunkt`.
- Zusätzlich in `walk_forward()`: `fenster_grund` je Fenster (`ok` / die beiden Gründe).
- Die Ergebnisdatei trägt `parameter_stabilitaet` (1.11), `kapital_staffel` (1.14) und in `kriterien_rechnerisch` die Zeilen „1.11 …“ (Näherung) und „1.14 …“ (alle vier Kapitale gerechnet). Verdrahtung in `zeitmaschine_lauf.py` (innerhalb des Prozess-Pools, vor dem Register-Eintrag).
- **Laufzeit-Zuschlag, geschätzt:** 1.11 rechnet je Nachbar die 10 Testfenster, bei S01 4 Nachbarn, bei S02 4, bei S03 2, bei D01–D03 je 2 (nur Nachbarn mit vorhandenem Rasterwert); 1.14 4 × 10 Testläufe. Das ist grob soviel wie ein halber bis ganzer weiterer Test-Durchgang ohne Einstellfenster, nach den 2 h 15 min der letzten B-Läufe für 8 Varianten also einige Minuten je Variante.

### 4.4 Tests

`tests/test_paket2_zm.py` (12 Tests): Gründe je Rasterpunkt (Trades, Drawdown, Not-Stopp, nicht berechenbar), alt und neu bewerten gleich, `einstellen` speichert Tabelle und Fenstergrund (drei Fälle), `auswerten` mit Tabelle, Zähler und Bargeld-Grund, Kapital-Staffel mit vier Stufen und mit Bargeld, 1.11 Schrittweiten (S01 nicht ±20 %, S03 innerhalb), Randfall und Bargeld, Einbindung im Lauf-Skript (Quelltext-Prüfung, Reihenfolge vor dem Register-Eintrag), Kriterien-Tabelle. Nur synthetische Daten, kein Zugriff auf Abschnitt B.

## 5. Wenn die Swing-Varianten das neue Universum nutzen sollen: was nötig wäre

Der Swing-Lauf entscheidet aus Tagesbalken, **führt aber über Minutenbalken aus** (`zm_lauf._swing_tag`: Eröffnungskurs des 9:30-Balkens, danach Stops und Orders in Zeitfolge). Ohne Minutenbalken eines Symbols gibt es keine Füllung (Zähler `ohne_eroeffnungsbalken`). Dazu filtert `zeitmaschine_lauf.universum()` auf Symbole mit fertigen Tages- UND Minutendaten, und `Daten` liest aus einer einzigen Ablage. Zwei Wege:

1. **Minutendaten für die 547 Symbole laden** (6 bis 7 GB, 6 bis 8 h), Ablage entweder in den alten Ordner (ändert `kurse.sqlite`, das darf nur nach Freigabe passieren) oder zweite Ablage plus kleine Änderung an `Daten`/`universum()`. Ausführung bleibt wie geprüft.
2. **Ausführung auf Tagesbasis** (Kauf zum Eröffnungskurs des Tages, Stop über Tagestief): kein Download, aber neues Füllmodell (Slippage, Lücken, Stop-Preise) und damit neu zu prüfen. Das ist eine Frage an quant und risiko-manager, nicht nur Technik.

Zusätzlich nötig in beiden Fällen: die neue Halal-Datei (`halal-historie-sp500.json`) und Mitgliedschaft je Tag als Universum in den Lauf (Hook `universum` in `Lauf` existiert), Splits-Tabelle der neuen Ablage.

## 6. Testergebnis (wörtlich)

`D:\Programme\python312\python.exe bereiche\trading\bot\pytest_lauf.py -q` → **`512 passed in 258.96s (0:04:18)`** (Stand 2026-12-17, nach allen Änderungen).

Vorher in dieser Sitzung (vor der Reparatur): `9 failed, 503 passed`. Die 9 roten Tests waren schon vor meiner Arbeit rot (Folge der B-Läufe vom 2026-12-16, nicht meiner Änderungen): `test_z8_fingerabdruecke_unveraendert_und_festlegung_im_register`, 3× `test_z6_*`, `test_freigabe_gehoert_zur_variante`, `test_register_fingerabdruck_und_hoechstzahl`, `test_b_eintrag_nur_einmal`, `test_tresor_genau_einmal`, `test_register_im_repo_noch_unausgewertet`. Sie kopierten das echte Register und erwarteten „unausgewertet“. Behebung nur in den Tests: neue Hilfsfunktion `zm_hilfen.register_vorlage()` (Kopie mit zurückgesetzten Auswertungen, das echte Register bleibt unangetastet), und der Repo-Test heisst jetzt `test_register_im_repo_tresor_unberuehrt` (prüft Tresor 0/0, ohne Tresor-Eintrag, Ergebnis und Lauf-Einstellungen gehören zusammen). In `test_z8_…` entfiel nur die Zeile `ausgewertet_b is None`. **Der risiko-manager soll diese Test-Änderung ausdrücklich ansehen.**
Neue Tests: 28 (16 + 12).

## 7. Offene Punkte

1. **Entscheidung:** Minutendaten für die 547 Symbole (6 bis 7 GB, 6 bis 8 h) oder Tagesausführung (Abschnitt 5). Erst danach können die Swing-Varianten ab 21.12. das neue Universum nutzen.
2. **Zinsertrag direkt auslesen:** größter Hebel (30,5 % aller Tage, Obergrenze plus 89 erlaubte Aktien je Tag). Braucht Entscheidung über Quelle und Qualitätsprüfung (nicht mein Urteil).
3. **Bis Mitte 2018 gibt es keine Marktkapitalisierung** (Kurse erst ab 2016-01, 36-Monats-Mittel), also für das neue Universum wie für das alte keine erlaubten Aktien vor Mitte 2018. Der Datenstart 2016 begrenzt auch das S&P-Universum. Kurse vor 2016 liefert Alpaca nicht.
4. **Kursdaten umbenannter Symbole** fehlen vor dem Wechsel (17 Symbole, 0,8 % der Mitglieder-Tage, im Tresor-Zeitraum keine erlaubten Tage betroffen). Mit einem Alias-Lauf (alte Kürzel nachladen) behebbar, aber die Kürzel müsste man aus den Änderungstabellen oder dem Gedächtnis holen.
5. **Wikipedia als Quelle** ist nicht amtlich. Bei einer wichtigen Entscheidung (z. B. Echtgeld) wäre ein bezahlter Index-Datensatz sauberer. Kosten gehören zu Haruns Freigabe.
6. 27 Symbole ohne Halal-Daten (siehe 2.3), 0 davon ändern die erlaubten Zahlen, sie stehen als „unbekannt“.
7. In den neuen Zeilen der Ergebnisdatei steht `rasterpunkte` je Fenster. Das vergrössert die Datei leicht (rund 10 × 9 Zeilen), unkritisch.
8. Für `data/trading.json`: keine neuen Kennzahlen eingetragen (keine Strategie-Ergebnisse, nur Datenbestand). Die rechte Hand kann Universumsgrösse und Zählung dort nach Wunsch ablegen.

## 8. Was der risiko-manager prüfen soll

1. **Mitgliederliste:** Stichprobe von 20 Aufnahmen und Entfernungen aus `mitglieder.json` gegen eine zweite Quelle, dazu die 5 Umbenennungen (besonders CDAY→DAY aus dem Gedächtnis) und die 16 Beitritts-Abweichungen. Passt die Vorgabe „zu jedem Tag so, wie sie damals war“ für K1?
2. **CIK-Zuordnung der 105 Namensliste-Treffer und 12 aus dem Gedächtnis:** Stichprobe, ob eine falsche Firma gewählt wurde (die 32 Namensabweichungen waren plausibel: z. B. TWC → Spectrum Management Holding, BBBY → ein späterer Name von Bed Bath).
3. **Halal:** Kein Lockern. Abgleich 0 von 39.655 stimmt, `bewerte`, Tags, Fristen und Branchenlisten sind unverändert. Stichprobe „Halal historisch“ gilt auch für neue Aktien erst nach einem Lauf.
4. **Kriterium 1.11:** Reicht die beschriftete Näherung bis zum nächsten B-Lauf, oder soll die ±20-%-Prüfung vorher umgesetzt werden (Vorschlag Abschnitt 4.1)? Dazu die Änderung: Bargeld-Fenster und Randfenster zählen jetzt wie im Hauptlauf mit.
5. **Test-Änderungen** (Abschnitt 6): ändern sie die Aussage der geprüften Regeln nicht?
6. **Bargeld-Grund-Spalten und Zähler** in der Ergebnisdatei reichen für die Frage „warum Bargeld?“ aus.
7. **Alles Große liegt ausserhalb des Repos:** `D:\Firma\trading-daten\sp500\`, Prüfsummen vorher und nachher stehen in `pruefsummen-anfang.txt` und oben.
