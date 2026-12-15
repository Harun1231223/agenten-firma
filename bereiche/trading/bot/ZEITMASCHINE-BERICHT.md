# Zeitmaschine T1: Bericht des trading-entwicklers (2026-12-15)

Nur Backtest und Paper-Simulator. Es gibt keinen Broker-Aufruf, keinen Trading-Endpunkt, keine Orders, keinen Echtgeld-Pfad (Test `test_kein_echtgeld_und_kein_orderpfad_in_zeitmaschine`). **Es gibt kein Ergebnis**: Abschnitt B und Tresor wurden nicht berührt (Register unverändert, `tresor_versuche` 0/0, `ausgewertet_b` überall `null`, Test `test_register_im_repo_noch_unausgewertet`). Die Zeitmaschine ist gebaut und mechanisch getestet, aber **für Abschnitt B noch nicht startbereit**: Es fehlt die echte Halal-Historie (siehe „Offene Punkte“, Nr. 1).

## 1. Aufbau

| Modul | Aufgabe |
|---|---|
| `zm_speicher.py` | Ablage (SQLite, kompakt): Tagesbalken roh, Tagesbalken mit Dividenden für SPUS/SPY, Splits, Download-Fortschritt, Minutenbalken je Symbol und Tag als zlib-Blob (nur reguläre Handelszeit) |
| `zm_download.py`, `zeitmaschine_download.py` | wiederaufnehmbarer Download von Alpaca (`feed=sip`, nur lesend), gemeinsamer Takt 150 Anfragen/Minute (Basic erlaubt 200), Wiederholung bei 429/5xx, Fortschritt je Seite, Abbruch per Datei `STOP-DOWNLOAD` |
| `daten.py` (erweitert) | `AlpacaQuelle`: `_get` (nur Marktdaten-Host, Schlüssel nur im Header), `balken_seite`, `korporative_aktionen` (Splits). Kein Orderpfad |
| `zm_daten.py` | Tageshistorie **zum Stichtag rückwärts split-bereinigt** (nur Splits mit Ex-Datum ≤ Stichtag), Rohkurse bleiben für Filter (≥ 5 $) und Gebühren, Minutentage |
| `zm_lauf.py` | ein Backtest-Lauf: Signal → Order → Risiko-Modul (zweites Tor bei der Füllung) → Simulator (Gebühren, Slippage, T+1) → Journal. Swing und Daytrading |
| `zm_walkforward.py` | 10 Fenster (Einstellen 36 Monate davor, Test 6 Monate), Einstellung nach `waehle_einstellung`, Stresslauf 2× Slippage, Verkettung zur Out-of-Sample-Reihe, Kennzahlen vs. SPUS, Monte-Carlo, abgezinste Sharpe, Kriterien-Tabelle (rechnerisch, kein Urteil), Kapital-Staffel (2.000/10.000/25.000 $), Nachbar-Stabilität, `tresor_lauf` |
| `zm_auswertung.py` | Sharpe, Drawdown, CAGR, Profit-Faktor, Top-1-%-Test, Aktienanteil, **Monte-Carlo 10.000 Läufe, fester Seed 20261215**, Block-Bootstrap 20 Tage, Bot und SPUS gemeinsam, Slippage 1–2×, Horizont 252 Tage; abgezinste Sharpe-Quote (Bailey/López de Prado, Formel im Docstring) |
| `zm_register.py` | Zugriffsschutz: Abschnitt B/C nur mit `Freigabe` aus dem Register (Fingerabdruck muss passen, höchstens 20 ausgewertet je Haltedauer, B-Eintrag nur einmal); Tresor nur nach B-Auswertung, Bestätigungstext, Versuch wird **vor** dem Lauf als verbraucht eingetragen |
| `zm_halal.py` | Halal-Historie laden (Format für EDGAR-Zwischenspeicher) und `test_historie` (nur Funktionstest) |
| `zm_qualitaet.py`, `zm_kandidaten.py` | Datenqualitäts-Bericht, Kandidatenliste (193 Symbole inkl. SPY, SPUS, 14 später delistete) |
| `zeitmaschine_lauf.py` | Aufrufer: `funktionstest`, `walkforward` (verweigert ohne `--bestaetigt-durch-risiko-manager` und ohne echte Halal-Datei), `qualitaet` |

Zu STRATEGIE-T1 Abschnitt 5: Punkte 1–9 sind umgesetzt (1 Daten/Splits/SPY nie kaufbar, weil nicht im handelbaren Universum und von der Strategie ausgenommen; 2 Historie-Vertrag; 3 Aufruf und neue Instanz je Lauf; 4 Kontext; 5 Menge nach der Formel; 6 Nachrichten-Pause und Terminkalender; 7 Swing-Ausführung; 8 Zählung `stop_am_einstiegstag`; 9 Register-Pflicht).

## 2. Festlegungen, die der risiko-manager kennen muss

- **Swing-Ausführung (5.7):** Entscheidung nach Schluss von Tag D auf Tagesbalken bis D. Am Tag D+1 gehen die Orders erst nach den ersten Minutenbalken raus (Engine-Uhr 9:31 oder 9:32, Entscheidungszeit = Engine-Uhr, weil das Risiko-Modul nur reguläre Handelszeit akzeptiert und die Engine Zurückdatieren verbietet) und werden nach Engine-Regel zur Eröffnung des **übernächsten** Minutenbalkens gefüllt (9:32 bis 9:33), plus 5 bp Slippage. Das ist bewusst später und damit strenger als die Eröffnungsauktion. Anfangs-Stops und Kosten laufen auf echten Minutenbalken (Stop-Füllung zur Eröffnung des Balkens nach der Berührung, schlechterer Wert). Test: `test_swing_lauf_ausfuehrung_am_naechsten_tag`.
- **Menge** wird am Ausführungstag aus dem Kurs des 9:30-Balkens gerechnet (Formel 5.5, Stop bleibt der vom Vorabend). **Zusätze der Zeitmaschine, nicht aus KRITERIEN:** Mengenpuffer ×0,98 (Spielraum zwischen Rechnung und Füllung) und Bargeld-Reserve 2 $. Beides nur strenger.
- **Daytrading:** Die Strategie läuft nicht an jedem Minutenende, sondern nur dort, wo sie etwas finden kann (Minutenschluss über dem Hoch der Eröffnungsspanne, Spanne positiv). Das ist eine Obermenge dessen, was die Strategie annimmt, also dieselben Entscheidungen, nur schneller. Beleg: `test_daytrading_vorfilter_aendert_keine_entscheidung`. Füllung zwei Balken nach dem Signal (Engine-Regel `order.zeit >= Balkenbeginn` kostet einen Balken Verzug: strenger als KRITERIEN „nächster Balken“).
- **Engine-Uhr:** Die Engine bekommt Minutenbalken nur für SPY (Uhr) und für Symbole mit Position oder offener Order. Tageswerte der Engine (ATR, 20-Tage-Volumen/-Umsatz, R1) kommen aus Tagesbalken (`TagesTracker`).
- **Fehlende Minuten werden nie aufgefüllt:** gefüllt wird nur auf vorhandenen Balken. Fehlt SPY einen Tag, wird an dem Tag nicht gehandelt (`tage_ohne_referenz`, Test vorhanden). Nicht gefüllte Orders werden am Tagesende verworfen und im Journal als blockiert protokolliert.
- **Fensterende:** offene Positionen werden zum Tagesschluss mit Kosten verkauft (Grund `fensterende`).
- **Änderungen an Dateien, die der risiko-manager schon kennt (bitte gezielt prüfen, alle Tests laufen):**
  - `engine.py`: neu `Bot.split_anwenden` (Stückzahl × Faktor, Preise ÷ Faktor, Bruchteil als Bargeld), `Bot.kurse_vergessen` (nur Zwischenspeicher, Geschwindigkeit), Konstruktor-Schalter `hoechststand_datei_nur_bei_aenderung` (Standard `False` = Verhalten unverändert; die Zeitmaschine setzt `True`, die Datei wird dann nur bei Wertänderung gelesen).
  - `markt.py`: `MarktdatenTracker.daten` rechnet nur noch mit den letzten 35 Tagen statt über die ganze Historie (gleiche Werte, ATR braucht 15, Volumen 20).
  - `zeit.py`: Zwischenspeicher (`lru_cache`) für Feiertage, Halbtage, Sommerzeit-Grenzen; `boersenfeiertage`/`halbtage` liefern jetzt `frozenset` (gleiche Elemente). Zufalls-Vergleich mit der alten Funktion über 20.000 Zeitpunkte: 0 Abweichungen.
  - `daten.py`: siehe oben, `AlpacaQuelle.balken` hat einen neuen Parameter `adjustment` (Standard `raw`).
  - `varianten-register.json`: nur ein Eintrag unter `abschnitt_a_ansichten` ergänzt (Transparenz, siehe Funktionstest); Datei wird dabei neu eingerückt (Inhalt sonst gleich).

## 3. Datenumfang, Größe, Download-Stand

- **Quelle:** Alpaca Basic, `feed=sip`, `adjustment=raw`, Tagesbalken und Minutenbalken ab 2016-01-01 bis 2026-11-30 (nur Daten älter als 20 Minuten). Splits: Alpaca `/v1/corporate-actions` (nur lesend), 46 Ereignisse. SPUS und SPY zusätzlich als `adjustment=all` (Dividenden) für den Vergleich. Nutzungsbedingungen: kostenloser Tarif, nur eigene Auswertung, keine Weitergabe, Ablage nur lokal unter `D:\Firma\trading-daten\kurse\` (nicht im Repo).
- **Umfang:** 193 Symbole (SPY, SPUS, 163 Kandidaten, 14 später delistete als Gegenprobe). Tagesbalken: vollständig geladen (494.874 Balken). Minutenbalken (reguläre Zeit, 390 je Tag) für alle außer SPUS: **ca. 1,08 Mio. Balken und ca. 18 MB je liquidem Symbol**, SQLite mit zlib. Schätzung für das Ganze **ca. 3,5 GB (Obergrenze 20 GB), weit darunter, deshalb kein Verkleinern des Umfangs nötig** [Schätzung aus 8 fertigen Symbolen; delistete und junge Symbole sind kleiner].
- **Download-Stand bei Abgabe:** Tagesdaten und Splits fertig (193/193). Minutenbalken laufen im Hintergrund (Prozess mit 8 Threads, ca. 125 Seiten/Minute, Takt 150/Minute): bei Abgabe 8 von 192 Symbolen fertig (SPY, AAPL, MSFT, GOOGL, AMZN, META, NVDA, TSLA), weitere 8 in Arbeit, zusammen ca. 15 Mio. Balken und 330 MB. Restdauer **ca. 3 bis 4 Stunden** [Schätzung]. Stand abfragen: `D:\Programme\python312\python.exe zeitmaschine_download.py --stand`, Log `D:\Firma\trading-daten\kurse\download.log`. Bricht der Prozess ab (Neustart des PCs): derselbe Befehl `zeitmaschine_download.py --threads 8` setzt fort, es geht höchstens eine Seite verloren. Anhalten: leere Datei `STOP-DOWNLOAD` im Kurse-Ordner.
- **Universum eines Laufs** = Symbole mit fertigem Tages- und Minutendownload. Unfertige werden ausgelassen, nicht ersetzt.

## 4. Datenqualität (Stand der fertigen Teile, `D:\Firma\trading-daten\kurse\qualitaet.json`)

- Fehlende Handelstage gegenüber SPY: **0** bei allen 193 Symbolen. Minuten-Abdeckung der fertigen Symbole im Mittel **99,7 %** (regulär 390 je Tag), einzelne Tage unter 90 % werden je Symbol gezählt.
- **Symbol-Wiederverwendung ist real:** `CA` (CA Technologies, 2018 übernommen) hat Kurse bis 2026-05 mit unerklärtem Sprung 2023-12-15, das ist ein anderes Unternehmen unter demselben Kürzel. Ohne Aktienliste mit Notierungszeitraum (CIK, erste/letzte Notierung, `universum.py`) kann die Zeitmaschine das nicht trennen. Solche Symbole gehören aus der Gegenprobe genommen oder auf den Notierungszeitraum beschnitten.
- Unerklärte Sprünge > 35 % ohne Split-Eintrag: AMD 1, BIIB 2, CA 1, DELL 1, DXCM 1, MRNA 1, OXY 1, SNAP 2, SNOW 1, TTD 1, ZM 1 (Spin-offs, Kurslücken nach Zahlen, Symbolwechsel). Sie werden nicht korrigiert, nur gemeldet.
- ROKU endet laut Daten am 2026-11-06 (als „beendet“ markiert): Ursache unbekannt (Delisting oder Datenende), vor B prüfen.
- **Survivorship ist NICHT gelöst.** Die Kandidatenliste stammt aus heutiger Sicht (zusammengestellt vom Entwickler, nicht aus einer Liste „wie sie damals war“). Der Anteil damaliger Aktien ohne Kursdaten ist **nicht berechenbar**. Gemessen ist nur: Alpaca liefert für später delistete Firmen Kurse bis zum Handelsende. Ohne die Liste ist die Strafrechnung (−50 %) nicht möglich. Folge: Ergebnisse auf dieser Liste sind zu optimistisch, bis das behoben ist.

## 5. Funktionstest (Abschnitt A, keine Ergebnisse)

Mechanik auf echten SIP-Daten, mit **Test-Halal (alle erlaubt, keine Halal-Prüfung)** und Grundeinstellung ohne Einstellen: S01 2017-03 bis 2017-06 (3 Symbole, 6 Trades, 1 Stop am Einstiegstag, Risiko-Modul ohne Ablehnung), S01 2017 ganzes Jahr (7 Symbole, 251 Tage, 40 Trades, 4,7 s), D01 2017-03 bis 2017-05 (3.968 Strategie-Aufrufe, 0 Signale: die Kostenhürde sperrt alles, wie der quant erwartet hat), D03 2017-03 bis 2017-04 (Mechanik: 53 bis 82 Trades je nach Symbolzahl, alle am selben Tag geschlossen, Stops und Zwangsschluss greifen). Ausgewertet wurden nur Zähler und Mechanik, keine Rendite, keine Kennzahl, keine Parameteränderung. Der Eintrag steht unter `abschnitt_a_ansichten` im Register.

## 6. Tests

`D:\Programme\python312\python.exe bereiche/trading/bot/pytest_lauf.py -q`: **406 passed** (vorher 379; 27 neue). Neue Datei `tests/test_zeitmaschine.py` (27 Tests, Hilfen in `tests/zm_hilfen.py`, nur synthetische Daten): Blob-Roundtrip, nur reguläre Zeit und Seitengrenzen, keine Lücken-Füllung, Split-Bereinigung nur mit bekannten Splits (inkl. Rückwärts-Aufruf), `split_anwenden` (Vorwärts-, Rückwärtssplit, Bargeld), Swing-Ausführung frühestens D+1 ab 9:32, Halal-Sperre im Lauf, Daytrading ohne Nachtposition, Tage ohne Referenz, **Strategie sieht nie offene Balken** (Wachhund für Swing und Daytrading), **Zeitreise (Zukunft vertauscht, Ergebnis bis D identisch, beide Varianten)**, Vorfilter-Gleichheit, Abschnitt B ohne Freigabe gesperrt, Freigabe gehört zur Variante, Fingerabdruck und Höchstzahl 20, B nur einmal eintragbar, Tresor genau einmal je Haltedauer, Fenster, Monte-Carlo (Seed, 10.000 als Standard, Schwellen), abgezinste Sharpe, Walk-Forward-Mechanik, Kapital-Staffel, Halal-Historie ehrlich, kein Echtgeld-/Orderpfad.

## 7. Laufzeit (gemessen mit 3 bis 7 Symbolen, Hochrechnung markiert)

Swing 251 Tage in 4,7 s (7 Symbole), Daytrading D03 42 Tage in 5,4 s (6 Symbole). Hochrechnung auf 100 bis 190 Symbole: Swing ca. 0,1 bis 0,3 s je Tag, Daytrading ca. 0,3 bis 1 s je Tag [Schätzung, wird im ersten vollen Lauf gemessen]. Ein Walk-Forward je Variante (≈ 10 × (9 Rasterpunkte × 756 Tage + 2 × 126 Tage)) sind etwa 70.000 simulierte Tage, mit 3 Prozessen grob 1 bis 3 Stunden je Swing-Variante, mehr bei Daytrading. Der Aufrufer nutzt `ProcessPoolExecutor`.

## 8. Offene Punkte

1. **Echte Halal-Historie fehlt.** EDGAR braucht `SEC_USER_AGENT` in `bot/.env` (steht auf Platzhalter, Harun). Danach: Einreichungen aller Kandidaten abrufen (`edgar.py`), mit Marktkapitalisierung aus den Kursen (`marktkap.py`) in das JSON-Format von `zm_halal.py` bringen. Ohne sie verweigert `zeitmaschine_lauf.py walkforward` den Start. Pflichtprüfung „Halal historisch“ (30 Trades nachrechnen) erst danach möglich.
2. **Aktienliste „wie sie damals war“** (Survivorship, Symbol-Wiederverwendung): EDGAR (Form 25, Formularindizes) oder Alpaca-Assets inaktiv (Trading-Host, in diesem Lauf bewusst nicht benutzt). Entscheidung nötig, ob der lesende Assets-Aufruf erlaubt ist.
3. Download der Minutenbalken läuft noch (siehe 3).
4. Nicht berechnet, weil Tresor oder Daten fehlen: Kriterien 1.2 und 1.5 (Tresor), Schatten-Backtest IEX gegen SIP (≥ 95 % Übereinstimmung, braucht IEX-Minuten, die es historisch nicht gibt), Strafrechnung Survivorship, Halal-Stichprobe.
5. **Kriterium 1.11 ist nur eine Näherung:** Rasterschritte (RSI 5/10/15 = 50 %, Stop 2,5/3/3,5 = 17 %) sind nicht ±20 %. Die exakte Prüfung bräuchte weitere Rasterpunkte und müsste vom quant vorab festgelegt werden.
6. Kriterium 1.9: „mehr als 10 Pp hinter SPUS“ ist hier als Differenz der 6-Monats-Gesamtrenditen gelesen (nicht annualisiert). Bitte bestätigen oder anders festlegen.
7. Die Engine-Tageswerte (ATR, Volumen) rechnen über Splits hinweg mit Rohdaten (konservativ: größere ATR, kleineres Volumen), und Spin-offs/Sonderdividenden werden nicht bereinigt.
8. Das Daytrading ruft `lage()` (Nachrichten-Pause) nur an Ereignisminuten auf. Sie wirkt damit bei Einreichung, die Wiederholung bei der Füllung nutzt den zuletzt gesetzten Wert.
9. Das Register wird von der Zeitmaschine geschrieben (B-Ergebnis, Tresor-Versuch). Der Schutz verhindert Versehen, keine Absicht: Er prüft der risiko-manager im Code und im Register.
10. Kennzahlen nach `data/trading.json` und `npm run check-data`: nicht gemacht, es gibt keine Ergebnisse.

## 9. Was der risiko-manager prüfen soll

1. Look-Ahead: `_Wachhund`-Test, Zeitreise-Test, `Verlauf.stelle` (Splits nur bis Stichtag), Daytrading-Vorfilter (Obermenge), Tageswerte nur vom Vortag. Bitte an 5 Stichtagen mit den echten Daten wiederholen.
2. Die Engine-Änderungen in Abschnitt 2 (besonders `split_anwenden`, `hoechststand_datei_nur_bei_aenderung`, `markt.daten`).
3. Ausführungsregeln: Swing 9:32/9:33 statt Auktion, Daytrading +1 Balken, Mengenpuffer, Bargeld-Reserve, Fensterende-Verkauf, Orders ohne Füllung.
4. Register-Schutz und Tresor-Ablauf (`zm_register.py`), Bestätigungstext, „Versuch vor dem Lauf verbraucht“.
5. Monte-Carlo und abgezinste Sharpe: Formeln und Eingaben (`zm_auswertung.py`), Seed 20261215.
6. Daten: Download-Skript (nur lesend, nur Marktdaten-Host, keine Schlüssel im Log), Qualitätsbericht, Symbol-Wiederverwendung (`CA`).
7. Erst nach 1 bis 6 und mit echter Halal-Historie: Freigabe für **einen** Walk-Forward pro registrierter Variante.

## 10. Bedienung

```
D:\Programme\python312\python.exe bereiche\trading\bot\zeitmaschine_download.py --stand
D:\Programme\python312\python.exe bereiche\trading\bot\zeitmaschine_download.py --threads 8       (setzt fort)
D:\Programme\python312\python.exe bereiche\trading\bot\zeitmaschine_lauf.py funktionstest --variante S01 --von 2017-03-01 --bis 2017-06-30
D:\Programme\python312\python.exe bereiche\trading\bot\zeitmaschine_lauf.py qualitaet
D:\Programme\python312\python.exe bereiche\trading\bot\pytest_lauf.py -q
```
