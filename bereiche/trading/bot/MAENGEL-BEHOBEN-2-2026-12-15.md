# Maengel behoben, Runde 2 (2026-12-15)

Gebaut vom `trading-entwickler`. Nur Paper/Backtest, keine Strategie-Logik, keine Commits, keine Live-Abrufe. Grundlage: `risiko/NACHPRUEFUNG-GERUEST-2026-12-15.md`.

## Testlauf
`D:\Programme\python312\python.exe bereiche\trading\bot\pytest_lauf.py`: **347 passed, 0 xfailed, 0 failed** (vorher 318 passed + 4 xfailed).
Abnahme nach Abschnitt 8: in `tests/test_risiko_pruefung_2.py` wurden NUR die vier `@mangel(...)`-Zeilen entfernt (Testlogik unveraendert; die Hilfsfunktion `mangel` steht noch in der Datei, ungenutzt). Alle vier laufen ohne xfail gruen.

## Tabelle
| Nr. | Wie | Test |
|---|---|---|
| N1 | `Bot.order` ruft keinen Tageswechsel mehr aus der Orderzeit des Aufrufers. Tageswechsel und Uhr kommen nur aus verarbeiteten Balken. Order spaeter als Uhr + 1 Balken wird blockiert und im Journal protokolliert (`zeit_in_zukunft`). `pruefe_notfaelle(jetzt, ...)` stellt weder Uhr noch Tag (kann nur Schliessen ausloesen, also nur strenger wirken); intern ruft `balken()` `_notfaelle` | `test_N1_*` (2 des risiko-managers), `test_N1_notfall_aufruf_*`, `test_N1_order_nach_der_uhr_*` |
| N2 | `sync_zustand(kurse)`: Kapital, Hoechststand und Notaus-Verkaufspreise nutzen Balkenkurse; Aufruferkurse wirken dort nur nach UNTEN. In den Marktdaten (Groessenrechnung, Referenzkurs-Abgleich) zaehlt der HOEHERE Wert (strenger). Aufruferkurse werden nie in `_kurse` gespeichert. Nur die Eroeffnung aus dem Fuell-Tor (`vertraut=True`, aus dem Balken) wird gespeichert | `test_N2_gefaelschter_kurs_*`, `test_N2_aufruferkurs_nach_unten_*`, `test_N2_notaus_verkauft_nicht_zum_aufruferkurs` |
| N3 | Risiko der Aufstockung wird mit dem tieferen von Order-Stop und Positions-Stop gerechnet (der Simulator behaelt den Positions-Stop). Hat die Position keinen Stop, uebernimmt sie den der Aufstockung | `test_N3_aufstocken_mit_engem_stop_*`, `test_N3_aufstocken_mit_gleichem_*`, `test_N3_stoplose_position_*` |
| R1 | Pruefung `R1_aufwaermzeit` (Kauf nur mit Engine-ATR und -Volumen/-Umsatz). Schalter `KontoZustand.aufwaermung_pflicht`, vom Bot im Backtest-Modus gesetzt (Paper: aus). Backtest ohne Strenge (`strikt=False`) wirft ValueError | `test_R1_*`, `test_backtest_ohne_strenge_nicht_moeglich` |
| R2 | Neu `tradingbot/marktkap.py`: Stichtagswert (Kurs x Aktienzahl) und 36-Monats-Mittel (Monatsenden, mind. 30 von 36), nur Daten <= Stichtag; Aktienzahlen aus companyfacts (`dei:EntityCommonStockSharesOutstanding`, mit `filed`). Beide Werte gehen in `marktkap`, `halal.bewerte` nimmt den kleineren. Fehlt einer: leer = unbekannt = gesperrt. Kurse hoechstens 7 Tage alt | `test_R2_*` (5) |
| R3 | Pruefung `R3_halal_datierte_quelle` im Backtest: `HalalHistorie.datiert=True`, `HalalListe.datiert=False`. Backtest kauft nur mit Halal-Historie aus datierten Einreichungen | `test_R3_*` |
| R4 | `Kalender.laden(pfad)` (JSON, Format unten), Abdeckung von/bis, Quelle Pflicht, jeder Formfehler = `KalenderFehler`. Im Backtest blockiert `R4_kalender_deckt_tag` jeden Kauf an Tagen ausserhalb der Abdeckung (kein stilles "kein Termin"). **Daten selbst fehlen noch** (siehe offen) | `test_R4_*` (5) |

Format Terminkalender: `{"quelle": "...", "von": "JJJJ-MM-TT", "bis": "JJJJ-MM-TT", "termine": {"JJJJ-MM-TT": ["FOMC","CPI","ARBEITSMARKT"]}}`; Tag = Entscheidungs- bzw. Veroeffentlichungstag. Ablage ausserhalb des Repos: `D:\Firma\trading-daten\terminkalender.json`.

## Aenderungen an Testdateien
- `tests/conftest.py`: **keine Aenderung.**
- `tests/test_maengel_behoben.py` (eigener Test, nicht Pruefdatei): `test_M19_tagesverlust_limit_wirkt_nach_gewinntag` trieb den Tageswechsel ueber `pruefe_notfaelle(Zukunftszeit)`, genau der Weg von N1. Jetzt laufen die zwei Tage ueber `balken()`; geprueft wird dasselbe (Tagesbeginn = 5300 nach Gewinntag).
- Neue Datei `tests/test_nachbesserung_2.py` (25 Tests).

## Quellen fuer R4 (nichts abgerufen, nichts Kostenpflichtiges)
- FOMC: Sitzungskalender inkl. Archiv, federalreserve.gov (monetarypolicy/fomccalendars.htm und Jahresseiten). Entscheidungstag = zweiter Sitzungstag.
- CPI und Arbeitsmarktbericht: Veroeffentlichungskalender des BLS (bls.gov/schedule/news_release, Archiv je Jahr). Beide frei zugaenglich.
- Sonderschliessungen: NYSE-Feiertage/Schliessungen; bis 2000 zurueck in `zeit.py` von Hand gepflegt.
Die Daten habe ich bewusst NICHT aus dem Gedaechtnis eingetragen (erfundene Termine waeren schlimmer als eine Luecke). Ein Abruf (z. B. `rechercheur`) mit Quellenangabe je Jahr ist noetig.

## Offene Punkte
- **R4-Daten fuer den T1-Zeitraum** mit Quelle fuellen (Recherche-Auftrag), Abdeckung von/bis ehrlich setzen. Bis dahin kauft der Backtest nie.
- R3-Hinweis: SIC-Code aus EDGAR ist der heutige (selten Look-Ahead bei Branchenwechsel), im T1-Gutachten ausweisen. Aktiensplits werden in `marktkap.py` nicht bereinigt: Kurse und Aktienzahlen muessen auf gleicher Basis kommen (Datenquelle der Kurshistorie pruefen).
- Weiter gesperrt (unklar = gesperrt, Frage an Harun offen): Branchen-Zweifelsfaelle, Kreuzfahrt/Drogerien/Discounter (N5), Marktkap.-Mittelung (bis dahin der kleinere Wert).
- Weiter offen wie gemeldet: M23 (ntfy-Pflicht), N5, N7, N8, N9, Broker-Paper, Wachter-Anbindung, Dauerlauf (alle vor T2 bzw. gering).
- Bekannt: `Kalender()` ohne Abdeckung (Standard in Unit-Tests) verlangt keine Abdeckung, nur der Backtest-Modus erzwingt sie.
