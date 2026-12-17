# Paper-Probelauf S04 und S05 (trading-entwickler, 2026-12-17)

**Probelauf der Technik. Er zählt NICHT als T2.** S04 und S05 haben T1 nicht bestanden (KRITERIEN Abschnitt 5, Satz 1). Das steht in jeder Ausgabe (`status`, Dashboard-`hinweis`) und im Journal-Meta. Spielgeld, je Konto ein eigener Simulator, **keine Orders an irgendeinen Broker**. Nicht committet, keine Stufe freigegeben.

## 0. Was nicht oder nur eingeschränkt funktioniert (zuerst lesen)

1. **Heute wurde noch kein Handelstag gerechnet.** Beim Bau (20:30 MEZ) war der 17.12. noch nicht abgeschlossen (Börse offen bis 22:00 MEZ, dazu 30 Minuten Puffer). Die Konten (je 5.000 $) stehen auf dem **16.12.**, Daten und Halal sind bis dahin geladen. **Der nächste Start rechnet den 17.12. nach und erst danach stehen die Orders für den 18.12. fest** (Start frühestens 22:30 MEZ, besser ab 23:00). Der Lauf entscheidet nie mit einem unfertigen Tag.
2. **Mitgliederliste ist nicht amtlich und wird nicht automatisch nachgeführt.** Quelle Wikipedia (Seitenstand 2026-12-07) plus die zwei dort schon eingetragenen Änderungen vom 21.12. (+LNG +ROIV, -ARE -MOS). Spätere Indexänderungen kennt der Lauf nicht; `python paper_lauf.py mitglieder` zeigt Abweichungen (nur Bericht), nachtragen muss ein Mensch. Neue Mitglieder ohne EDGAR-Zuordnung (LNG, ROIV) bleiben „unbekannt“ und werden nie gekauft. Ein Indexaustritt ist kein Verkaufsgrund.
3. **Terminkalender: Zeitmaschinen-Datei endet 2026-11-30, ergänzt bis 2027-12-31** aus Fed (`fomccalendars.htm`) und BLS (`schedule/2026|2027/home.htm`), Abruf 2026-12-17. **Die FOMC-Termine 2027 sind bei der Fed „tentative“ (vorläufig).** Unangekündigte Fed-Aktionen kann kein Kalender vorhersagen. Ab 2028-01-01 gilt der Kalender als nicht abgedeckt: das Risiko-Modul sperrt dann jeden Kauf (R4), der Status warnt ab 45 Tage vorher.
4. **Halal-Aktualisierung mit bis zu einem Tag Verzug.** EDGAR-Tagesindex (eine Datei je Handelstag) statt Abfrage aller Firmen. Einreichung am Tag F gilt ohnehin erst ab dem nächsten Handelstag (Z2), der Index von F wird beim Lauf für F+1 gelesen. Folge: „nicht erlaubt“ wird spätestens am zweiten Handelstag nach der Einreichung zum Verkaufssignal. Fehlt ein Index oder misslingt ein Abruf: **keine neuen Käufe** an dem Tag (Halal-Abbau-Verkäufe bleiben möglich).
5. **Nur US-Mitglieder mit 10-K/10-Q, 27 Symbole ohne Halal-Daten** (siehe SP500-Bericht) bleiben „unbekannt“. Die Marktkapitalisierung neuer Einreichungen nutzt Dezember-Kurse (21 Zeilen aus Dezember änderten sich gegenüber dem Bau vom 17.12. nur im Feld `marktkap`, 2 Einreichungen sind neu: AVGO, COST).
6. **Zeitplan nicht eingerichtet** (Auftrag). Nur wenn der PC läuft und jemand startet, wird gerechnet. Verpasste Tage holt der nächste Start nach.
7. S04 und S05 laufen auf **derselben** Marktlage und Halal-Liste; die Konten sind getrennt, die Ergebnisse aber nicht unabhängig voneinander (gleiche Aktien, gleiche Tage).

## 1. In einfachen Worten: starten, stoppen, nachsehen

- **Starten:** Doppelklick auf `bereiche\trading\bot\paper-lauf-starten.cmd` (einmal pro Abend, ab 22:30 MEZ, am besten ab 23:00). Fenster bleibt offen, zeigt zum Schluss den Status. Verpasst? Einfach später starten, der Lauf holt alle fehlenden Handelstage der Reihe nach nach (ohne Blick in die Zukunft) und markiert sie im Journal als „nachgeholt“. Zweimal am selben Tag starten ändert nichts.
- **Stoppen (Not-Aus):** leere Datei `bereiche\trading\bot\STOP` anlegen. Dann entstehen in **beiden** Konten keine neuen Käufe (Stops und Verkäufe laufen weiter). Wieder freigeben: Datei löschen.
- **Not-Stopp je Konto:** Bei 15 % Drawdown legt ein Konto selbst `D:\Firma\trading-daten\paper\konten\<ID>\NOTSTOPP.json` an und schließt alles; **nur dieses Konto** stoppt. Weiter nur, wenn Harun dort eine leere Datei `NEUSTART-FREIGABE` ablegt.
- **Nachsehen:** `D:\Programme\python312\python.exe bereiche\trading\bot\paper_lauf.py status` zeigt beide Konten nebeneinander: Start, letzter Tag, offene Positionen, geplante Orders für den nächsten Handelstag, Wertentwicklung in Prozent, SPUS, Sperren. Dashboard: `data/trading.json` wird nach jedem Lauf aktualisiert.
- **Weitere Befehle:** `einrichten` (fehlende Konten anlegen), `daten` (nur Kurse und EDGAR auffrischen), `ausgabe` (Dashboard-Datei neu), `mitglieder` (Indexliste gegen Wikipedia vergleichen).
- **Windows-Aufgabe (NICHT angelegt, nur der Befehl):**
  `schtasks /Create /SC DAILY /ST 23:00 /TN "PaperProbelauf" /TR "\"D:\Programme\python312\python.exe\" \"D:\Firma\agenten-firma\bereiche\trading\bot\paper_lauf.py\""`
  (23:00 Ortszeit ist in allen Wochen der versetzten Zeitumstellung nach Börsenschluss plus Puffer.)

## 2. Aufbau

| Datei | Aufgabe |
|---|---|
| `paper_lauf.py`, `paper-lauf-starten.cmd` | Befehle und Doppelklick-Start |
| `tradingbot/paper_betrieb.py` | Konten, Einrichtung, Lauf mit Nachholen, gemeinsamer Tagesteil, Status, Dashboard |
| `tradingbot/paper_kern.py` | `PaperLauf` (erbt von `zm_lauf.Lauf`), Zustand, Halal-Abbau, Wächter, Umschichtungstermine |
| `tradingbot/paper_daten.py` | Abruf (nur Marktdaten, lesend), „Tag abgeschlossen“, Datenwächter |
| `tradingbot/paper_halal.py` | EDGAR-Tagesindex, Neuaufbau nur betroffener Firmen mit denselben Regeln |
| `tradingbot/paper_kalender.py`, `paper_ausgabe.py`, `paper_mitglieder.py` | Kalender, Dashboard-Ausgabe, Listenabgleich |

**Gleicher Code wie die Zeitmaschine.** `PaperLauf` ruft `Lauf._tag` unverändert auf: Order zur Eröffnung des Folgetags (Engine-Uhr 9:31, Füllung 9:32), Stops auf Minutenbalken, Gebühren, Slippage (5 bp), T+1 mit getrenntem abgerechnetem Geld, Risiko-Modul mit zweitem Tor bei der Füllung, alle Limits aus `konstanten.py`. Neu ist nur: (a) Zustand zwischen den Tagen speichern und laden, (b) Halal-Abbau als zusätzliches Verkaufssignal, (c) Sperren (Datenfehler, STOP, Not-Stopp, Kalender), (d) Wächter nach dem Tag. Den Unterschied zur Zeitmaschine fand der Test „Nachholen = täglich“: die Tageslisten der Strategie (Volumen für die Mengenrechnung) müssen zu Tagesbeginn auf dem Stand des Vortags stehen; das ist eingebaut.

**Zwei getrennte Konten** unter `D:\Firma\trading-daten\paper\konten\S04\` und `...\S05\`: je eigene Datenbank (Journal und Zustand in einer Datei), eigener Höchststand, eigener Not-Stopp, eigenes Melder-Log, 5.000 $ Spielgeld. Gemeinsam und nur einmal geladen: Kurse (`paper\kurse`), Halal (`paper\halal-historie.json`), Kalender, Mitgliederliste, STOP-Datei. Weitere registrierte Swing-Varianten (ohne Chancen-Tabelle) kommen über die Liste `AKTIVE_VARIANTEN` in `paper_kern.py`, aktiv sind nur S04 und S05. Ein Fehler in einem Konto hält das andere nicht an (Test).

**Atomarer Tag.** Jedes Konto rechnet einen Tag auf einer Kopie seiner Datenbank und ersetzt sie erst bei Erfolg (`os.replace`). Abbruch mitten im Tag oder zwischen den Konten hinterlässt nie einen halben Zustand; der nächste Start bringt beide Konten auf denselben Tag.

**Parameter (vorab festgelegt, kein Nachjustieren).** `Variante.baue({})` aus `strategie_varianten.py` (unverändert, Fingerabdrücke gegen das Register getestet): S05 = Ausbruch über das 50-Tage-Hoch, Trend 50 > 200, Stop 3,0 × ATR, ohne Marktphasenfilter; S04 = Rücksetzer RSI(2) < 10 im 200-Tage-Aufwärtstrend, Ziel 5-Tage-Linie, Zeitstopp 10 Tage, Stop 3,0 × ATR, ohne Marktphasenfilter. Begründung: die Grundwerte sind die Mitte des vorab registrierten Rasters, nichts wurde auf Daten eingestellt. Weder Register noch Strategie-Datei wurden verändert. Die Zeit 2025-01 bis 2026-11 ist Tresor: Kurse davor dienen nur als Vorlauf für Indikatoren; Tage bis 2026-11-30 sind im Code nicht verarbeitbar (Test), es gibt keinen Probe-Backtest. Die einzige Probe auf echten Daten war eine **Entscheidung ohne Ausführung für den 16.12.** in einem Wegwerf-Konto (0 Signale: von 86 erlaubten Mitgliedern lag keines auf einem neuen 50-Tage-Hoch); Ergebnis verworfen, keine Rendite.

**Universum.** Heutige S&P-500-Mitglieder (Stand siehe oben) ∩ Halal „erlaubt“ am Entscheidungstag (86 am 16.12.: 86 erlaubt, 81 nicht erlaubt, 336 unbekannt) ∩ Strategie-Vorfilter (frischer Schluss, Kurs ≥ 5 $, Umsatz ≥ 10 Mio. $). Auf Datenfehler gesperrte Werte (Sprung > 40 % ohne bekannten Split, unplausibler Balken, fehlender Tagesbalken) fliegen für den Tag aus der Liste.

**Halal-Abbau (Haruns Regel 2026-12-17).** Nach Handelsschluss von Tag D: gehaltene Aktie „nicht erlaubt“ → Verkauf zur Eröffnung D+1. „Unbekannt“ → Neukauf gesperrt, warten; ist D+1 ein Umschichtungstermin und der Status dann noch unbekannt, Verkauf an diesem Tag. **S04 und S05 haben keine Termine; ich nutze dafür die Termine des Ranglisten-Konzepts:** erster Handelstag ab dem 6. bzw. 16. Handelstag des Monats, an dem weder dieser Tag noch der Folgetag ein FOMC-/CPI-/Arbeitsmarkt-Tag ist (höchstens 5 Handelstage Suchzeit). Beispiel Dezember 2026: 11.12. und 22.12. Kann der Termin wegen fehlender Kalenderabdeckung nicht bestimmt werden, wird „unbekannt“ nicht verkauft und der Status meldet das.

**Wächter.** Tagesdaten (SPY-Minuten ≥ 97 % und bis kurz vor Schluss, ≥ 90 % der Aktien mit Tagesbalken, sonst wird der Tag nicht verarbeitet), Ausreißer (siehe oben), Halal-/Kalender-/STOP-Sperren, ungewöhnlicher Verlust nach dem Tag (Einzeltrade > 2 × geplantes Risiko oder Tagesverlust ≥ 2/3 des Limits → Pause für Käufe am nächsten Handelstag, Eintrag im lokalen Log). Fehlen Minutenbalken einer gehaltenen oder geplanten Aktie, obwohl ihr Tagesbalken da ist, wird der Tag abgelehnt.

**Melder.** Nur lokales Log (`konten\<ID>\melder.log`). Der Code liest `NTFY_TOPIC` nie, `Melder()` hat kein Topic, ein Test erzwingt, dass nie gesendet wird, auch wenn die Umgebung ein Topic hat. In `.env`: `NTFY_TOPIC` gesetzt (Wert nicht genannt), `SEC_USER_AGENT` gesetzt, Alpaca-Schlüssel gesetzt. Nichts davon wird ausgegeben oder geloggt.

**Dashboard (`data/trading.json`).** Geschrieben werden nur `kurven.paper` und `kennzahlen.paper` (beide für das **Hauptkonto S05**), das neue optionale Feld `paperKonten` (je Konto: id, Start, letzter Lauf, Kurve Index 100, Kennzahlen in Prozent, offene Positionen ohne Beträge: Symbol, seit, Ergebnis %, Stop-Abstand %), die `paper`-Einträge in `trades` mit optionaler `variante` und der Absatz `[PAPER-PROBELAUF]` im `hinweis`. SPUS-Index (mit Dividenden) im selben Zeitraum, Basis ist der Schluss des Tags vor dem Start (17.12.). Schema in `dashboard/lib/schemas.ts` rückwärtskompatibel erweitert (nur optionale Felder), sonst nichts am Dashboard geändert: Anzeige baut der `dashboard-entwickler`. `trades` enthält wie das Schema verlangt Kurs und Gebühr je Order (Spielgeld, kein Kontostand), `ergebnis` in Prozent des Einsatzes. Atomar geschrieben, UTF-8. Heute stehen dort noch keine Kurven (kein gerechneter Handelstag).

## 3. Testergebnis (wörtlich)

`pytest_lauf.py -q` (gesamte Suite, vorher 542): **571 passed in 340.77s (0:05:40)**

Neu: `tests/test_paper.py`, 29 Tests (542 + 29 = 571): Tag erst nach Schluss plus Puffer abgeschlossen, unfertiger Tag abgelehnt, unvollständige SPY-Daten lehnen den Tag ab ohne Änderung, Tresor-Tage nie verarbeitbar, **Nachholen mehrerer Tage = tägliche Läufe** (Zustand, Trades, Kapital identisch, „nachgeholt“ markiert), Doppelstart ohne Wirkung (Hash der Datenbank), kein Blick in die Zukunft (Ablage mit und ohne spätere Daten ergibt dasselbe), Abbruch hinterlässt keinen halben Zustand, Abbauregel „nicht erlaubt“ und „unbekannt bis Termin“, Umschichtungstermine, STOP-Datei, Kalenderlücke, Halal-Fehler sperren Käufe, **kein Broker-Pfad und kein ntfy im Paper-Code**, Dashboard nur vorgesehene Felder ohne Beträge, atomares Schreiben, EDGAR-Index lesen, Kalender-Erweiterung, **zwei Konten ohne Einfluss aufeinander (S05 im Zweierlauf = S05 allein), Not-Stopp nur im betroffenen Konto, gemeinsame STOP-Datei, Abbruch zwischen den Konten und Angleichen beim nächsten Start, Fehler in einem Konto hält das andere nicht an**, Dashboard mit beiden Konten und Varianten-ID, Grundeinstellung und Register-Fingerabdrücke.
`npm run check-data`: „Alle Daten gültig.“ `npx tsc --noEmit` (dashboard): ohne Ausgabe, grün. Die bestehenden Sicherheitstests (kein `/v2/orders`, kein Live-Host, keine Schlüssel in der Git-Historie) laufen unverändert mit.

## 4. Grenzen und offene Punkte

- Keine Kriterien und Limits geändert, Halal nicht gelockert, nichts gelöscht, nichts committet. Nur selbst gestartete Prozesse beendet. Alles Große auf D: (`paper\`, ca. 130 MB). Zu den bestehenden Daten: `sp500\kurse` und `kurse` nur gelesen.
- Der Probelauf prüft die **Technik** (Signale, Ausführung, Kosten, T+1, Halal-Abbau, Wächter). Für T2 gilt er nicht; die Auswertung gegen SPUS ist nur als Information zu lesen.
- Swing-Ausführung hat die bekannte Zeitmaschinen-Eigenschaft: Order erst nach dem ersten Minutenbalken (Füllung 9:32), nicht in der Eröffnungsauktion. Beim Nachholen am nächsten Morgen wird die Füllung rückwirkend aus den echten Minutenbalken gerechnet (hypothetisch, deshalb „nachgeholt“).
- Datenquelle Alpaca Basic (SIP, Verzögerung 15 Minuten, nur Marktdaten, Nutzung nur für die eigene Auswertung). EDGAR: 5 Anfragen/s, User-Agent nur aus `.env`.
- `halal-historie.json` im Paper-Ordner ist eine Kopie der S&P-Historie mit nachgeführten Einreichungen; die Originale unter `sp500\` blieben unverändert.
- Dashboard-Anzeige der Konten fehlt noch (Aufgabe `dashboard-entwickler`).

## 5. Was der risiko-manager prüfen soll

1. Dass `PaperLauf` die Zeitmaschinen-Logik wirklich unverändert nutzt (`paper_kern.py`, nur Zustand/Halal-Abbau/Sperren ergänzt) und dass Paper und Zeitmaschine vergleichbar bleiben (Test „Nachholen = täglich“, das gefundene Tagesbeginn-Detail).
2. Die Abbauregel samt Übertragung der Termine aus dem Ranglisten-Konzept (6./16. Handelstag, Kalenderfilter) und das Verhalten bei fehlendem Kalender.
3. Halal-Aktualisierung: Tagesindex, Neuaufbau nur betroffener Firmen mit unveränderten Regeln, Sperre bei Fehlern, Verzug von bis zu einem Tag (Abschnitt 0, Punkt 4).
4. Kontentrennung (eigene Datenbank, Höchststand, Not-Stopp; STOP gemeinsam) und der Ablauf bei Abbruch zwischen den Konten.
5. Kein Broker-/ntfy-Pfad (Test plus Durchsicht), keine Schlüssel im Dashboard-JSON.
6. Dass die Kalender-Erweiterung (FOMC 2027 vorläufig) und die Mitgliederliste (Wikipedia) als Quelle für einen Probelauf ausreichen.
7. Dass die Texte „zählt nicht als T2“ überall sichtbar sind.
