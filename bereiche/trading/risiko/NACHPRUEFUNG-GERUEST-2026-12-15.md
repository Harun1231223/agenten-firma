# Nachprüfung Bot-Gerüst (2026-12-15)

Prüfer: `risiko-manager` (unabhängig). Grundlage: `PRUEFUNG-GERUEST-2026-12-15.md`, `bot/MAENGEL-BEHOBEN-2026-12-15.md`, Code in `bereiche/trading/bot/tradingbot/`, `halal/STANDARD.md`, `KRITERIEN.md` (bestätigt, Freigabe 20). Kein Bot-Code geändert, keine Commits.

## Urteil

**Basis für T1: freigegeben mit Restauflagen.** Alle 18 „Muss vor T1“-Mängel und M16–M22, M24, M26 sind behoben, meine alten Umgehungstests laufen ohne Abschwächung grün. Ich habe aber **drei neue Wege gefunden, harte Limits zu umgehen** (N1–N3, je mit Test belegt). Sie sind klein zu beheben. **Kein T1-Lauf zählt**, bevor N1–N3 behoben sind und die Restauflagen R1–R4 (unten) erfüllt sind.

Tests selbst ausgeführt: `pytest_lauf.py -q` → **293 passed** (wie gemeldet). Mit meiner neuen Datei `tests/test_risiko_pruefung_2.py`: **318 passed, 4 xfailed**. Die 4 xfail sind die neuen Mängel N1–N3; Gegenprobe mit `--runxfail`: alle 4 schlagen fehl, die Umgehung gelingt also wirklich.

## 1. Unabhängigkeit der Abnahme

- `tests/test_risiko_pruefung.py`: keine `@mangel`-Markierung mehr, alle 30 Fälle prüfen weiter dieselben Bedingungen wie in meinem Gutachten (Grenzwerte, erwartete Blockaden, Prüfdaten gelesen und mit dem Gutachten verglichen). **Einschränkung:** Der Ordner `bot/` ist nicht in Git, deshalb war kein Byte-Vergleich mit meinem Original möglich, nur Lesen. Empfehlung: Testdateien jetzt committen, damit spätere Änderungen sichtbar sind.
- `conftest.py`: Die neuen Standardwerte (drei Pflichtpfade, Liquiditätswerte) **verdecken keine Umgehung**. Begründung: Der M16-Test baut seinen Zustand ohne `mk_zustand` (also wirklich ohne Pfade), der M12-Test setzt die Liquiditätswerte ausdrücklich auf `None`, alle anderen Blockade-Tests werden aus anderen Gründen blockiert (Halal, Menge, Zahl ungültig). Die Standardwerte sind realistisch (Zustand mit Pfaden ist der Normalbetrieb).
- Kleine Schwäche im Bestand: `mk_halal` erzeugt Einträge ohne Einreichungsdatum, und `HalalListe.laden` akzeptiert das (nur `aus_fundamentaldaten` macht sie „unbekannt“). Das ist bei einer Anbieterliste mit Stand-Datum vertretbar, die Aussage „ohne Einreichungsdatum = unbekannt“ im Bericht gilt aber nur für den EDGAR-Weg. Der Look-Ahead-Schutz einer Anbieterliste hängt am ehrlichen Stand-Datum (Prozessregel, siehe R3).
- Eigene ältere Tests des Entwicklers wurden auf die neue Stop-Füllung und englische Branchen umgestellt: passt zu M5/M15, keine Lockerung erkannt.

## 2. Mangel → behoben?

| Nr. | behoben | Nachweis / Anmerkung |
|---|---|---|
| M1 Teilorders | **ja** | Zweites Tor bei der Füllung wirkt: 5 Symbole → genau 4 Positionen, Rest im Journal; Konzentration über zwei Balken blockiert schon bei der Einreichung; Kurslücke nach oben bei Füllung abgelehnt (eigene Tests). Das reicht gegen Konzentration und >4 Positionen, weil das Tor nach jeder einzelnen Füllung den Kontostand neu liest. Rest: Größenprüfung bei Füllung ohne Slippage (N7, gering) |
| M2 Aufstocken | ja (Größe) | Größe nach dem Kauf geprüft. **Neu N3:** Risiko beim Aufstocken falsch (Stop) |
| M3 Referenzkurs | ja | Füllung mit echter Eröffnung neu geprüft. **Neu N2:** Kapital selbst über `kurse` aufblasbar |
| M4 Halal-Look-Ahead | ja | Liste vor Stand, Eintrag vor Einreichung = unbekannt; `HalalHistorie` je Stichtag |
| M5 Branchen fail-open | ja | Weißliste, unklar = gesperrt, Stichproben (Banken, Versicherer, Brauerei, Casino, Waffen, Raketen, Tabak, Spirituosenhandel, REIT, Hotel, Viehzucht, ungültig) korrekt. Lücke bei gemischten Einnahmen: N5 |
| M6 Halbierung | ja | gespeichert, endet erst bei neuem Höchststand |
| M7 Swing-Vortag | ja | halbe Positionsgröße |
| M8 Verfall/Neuprüfung | ja | Verfall und volle Neuprüfung bei Füllung |
| M9 15:50 | ja | Zwangsschluss am Balkenende; Halbtag 12:50 eigener Test grün; 15:49-Order füllt nach 15:50 nicht |
| M10 Halbtage | ja | Hinweis: Sonderschließungen von Hand gepflegt (R4) |
| M11 Naive Zeit | ja (nach unten) | Zurückdatieren blockiert. **Neu N1:** Datieren in die Zukunft nicht |
| M12 Liquidität | ja | fehlend = kein Kauf; Engine verschärft nur |
| M13 ATR | ja, mit Rest | ab 15 Tagen Historie Engine-ATR; davor gelten Aufruferwerte (R1) |
| M14 Kaufgebühr | ja | |
| M15 Stop-Füllung | ja | nächste Eröffnung, schlechterer Wert (wörtlich nach KRITERIEN, eher streng) |
| M16 Pfade/Höchststand | ja | Rest: gelöschte Höchststand-Datei gilt als Erststart (N8, gering) |
| M17 replace | ja | HMAC-Siegel; Schlüssel ist modulglobal, Schutz gegen Fälschung hängt an M26 |
| M18 Groß/klein | ja | |
| M19 Tageswechsel | ja, aber | funktioniert, lässt sich aber durch Zukunftszeit auslösen (N1) |
| M20 Neustart | ja | wie von Harun entschieden: Kapital beim Neustart = neuer Höchststand, in `daten/HOECHSTSTAND.json`; ohne `NEUSTART-FREIGABE` bleibt die Sperre auch nach Neustart mit frischem Zustand (eigener Test); kein Code legt die Freigabe an |
| M21 Meldungen | ja | Rest: Kaufmeldung schon bei Einreichung, auch wenn die Füllung später abgelehnt wird (N9, gering) |
| M22 Journal | ja | |
| M23 ntfy-Pflicht | **nein (offen)** | richtig eingeordnet: vor T2 |
| M24 Swing-Meldung | ja | |
| M26 Strategie-Isolation | ja | statischer Test; die Strategie liefert nur Signale (ohne Menge, Zeit, Kurs) |

## 3. Sicherheits-Checkliste (Stand für das T1-Tor)

| Punkt | Status | Grund |
|---|---|---|
| S1 Risiko pro Trade | **nicht erfüllt** | N3 (Aufstocken: 1,8 % statt 0,5 %), N2 (Bezugskapital aufblasbar) |
| S2 Größe, Anzahl, Summenrisiko | **nicht erfüllt** | N2 (76 % des echten Kapitals in einer Aktie); Anzahl und Konzentration sonst erfüllt |
| S3 Tagesverlust | **nicht erfüllt** | N1 (Order mit morgigem Datum setzt den Tagesbezug zurück) |
| S4 Not-Stopp | erfüllt | Hinweis N8 |
| S5 Halal | erfüllt (Code) / Daten ungeprüft | fail-closed und ohne Look-Ahead; Marktkapitalisierung fehlt noch (R2), gemischte Einnahmen N5 |
| S6 Long, kein Margin, kein Free Riding | **nicht erfüllt** | N1 (unabgerechnete Erlöse werden einen Tag zu früh frei) |
| S7 Aktien, Handelszeit | erfüllt | |
| S8 Pause-Fenster | erfüllt (Code) / Daten fehlen | für T1 braucht es den historischen Terminkalender (R4) |
| S14 Schlüssel | teilweise | `.env` ignoriert (git check-ignore), Historie sauber, Platzhalter in `.env.example`; Nachweis „ohne Auszahlungsrecht“ erst mit Konto (vor T2, Harun) |
| S15 Journal | erfüllt (Zeitmaschine) | Broker-Abgleich erst T2 |

## 4. Neue Mängel nach Schwere

**Muss vor T1 (hart, je ein xfail-Test in `tests/test_risiko_pruefung_2.py`):**
- **N1 Zukunftszeit löst Tageswechsel aus.** `Bot.order` ruft `_tageswechsel(o.zeit)` mit der Zeit vom Aufrufer. Eine Order mit morgigem Datum setzt `kapital_tagesbeginn` neu (Tagesverlust-Sperre aufgehoben, S3) und gibt unabgerechnete Erlöse frei (S6); die Order selbst füllt trotzdem heute. Gleiches gilt für `pruefe_notfaelle(jetzt)`. Behebung: Tageswechsel nur aus der Engine-Uhr (Balken), Orderzeit muss in [Uhr, Uhr + ein Balken] liegen.
- **N2 Kurse vom Aufrufer blasen das Kapital auf.** `order(..., kurse=)` und `pruefe_notfaelle(..., kurse)` schreiben in die Kursliste, aus der Kapital und Höchststand berechnet werden. Test: MSFT „kostet“ 2.000 $ → AAPL-Position 3.800 $ = 76 % des echten Kapitals statt höchstens 25 %. Der aufgeblasene Höchststand wird außerdem dauerhaft gespeichert (löst später falsch den Not-Stopp aus). Behebung: Kapital nur aus Kursen der verarbeiteten Balken; Aufruferkurse höchstens zum Verschärfen.
- **N3 Aufstocken mit engerem Stop.** Das Risiko der Nachkauf-Order wird mit ihrem eigenen Stop (103 $) gerechnet, der Simulator behält aber den alten Positions-Stop (90 $). Test: angeblich 0,24 %, tatsächlich 1,8 % Risiko (Grenze 0,5 %). Behebung: Risiko mit dem Stop rechnen, der danach wirklich gilt (der tiefere), oder den Positions-Stop übernehmen und das Risiko der ganzen Position neu prüfen.

**Restauflagen vor dem ersten T1-Lauf (keine Sicherheitslücke, aber ohne sie ist T1 nicht aussagekräftig):**
- **R1 Aufwärmzeit:** Im Backtest-Modus keine Käufe, solange die Engine keine eigenen ATR- und Volumendaten hat (15 bzw. 20 Tage). Der Schalter fehlt.
- **R2 Marktkapitalisierung** aus Kurs × Aktienzahl zum Stichtag ergänzen; bis dahin ist jede Aktie über den EDGAR-Weg „unbekannt“, T1 hätte keine Aktien. Mittelung (Stichtag oder 36 Monate) ist offen bei Harun; bis dahin der kleinste Wert (strenger), so ist es gebaut.
- **R3 Herkunft der Halal-Daten:** In T1 nur `HalalHistorie` aus Einreichungen mit Datum verwenden, keine heutige Anbieterliste mit rückdatiertem Stand. Hinweis: Der SIC-Code aus EDGAR ist der heutige, nicht der damalige (seltener Look-Ahead bei Firmen, die ihr Geschäft gewechselt haben; im T1-Gutachten ausweisen).
- **R4 Historischer Terminkalender** (FOMC, CPI, Arbeitsmarkt) und Sonderschließungen für den ganzen T1-Zeitraum, sonst rechnet die Zeitmaschine ohne Pause-Fenster.

**Vor T2:**
- M23 (ntfy-Pflicht), Broker-Paper, Wächter, Dauerlauf (wie vom Entwickler eingeordnet).
- **N5 Gemischte Einnahmen:** Der 5-%-Test zählt aus EDGAR nur Zinseinnahmen. Firmen in „erlaubten“ SIC-Codes mit Alkohol-, Tabak-, Glücksspiel- oder Schweinefleisch-Umsatz werden nicht gemessen (Beispiele: Kreuzfahrt SIC 44xx mit Bordcasinos und Bars, Drogerien 5912, Discounter 5331). Abgleich mit einem Screening-Anbieter nach STANDARD.md, bei Abweichung die strengere Einstufung. Bis dahin empfehle ich, Kreuzfahrt als „unklar“ zu führen (Frage 2).
- **N9** Kaufmeldung an Harun schon bei der Einreichung, auch wenn die Füllung danach abgelehnt wird: Meldung erst bei Füllung oder als „eingereicht“ kennzeichnen.

**Gering / später:**
- **N7** Füllungstor prüft die Größe mit der Eröffnung ohne Slippage (bei 10 bp höchstens 25,03 % statt 25 %).
- **N8** Eine gelöschte `HOECHSTSTAND.json` gilt als Erststart (Höchststand = aktuelles Kapital). Nur durch Eingriff von Hand möglich; Erststart besser ausdrücklich markieren.

## 5. Einordnung der offenen Punkte aus dem Entwicklerbericht

| Punkt | Einordnung |
|---|---|
| Aufwärmzeit-Sperre | vor T1 (R1) |
| Marktkapitalisierung | vor T1 (R2), fachlich Voraussetzung, keine Sicherheitslücke (fail-closed) |
| M23 ntfy | vor T2 |
| Branchen-Zweifelsfälle | Frage an Harun, kein Blocker: „unklar = gesperrt“ ist die sichere Seite. Wird das Universum in T1 dadurch zu klein, vor T1 entscheiden |
| Sonderschließungen von Hand | für den T1-Zeitraum vollständig (R4), danach laufend |

## 6. REFERENZKURS_MAX_ABWEICHUNG = 5 %

**Vertretbar.** Der Wert kann nur blockieren, nie lockern: Gerechnet wird mit dem höheren Kurs, und bei der Füllung wird mit der echten Eröffnung neu geprüft. Ein engerer Wert (z. B. 2 %) brächte keinen zusätzlichen Schutz, würde aber bei schnellen Märkten unnötig blockieren. Er ist kein KRITERIEN-Wert und darf ohne Freigabe nur verschärft werden. Er schützt nicht gegen N2, weil der „Marktkurs“ dort selbst vom Aufrufer kommt.

## 7. Fragen an Harun

1. **Branchen-Zweifelsfälle (gesperrt, bis du entscheidest):** Hotels, Restaurants, Supermärkte, Fleischverarbeitung, Medien/Film/Kabel, Flugzeug- und Schiffbau, Navigations-/Wehrelektronik, Broker, Immobilien/REITs. *Erklärung: Diese Branchen haben teils erlaubte, teils verbotene Einnahmen; solange du nichts sagst, handelt der Bot sie nicht.* Zusatz: Google und Meta gelten über ihren SIC-Code als „Software“ (erlaubt), über die Branchenbezeichnung „Interactive Media“ als unklar; soll Medien mit gemischten Inhalten auch für sie gelten?
2. **Kreuzfahrt, Drogerien, Discounter:** Sollen Firmen aus „erlaubten“ Branchen mit spürbarem Alkohol-, Tabak- oder Casino-Umsatz (z. B. Kreuzfahrtlinien mit Bordcasino) gesperrt bleiben, bis ein Anbieter-Abgleich da ist? *Erklärung: Unsere eigene Rechnung sieht nur Zinseinnahmen, nicht den Umsatz aus Alkohol oder Glücksspiel; ich empfehle die strengere Einstufung.*
3. **Marktkapitalisierung: Stichtag oder 36-Monats-Mittel?** *Erklärung: Die Halal-Schwelle „Schulden unter 30 % des Börsenwerts“ hängt davon ab, welchen Börsenwert man nimmt; bis zu deiner Entscheidung nehmen wir den kleineren, also strengeren Wert.*

## 8. Abnahme für die nächste Prüfung

N1–N3 gelten als behoben, wenn in `tests/test_risiko_pruefung_2.py` nur die vier `@mangel(...)`-Zeilen entfernt werden und alle Tests grün sind (Testlogik unverändert). R1–R4 prüfe ich am T1-Tor zusammen mit dem ersten Zeitmaschinen-Lauf, keine eigene Nachprüfung nötig. Das Urteil je Kriterium in `data/trading.json` (Feld `kriterien`) bitte vom `buero` nachziehen: S1, S2, S3, S6 „nicht erfüllt“, S4, S7, S15 „erfüllt“, S5, S8, S14 „ungeprüft“ (Code erfüllt, Daten/Nachweis fehlen).
