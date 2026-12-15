# Konzept-Update v0.6 "Tempo" (Up Together, Arbeitstitel unverändert)

Stand 2026-12-15, game-designer. Grundlage: Haruns Spieltest v0.5 (Spaß 2 von 5: zu langsam, zu wenig Blöcke für den starken Wind, Sound fehlt), PRUEFBERICHT-v0.5.md, Config.lua v0.5. KONZEPT.md bleibt gültig, hier steht nur die Änderung. Alle Zahlen sind Startwerte (Vermutung), der spieltester prüft sie. Texte im Spiel bleiben Englisch.

**Roadmap-Hinweis:** S1-Abbruch ist "Spaß <= 2 nach zwei Iterationen". v0.5 war Iteration 1 mit Spaß 2. v0.6 ist also die zweite und letzte Iteration. Bewertet Harun v0.6 wieder mit <= 2, ist das Konzept nach ROADMAP zu verwerfen (rechte Hand schlägt es dann vor, nicht der Designer). Deshalb ist v0.6 bewusst eine Tempo-Wende, keine Kleinkorrektur.

## 1. Tempo (Config-Änderungen, alles in `Config.lua`)

Diagnose: Ein Spieler wirft alle 3 s und der Kran braucht ca. 6,3 s pro Hin-und-Her (Geschwindigkeit 1,0). Das sind etwa 12 bis 20 Blöcke pro Minute mit langen Leerzeiten, Bots alle 8 bis 12 s. Wind trifft nur die obersten 7 bis 10 Studs, ein Verlust von 3 bis 4 Blöcken pro Stoß ist aber bei 40 Blöcken Budget zu teuer, also muss man übervorsichtig bauen.

| Wert | v0.5 | v0.6 Start | Begründung |
|---|---|---|---|
| `WurfPause` | 3 | **1.2** | Schnelles Takt-Gefühl, eigene Pause sichtbar als Balken am Wurfknopf. Nicht unter 1 s (Physik-Last, Blöcke überlagern sich) |
| `Kran.Geschwindigkeit` | 1.0 | **1.7** | Hin-und-Her ca. 3,7 s. Das Timing wird zum Geschicklichkeitsspiel statt Warten |
| `BlockLimit` | 40 | **70** | Mehr Spielraum für robustes Bauen. Obergrenze wegen GTX 1060: ab 80 Teilen Messung nötig |
| `BotAbstand` | {8,12} | **{4,6}** | Bots tragen sichtbar mit, wirken lebendig, schaffen das Ziel allein weiter nicht (testen) |
| `Runde.WindZeiten` | {60,120} | **{35, 75}** | Rundenlänge ca. 90 bis 100 s statt 2 bis 3 Minuten |
| `WindDauer` / `WindWarnung` | 5 / 3 | **4 / 2** | kürzer, knackiger |
| `Wind.PulsPeriode` | 1.25 | **0.9** | schnellere Böen passen zum Tempo. `PulsAnteil` 0.4 bleibt |
| `WindStaerke` | {145,160} | **{145,160} unverändert** | Harun akzeptiert den starken Wind, wenn Tempo und Blöcke stimmen. Nicht gleichzeitig Wind und Tempo drehen |
| `Karte.ZielHoehe` | 20 | **26** | Mit 70 Blöcken (Ø ca. 2,5 Studs Höhe, gute Stapelung ca. 55 % Nutzung) ist 26 nur mit solidem Bau erreichbar. Siehe Testfälle |
| `Runde.Pause` | 12 | **7** | schneller zur nächsten Runde |
| `Runde.Countdown` | 8 | **5** | dito |
| `WarteAllein` | 20 | **10** | Nicht allein vor leerer Lobby warten |

Verhältnis Wind zu Tempo: Wind pro Stoß bleibt gleich stark, kommt aber nach 35 s und 75 s und die Blöcke fallen ca. 2,5 mal so schnell. Ein verlorener Block kostet dadurch weniger (Pause 1,2 s statt 3 s, Budget 70), das macht den Wind fair statt strafend. Windstärke wird erst gesenkt, wenn Spieltester zeigt, dass solides Bauen den Stoß 1 nicht überlebt (siehe Testfälle).

### Die 3 Änderungen mit dem größten Effekt
1. **WurfPause 1.2 plus Kran 1.7:** direkter Eindruck von "mehr los". Das ist der Kern von Haruns Kritik.
2. **BlockLimit 70 plus kürzere Runde (Wind bei 35 s / 75 s):** Wind wird zur Dauer-Spannung, Fehler sind verkraftbar.
3. **Sound passend zum Tempo (Abschnitt 2) plus kleiner Kamera-Ruck (client-only, kein Asset):** Rückmeldung bei jedem Block. Ohne Ton fehlt ein Drittel des "geht ab"-Gefühls.

Optional, nur wenn im selben Lauf billig: Block-Spawnhöhe `BalkenHoehe` 40 auf 30 (Fallzeit ca. 0,55 s statt 0,63 s).

## 2. Soundeffekte (keine Musik)

**Wichtige technische Aussage (belegt):** Roblox-Sounds brauchen eine Asset-ID. Code-Synthese im Spiel ist nicht verlässlich: `AudioStreamWriter` ist laut Roblox-Referenz nur in Roblox Studio nutzbar (https://create.roblox.com/docs/reference/engine/classes/AudioStreamWriter). Für ein veröffentlichtes Spiel taugt das nicht.

**Vorschlag (Frage an Harun, Freigabe nötig):** Die Geräusche werden vom `ton-studio` bzw. `game-entwickler` per Python selbst synthetisiert (Sinus, Rauschen, Hüllkurven, als kurze WAV/OGG, Eigenwerk, keine fremde Lizenz) und liegen in `spiel/assets/sounds/`. Hochladen auf Roblox (Creator Hub, Audio-Upload) macht Harun selbst oder erteilt eine Freigabe dafür, denn das ist ein Upload auf sein Konto. Ob der Audio-Upload eine Altersprüfung oder Gebühr braucht, vorher belegen (nicht angenommen). Bis dahin bleibt `Config.Sounds` leer. Keine Toolbox-Sounds, keine Einfügung ohne Freigabe.
Alternative ohne Upload: eingebaute Studio-Sounds (`rbxasset://sounds/...`) sind Roblox-Eigentum, die Nutzungsrechte für kommerzielle Spiele sind nicht belegt, daher nicht verwenden, bis geklärt.

Tempo-Bezug: ein Basisgeräusch, per `PlaybackSpeed` und Lautstärke variiert (Höhe des Turms hebt die Tonhöhe, Treffer mit Abstand zur Mitte klingt dumpfer). So reichen wenige Dateien.

| Geräusch | Auslöser | Klang (Synthese) | Tempo-Bezug |
|---|---|---|---|
| Wurf/Release | Spieler lässt Block fallen | kurzes "Tick", 60 ms, Sinus 900 Hz fallend | immer; kurz, damit es bei 1,2 s Pause nicht stört |
| Block landet | Block kommt zur Ruhe oder prallt, Tempo > Schwelle | dumpfer "Thunk" (Rauschen gefiltert + 120 Hz), 120 ms | Pitch steigt mit Turmhöhe (0,9 bis 1,3), Lautstärke nach Aufprallgeschwindigkeit; max. 1 pro 80 ms, sonst Klangbrei |
| Perfekt-Landung (optional) | Block bleibt innerhalb 1 s ruhig auf Turm | heller "Ping", 200 ms | belohnt solides Bauen |
| Turm wackelt | Turm-Spitze Tempo > 1,5 | leises tiefes Knarren, Rauschen mit Tremolo, loop solange es wackelt | Lautstärke nach Wackeltempo |
| Böe kommt | Windwarnung | Rauschen anschwellend 2 s | Länge = WindWarnung |
| Böe/Puls | jede Böe in der Wind-Phase | kurzes "Wusch" pro Puls (0,9 s) | im Takt der PulsPeriode |
| Einsturz | Einsturz-Bedingung | Reihe Thunks plus tiefes Rumpeln, 1,5 s | Pitch tiefer, kein Zufallsgeld-Bezug |
| Höhen-Meilenstein | Höhe 25 %, 50 %, 75 % des Ziels | aufsteigender Zweiklang, 250 ms | bei Schnellsteigung eher dicht, daher je Meilenstein nur einmal |
| Sieg | Sturm überstanden/Ziel erreicht | kurze Fanfare aus 3 Sinustönen (C-E-G), 1 s | |
| Niederlage | Ziel verfehlt/Einsturz | fallender Zweiklang, 0,7 s | |
| Countdown | Sekunden 3, 2, 1 | "Beep" 440 Hz, bei 0 höherer Beep 880 Hz | |

Pflicht: Gesamtlautstärke niedrig (0,5), Settings-Schalter "Sound on/off" im HUD (Roblox-Spieler erwarten das, und Kinderspiele dürfen nicht grell sein). Die ersten 3 (Wurf, Landung, Böe) zuerst, der Rest, wenn Upload klappt.

## 3. HUD gegen Chat-Überlappung
Ursache: Das Eck-Label "Daily tower / Next block" sitzt bei Position (10, 8) oben links, dort liegt das Standard-Chatfenster (Client.client.lua Zeile 82).
- "Next block" geht in die Mitte neben/unter die Hauptleiste (Zeile 57, `0.5,-230`), nah am Auge, da es für die Wurfentscheidung zählt: eigene Zeile unter der Höhenanzeige.
- "Daily tower <Datum>" wandert nach unten links über den Emote-Reihe oder in die Pausen-/Rundenanzeige; es ist nur Nebeninfo.
- Alle HUD-Elemente mindestens 360 px von der linken Kante entfernt oder mittig verankert (AnchorPoint 0.5). Chat nicht abschalten (Roblox-Standard, Filter, Kinderschutz).
- Test bei 1366x768, 1920x1080 und Handy-Quer (Studio-Emulator). Keine Überlappung mit Chat, Topbar und Wurfknopf.

## 4. Testfälle für den spieltester
Setup: Studio Play, 1 Spieler plus 2 Bots (BotAbstand 4 bis 6), Config v0.6. Je 5 Runden pro Spielerprofil, Ergebnisse als Tabelle. Simulierter Spieler wie im Prüfbericht (Client-Schleife, Wurf am Kran-Nulldurchgang). "Solide" = Wurf bei |Kranposition| <= 1 Stud, abwechselnd Würfel/Slab bevorzugt flach stapeln. "Schlampig" = Wurf zu zufälligem Zeitpunkt.

| Nr. | Messung | Sollwert (Start) | Wenn verfehlt |
|---|---|---|---|
| T1 | Rundendauer Start bis Ende-Banner (ohne Countdown), solide | 80 bis 110 s | zu lang: Wind 3 s früher; zu kurz: Wind 5 s später |
| T2 | Blöcke pro Minute, 1 echter Spieler | 30 bis 45 (Rest Warten auf Kran-Timing) | unter 25: Kran schneller oder Wurf-Fenster größer |
| T3 | Blöcke pro Minute Bots zusammen | 20 bis 25 | Bots dürfen das Ziel allein nicht erreichen |
| T4 | Ziel erreicht, solid | 50 bis 70 % der Runden | unter 40 %: ZielHoehe 24 oder WindStaerke {135,150}; über 80 %: ZielHoehe 28 |
| T5 | Ziel erreicht, schlampig | 0 bis 15 % | über 25 %: Ziel zu leicht |
| T6 | Einsturz im Stoß 1, solid | 0 von 5 (wie v0.5) | sonst Wind-Band prüfen |
| T7 | Blocklimit erreicht vor Sturm | in höchstens 1 von 5 Runden | sonst Limit 80 prüfen mit FPS |
| T8 | FPS (Studio, 70 Blöcke) | mindestens 30 stabil | unter 30: Limit 55 |
| T9 | HUD (3 Auflösungen) | keine Überlappung mit Chat | |
| T10 | Pause zwischen Runden bis Start | 7 + 5 s Countdown + WarteAllein-Pfad funktioniert | |
| T11 | Fehlerkonsole | keine neuen Fehler aus Spielcode | |

Spaß bewertet nur Harun. Vor Haruns Test sollte der spieltester Schnitt aus T1, T2, T4 melden.

## Nicht in v0.6
Neue Kranformen, weitere Karten, Musik, Kauf-Code, neue Figuren, Rangliste, Wind-Partikel, Zeitlupe, Namensänderung, Avatar-Animationen (HTTP 403, nur kosmetisch).

## Risiken
- Umfang: Config-Werte plus HUD plus Sound-Hooks sind ein Lauf; Audio-Upload hängt an Harun und kann v0.6 nicht blockieren (Hooks leer = still).
- Zu viel Tempo: Physik-Instabilität bei 70 Blöcken und 1,2 s Pause; spieltester T8.
- Kernrisiko: Wenn Tempo allein den Spaß nicht hebt, greift das S1-Abbruchkriterium.
