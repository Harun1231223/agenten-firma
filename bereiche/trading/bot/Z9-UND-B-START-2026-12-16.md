# Z9 behoben und B-Start vorbereitet (trading-entwickler, 2026-12-16)

Kein B-Lauf, kein Tresor, Register nicht beschrieben, nichts committet. Tests: **484 grün** (463 + 8 in `tests/test_z9.py` + 13 in `tests/test_b_laeufe.py`).

## 1. Z9

**Änderung** (`tradingbot/edgar.py`, `_schulden_wert`): Die weiteren Tags `DebtLongtermAndShorttermCombinedAmount`, `DebtAndCapitalLeaseObligations`, `DebtInstrumentCarryingAmount`, `LongTermNotesPayable` + `NotesPayableCurrent`, `UnsecuredLongTermDebt` + `UnsecuredDebtCurrent` gehen nur über das Maximum ein, nie addiert zum übrigen Wert. Der Wert ist nie kleiner als vor Z9.

**Zwei Abweichungen vom Wortlaut des Gutachtens, beide nur strenger, beide nötig für Punkt (c) „keine Einreichung wird lockerer“** (die erste Fassung nach Wortlaut hat (c) verletzt, der Nachweis hat es gefunden):
1. **`DebtInstrumentCarryingAmount` zählt nicht als belastbare Langfrist-Angabe der aktuellen Einreichung**, es geht nur ins Maximum. Es kann ein einzelnes Papier sein (ORCL 10-Q 2022-12: 7 Mrd. von rund 90 Mrd.). Zählte es als Langfrist-Angabe, würde die Regel „früher vorhanden, jetzt fehlt = unbekannt“ ausgehebelt, und ORCL 2022-12-13 wäre mit 9,7 Mrd. „erlaubt“ geworden. Für die Vorgeschichte („hatte früher eine Angabe“) zählen dagegen alle Z9-Gesamt- und Langfrist-Tags. Die Kurzfrist-Tags (`NotesPayableCurrent`, `UnsecuredDebtCurrent`) zählen nirgends als Langfrist-Angabe.
2. **Hat eine Einreichung nach den alten Z1-Tags gar keine Schulden-Angabe, bleibt sie unbekannt**, auch wenn ein Z9-Tag da ist (CDNS, TWLO, ADI-10-Q, WDC: dort würden die neuen Tags richtige Werte liefern, die Datei würde aber lockerer als `d213c275...`). Das ist bewusst konservativ. Kosten: einige erlaubte Tage dieser Firmen bleiben unbekannt (kein Handel). Der Entwickler lockert das nicht von sich aus; wenn der risiko-manager es nachträglich will, wäre es eine eigene Änderung mit neuem Nachweis (nicht vor B).

**Nachweis (automatisch):** `z9_nachweis.py` (Exit 0 = erbracht) und Test `test_nachweis_orcl_nicht_erlaubt_und_nichts_lockerer` (läuft nur, wenn die echten Dateien da sind). Ergebnis auf den echten Dateien:

| Punkt | Ergebnis |
|---|---|
| (a) ORCL 10-K 2019-06-21, 2020-06-22, 2021-06-21, 2022-06-21 | alle nicht erlaubt, 2020-06-22 Schuld 71,8 Mrd. (verlangt ≥ 71,5). ORCL an **0** erlaubten Handelstagen 2019 bis 2022 (alte Datei: 129 / 61 / 60 / 60 Wochentage in 2019 / 2020 / 2021 / 2022) |
| (b) ADI 2020-02-19 | erlaubt, Schuld rund 5,49 Mrd. |
| (c) neue Datei gegen alte (SHA-256 `d213c275...` geprüft, Kopie in `D:\Firma\trading-daten\edgar\archiv\halal-historie.vor-Z9.json`) | **0 von 11.017 Einreichungen lockerer, 0 von 540.930 Wertpapier-Tagen (190 Symbole, Wochentage 2016-01 bis 2026-11) lockerer.** Strenger: 10 Einreichungen (7 erlaubt -> nicht erlaubt, 2 erlaubt -> unbekannt, 1 nicht erlaubt -> unbekannt), 622 Wertpapier-Tage. Betroffen nur ORCL (7), TMUS (2), MCHP (1). Keine Schuld einer Einreichung wurde kleiner |
| (d) Suite | 484 grün (175 s) |
| (e) neue Prüfsumme | `halal_sha256` = `4ee0fa4d10599a3af8e1b2af1a71397bcd219a358e459525e25b1c331291826a` (zweimal gebaut, gleich). Z8-Anteile unverändert (Trockenlauf `vor_b_trockenlauf.py`). Nachträge in `VOR-B-BEREIT-2026-12-16.md` und `HALAL-HISTORIE-BERICHT.md` (dort die neue Statistik: 2020 bis 2024 erlaubt 51.821 = 21,7 %) |

Auffällig für den risiko-manager (nicht Teil des Auftrags): TMUS (2 Einreichungen erlaubt -> nicht erlaubt) und MCHP (1) werden durch die Gesamt-Tags strenger. Das ist die Richtung des Gutachtens, aber nicht in der Stichprobe von ihm gewesen. Die `halal-historie-zins-vortragen.json` wurde beim Bauen ebenfalls neu geschrieben (nicht für B, alte Fassung im Archiv).

Im Archiv liegen jetzt: `halal-historie.vor-Z9.json`, `halal-statistik.vor-Z9.json`, `halal-historie-zins-vortragen.vor-Z9.json`. Nichts gelöscht.

## 2. Start-Skript `bot/b_laeufe.py`

Es startet nichts anderes als `zeitmaschine_lauf.py walkforward` (kein Tresor, keine neue Variante), je Variante genau einmal, in der Reihenfolge **S03, S01, S02, S04, S05, D01, D02, D03**, mit `--bestaetigt-durch-risiko-manager`, `--halal-datei D:\Firma\trading-daten\edgar\halal-historie.json` (streng, fest eingebaut, nie die zins-vortragen-Datei) und `--prozesse 3`.

**Vor jedem Lauf (sonst Halt):** `git status --porcelain -- bereiche/trading/bot` leer; HEAD gleich dem HEAD des ersten Laufs; die drei Prüfsummen (selbst neu berechnet) gleich den Vorgaben; mindestens 1.500 MB freier Speicher; Variante noch nicht im Register als ausgewertet (eine schon eingetragene wird nur geprüft und übersprungen, nie wiederholt); keine verwaiste Ergebnisdatei.
**Nach jedem Lauf (sonst Halt):** Register-Eintrag `lauf_b`: `halal_sha256`, `symbole_sha256`, `kalender_sha256` gleich den Vorgaben und gleich dem ersten Lauf, `commit` gleich Start-HEAD, `arbeitsstand_sauber` true; Ergebnisdatei vorhanden; Längen `tage`, `bot`, `spus`, `fenster_nr`, `slippage_anteil` der `rohreihen` gleich und nicht leer.
**Vorgaben im Skript:** kalender `cb72df39...51893`, symbole `ffed310e...4ea5`, halal `4ee0fa4d...1826a`.
**Fehlerfälle nach Punkt 7:** Ergebnisdatei ohne Register-Eintrag oder Rückgabewert ungleich 0 mit Ergebnisdatei = Halt mit Meldung „gilt als ausgewertet, rechte Hand trägt nach, Neustart nur mit `wiederholung_vormerken` und Grund“. Absturz vor der Ergebnisdatei = Halt mit Verweis auf das Log; ein Neustart ist dann ohne Eintrag erlaubt. Auch dann ein Halt, kein automatischer Neuversuch.
**Sonstiges:** hält den Rechner wach (Windows `SetThreadExecutionState`), misst alle 30 s freien Speicher und alle `python.exe`-Prozesse (Anzahl, Arbeitsspeicher) für den Bericht. Nie ein User-Agent, nie Kontodaten. Der Bericht enthält **keine Kennzahlen und keine Rangfolge**.

**Wohin geschrieben wird (Lösung des Problems „Arbeitsstand nicht sauber“):** Der Lauf schreibt nichts unter `bereiche/trading/bot`.
- Ergebnisdateien: `D:\Firma\trading-daten\ergebnisse\B-<ID>-<Datum>.json` (feste Konstante in `zeitmaschine_lauf.py`, außerhalb des Repos).
- Register: `bereiche/trading/varianten-register.json`. Das liegt im Repo, aber **neben** `bot/`, nicht darin (`REGISTER_STANDARD` = zwei Ordner über `tradingbot/`). Die Prüfung `git status --porcelain -- bereiche/trading/bot` und `arbeitsstand_sauber` sehen es deshalb nicht, und der zweite Lauf scheitert nicht daran. Ein Test (`test_ausgabeorte_liegen_nicht_unter_bot`) hält das fest.
- Logs und Statusbericht: `D:\Firma\trading-daten\b-laeufe\` (`<Datum>-<ID>.log`, `<Datum>-b-laeufe.log`, `STATUS-<Datum>.md`, nach jeder fertigen Variante aktualisiert).
- `__pycache__` und `bot/daten/` sind in `.gitignore`. Geprüft: `git status` zeigt nach Tests und Trockenlauf nur meine drei Quelldateien.
- Folge für die rechte Hand: Das Register ändert sich nach jedem Lauf. Es sollte nach den Läufen (oder zwischendurch) committet werden, **aber nicht** Dateien unter `bot/` ändern, solange Läufe offen sind.

**Trockenlauf** `--nur-pruefen` (rechnet nichts, schreibt nichts): Prüfsummen OK (alle drei, 191 Symbole), Register: alle 8 freigabefähig und noch nicht ausgewertet, keine Altlast in `ergebnisse`, 4.194 MB frei von 8.124 MB, Ausgabeorte außerhalb von `bot/`, Halal-Datei streng. **Einziger Fehler: Code-Stand nicht sauber**, weil die Änderungen noch nicht committet sind (`edgar.py`, `b_laeufe.py`, `z9_nachweis.py`, `tests/test_z9.py`, `tests/test_b_laeufe.py`; dazu die Berichtsdateien). Das ist so gewollt. Nach dem Commit ist die Zeile grün.

## 3. Ablauf für die rechte Hand

1. Alles committen (Quellcode, Tests, Berichte, `VOR-B-BEREIT` und `HALAL-HISTORIE-BERICHT`). Danach: `git status --porcelain -- bereiche/trading/bot` muss leer sein.
2. Trockenlauf: `D:\Programme\python312\python.exe bereiche\trading\bot\b_laeufe.py --nur-pruefen` muss „bereit zum Start“ melden.
3. Start (aus `D:\Firma\agenten-firma`, am besten im Hintergrund, Laufzeit grob 13 Stunden laut Schätzung, obere Grenze):

```
D:\Programme\python312\python.exe bereiche\trading\bot\b_laeufe.py --start
```

4. Nach einem Halt (Meldung steht im Log und in `STATUS-<Datum>.md`): Ursache lesen, nichts ändern am Code, an der Halal-Datei, am Kalender oder an der Symbolliste, dann dem risiko-manager melden. Erneutes `--start` führt bereits eingetragene Varianten nicht noch einmal aus.
5. Parallel nichts anderes rechnen: der Rechner hat 4 Kerne und 8 GB (derzeit 4,2 GB frei). Die schwersten Läufe sind D01 bis D03.

## 4. Bekannte Schwächen

- Laufzeit und Speicherbedarf bei 3 Prozessen wurden nie am echten B-Lauf gemessen. Das Skript misst mit und hält bei unter 1.500 MB frei nur **vor** einem Lauf an, nicht mittendrin.
- „Höchstens 3 Prozesse“ heißt 3 Rechen-Prozesse (`--prozesse 3`) plus der wartende Eltern-Prozess des Laufs und das Skript selbst. Der Bericht nennt die beobachtete Höchstzahl der `python.exe` (alle auf dem Rechner, nicht nur meine).
- Das Skript kann das Windows-Fenster nicht daran hindern, geschlossen zu werden. Dann bricht der Lauf ab (Punkt 7: je nach Zeitpunkt Neustart mit oder ohne Wiederholungs-Eintrag).
- Z9 Regel 2 (Einreichungen ohne alte Schulden-Tags bleiben unbekannt) ist konservativ und kostet einige erlaubte Tage (CDNS, TWLO, ADI, WDC). K10 (Leasing) und K12 (Anteil mit Kursdaten) weiterhin offen, nicht vor B.

## 5. Was der risiko-manager prüfen soll

- `git diff` von `tradingbot/edgar.py` (Z9) und `z9_nachweis.py` auf den Nachweis: wirklich je Einreichung und je Tag, nicht nur Stichproben.
- TMUS und MCHP (strenger durch die Gesamt-Tags) kurz gegen die Rohdaten.
- Dass `b_laeufe.py` die Anweisung Abschnitt 5 vollständig abbildet (Reihenfolge, Halt, Längenprüfung, nur streng, keine Wiederholung).
