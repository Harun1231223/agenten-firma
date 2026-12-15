# Trading-Bot: Geruest (nur Paper/Backtest, keine Strategie)

Stand 2026-12-15. Gebaut vom `trading-entwickler`. Es gibt **keinen** Echtgeld-Pfad: `Modus` kennt nur `backtest` und `paper`, im Code steht nur die Paper-URL von Alpaca, es gibt keinen Order-Aufruf an einen Broker. Pruefung: `risiko-manager`.

## Aufbau (`tradingbot/`)

| Datei | Aufgabe |
|---|---|
| `konstanten.py` | Alle harten Limits und das Kostenmodell als **Konstanten** (frozen, kein Konfig-Pfad). Werte aus `risiko/KRITERIEN.md` Abschnitt 2 und 3 |
| `risiko.py` | Vetorecht vor jeder Order. Fuehrt immer **alle** Pruefungen aus (S1-S9, Halal, Handelszeit, Pausen) und liefert die Liste fuers Journal. Nur eine hier bestandene Order wird zum `GeprueftOrder`, nur das nimmt der Simulator an |
| `halal.py` | Halal-Screening nach `halal/STANDARD.md` (AAOIFI vorlaeufig). Unbekannt, fehlend, veraltet (> 120 Tage) = nicht erlaubt |
| `notaus.py` | `STOP`-Datei (Daytrading: alles schliessen, Swing: nur neue Kaeufe stoppen), Not-Stopp-Markierung bei 15 % Drawdown, Neustart nur ueber `NEUSTART-FREIGABE` von Harun |
| `simulator.py` | Paper-Konto: Gebuehr, Slippage, Naechster-Balken-Ausfuehrung, Stops, T+1 (abgerechnet/unabgerechnet getrennt) |
| `journal.py` | SQLite-Journal, alle Pflichtfelder, plus Tabelle der blockierten Orders |
| `waechter.py` | Datenfehler (S10), Verbindung (S11), ungewoehnlicher Verlust und Abgleich (S12) |
| `melder.py` | ntfy-Melder, Topic nur aus `.env`, prueft jede Nachricht auf Betraege/Kontodaten/Schluessel |
| `daten.py` | `DatenQuelle`-Schnittstelle, `BeispielQuelle` (offline, fester Seed), `AlpacaQuelle` (Basic/IEX, nur Marktdaten, braucht Schluessel) |
| `strategie.py` | Platzhalter: `Signal`, `Strategie`-Protocol, `LeereStrategie`. Die Logik schreibt der `trading-quant` |
| `zeit.py` | ET-Zeit, US-Sommerzeit, Boersenfeiertage, Handelstage ohne externe Pakete |
| `engine.py` | Verdrahtung Order -> Risiko -> Simulator -> Journal -> Melder; Not-Aus-Ausfuehrung |

## Start und Tests

Das Python unter `D:\Programme\python312` ist die eingebettete Variante **ohne** `venv`-Modul. Statt einer echten venv liegen die Pakete (nur `pytest`, ca. 15 MB) in `.venv/pkgs`. Tests:

```
D:\Programme\python312\python.exe bereiche\trading\bot\pytest_lauf.py
```

`pytest_lauf.py` legt temporaere Dateien in `daten/pytest-tmp` ab (nichts auf C:). Alle Ordner `.venv`, `daten`, Dateien `.env`, `STOP`, `NOTSTOPP.json`, `NEUSTART-FREIGABE` stehen in `.gitignore`.

Pakete neu installieren (nur wenn noetig): `python.exe -m pip install --no-cache-dir --target bereiche\trading\bot\.venv\pkgs pytest`

## Not-Aus bedienen

- Not-Aus ausloesen: leere Datei `bereiche/trading/bot/STOP` anlegen. Aufheben: Datei loeschen.
- Not-Stopp (Drawdown 15 %): der Bot legt `NOTSTOPP.json` an. Neustart nur, wenn Harun die leere Datei `NEUSTART-FREIGABE` daneben legt. Kein Code erzeugt diese Datei.

## Zugang einrichten (macht Harun)

`.env.example` nach `.env` kopieren, Paper-Schluessel von Alpaca und ein langes zufaelliges ntfy-Topic (mind. 32 Zeichen) eintragen. Details im `GERUEST-BERICHT.md`.

## Bewusste Festlegungen

- Gebuehr: `max(1 $, min(0,005 $ x Stueck, 1 % des Werts))`. Bei kleinen Orders (unter 100 $) ist die Mindestgebuehr hoeher als der 1-%-Deckel; es gilt die hoehere (strenger). KRITERIEN nennt beide Werte als [Annahme].
- Halal: bei mehreren Marktkapitalisierungen (Stichtag, 36-Monats-Schnitt) gilt der kleinste Wert (strengere Auslegung). Forderungstest ist nicht eingebaut (Standard offen).
- Daytrading: keine neuen Kaeufe ab 15:50 ET (Schliess-Zeitpunkt aus KRITERIEN). Das Schliessen selbst loest die Zeitmaschine/der Lauf aus (`Bot.pruefe_notfaelle`), es gibt noch keinen Zeitplaner.

## Stand nach Maengelbehebung (2026-12-15)

Neue Module: `markt.py` (ATR/Volumen aus den Balken), `branchen.py` (Weissliste SIC/GICS, englisch), `edgar.py` (Parser und Abruf mit User-Agent aus `.env`, Tests nur offline), `universum.py` (Aktienliste inkl. Delistings). Zweites Tor bei der Fuellung: `Bot._fuell_pruefer`. Hoechststand in `daten/HOECHSTSTAND.json` (ignoriert). Pfade fuer STOP, NOTSTOPP und Hoechststand sind Pflicht, sonst keine Kaeufe. Details: `MAENGEL-BEHOBEN-2026-12-15.md`.

Regel fuer Strategie-Code (Test M26): Dateien `tradingbot/strategie*.py` duerfen `konstanten`, `risiko`, `simulator`, `engine`, `notaus`, `journal`, `melder`, `halal` nicht importieren und kein `open`, `exec`, `eval`, `setattr`, `os.` benutzen.

## Zeitmaschine (T1, Stand 2026-12-15)

Neue Module `tradingbot/zm_*.py` (Speicher, Download, Daten, Lauf, Walk-Forward, Auswertung, Register, Halal, Qualitaet) und die
Aufrufer `zeitmaschine_download.py` (Kurshistorie von Alpaca, nur lesend, wiederaufnehmbar) und `zeitmaschine_lauf.py`
(Funktionstest, Walk-Forward, Tresor, Qualitaetsbericht). Daten liegen unter `D:\Firma\trading-daten\kurse\` (nicht im Repo).
Aufbau, Festlegungen und offene Punkte: `ZEITMASCHINE-BERICHT.md`. Abschnitt B und Tresor laufen nur mit Freigabe des
Registers (`varianten-register.json`) und nach Pruefung durch den risiko-manager.
