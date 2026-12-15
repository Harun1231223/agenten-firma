# Geruest-Bericht Trading-Bot (2026-12-15)

Gebaut vom `trading-entwickler`. Nur Paper/Backtest, keine Strategie, keine Commits, keine Konten, keine Schluessel.

## Was gebaut wurde
Siehe `README.md` (Tabelle der Module). Alle Punkte des Auftrags: Datenpipeline (Alpaca-IEX-Quelle + Offline-Beispieldaten), Halal-Screening, Journal (SQLite), Waechter, harte Limits als Konstanten, Not-Aus (STOP-Datei, Daytrading/Swing getrennt), ntfy-Melder, Paper-Simulator mit Kostenmodell und T+1, Strategie-Platzhalter, `.env.example`.

## Testergebnis
`154 passed, 0 failed` in ca. 1,2 s (`pytest_lauf.py`). Dateien: `tests/test_konstanten.py`, `test_risiko.py`, `test_notaus_simulator.py`, `test_halal_journal_waechter.py`, `test_sicherheit.py`, `test_zeit_integration.py`. Der Test `test_S14_kein_schluessel_in_der_git_historie` benutzt `git` im Repo.

## venv-Groesse
**15 MB** (nur `pytest` samt Abhaengigkeiten). Abweichung: Das Python unter `D:\Programme\python312` ist die eingebettete Variante ohne `venv`-Modul. Statt `.venv` als echte venv liegen die Pakete in `.venv/pkgs` (`pip install --target`), gestartet ueber `pytest_lauf.py`. Der Bot selbst nutzt nur die Standardbibliothek (kein `requests`, kein `pandas`).

## Sicherheits-Checkliste (KRITERIEN Abschnitt 8)
Zeitzonen-Rechnung (S7) ohne `zoneinfo`, weil Windows keine tz-Datenbank hat; US-Sommerzeit ist selbst berechnet und getestet (Maerz 2027).

| Nr. | Stand | Nachweis / was offen ist |
|---|---|---|
| S1 Risiko pro Trade | getestet | Daytrading 0,5 %, Swing 1 %, Mindest-Stop 1 x ATR, Kauf ohne Stop blockiert, Halbierung ab 7,5 % Drawdown |
| S2 Position/Anzahl/Summenrisiko | getestet | Positionsgroesse 25/20 %, 4/5 Positionen, Summenrisiko 2/5 % |
| S3 Tagesverlust | getestet (Automatik) | Daytrading: Kaeufe blockiert + Aktion "alles schliessen"; Swing nur Kaeufe blockiert. **Offen:** Probe im Betrieb |
| S4 Not-Stopp 15 % | getestet | Schliessen, Markierung, Neustart-Versuch scheitert, nur `NEUSTART-FREIGABE` hebt auf, Test dass kein Code die Freigabe-Datei schreibt |
| S5 Halal vor jeder Order | getestet | gesperrt, unbekannt, veraltet (121 Tage), fehlende/kaputte Liste, Schreibweisen-Umgehung. **Offen:** Umgehungsversuch durch den risiko-manager; Fundamentaldaten (EDGAR) noch nicht angebunden |
| S6 Long/Margin/Free Riding | getestet | Verkauf ueber Bestand, Leerverkauf, Kauf ueber abgerechnetes Geld (auch im Simulator), Verkauf mit unabgerechnet gekauftem Bestand, kein Nachkaufen im Verlust |
| S7 Aktien, Handelszeit | getestet | ETF/Option/Krypto/Future/CFD/Forex/Anleihe blockiert, 9:30-16:00 ET, Wochenende, Feiertag, versetzte Umstellung Maerz 2027. Boersenfeiertage selbst berechnet, **Halbtage (z. B. 24.12.) nicht abgebildet** |
| S8 Pause-Fenster | getestet | FOMC (Daytrading 13:30-15:00, Swing bis 15:00), CPI/Arbeitsmarkt vor 10:00, Swing-Vortag halbes Risiko. **Offen:** Kalender der Termine ist nur ein Datenobjekt, keine echte Terminliste (kommt mit Zeitmaschine/Nachrichten-Modul) |
| S9 Not-Aus | getestet (Automatik) | STOP-Datei: Kaeufe blockiert, Daytrading schliesst alles + storniert, Swing nur Kaeufe/Orders stoppen und Stops bleiben, laeuft auch bei totem Melder, Dauer gemessen (< 60 s). **Offen:** Probe im Betrieb mit Broker-Paper; kein Zeitplaner, der das Pruefen laufend aufruft |
| S10 Waechter Daten | getestet | veraltet > 60 s, Luecke > 3 Min, Ausreisser > 8 % (mit/ohne Bestaetigung), Kurs <= 0, falsche Reihenfolge. **Offen:** Anbindung an den Live-Datenstrom und Folge "keine neuen Kaeufe" ist ueber `waechter_pause` im Zustand vorbereitet, aber noch keine Schleife |
| S11 Verbindungsabbruch | getestet (Logik) | > 60 s weg, Abgleich nach Wiederverbindung. **Offen:** Probe mit echter Broker-Verbindung (noch kein Broker) |
| S12 Ungewoehnlicher Verlust | getestet (Logik) | Einzelverlust > 2 x Risiko, 2/3 Tagesverlust in 30 Min., Konto-/Positionsabgleich. **Offen:** Abgleich gegen echtes Broker-Konto |
| S13 Melder | getestet | nur Symbol/Richtung/Menge/Grund/Risiko %, Filter gegen Dollar-/Euro-Betraege, Kontonummern, Schluessel, Topic >= 32 Zeichen, ohne Topic nur lokales Log, Melder > 10 Min. weg = keine Kaeufe. **Offen:** Probe mit echtem ntfy-Topic (Harun) |
| S14 Schluessel | getestet | `.env`, `STOP`, `.venv`, `NOTSTOPP.json`, `NEUSTART-FREIGABE`, `daten/` per `git check-ignore`; `.env.example` nur Platzhalter; Historie und Dateien ohne Schluessel-Muster; kein Live-Host, kein `/v2/orders`, kein Live-Modus. **Offen:** Nachweis Auszahlungsrecht durch Harun |
| S15 Journal | getestet (Zeitmaschine/Paper-Simulator) | alle Pflichtfelder, ungueltige Eintraege abgelehnt, blockierte Orders protokolliert, Ergebnis aller Limit-Pruefungen je Trade. **Offen:** taeglicher Abgleich mit Broker |
| S16 Dashboard | nicht Teil des Gerueste | Test prueft nur `data/trading.json` auf Geheimnis-Woerter. Eigentliche Durchsicht Dashboard durch risiko-manager |

## Bekannte Schwaechen
- Kein Zeitplaner/Dauerlauf: `Bot.pruefe_notfaelle` und die Waechter muessen von einer Schleife aufgerufen werden (kommt mit Paper-Betrieb).
- Halal: keine Anbindung an SEC EDGAR, Liste kommt nur aus `HalalListe.laden(JSON)` oder aus uebergebenen Fundamentaldaten. Standard AAOIFI vorlaeufig, Forderungstest und Marktkap-Mittelung offen.
- Alpaca-Quelle ist **nicht gegen die echte API getestet** (kein Konto). Ob die Basic-Historie IEX oder SIP liefert (KRITERIEN Abschnitt 4), ist noch zu pruefen.
- Boersenkalender ohne Halbtage und ohne Sonderschliessungen.
- Gebuehr-Auslegung (Mindestgebuehr vor 1-%-Deckel) ist eine strenge Annahme, siehe README.
- Kennzahlen nach `data/trading.json` noch nicht geschrieben (kommt mit der Zeitmaschine); Schema nicht geaendert.
- `.gitignore` um `NOTSTOPP.json`, `NEUSTART-FREIGABE`, `.pytest_cache` erweitert.

## Was der risiko-manager pruefen soll
`tradingbot/konstanten.py` gegen KRITERIEN 2/3, `risiko.py` (alle Pruefungen, Umgehungsversuche, GeprueftOrder-Token), `notaus.py`, `halal.py`, `simulator.py` (T+1, Free-Riding-Weg) und `tests/`.

## Was Harun fuer den Datenzugang tun muss (nur er darf Konten anlegen)
1. Kostenloses Alpaca-Konto (Paper) anlegen, ob Deutschland frei ist, zeigt der Anmeldeprozess (T0 offen). Nur **Paper**-Schluessel erzeugen.
2. `bot/.env.example` nach `bot/.env` kopieren und `ALPACA_KEY_ID`, `ALPACA_SECRET_KEY` eintragen. Nichts davon in den Chat oder in Commits.
3. ntfy-App aufs Handy, ein zufaelliges Topic mit mindestens 32 Zeichen waehlen, in `.env` bei `NTFY_TOPIC` eintragen und in der App abonnieren.
4. Sagen, wenn der Zugang steht. Dann prueft der `trading-entwickler` die Alpaca-Quelle (IEX/SIP) und baut den EDGAR-Abruf. Ohne Konto laeuft die Zeitmaschine zunaechst nur auf Beispieldaten.
