# Vision-Konzept v1.0 "Sky Race" (Arbeitstitel im Code weiter "Up Together", Name wird von Harun ersetzt)

Stand 2026-12-15, game-designer. Grundlage: Haruns Urteil zu v0.6 (Tempo passt, aber "nicht wirklich Spiel dran"; Wunsch: sehr weite Version mit Tempo, Suchtfaktor, Wettkampf mit Freunden), KONZEPT.md, KONZEPT-v0.6.md, AENDERUNGEN-v0.6.md, IDEEN-SPAETER.md, Code-Stand v0.6. Alle Zahlen sind Startwerte (Vermutung), der spieltester kalibriert sie. Texte im Spiel Englisch, dieses Konzept Deutsch. KONZEPT.md und KONZEPT-v0.6.md bleiben als Historie bestehen.

## 0. Diagnose: warum v0.6 "kein Spiel" ist
In v0.5/v0.6 gibt es eine Entscheidung pro Wurf (Timing) und sonst nichts. Alle bauen an einem Turm, niemand kann gewinnen, verlieren oder jemanden ärgern. Der einzige Gegner ist ein Zufalls-nahes Windband. Es fehlen: **Konkurrenz, Entscheidungen zwischen Wurf und Wurf, Ziel pro Person, Folgen für andere**. Tempo war nur die Voraussetzung. Die Vision ersetzt den gemeinsamen Turm als Hauptmodus durch ein **Rennen mit eigenen Türmen nebeneinander** und behält den Koop-Turm als Nebenmodus.

## 1. Kern-Fantasie und die 30 Sekunden
**Kern-Fantasie:** Du bist Kran-Meister im Wolkenrennen: Du stapelst schneller und sauberer als alle anderen, ballst mit Perfekt-Landungen Windkraft auf und schickst sie dem Führenden an die Turmspitze, während dein eigener Turm im Sturm wackelt.

**30 Sekunden:**
- 0 bis 5 s: Block fällt auf Tipp, Landung "thunk", Turm steht (Rückmeldung sofort).
- 5 bis 15 s: Du triffst die Mitte, "Perfect x2", Kamera zoomt leicht, Ping klingt höher, die Windleiste füllt sich.
- 15 bis 25 s: Daneben der Turm von Rakel-Bot steigt höher, Höhenbalken zeigt "2nd". Du merkst: du holst auf.
- 25 bis 30 s: Leiste voll, Knopf leuchtet: Gust an den Führenden schicken oder die eigene Spitze festkleben. Entscheidung, Warnton beim Opfer, Jubel oder "Oops".
Spaß-Hypothese (Vermutung): Eigener Fortschritt sichtbar neben den anderen, kurze Entscheidung mit Folgen, Schadenfreude ohne echten Verlust (Fundament bleibt).

## 2. Wettkampf mit Freunden
### Hauptmodus: **Sky Race** (2 bis 8 Spieler, FFA)
- Jeder hat **eine eigene Plattform mit eigenem Kran**, alle nebeneinander auf einem Halbkreis aus Wolkeninseln, Blick auf alle Türme. Alle bekommen **dieselbe Block-Reihenfolge** (Seed), das macht es fair und vergleichbar.
- Ziel: **Zuerst die Cloud Line** (Höhe 60 Studs, Startwert) stabil halten (1,2 s ruhig) **oder** nach 120 s der höchste stabile Turm. Gewinner früh = Rest läuft 10 s "Final Rush" weiter für Platz 2/3.
- Höhe zählt nur, was ruht (Block 1,2 s ohne Bewegung, über dem Turm). Server misst, Client darf nichts melden außer Wurfzeitpunkt (wie heute).
- **Windmeter (Skill, nie Kauf):** Perfekte Landungen laden eine Leiste (siehe 3). Voll = 1 Ladung (max. 1 gespeichert). Einsatz entweder **Gust** (Wind auf den gewählten Gegner, Standardziel: Führender) oder **Anchor** (eigene obersten 4 Blöcke 6 s verleimt). Angriff oder Verteidigung ist die Entscheidung.
- **Fair:** Gust hat 3 s Vorwarnung beim Opfer (Pfeil, Fiep-Wirbel, Ton), wirkt nur auf das obere Band (7 bis 10 Studs, vorhandenes Wind-Modell, Stärke wie Stoß 1 = 145), Opfer danach 6 s immun, höchstens 1 Gust gleichzeitig pro Turm. Untere Blöcke werden fest (Foundation Lock, Abschnitt 5), also nie Totalverlust.
- Gegen Mitspieler-Frust: wer **mehr als 15 % unter dem Führenden** liegt, lädt die Leiste 1,5-fach schneller (Aufholhilfe). Kein Rauswurf, niemand wartet: alle bauen bis zum Rundenende.
### Nebenmodus 1: **Storm Tower** (Koop, bisheriger Modus)
Ein gemeinsamer Turm gegen Sturm, mit Tagesturm und Denkmal (bestehender Code). Dient als entspannter Einstieg und für Freunde, die nicht gegeneinander wollen. Wahl per Abstimmung in der Lobby (10 s), Standard = Sky Race, sobald 2 Menschen da sind.
### Nebenmodus 2 (Paket C): **Team Race 2v2 / 4v4** (ein Turm pro Team, Gust nur gegen das Gegner-Team).
### 1 Spieler, 2 bis 8 Spieler
- **1 Spieler:** Sky Race gegen 3 Bots (Namen und Farben aus der Bibel: **Kip** schnell und schlampig, **Nubo** langsam und sauber, **Rakel** präzise und taktisch). Bot-Genauigkeit skaliert mit der eigenen Perfekt-Quote der letzten 5 Runden (Gegner bleibt knapp schlagbar). Bots nutzen Gust nur auf den Führenden, höchstens alle 25 s. Jede Bot-Anzeige trägt "(bot)".
- **2 bis 8:** Auffüllen mit Bots auf mindestens 4 Türme, Bots weichen bei Beitritt von Menschen. Beitritt mitten in der Runde: Zuschauerkamera (wechselt zwischen Türmen), nächste Runde dabei.
- Freunde: Roblox-Standard (Beitritt über Freundesliste), Paket B: Einladungs-Knopf (SocialService, Bordmittel) und "Again?"-Abstimmung am Ende.

## 3. Wiederspiel-Reiz (ohne manipulative Muster)
| Baustein | Umsetzung | Werte (Start) |
|---|---|---|
| Kurze Runden | Lobby 8 s, Countdown 3 s, Spiel 120 s, Ergebnis 8 s = ca. 2:20 | |
| Spannungskurve | 0 bis 35 s Aufbau, Event 1 bei 40 s, Event 2 bei 80 s, ab 100 s "Final Rush" (Kran 1,25-fach, Gust ohne Immunität), letzte 10 s Photo Finish | |
| Perfect/Combo | Perfect = Block ruht, Versatz zum Block darunter höchstens 0,6 Studs, Neigung höchstens 5 Grad, innerhalb 0,5 s. Combo = Perfects in Folge, Stufen x2 bis x5 | Leiste: Perfect +20, solide Landung +6, Combo-Stufe +5 je Stufe, voll bei 100 |
| Fortschritt | **XP und Level 1 bis 30**, deterministische Freischaltungen (Liste sichtbar vorab, kein Zufall) | XP pro Runde: 20 Teilnahme + 1 je Studs Höhe + 2 je Perfect + Platz-Bonus (1.: 40, 2.: 25, 3.: 15, sonst 10). Level n braucht 100 + 40n XP |
| Titel | Rookie Stacker (1), Crane Cadet (5), Sky Builder (10), Wind Rider (15), Cloud Architect (20), Tower Legend (30). Zusatz-Titel durch Erfolge ("Fiep's Friend": 10 Gusts überstanden) | |
| Freischaltungen | Blockfarben, Blockmuster (Material), Kran-Skins, Landeeffekt-Farben, Sieger-Pose des Baumeisters, Namensschild-Rahmen. Alle nur durch Level oder Erfolg | |
| Rekorde | Persönliche Bestwerte: Höhe, Combo, Perfects pro Runde, schnellste Cloud Line; im Ergebnis "New record!" | |
| Tägliche Herausforderung | **Daily Race:** feste Seed-Reihenfolge des Tages (bestehende `Tagesfolge`), eigenes Ranking, Gratis-Bonus 50 XP beim ersten Abschluss des Tages. 3 optionale Tagesaufgaben ("Land 10 perfects", "Survive 2 gusts", "Win a race") für je 30 XP | Kein Streak-Verlust, kein Ablauf-Druck, kein "verpasst!" |
| Ranglisten | OrderedDataStore: Top 10 des Tages und Bestwert aller Zeiten (Höhe), Anzeige als Tafel in der Lobby. Namen kommen von Roblox (gefiltert) | |
| Comeback | Aufholhilfe der Leiste (siehe 2), nach Einsturz **Rebuild-Bonus:** die nächsten 4 Blöcke sind Cubes mit Reibung 1.2 und Leiste +30 | |
| Server-Sitzung | Kronen-Zähler: wer in dieser Server-Sitzung die meisten Rennen gewonnen hat, trägt eine Krone (Paket B) | |
**Verboten und nicht gebaut:** Zufalls-Belohnungen jeder Art, Lootboxen, Glücksrad, Ladungen oder Freischaltungen gegen Geld, Zeitdruck-Angebote, Streak-Strafen, Push-Spam, "Freunde haben es schon"-Druck, Pay-to-win. Alle Freischaltungen sind vorab sichtbar (Fortschritt "Level 7: Candy Crane"). Altersgerecht: Sabotage ist Wind, kein Schaden an Personen; Chat bleibt Roblox-Standard mit Filter.

## 4. Spielgefühl (Juice), alles clientseitig und per Bordmitteln
| Moment | Umsetzung |
|---|---|
| Wurf | Kran-Haken "klackt" (kleiner Tween), Block hat Ziellinie (dünner Beam) nach unten, damit man die Fallspur liest. Lesbarkeit vor Effekt |
| Landung | Staubpuff (ParticleEmitter, kleine Burst), Mini-Kamera-Ruck 0,05 s proportional zur Aufprallgeschwindigkeit, Block blitzt 0,1 s heller |
| Perfect | Zahl "PERFECT x3" in Spielerfarbe über dem Block, Ring-Welle (Part, Tween), FOV +3 Grad für 0,2 s, Ping, Tonhöhe steigt je Combo-Stufe (PlaybackSpeed 1.0 bis 1.5) |
| Turm wackelt | Warn-Highlight (Highlight-Instanz) rot an der Spitze ab Wackeltempo, Knarren wie v0.6 |
| Gust gesendet/empfangen | Sender: Wirbel-Spur (Trail) fliegt zum Opfer. Opfer: Bildschirmrand-Pfeil, 3-s-Countdown-Ring, Fiep-Wirbel (Mint, Bibelfarbe `#A8E6CF`) |
| Einsturz | **Hitstop** 0,25 s (nur Turm des Opfers per Anchored kurz einfrieren), dann Kamera-Zoom auf die fallende Spitze, Vignette plus Entsättigung (ColorCorrection) 1 s, Ton eine Oktave tiefer. Echte Physik-Zeitlupe ist in Roblox nicht belegt möglich; das hier ist der Ersatz (ehrlich so in Zeichnung) |
| Photo Finish | Letzte 10 s: Kamera weitet auf alle Türme, Höhenbalken pulsiert, Herzschlag-Sound |
| Sieg | Konfetti aus Parts, Podest-Ansicht, Baumeister-Siegerpose |
| Kamera | Folgt der Spitze des eigenen Turms (sanfte Lerp), Toggle "Overview" (Taste/Knopf) zeigt alle Türme. FOV 70 normal |
| Umgebung | Lichtstimmung nach der höchsten Höhe der Runde: Morgen, Gold, Sonnenuntergang, Nacht (ClockTime-Tween). Atmosphere, Bloom, SunRays, Wolken als weiche Kugel-Parts |
| UI | Große, sehr lesbare Zahlen (Gotham), Höhenbalken mit allen Spieler-Farben als Marker, eigener Turm farbig umrandet. Touch: Wurfknopf, Gust/Anchor-Knopf, Overview-Knopf, genug Abstand zu Chat und Topbar |
| Sound | Bestehende 12 Hooks plus neue (selbst erzeugt, Upload durch Harun): combo_ping, gust_senden, gust_warnung, anchor, quake, thunder, finish_tick, levelup, ui_klick, podest. **Keine Musik** (Entscheidung Harun) |

## 5. Blöcke und Abwechslung
- **Foundation Lock:** Ruhende Blöcke tiefer als 14 Studs unter der Turmspitze werden verankert (Anchored). Vorteile: nie Totalverlust, weniger Physik-Last bei 8 Türmen, Wind trifft ohnehin nur das obere Band. Das ist Leistungs-Voraussetzung für 8 Türme.
- **Formen (Reihenfolge fest aus dem Seed, 3 Blöcke Vorschau):** Cube 3x3x3, Beam 7x2x3, Slab 4x2x4 (vorhanden). Neu in Paket B: **Plank** 9x1.5x3 (Brücke), **Wedge** (Keil, schwierig), **Sticky** (grün, Reibung 2.0), **Heavy** (dunkel, Dichte 1.6, wirkt als Gegengewicht, aber schwerer zu setzen). Spezialblöcke an festen Positionen (z. B. jeder 7. Block), für alle gleich, kein Zufall.
- **Ereignisse (pro Runde 2 aus der Liste, gleich für alle Türme, Warnung 2 bis 3 s, Dauer 4 s):**
  - **Breeze** (Böen-Puls wie v0.6, schwach, alle Türme) = Paket A.
  - **Quake:** Plattformen vibrieren seitlich, Amplitude 0,4 Studs, 3 s. Nur Plattform, Kamera wackelt leicht. Paket B.
  - **Thunder:** Blitz-Flash und lauter Knall, markiert den aktuell höchsten Turm 2 s (Highlight) und löst Wackeln mit Stärke 100 aus. Paket B.
  - **Calm:** 10 s kein Wind (Atempause, Combo-Bonus +50 %). Paket B.
- Lesbarkeit: jedes Ereignis hat Farbe, Symbol und Text (Englisch, z. B. "Quake in 3"), Dauer und Stärke sind konstant, nichts trifft ohne Warnung.

## 6. Optik nur mit Roblox-Bordmitteln
- Parts (Block, Ball, Zylinder, Wedge), Materialien (SmoothPlastic, Neon, Glass, Metal), Beleuchtung (Lighting, Atmosphere, Bloom, ColorCorrection, DepthOfField, SunRays), ParticleEmitter (Standard-Textur, Partikel-Alternative aus Parts falls Rechte unklar), Beam, Trail, Highlight, UI (Frame, TextLabel, UIStroke, UIGradient, UICorner), TweenService. Schrift: Gotham.
- Keine Toolbox-/Katalog-Assets, keine Uploads außer den selbst erzeugten Sounds durch Harun. Keine Avatar-Animationen (vorheriger Befund HTTP 403).
- Stil: Wolkeninseln, weiche Farben, kräftige Block-Farben je Spieler; Baumeister aus Grundteilen. Bibel-Bezug: Fiep (Wind, Mint) als Gust-Symbol, Kip, Nubo, Rakel als Bot-Namen und Farben (Orange `#F28C28`, Blau `#5BC0EB`, Violett `#7B4FD6`), das Brett als Rekord-Tafel. Neue Figuren nur über youtube-autor bzw. rechte Hand.

## 7. Bau-Plan für den game-entwickler
Code-Wiederverwendung: `Config.lua` (alle Werte), `Kran.lua`/`Kraene.lua` (pro Slot eigene Plattform), `Tagesfolge.lua` (Seed), `Daten.lua`/`Katalog.lua` (Inventar, XP, Besuchstage), `Emotes`, `Analytics`, Wind-Modell aus `Runde.windAnwenden` (pro Turm mit Parametern), `Welt.windpfeil/animiere`, Client-`ton()`, `blockBeobachten`, `wackelnPruefen`, HUD. Neu: `Rennen.lua` (Zustand pro Turm), `Meter.lua` (Windleiste, Gust/Anchor), `Fortschritt.lua` (XP, Level). Der Koop-Modus bleibt bis Paket B auf dem alten Pfad lauffähig (Modus-Schalter in `Config.Modus`).

### Paket A: muss in diese Version (ambitioniert, 1 bis 2 Entwickler-Läufe)
| Nr. | Inhalt | Startwerte |
|---|---|---|
| A1 | **Sky Race Grundgerüst:** 8 Plattformen im Halbkreis (Radius 60 Studs, je 18x18), je ein Kran, Kran-Höhe steigt mit der Turmspitze (Spitze + 18 Studs, Tween), gleiche Seed-Reihenfolge, Höhenmessung pro Turm (ruhend 1,2 s), Cloud Line 60, Rundenzeit 120 s, Final Rush ab 100 s, Platz-Berechnung, Ergebnisscreen mit Podest | `Config.Rennen = {Spieler=8, Zeit=120, Ziel=60, RuheZeit=1.2, KranAufschlag=18, FinalRush=100}` |
| A2 | **Foundation Lock** (Verankerung ab 14 Studs unter Spitze, Blocklimit pro Turm 28 unverankert) | `LockAbstand=14`, `BlockLimitTurm=28` |
| A3 | **Perfect/Combo + Windleiste + Gust + Anchor** inkl. Vorwarnung, Immunität, Aufholhilfe, Zielwahl (Standard Führender, Tippen auf Namen ändert) | Leiste +20/+6/+5, Gust 145, Warnung 3 s, Dauer 2,5 s, Immun 6 s, Anchor 6 s, Aufholhilfe x1,5 ab 15 % Rückstand |
| A4 | **Bots (Kip, Nubo, Rakel)** mit Genauigkeit nach Spieler-Quote, Auffüllen auf 4 Türme, Bot-Gust alle 25 s höchstens | Kip: Fenster 3.0, Pause 1.1; Nubo: Fenster 1.0, Pause 1.6; Rakel: Fenster 1.5, Pause 1.2 |
| A5 | **Juice-Kern:** Folgekamera + Overview, Landung-Staub, Perfect-Anzeige und -Ring, Hitstop und Entsättigung bei Einsturz, Gust-Warnung UI, Höhenbalken mit Markern, Lichtstimmung nach Höhe, Sound-Hooks erweitert (leer bis Upload) | siehe Abschnitt 4 |
| A6 | **XP/Level/Titel** (1 bis 30) im DataStore, Ergebnis zeigt XP-Balken, 8 erste Freischaltungen (Farben und Titel), Rekorde (Höhe, Combo) | Formel siehe 3 |
| A7 | HUD für Handy, Chat-Abstand, Modus-Schalter `Config.Modus` (`"rennen"`/`"koop"`) | |
**Aufwandsrisiko Paket A:** A1 greift tief in Welt, Kraene und Runde ein. Reihenfolge im Lauf: A1, A2, A3, A4, dann A5/A6/A7. Wenn A1 bis A4 nicht in einem Lauf fertig werden, ist ein zweiter Lauf eingeplant; A5/A6 sind der zweite Lauf. Nicht A1 halb liefern: lieber A5-Teile streichen.

### Paket B: wenn Zeit
B1 Ereignisse Quake, Thunder, Calm (je 4 s, Warnung 3 s). B2 Spezialblöcke Plank, Wedge, Sticky, Heavy, an festen Positionen. B3 Daily Race mit Rangliste (OrderedDataStore, Tafel in der Lobby), 3 Tagesaufgaben, 50 XP Bonus. B4 Moduswahl-Abstimmung, Koop-Modus auf neue Rundenhülle portieren. B5 Einladungs-Knopf (`SocialService`), "Again?"-Abstimmung, Server-Krone. B6 Freischaltungen auf 20 erweitern (Blockmuster, Kran-Skins, Landeeffekt-Farben, Siegerposen). B7 Erfolge mit Titeln.
### Paket C: später
C1 Team Race 2v2/4v4. C2 weitere Karten und Wolken-Themen (Nachtinsel, Sturmfeld). C3 Wochen-Herausforderung. C4 Replay-Clip der letzten 5 s (TikTok-Material, nur per Studio-Aufnahme geprüft). C5 Zuschauer-Wetten (nein, nicht bauen: Glücksspiel-Nähe, bewusst verworfen). C6 Private-Server-Nutzung nach Recherche.

### Akzeptanz-Testfälle (spieltester), Studio Play, 1 Spieler plus 3 Bots, 5 Runden je Profil
| Nr. | Test | Soll |
|---|---|---|
| V1 | Rundenlänge, solide gespielt | 100 bis 130 s, Cloud Line von 40 bis 60 % erreicht |
| V2 | Schlampig gespielt (Wurf zufällig) | Cloud Line unter 10 %, trotzdem Platzierung 2 bis 4 gegen Bots |
| V3 | Pro Turm höchstens 28 unverankerte Blöcke, Lock greift | geprüft per Zähler im Output |
| V4 | FPS mit 8 Türmen (Studio, 4 Bots plus 4 simulierte Spieler) | mindestens 30 stabil; sonst `BlockLimitTurm` 22 |
| V5 | Perfect-Erkennung | 10 saubere Würfe: mindestens 8 Perfect; 10 versetzte (Versatz 1,5): 0 Perfect |
| V6 | Windleiste voll nach | 4 bis 7 Perfects ohne Combo; weniger bei Combo |
| V7 | Gust: Warnung 3 s sichtbar, Wirkung nur oberes Band, Immunität 6 s | Opfer verliert höchstens 4 Blöcke, keine zwei Gusts gleichzeitig |
| V8 | Anchor | Turm unter Gust bleibt; Blöcke lösen sich nach 6 s wieder (Test: nächster Gust trifft) |
| V9 | Einsturz | Fundament bleibt, Rebuild-Bonus aktiv, Hitstop 0,25 s, keine Fehler in Konsole |
| V10 | Aufholhilfe | Spieler 20 % hinten lädt Leiste in etwa 2/3 der Zeit des Führenden |
| V11 | Bots | 3 Bot-Typen verhalten sich unterschiedlich (Block/min Kip > Rakel > Nubo), schlagen sauberen Spieler in unter 40 % der Runden |
| V12 | Beitritt/Abgang mitten in Runde | Zuschauerkamera, kein Absturz, Bot weicht nach der Runde |
| V13 | XP/Level | Rechnung nach Formel stimmt, Speichern und Laden funktioniert (Fallback ohne DataStore) |
| V14 | HUD bei 1366x768, 1920x1080, Handy-quer | keine Überlappung mit Chat/Topbar, Touch-Knöpfe erreichbar |
| V15 | Konsole | keine neuen Fehler aus Spielcode |
Spaß bewertet nur Harun; Vorab-Bericht des spieltesters: V1, V2, V4, V7, V11.

## 8. Monetarisierung (Ausblick, nichts davon einbauen)
Später, nur wenn Zahlen tragen und Freigabe 12 beantwortet ist: Festpreis-Kosmetik (Farben, Kran-Skins, Landeeffekte, Siegerposen) mit Vorschau und sichtbarem Preis über den vorhandenen Katalog (`quelle = "kauf"`), Premium Payouts über Spielzeit. Nie: Zufallsboxen, Ladungen oder Wind-Vorteile für Geld, Zeitdruck-Angebote, Pay-to-win. Gebühren und Regeln vorher neu belegen, nicht annehmen.

## 9. Namensvorschläge (nur Vorschlag, Markenprüfung folgt)
1. **Stackwind** (Stapeln plus Wind, passt zu Gust und Rennen)
2. **Cloud Crane Clash** (Beschreibung des Spiels, gut suchbar)
3. **Wobble Peak** (Wackelturm, kurz, kindgerecht)

## Nicht in dieser Version
Musik, Shop/Käufe, Zufalls-Belohnungen jeder Art, Team Race, mehrere Karten, Voice, Toolbox-Assets, neue Bibel-Figuren, Avatar-Animationen, echte Physik-Zeitlupe.

## Risiken
- **Umbau-Größe:** Von einem Turm auf 8 Türme umzustellen ist der größte Schritt. Plan: Reihenfolge A1 zuerst, bei Zeitnot A5 und A6 kürzen.
- **Physik-Last und Netzwerk:** 8 Türme, Haruns PC (GTX 1060, 8 GB) ist Testgrenze. Foundation Lock und Blocklimit pro Turm sind die Abfederung (V4).
- **Fairness der Sabotage:** Leader-Targeting kann frustrieren. Gegenmittel: Warnung, Immunität, Anchor, Aufholhilfe, nur oberes Band. Bei V7 Werte prüfen.
- **Spaß unbewiesen:** S1-Abbruchkriterium (Spaß <= 2 nach zwei Iterationen) bleibt; Haruns Wunsch nach einer "sehr weiten Version" ist eine begründete Abweichung, die rechte Hand und Harun entscheiden müssen (neues Experiment S1b oder Fortsetzung).
- **Audio:** Ohne Upload bleibt das Spiel stumm; Juice leidet erheblich. Upload-Freigabe durch Harun zeitnah.
- **Rechte an Standard-Partikeltexturen:** Nutzung der ParticleEmitter-Standardtextur nicht belegt, Fallback aus Parts vorhanden.
- **Zielgruppe:** Jugendliche gewünscht, Roblox-Kinder jünger als 13; Sabotage bleibt Wind, kein Gewalt-Inhalt; Altersangaben vom `app-entwickler` prüfen lassen.
- **Name/Marke:** "Up Together" ist rot, Titel erst nach Prüfung ersetzen.
