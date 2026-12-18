# Handy-Meldungen im Paper-Probelauf S04/S05 (trading-entwickler, 2026-12-18)

Weiter nur Spielgeld, **kein Broker-Pfad** (Test unveraendert streng). Nicht committet, keine Stufe freigegeben, Strategie und `konstanten.py` unberuehrt.

## Was geaendert wurde
- **Neu `tradingbot/paper_melder.py`**: sendet ueber ntfy (Topic nur aus `bot/.env`, `NTFY_TOPIC`, mind. 32 Zeichen; nie ausgegeben, geloggt oder gespeichert). Jede Nachricht geht durch `melder.nachricht_sauber` (**unveraendert, nicht gelockert**, Entscheidung Harun 2026-12-14): **keine Dollarbetraege, kein Kontostand, keine Summen**. Was durchfaellt, wird nicht gesendet, nur lokal geloggt.
- **Inhalt je Konto, Titel immer "Paper S04 - ..." bzw. "Paper S05 - ..."**: jeder Kauf/Verkauf (Aktie, Menge, Kurs je Aktie, Grund; Verkauf mit Ergebnis in %), abends Tagesende (Tag %, seit Start %, offene Positionen, Abstand zum Not-Stopp in Prozentpunkten), Warnungen mit hoher Prioritaet (Not-Stopp = urgent, STOP-Datei, Datenfehler, Halal-Fehler, Wächter-Pause, Tag abgelehnt, Absturz = urgent). Gemeinsame Warnungen (STOP, Halal, Daten) einmal fuer "S04 + S05".
- **Nachgeholte Tage**: eine einzige Sammelnachricht je Konto ("nachgeholt": Zeitraum, bis 12 Trades, Stand, Warnungen) statt einer Flut.
- **Sendefehler stoeren nie**: Ausnahmen werden abgefangen, `melder.log` (global und je Konto) bekommt nur die Fehlerklasse (nie URL/Topic). Fehlgeschlagene Nachrichten bleiben in `meldungen.json` (Warteschlange) und werden beim naechsten Start nachgesendet.
- **Doppelstart = keine Doppelmeldung**: Schluessel je Nachricht (z. B. Konto|trade|Id, Konto|tag|Datum) in `D:\Firma\trading-daten\paper\meldungen.json`.
- **Unter pytest sendet der Standard-Sender nie echt** (verweigert), Tests nutzen einen Fake-Sender.
- `paper_betrieb.py`: Meldungen nach jedem verarbeiteten Konto-Tag, Warnungen an den Fehlerstellen, Absturz-Meldung in `paper_lauf.py`. `paper_kern.py`: nur Kommentare.
- **`python paper_lauf.py testmeldung`**: genau eine Nachricht "Paper-Probelauf: Meldungen aktiv". NICHT ausgefuehrt.
- **Dashboard-Status (Zusatzauftrag)**: `paperKonten[].status` ("laeuft" | "notstopp" | "gesperrt") und `statusGrund` aus NOTSTOPP.json, STOP-Datei, Halal-/Kalender-/Daten-Sperren; ohne Betraege. Sonst Dashboard-JSON unveraendert.

## Tests
- Alter Test "nie senden" ersetzt durch `test_kein_broker_pfad_und_ntfy_nur_im_melder_modul` (Broker-Strings in allen paper_*-Dateien verboten, ntfy/Topic/`lade_env` nur in `paper_melder.py`).
- Neu `tests/test_paper_meldungen.py` (21 Tests): ohne/zu kurzes Topic kein Senden, Topic aus .env, Standard-Sender gesperrt, Topic nie in Logs/Dateien/Ausgabe/Dashboard-JSON (auch wenn der Fehlertext es enthaelt), Sendefehler (Lauf identisch, Nachsenden, Sender stuerzt mit MemoryError ab), Doppelstart (auch neuer Prozess), Inhalt und Kennzeichnung beider Konten, Verkauf mit Ergebnis in %, unsaubere Nachricht, Sammelmeldung, Warnungen (STOP, Not-Stopp urgent nur S04, Halal, Tag abgelehnt einmalig, Absturz), Testmeldung (mit und ohne Topic), Dashboard-Status.
- Gesamtergebnis: siehe Rueckmeldung (Stand beim Schreiben: Lauf der ganzen Suite).

## Grenzen
- Kurs je Aktie wird als Zahl ohne Waehrungszeichen gesendet (besteht die Pruefung). Stopp-/Halal-Gruende stammen aus dem Journal-Text (auf 110 Zeichen gekuerzt).
- Not-Stopp-Warnung kommt beim Lauf des Tages, an dem er aktiv wird, nicht in Echtzeit (der Lauf rechnet einmal abends). Nach dem Tag kaeme auch kein Preis mehr: es gibt keine Intraday-Meldungen.
- Ntfy ohne Anmeldung: Wer das Topic kennt, kann mitlesen. Deshalb keine Betraege.
- Eine nicht erreichbare Warteschlange (Netz weg) sendet erst beim naechsten Start nach.

## Fuer den risiko-manager (ab 21.12.)
1. `nachricht_sauber` unveraendert und fuer ALLE Paper-Nachrichten wirksam (`paper_melder._senden`); kein Weg am Filter vorbei.
2. Kein Topic/Schluessel in Logs, `meldungen.json`, Dashboard-JSON, Konsole (Test plus Durchsicht von `melder.log` nach dem ersten echten Lauf).
3. Sendefehler und Doppelstart ohne Wirkung auf Konto, Journal, Limits; Meldungen entstehen nach dem atomaren Tagesabschluss und aendern nichts am Zustand.
4. Kein Broker-/Order-Pfad (Test `test_kein_broker_pfad_...` plus bestehende Sicherheitstests).
5. Dass Warnungen (Not-Stopp, STOP, Halal, Daten, Absturz) in einem echten Fall ankommen; Status `notstopp`/`gesperrt` im Dashboard stimmt.
