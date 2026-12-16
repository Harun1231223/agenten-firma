# Vor B bereit (trading-entwickler, 2026-12-16)

Kein Walk-Forward, kein Abschnitt B, kein Tresor, Register nicht beschrieben, nicht committet. Tests: 463 grün (457 + 6 neue in `tests/test_z8_einbau.py`).

## 1. Z8 eingebaut (`tradingbot/zm_walkforward.py`)
- `anteil_einstellfenster(halal, symbole, von, bis, universum=None)`: Handelstage mit mindestens einer Aktie, die laut Halal-Historie am Tag `erlaubt` ist (Prüfung zum jeweiligen Tag, kein Look-Ahead) und im Universum ist (Symbolliste, bei vorhandener Aktienliste zusätzlich notiert am Tag), geteilt durch alle Handelstage des Fensters.
- `einstellen` nimmt die Mindestzahl aus `strategie_varianten.min_trades_einstellen(haltedauer, anteil)`. Basis 300/120 und `min_anteil` 0,25 stehen nur dort, nicht doppelt. Ein Test vergleicht diese Funktion mit den Werten im Register (`festlegungen_vor_b`). Anteil unter 0,25: keine Einstellung, es wird nicht gerechnet, Fenster = Bargeld (Z4).
- `bewerte_einstellung(erg, haltedauer, min_trades)` bekommt die Mindestzahl übergeben.
- Ergebnisdatei: `fenster[i].einstell` mit `anteil`, `tage_mit_handelbarer_aktie`, `tage_gesamt`, `min_trades`, `min_anteil` (auch bei Bargeld-Fenstern). Fingerabdrücke der Varianten unverändert (Test grün).
- Tests (synthetisch, offline): Anteil aus Halal und Handelstagen, Look-Ahead-Probe, leere Symbolliste, Grenzfall 0,2499 (Bargeld, nichts gerechnet) und genau 0,25 (Mindestzahl 30 bei Swing), 29 statt 30 Trades ungültig, Metadaten in Fensterliste, Register gegen Funktion.

## 2. Trockenlauf (nur Anteile, `vor_b_trockenlauf.py`, 0,9 s)
Halal-Datei streng, 191 Symbole aus der Ablage. Quant-Erwartung und Rechnung stimmen **in allen 10 Fenstern genau überein**, keine Abweichung.

| Fenster | Handelstage mit Aktie / gesamt | Anteil | Daytrading | Swing |
|---|---|---|---|---|
| F1 | 365 / 754 | 0,4841 | 146 | 59 |
| F2 | 490 / 754 | 0,6499 | 195 | 78 |
| F3 | 618 / 756 | 0,8175 | 246 | 99 |
| F4 | 742 / 755 | 0,9828 | 295 | 118 |
| F5 bis F10 | alle | 1,0 | 300 | 120 |

(F5 757/757, F7 756/756, F9 und F10 753/753. Kein Fenster unter 0,25.)

## 3. Prüfsummen für den B-Start (Z6/Z7)
- Symbolliste: 191 Symbole mit Tages- und Minutendaten (ohne SPY und SPUS; mit SPY als Referenz 192 Symbole mit Minutendaten), SPUS Tagesdaten fertig.
  - `symbole_sha256` = `ffed310e4540fc9c5315e10a489d54cdd78af526eea8301b272e79b9f4ca4ea5`
- Halal-Datei `D:\Firma\trading-daten\edgar\halal-historie.json`:
  - `halal_sha256` = `d213c275adf727edc89aa5a555c2c44efa3b6fd2e2227ed5a3858f59f0dc128c`
- Terminkalender `D:\Firma\trading-daten\terminkalender.json`:
  - `kalender_sha256` = `cb72df3988821313de04ed483646df54b2b378fd32cdf8b9c37be4f7faf51893`
- Code-Stand: aktuelles HEAD `cebcd8d`, aber `arbeitsstand_sauber` = false (uncommittete Änderungen an `zm_walkforward.py`, den neuen Tests und `vor_b_trockenlauf.py`). **Erst committen, dann beim B-Start `lauf_einstellungen` neu rechnen lassen** (macht `zeitmaschine_lauf.py walkforward` selbst). Die drei Prüfsummen oben bleiben dabei gleich, solange die Dateien unverändert sind.
- Neu ausgeben: `D:\Programme\python312\python.exe bereiche\trading\bot\vor_b_trockenlauf.py`.

## 4. Rauchtest und Laufzeit (Abschnitt A, 2017-03-01 bis 2017-06-30, 86 Handelstage, 191 Symbole, alle als erlaubt = Testdaten, Grundeinstellung; keine Kennzahl ausgewertet)
- Swing S01: 15 bis 19 s (rund 0,2 s je Handelstag), 69 bis 72 Trades, kein Notstopp.
- Daytrading D01: 96 s (rund 1,1 s je Handelstag), 37 Trades, kein Notstopp.
- Hochrechnung je Walk-Forward (10 Fenster: je Fenster alle Rasterpunkte auf 36 Monaten plus Test und Stresslauf auf 6 Monaten, also Rasterpunkte × 756 + 252 Tage je Fenster), CPU-Zeit durch 3 Prozesse (Standard, 4 Kerne, 8 GB RAM; Speicherverbrauch nicht gemessen):

| Variante | Tage insgesamt | CPU-Zeit | mit 3 Prozessen |
|---|---|---|---|
| Swing mit 9 Punkten (S01, S02, S04, S05) | 70.560 | ca. 3,4 h | ca. 1 bis 1,2 h |
| Swing S03 (3 Punkte) | 25.200 | ca. 1,2 h | ca. 25 min |
| Daytrading mit 3 Punkten (D01 bis D03) | 25.200 | ca. 7,8 h | ca. 2,6 h (mit 4 Prozessen ca. 2 h) |

Alle 8 Varianten zusammen: grob 13 Stunden mit 3 Prozessen. Das ist eine obere Schätzung, weil im Rauchtest alle 191 Symbole erlaubt waren; mit der echten strengen Halal-Liste sind weniger handelbar (vor allem F1 bis F3), das Rechnen geht schneller. Hinzu kommen Monte-Carlo mit 10.000 Läufen (Sekunden) sowie Kapital-Staffel und Nachbar-Stabilität (1.11/1.14, je grob ein weiterer Testfenster-Lauf pro Punkt, klein gegen das Einstellen). Fenster laufen nacheinander, die Rasterpunkte je Fenster parallel.

## Schwächen / Hinweise für den risiko-manager
- `anteil` zählt Halal ∩ Symbolliste. Ob ein Symbol an dem Tag schon Kursdaten hatte (IPO nach Halal-Eintrag), prüft die Zählung nicht; im Lauf selbst setzt `_handelbar` das durch. Der Anteil könnte dadurch einzelne Tage zu hoch liegen; im Trockenlauf ist das nicht aufgefallen (Werte decken sich mit der Erwartung).
- `_CTX["universum"]` ist im B-Aufruf `None` (keine Aktienliste), der Filter „notiert am Tag“ ist also ungenutzt (Z7-Lücke, wie bisher).
- Speicherbedarf bei 3 parallelen Prozessen auf 8 GB wurde nicht gemessen, vor dem echten Lauf beobachten.

## Nachtrag Z9 (2026-12-16)
Halal-Datei nach Z9 neu gebaut: `halal_sha256` = `4ee0fa4d10599a3af8e1b2af1a71397bcd219a358e459525e25b1c331291826a` (ersetzt `d213c275...`). Kalender und Symbolliste unverändert. Z8-Anteile je Fenster unverändert (Trockenlauf `vor_b_trockenlauf.py`: F1 0,4841, F2 0,6499, F3 0,8175, F4 0,9828, F5 bis F10 1,0). Details: `Z9-UND-B-START-2026-12-16.md`, `HALAL-HISTORIE-BERICHT.md`.
