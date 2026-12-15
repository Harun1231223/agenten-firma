# Prüfung Bot-Gerüst (2026-12-15)

Prüfer: `risiko-manager`. Geprüft: `bereiche/trading/bot/` (Stand 2026-12-15, gebaut vom `trading-entwickler`, nur Paper/Backtest, ohne Strategie). Maßstab: `KRITERIEN.md` (verbindlich seit 2026-12-15, Freigabe 20), Abschnitte 2, 3, 4 (Pflicht-Prüfungen) und 8. Kein Bot-Code geändert.

## Urteil

**Gerüst tauglich als Basis für T1: mit Auflagen.**

Die Bauweise stimmt: ein einziges Tor (`pruefe_order`) vor jeder Order, Simulator nimmt nur `GeprueftOrder`, Limits als Konstanten ohne Konfig- oder `.env`-Pfad, „unbekannt = nicht erlaubt“ bei Halal, T+1 mit getrenntem Bargeld, kein Live-Endpunkt, keine Schlüssel in Dateien. Aber: Mehrere harte Limits lassen sich heute umgehen (Teilorders, Aufstocken, falscher Referenzkurs). Die Halal-Prüfung hat einen Look-Ahead-Fehler, und unbekannte Branchenbezeichnungen gelten als erlaubt. Mehrere Kostenregeln weichen von Abschnitt 2 ab. **Kein Zeitmaschinen-Lauf mit Strategie-Code zählt für T1, solange die Liste „Muss vor T1“ nicht behoben ist** und alle `xfail`-Tests in `tests/test_risiko_pruefung.py` nicht zu normalen, bestandenen Tests geworden sind.

## Testlauf

| Lauf | Ergebnis |
|---|---|
| Tests des Entwicklers (`pytest_lauf.py -q`) | 154 bestanden, 0 fehlgeschlagen (selbst ausgeführt) |
| Mit meinen Umgehungs-Tests (`tests/test_risiko_pruefung.py`) | 185 bestanden, 30 `xfail` |
| Gegenprobe `--runxfail` | alle 30 `xfail` scheitern an der Prüfbedingung (AssertionError), nicht an Testfehlern. Die Umgehungen gelingen also wirklich |

Aufbau meiner Testdatei: Normale Tests sind Umgehungsversuche, die korrekt scheitern (31). `xfail(strict=True)` sind Umgehungen, die heute gelingen (Mängel M1–M18). Ist ein Mangel behoben, meldet pytest „XPASS“ als Fehler, dann wird der Marker entfernt und der Test bleibt als Schutz. Ausnahme: Der Test zu M13 prüft nur, ob es eine eigene ATR-Prüfung gibt. Er muss umgeschrieben werden, sobald die ATR aus dem Datenmodul kommt.

## Konstanten gegen KRITERIEN Abschnitt 2 und 3 (Wert für Wert)

| Wert | KRITERIEN | `konstanten.py` | Befund |
|---|---|---|---|
| Risiko pro Trade | 0,5 % / 1,0 % | 0.005 / 0.010 | stimmt |
| Mindest-Stop | 1 × ATR | 1.0 / 1.0 | stimmt (aber ATR ungeprüft, M13) |
| Höchste Positionsgröße | 25 % / 20 % | 0.25 / 0.20 | stimmt (aber umgehbar, M1–M3) |
| Offene Positionen | 4 / 5 | 4 / 5 | stimmt (aber umgehbar, M1) |
| Summen-Risiko | 2 % / 5 % | 0.02 / 0.05 | stimmt |
| Tagesverlust | 1,5 % / 3 % | 0.015 / 0.03 | stimmt (Tageswechsel fehlt, M19) |
| Halbierung | ab 7,5 % bis neuer Höchststand | 0.075, aber nur solange Drawdown ≥ 7,5 % | **weicht ab** (M6) |
| Not-Stopp | 15 % | 0.15 | stimmt |
| Handelszeit / Daytrading-Schluss | 9:30–16:00 ET, Schluss 15:50 | (9,30), (16,0), (15,50) | Werte stimmen, Zwangsschluss fehlt (M9) |
| FOMC Daytrading / Swing | 13:30–15:00 / vor 15:00 | stimmt | stimmt |
| CPI, Arbeitsmarkt | vor 10:00 | (10,0) | stimmt |
| Vortag (Swing) | halbe **Positionsgröße** | halbes **Risiko** | **weicht ab** (M7) |
| Halal-Liste veraltet | > 120 Tage | 120 | stimmt |
| Gebühr | 0,005 $/Aktie, min. 1 $, max. 1 % | gleich, Mindestgebühr schlägt Deckel | zulässig, da strenger |
| Regulatorisch | 0,01 % auf Verkäufe | 0.0001 | stimmt |
| Slippage Basis / Stress | 10/20 bp, 5/10 bp | stimmt | stimmt |
| 0,5 % Tagesvolumen, Kurs ≥ 5 $, Umsatz ≥ 10 Mio. $ | Pflicht | Werte stimmen | nur wirksam, wenn mitgegeben (M12) |
| Paper-Startkapital | 5.000 $ | 5000.0 | stimmt |
| Wächter-Schwellen S10–S13 | 60 s, 3 Min, 8 %, 60 s, 2×, 2/3 in 30 Min, 0,5 %, 10 Min, 32 Zeichen | stimmt | stimmt |

**Lockerbar per Konfig oder `.env`?** Nein. `konstanten.py`, `risiko.py`, `simulator.py`, `halal.py`, `notaus.py` lesen keine Umgebung, keine Datei, keine Argumente (Test `test_ok_konstanten_nicht_per_umgebung_lockerbar`). `LIMITS` ist schreibgeschützt, `Limits` ist frozen. Einschränkung: Code im selben Python-Prozess kann Module zur Laufzeit verändern. Das lässt sich in Python nicht verhindern, nur durch eine Regel mit Test (M26).

## Mängel nach Schwere

### Muss vor T1 behoben sein (sonst rechnet die Zeitmaschine falsch oder Limits sind umgehbar)

| Nr. | Mangel | Wirkung | Test |
|---|---|---|---|
| M1 | Offene, noch nicht gefüllte Orders zählen nicht in S1/S2. Vier Kauforders à 24 % im selben Balken werden alle freigegeben | 96 % des Kapitals in einer Aktie, Risiko 1,9 % auf einem Trade statt 0,5 %. 5 Positionen statt 4 | `test_M1_*` |
| M2 | Positionsgröße prüft nur die neue Order, nicht die Position danach. Aufstocken im Gewinn ist unbegrenzt | 48 % in einer Aktie | `test_M2_*` |
| M3 | `referenzkurs` (und `instrument`) kommen vom Aufrufer und werden nicht gegen Marktdaten geprüft. Bei der Füllung wird nichts nachgeprüft | Order mit Referenz 27,70 $ wird zu 100 $ gefüllt: 90 % des Kapitals | `test_M3_*` |
| M4 | **Look-Ahead im Halal-Filter:** Eine Liste mit Stand 2026-12-01 gilt für eine Order im März 2021 (Altersprüfung nur nach oben). `Fundamentaldaten.veroeffentlicht` wird nie ausgewertet | Backtest kauft mit heutigem Halal-Wissen. Verstößt gegen Pflicht-Prüfung „Halal historisch“ | `test_M4_*` |
| M5 | **Branchenfilter ist eine Schwarzliste mit festen deutschen Wörtern.** „Banken“, „Commercial Banks“, SIC 6021, „Casinos & Gaming“, „Brauerei“, „Defense“ gelten als erlaubt | Bei echten EDGAR-Daten (SIC-Codes, englische Namen) rutschen verbotene Branchen durch. Verstößt gegen „unbekannt = nicht erlaubt“ | `test_M5_*` (7 Fälle) |
| M6 | Halbierung endet, sobald Drawdown unter 7,5 % fällt. KRITERIEN: bis zum neuen Höchststand | Backtest zu freundlich in Erholungsphasen | `test_M6_*` |
| M7 | Swing-Vortag halbiert nur das Risiko. Greift der 20-%-Deckel, bleibt die Position voll | Termin-Risiko nicht begrenzt | `test_M7_*` |
| M8 | Eingereichte Orders verfallen nie und werden bei der Füllung nicht erneut geprüft. Swing-Tagesverlust, Wächter-, Nachrichten-Pause, Halal-Änderung storniert keine offenen Käufe | Kauf nach Tagesverlust-Limit. Daytrading-Kauf von 15:49 wird am nächsten Morgen gefüllt | `test_M8_*` |
| M9 | Kein Zwangsschluss 15:50 ET für Daytrading | Übernacht-Positionen im Daytrading möglich, Ergebnisse vermischt | `test_M9_*` |
| M10 | Börsenkalender ohne Halbtage (13:00 Schluss: Tag nach Thanksgiving, 24.12., 3.7.) und ohne Sonderschließungen (2018-12-05, 2025-01-09) | An Halbtagen liegt 15:50 nach Börsenschluss: Daytrading hält über Nacht. Orders an geschlossenen Tagen | `test_M10_*` |
| M11 | Zeit: naive Zeitstempel werden still als UTC gelesen. `order.zeit` setzt der Aufrufer, davon hängt „nächster Balken“ ab | 15:55 ET naiv wird zu 10:55 ET, Kauf erlaubt. Eine zurückdatierte Order wird im Signal-Balken gefüllt (Look-Ahead) | `test_M11_*` |
| M12 | Mindest-Tagesumsatz und 0,5 %-Volumen-Regel nur, wenn Werte mitgegeben werden | Fehlende Daten = keine Prüfung (muss: kein Kauf) | `test_M12_*` |
| M13 | ATR kommt vom Aufrufer. Winzige ATR schaltet die 1-ATR-Mindestregel aus | Risiko pro Trade zu klein ausgewiesen | `test_M13_*` |
| M14 | `ergebnis` je Verkauf enthält die Kaufgebühr nicht (Einstieg = Füllpreis ohne Gebühr) | Profit-Faktor (1.7), Trefferquote, Kriterium 1.10 zu gut. Bei 5.000 $ und täglichem Daytrading etwa 5 % pro Jahr | `test_M14_*` |
| M15 | Stop-Füllung nutzt die Eröffnung **desselben** Balkens. Abschnitt 2: schlechterer Wert aus Stop-Kurs und **nächster** Eröffnung | Stop-Füllungen zu freundlich. Entweder wörtlich umsetzen oder Freigabe für eine Änderung (lockerer nur mit Freigabe) | `test_M15_*` |
| M19 | Kein Tageswechsel: `kapital_tagesbeginn` wird nie neu gesetzt, `tag_abschluss` (T+1-Freigabe) ruft niemand auf | Tagesverlust-Limit ohne Wirkung nach Gewinntagen, Verkaufserlöse werden nie frei | Zeitmaschinen-Test nötig |
| M26 | Keine Regel, dass Strategie-Code `konstanten`, `risiko`, `simulator` nicht verändern oder importieren darf | Umgehung zur Laufzeit möglich, sobald Strategie-Code kommt | statischer Test nötig |
| bekannt | EDGAR-Abruf mit **Einreichungsdatum**, historische Aktienliste inkl. Delistings (Survivorship), Prüfung IEX oder SIP | Ohne das sind die Pflicht-Prüfungen „Halal historisch“, „Survivorship“, „IEX-Datenlage“ nicht bestehbar | vom Entwickler selbst genannt |

### Muss vor T2 behoben sein

| Nr. | Mangel |
|---|---|
| M16 | Ohne gesetzte Pfade (`stop_datei`, `notstopp_markierung`, Standard `None`) wirken Not-Aus und Not-Stopp-Sperre nicht. Nach Neustart mit neuem Zustand ist der Höchststand das aktuelle Kapital, Käufe sind wieder frei. Standard muss „ohne Pfad keine Käufe“ sein, Höchststand muss gespeichert werden |
| M17 | `dataclasses.replace(geprueft, order=…)` erzeugt eine gültige `GeprueftOrder` mit fremder Order. Strategie hat heute keinen Zugriff, trotzdem schließen |
| M18 | Symbole werden nur bei Halal groß geschrieben, nicht bei Positionen: `aapl` und `AAPL` sind getrennte Positionen. Überall vereinheitlichen |
| M20 | Nach Haruns `NEUSTART-FREIGABE` bleibt der alte Höchststand: Der Not-Stopp löst sofort wieder aus. Bezugspunkt nach Neustart fehlt auch in KRITERIEN. Mein Vorschlag (Frage an Harun): Höchststand = Kapital beim Neustart |
| M21 | Melder meldet nur Käufe. S13: vor **jedem** Trade-Abschluss (auch Verkauf, Stop, Not-Aus) |
| M22 | Simulator verwirft eine nicht gedeckte Order still, ohne Journal-Eintrag. Kriterium 2.10: alle Abbrüche im Journal |
| M23 | Ohne ntfy-Topic gilt der Melder nie als ausgefallen. In T2 muss fehlendes Topic Käufe sperren |
| M24 | Swing-Tagesverlust: „Meldung an Harun“ fehlt |
| bekannt | Zeitplaner und Dauerlauf, Anbindung der Wächter an den Datenstrom, Broker-Paper-Anbindung (S11, S12, S15-Abgleich), Instrumenttyp aus Stammdaten statt aus der Order, echter Terminkalender (FOMC, CPI, Arbeitsmarkt) nur mit vorher angekündigten Terminen |

### Später (vor T3)

- Halal-Standard endgültig (Freigabe offen): Forderungstest, Mittelung der Marktkapitalisierung, Abbau-Regel. Bis dahin sind 30/30/5 % mit kleinster Marktkapitalisierung vertretbar (strengere Auslegung). Empfehlung: Die Zeitmaschine rechnet zusätzlich mit Forderungstest, damit sichtbar wird, ob das Ergebnis vom Standard abhängt. Ob er gilt, entscheidet Harun.
- Live-Schalter: Heute gibt es keinen Live-Pfad, das ist richtig so. Vor T3 braucht es einen Schalter, den nur Harun setzt, mit Test.
- Nachweis „Schlüssel ohne Auszahlungsrecht“ durch Harun.

## Halal-Prüfung gegen `halal/STANDARD.md`

| Punkt | Befund |
|---|---|
| Unbekannt, fehlende Daten, fehlende oder kaputte Liste, veraltete Liste (> 120 Tage) | blockiert, eigene Umgehungsversuche (Schreibweisen, falscher Status, Leerzeichen, ETF-Symbol) gescheitert |
| Liste aus der Zukunft | **nicht blockiert** (M4) |
| Branchen | **Schwarzliste fail-open** (M5). Nötig: Zuordnung je SIC-Code als Weißliste: erlaubt / verboten / unklar, unklar = nicht erlaubt. Zweifelsfälle (Medien, Hotels mit Alkoholanteil) als Frage an Harun |
| Schwellen 30 / 30 / 5 % | wie AAOIFI vorläufig, Vergleich mit ≥ (strenger) |
| Forderungstest, Marktkap-Mittelung, EDGAR-Abruf | fehlen. EDGAR mit Einreichungsdatum ist **vor T1 nötig** (Pflicht-Prüfung „Halal historisch“). Forderungstest erst nach Standard-Bestätigung (vor T3) |
| `data/halal-liste.json` | leer. Stichprobe nicht möglich: ungeprüft |

## Kostenmodell (Abschnitt 2) im Simulator

| Punkt | Befund |
|---|---|
| Gebühr, Mindestgebühr vor 1-%-Deckel | strenger als IBKR (bei Orders unter 100 $ ist echte Gebühr kleiner). Zulässig |
| Regulatorische Gebühr, Slippage, Stresstest | stimmt |
| Ausführung im nächsten Balken | stimmt, solange `order.zeit` vom Motor und nicht von der Strategie kommt (M11) |
| Stop-Füllung | weicht ab (M15) |
| Limit-Orders „durchkreuzt“ | noch keine Limit-Orders im Simulator. Vor Einsatz nachrüsten und testen |
| T+1 | stimmt: Käufe nur aus abgerechnetem Geld, Erlöse am nächsten Handelstag frei (auch über Wochenende und Feiertag). Freigabe muss aber jemand aufrufen (M19) |
| Free-Riding | baulich ausgeschlossen, weil jeder Kauf mit abgerechnetem Geld bezahlt ist. Das Feld `mit_unabgerechnetem_geld` wird nie gesetzt, die Prüfung ist eine zweite Sicherung |
| Ergebnis je Trade | ohne Kaufgebühr (M14) |
| Zinsen | keine. Stimmt |

## Not-Aus (`notaus.py`)

| Punkt | Befund |
|---|---|
| Daytrading: Käufe stoppen, Orders stornieren, alles schließen | erfüllt (Automatik, < 60 s, auch bei totem Melder) |
| Swing: nur neue Käufe stoppen, Stops bleiben (Haruns Antwort Frage 4) | erfüllt. Offene Orders werden storniert, Positionen und Stops bleiben, Stop greift danach weiter |
| Not-Stopp 15 %: alles schließen, Markierung, Neustart nur über `NEUSTART-FREIGABE` | erfüllt mit gesetzten Pfaden. Markierung überlebt Neustart, falscher Dateiname hebt nichts auf. Kein Bot-Code schreibt die Freigabe-Datei. Auflagen: M16, M20 |
| Probe im Betrieb mit Zeitmessung | ungeprüft (kein Paper-Betrieb) |

## Sicherheits-Checkliste (Abschnitt 8)

| Nr. | Funktion | Status | Begründung |
|---|---|---|---|
| S1 | Risiko pro Trade | **nicht erfüllt** | Einzelorder korrekt blockiert, aber per Teilorders (M1) und falscher ATR (M13) umgehbar |
| S2 | Positionsgröße, Anzahl, Summenrisiko | **nicht erfüllt** | M1, M2, M3 |
| S3 | Tagesverlust | **nicht erfüllt** | M8, M19. Probe im Betrieb: ungeprüft |
| S4 | Not-Stopp 15 % | erfüllt (Automatik) | Neustart-Versuch scheitert. Auflagen M16, M20 vor T2 |
| S5 | Halal vor jeder Order | **nicht erfüllt** | M4 (Look-Ahead), M5 (Branchen fail-open). Meine direkten Umgehungsversuche scheitern |
| S6 | Nur Long, kein Margin, kein Free Riding | erfüllt | auch doppelte Verkaufsorders erzeugen keinen Leerverkauf |
| S7 | Nur Aktien, reguläre Handelszeit | **nicht erfüllt** | M10 (Halbtage, Sonderschließungen), Instrumenttyp vom Aufrufer (M3). Versetzte Zeitumstellung März und Oktober/November richtig |
| S8 | Pause-Fenster | **nicht erfüllt** | Fenster richtig, Vortag-Regel falsch (M7). Echter Terminkalender fehlt |
| S9 | Not-Aus | ungeprüft | Automatik erfüllt. Pflicht-Nachweis ist die Probe im Betrieb |
| S10 | Wächter Datenfehler | ungeprüft | Logik-Tests erfüllt, nicht an Datenstrom angebunden, keine Probe |
| S11 | Wächter Verbindung | ungeprüft | nur Logik, kein Broker |
| S12 | Wächter ungewöhnlicher Verlust | ungeprüft | Logik-Tests erfüllt, keine Probe |
| S13 | Melder | **nicht erfüllt** | Filter gegen Beträge, Kontonummern, Schlüssel und 32-Zeichen-Topic erfüllt. Verkäufe werden nicht gemeldet (M21), fehlendes Topic sperrt nicht (M23) |
| S14 | Schlüssel | erfüllt (Code-Teil) | `.env`, `.env.*`, `STOP`, `NOTSTOPP.json`, `NEUSTART-FREIGABE`, `daten/`, `.venv/` ignoriert (selbst mit `git check-ignore` geprüft). Keine Schlüssel-Muster in 27 Commits und im Bot-Ordner (selbst gesucht). Nur `paper-api` und `data.alpaca.markets` im Code, kein Order-Aufruf, kein Live-Modus. **Ungeprüft:** Auszahlungsrecht (Nachweis durch Harun). Hinweis: Bot-Ordner ist noch nicht committet, Historien-Suche nach dem ersten Commit wiederholen |
| S15 | Journal | **nicht erfüllt** | Pflichtfelder und blockierte Orders erfüllt. Ergebnis-Feld falsch (M14), stille Abbrüche im Simulator (M22). Broker-Abgleich ungeprüft |
| S16 | Dashboard | ungeprüft | `data/trading.json` ohne Geheimnis-Felder (Test). Dashboard-Seite selbst nicht durchgesehen |

**Vor dem T1-Gutachten Pflicht (Abschnitt 8): S1–S8, S14, S15.** Davon heute erfüllt: S4, S6, S14 (Code-Teil). Nicht erfüllt: S1, S2, S3, S5, S7, S8, S15.

## Was als Nächstes passieren soll

1. `trading-entwickler` behebt die Liste „Muss vor T1“ und lässt die `xfail`-Marker in `tests/test_risiko_pruefung.py` fallen, sobald der jeweilige Test besteht. Die Tests nicht abschwächen. Bei M13 und M19 neue Tests schreiben (eigene ATR aus dem Datenmodul, Tageswechsel in der Zeitmaschine).
2. Danach Nachprüfung durch mich: nur die geänderten Stellen und meine Tests (kurzer Lauf, kein volles Gutachten).
3. Fragen an Harun (über die rechte Hand): (a) Bezugspunkt nach Not-Stopp-Neustart (M20), Vorschlag: Höchststand = Kapital beim Neustart. (b) Branchen-Zweifelsfälle bei der SIC-Zuordnung (M5), sobald die Liste steht.
4. `data/trading.json` ist veraltet (Benchmark „noch festzulegen“, `kriterienBestaetigt: false`, Kriterienliste aus der Zeit vor KRITERIEN.md). Nachtragen durch `buero`: Benchmark SPUS, Kriterien bestätigt, Status aller T1-Kriterien „ungeprüft“.
