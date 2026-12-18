# Erkenntnisse

Was hat funktioniert, was nicht, und warum? Die rechte Hand liest das vor jeder Planung, damit Fehler nicht wiederholt werden.

## Funktioniert
- 2026-12-17: Erst nur zählen (Stufe 0, ohne Rendite), dann prüfen lassen, dann erst testen. So wurde eine aussichtslose Trading-Idee gestoppt, ohne einen Versuch oder den großen Daten-Download zu verbrauchen.
- 2026-12-14: Recherche (Sonnet) direkt an den Designer weiterreichen ergibt in einer Sitzung eine entscheidungsreife Vorlage für Harun, ohne Opus.

## Funktioniert nicht
- 2026-12-17: Trading-Kriterien wurden einzeln sinnvoll festgelegt, aber nie zusammen auf Erreichbarkeit gerechnet (15 % Rückgang, ETF + 2 Punkte, 90 % Sicherheit bei 5 Jahren Daten). Künftig bei jedem neuen Ziel vorab prüfen, ob alle Kriterien zusammen überhaupt erreichbar sind.
- 2026-12-17: check-data hat kaputte Umlaute nicht erkannt, erst der pruefer hat sie gesehen. Behoben, neue Seiten immer im Browser ansehen.
- 2026-12-14: Plattform-Recherche nach „billigstem Weg“ hat den Gewinn ausgeblendet. Rechercheur-Aufträge immer nach belegtem Gewinnpotenzial formulieren.

- 2026-12-14: Roblox bietet einen offiziellen Studio-MCP-Server (Playtest starten, Konsole lesen, Screenshots, Eingaben simulieren). Damit können Agenten Roblox-Spiele selbst testen; Spaß bleibt Haruns Urteil.
- 2026-12-14: Subagenten ohne Bash (z. B. rechercheur) können `npm run check-data` nicht ausführen: Die rechte Hand prüft danach selbst.
- 2026-12-14: Physik-Balance in Roblox lässt sich nicht per Zahlendrehen allein einstellen, wenn das Modell eine harte Schwelle hat (gleiche Kraft auf alle Blöcke + Haftreibung = alles oder nichts). Erst das Modell prüfen, dann die Werte. Jede Prüfrunde des pruefer kostet ca. 80k Tokens.
- 2026-12-14: Kokoro-TTS klingt bei energischen Figuren gut, wird aber durch starkes Nachbearbeiten (Zeitdehnung, Tonhöhe, Modulation) robotisch. Charakter über Stimmwahl und Text erzeugen, nicht über Effekte.
- 2026-12-14: Agenten-Berichte nicht blind übernehmen: einmal wurden Platzhalter-Dateien gemeldet, die nicht existierten, und ein JSON-Eintrag war ungültig. Nach jedem Agenten selbst nachsehen und check-data laufen lassen.
- 2026-12-14: Fachbegriffe (z. B. Benchmark-ETF SPUS) in Freigaben immer in einem Satz erklären: Harun hat Freigabe 17 zuerst nicht verstanden, erst die Erklärung "wird nicht gekauft, nur Messlatte" hat sie lösbar gemacht.
- 2026-12-14: Auf dem Desktop-PC startet `python` die Store-Attrappe und hängt. Immer D:/Programme/python312/python.exe verwenden.
- 2026-12-15: Die Auslagerungsdatei (pagefile.sys) lag systemverwaltet auf C: und belegte bei 7,9 GB RAM bis 6,5 GB. Nach Verlegung auf D: hat C: 16,2 GB frei. Bei plötzlich fehlendem C:-Speicher zuerst Pagefile und Ruhezustand prüfen.
- 2026-12-15: Alpaca Basic (kostenlos): Historische Minutenbalken mit feed=iex erst ab ca. 2020-07; mit feed=sip volle Historie ab 2016 inkl. Gesamtmarkt-Volumen (Daten älter als 15 Min.). Backtest daher auf SIP, Live-Paper auf IEX (Volumen dort ca. 3 % des Gesamtmarkts).
- 2026-12-15: Roblox Studio: Nach Prüf- oder Play-Läufen hängt `close_place` am Speichern-Dialog, und `save_place` ist für Agenten gesperrt. Ein neuer Build lässt sich ohne Haruns Klick öffnen, indem man die .rbxlx-Datei per Start-Process in einem eigenen Studio-Fenster startet.
- 2026-12-16: SEC EDGAR braucht kein Konto: nur Name + Mail im User-Agent, die SEC schickt keine Mails. 5 Anfragen/s laufen ohne 429.
- 2026-12-16: SEC-XBRL-Daten sind lückenhaft: Bei vielen Großfirmen (MSFT, META, AMD …) fehlen Zins- oder Schulden-Tags. Fehlende Werte nie als 0 werten (Fund des risiko-managers: ABBV sonst „erlaubt“ mit 17 Mio. statt 82 Mrd. $ Schulden). Streng bleiben 2020–2024 rund 70 % der Aktien-Tage „unbekannt“.
- 2026-12-16: Das 36-Monats-Mittel der Marktkapitalisierung braucht Kurse ab 30 Monaten vorher: mit Kursen ab 2016 gibt es erst ab Mitte 2018 ein Halal-Urteil.
- 2026-12-16: C: wuchs 15.–16.12. um ca. 3 GB durch Updates und Caches (Office-Update-Download 1,1 GB, Edge-Cache, Claude-Code- und VS-Code-Versionen), nicht durch die Firma.

- 2026-12-16: Abschnitt B (Walk-Forward 2020–2024, 8 Varianten): keine schlägt SPUS (+17,5 %/Jahr), beste S05 ca. +7 %/Jahr. Daytrading scheitert mit 5.000 $ an den Kosten (D01/D02 nur 20–31 statt 146 Trades, D03 Not-Stopp nach 2–3 Monaten). Vier Varianten (S02, D01–D03) haben nie gehandelt: Einstiegsregeln zu streng für ca. 40 erlaubte Aktien. S05 gut pro Trade (Profit-Faktor 2,31), aber zu wenige Trades. Halal: 0 Verstöße in 1.139 Trades.
- 2026-12-16: Laufzeit-Schätzungen aus Probeläufen mit allen 191 Aktien sind mit der strengen Halal-Liste ca. 6-mal zu hoch (B: 2 h 15 min statt 13 h).
- 2026-12-16: Subagenten schreiben ihr Gedächtnis relativ zum Arbeitsordner: Wurde die Sitzung in einem Unterordner gestartet, landet es dort (`bereiche/trading/.claude/`). Vor dem Start eines Agenten im Hauptordner sein.
- 2026-12-18: Alpaca Basic lehnt eine Abfrage mit feed=sip komplett ab (HTTP 403 „recent SIP data“), sobald ihr Ende in den letzten 15 Minuten oder in der Zukunft liegt. Abfrage-Ende immer auf „jetzt minus 16 Min.“ begrenzen. Fiel erst beim ersten Lauf am selben Abend auf, weil Tests mit Fake-Abruf laufen.

## Offene Fragen
- 2026-12-14: Konditionen von Poki, GameDistribution und Steam-Anteil sind nicht auf Primärquellen belegt; Zahlen daraus nur als Vermutung nutzen.
- 2026-12-14: Solange die Serienbibel leer ist, haben Spielideen nur Platzhalter-Figuren. Y0 bremst den Universum-Bezug aller Bereiche.
