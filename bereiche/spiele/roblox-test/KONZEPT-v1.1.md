# Konzept v1.1 "Sky Race" (Arbeitstitel im Code weiter "Up Together")

Stand 2026-12-15, game-designer. Grundlage: KONZEPT-v1-VISION.md, AENDERUNGEN-v1.0-a.md (inkl. Nachtrag Cloud Line 60 -> 22), IDEEN-SPAETER.md, Config.lua (Stand v1.0-a2). Haruns Urteil zu v1.0-a: Spaß 3, "die Böe ist cool", viel Luft nach oben, mehr Konzepte gewünscht. Alle Zahlen sind Startwerte (Vermutung), der spieltester kalibriert. Texte im Spiel Englisch. Vorgänger-Konzepte bleiben unverändert.

## 1. Diagnose: was fehlt von 3 zu 4-5
Einschätzung (Vermutung, gestützt auf Haruns Satz und den Entwicklertest, noch nicht gemessen):

| Achse | Befund | Gewicht |
|---|---|---|
| Spannung/Tempo | Türme erreichen in 120 s nur 10-17 Studs. Das Ziel (Cloud Line) ist kaum erreichbar, also gibt es kein Ziel-Gefühl und keinen knappen Zieleinlauf. | sehr hoch |
| Interaktion | Es gibt genau eine Interaktion (Gust/Anchor, Leiste voll). Sie kommt gut an, ist aber selten (Leiste braucht 4-7 Perfects) und einseitig: der Gegner kann nur zusehen. | hoch |
| Entscheidungen zwischen Würfen | Nur das Timing. Der Block kommt vorgegeben. | hoch |
| Abwechslung | Nur 3 Formen, nur Breeze. Jede Runde fühlt sich gleich an. | mittel |
| Zwischenziele/Fortschritt | Zwischen Start und Linie passiert nichts, XP kommen erst im Ergebnis. | mittel |
| Lesbarkeit | 3D-Optik ungeprüft; Perfect-Toleranz bei Kran-Tempo 1,5 vermutlich streng (frustriert). | mittel |
| Ton | Spiel ist stumm (Hooks leer). Größter Gefühls-Hebel, aber reine Aufgabe für Harun (Upload) oder einen erzeugten Satz. | hoch, außerhalb des Codes |

Kernaussage: Zuerst muss das Rennen überhaupt knapp ausgehen können (Balance), dann braucht die Böe Geschwister: mehr Reaktionsmöglichkeiten für Opfer und mehr Wahlmöglichkeiten für Sender. **Interaktion wird so ausgebaut, dass beide Seiten etwas tun können**: das Opfer kann parieren (Brace), der Sender kann zwischen Böe, Anchor und Curveball wählen, und der Block selbst wird eine Entscheidung (Hold).

## 2. Neue Konzepte, bewertet
Spaß-Wirkung S und Aufwand A je 1 (niedrig) bis 5 (hoch). Schätzungen, nicht gemessen.

| Nr. | Idee | Kurz | S | A | Wahl |
|---|---|---|---|---|---|
| K1 | **Brace (Gegen-Böe)** | Während der 3-s-Vorwarnung kann das Opfer im Fenster der letzten 0,6 s "Brace" tippen: Böe wirkt nur halb (x0,5), bei perfektem Timing (0,3 s) prallt sie ab und trifft den Sender mit x0,5. Cooldown 20 s. Das Opfer wird vom Zuschauer zum Mitspieler. | 5 | 2 | **Muss** |
| K2 | **Curveball** (dritte Leistenwahl) | Statt Böe/Anchor: der nächste Block des gewählten Gegners wird ein Wedge-Block (Keil) oder Heavy (Reihenfolge fest, kein Zufall, 3 s vorher in dessen Vorschau markiert "from <Name>"). Kein Wind nötig, kein Totalverlust, kleiner Ärger. | 4 | 2 | **Muss** |
| K3 | **Hold/Swap** | Der nächste Block kann einmal pro 10 s gegen den Block danach getauscht werden (Taste/Knopf). Gibt eine Entscheidung zwischen Würfen und macht Curveball zu Gegenspiel. | 4 | 2 | **Muss** |
| K4 | **Checkpoints** (Wolkenbanner bei 33 % und 66 % der Linie) | Wer ein Banner zuerst ruhend erreicht, bekommt +25 Leiste und sein Name leuchtet am Banner auf. Gibt Zwischenspannung und etwas zu jagen. Verlierer bekommen nichts weggenommen. | 4 | 1 | **Muss** |
| K5 | **Sudden Death / Photo Finish** | Liegen nach Rundenende die Plätze 1/2 unter 2 Studs auseinander (Zielzeit gleich), läuft 15 s Overtime nur für diese Türme. | 3 | 2 | Kann |
| K6 | **Quake und Calm** | Aus Paket B1, ohne Thunder. Quake: Plattformen vibrieren 0,4 Studs 3 s (Brace-Training); Calm: 10 s kein Wind, Combo +50 %. Pro Runde 2 Ereignisse aus Breeze/Quake/Calm, für alle gleich, Reihenfolge aus dem Seed. | 3 | 2 | Kann (billig) |
| K7 | **"Again?"-Abstimmung** | Im Ergebnis Knopf "Again" (Ja/Nein, 8 s), startet sofort. Senkt Wartezeit zwischen Runden. | 3 | 1 | Kann |
| K8 | **Quick Reactions** | 4 Schnelltasten im Ergebnis/Spiel ("GG", "Wow", "Oops", Fiep-Schnipser) als Text-Banner über dem Turm, gefiltert, nur vordefiniert. Soziales Gefühl ohne Chat-Last. | 3 | 1 | Kann |
| K9 | **Wolkenbläser** (Block-Wechselwind) | Eine große Windrichtung pro Runde (Pfeil im HUD), Böen schieben immer so; Türme lehnen sich entgegen. Lesbar, taktisch. | 3 | 3 | später |
| K10 | **Server-Krone, Erfolge** | Aus Paket B5/B7. Binden, aber erst nach spürbarem Spaß. | 2 | 2 | später |
| K11 | **Daily Race + Rangliste** | Aus B3. Wiederkehr, aber braucht erst stabiles Rennen. | 3 | 4 | v1.2 |
| K12 | **Thunder, Spezialblöcke Sticky/Plank** | B1/B2 Rest. Blocktypen kommen teils über Curveball. | 3 | 3 | v1.2 |

Auswahl für v1.1: K1, K2, K3, K4 (Muss), K5 bis K8 (Kann). Priorisiert wurde nach "Interaktion + Entscheidung" statt Paket B abzuarbeiten. Daily Race und Rangliste rutschen nach hinten, weil sie Wiederkehr erzeugen, aber nichts am Spaß in der einzelnen Runde ändern.

### Ausbau Interaktion im Detail
- **Windleiste, drei Wahlmöglichkeiten bei voller Leiste:** Gust (Ziel wählbar), Anchor (eigene 4 Blöcke), Curveball (Ziel wählbar). Weiter 1 Ladung, 100 Leiste.
- **Brace (K1):** Knopf erscheint nur bei eingehender Vorwarnung. Fenster Mitte der letzten 0,6 s: x0,5 Wirkung. Perfekt-Fenster 0,3 s: Reflektion x0,5 auf den Sender (der Sender sieht "Reflected!"). Bots nutzen Brace mit Trefferquote 35 % (Kip 20 %, Nubo 40 %, Rakel 50 %). Kein Frust, weil immer Warnung, Immunität und nur oberes Band gelten wie in v1.0.
- **Curveball (K2):** Opfer-Hinweis 3 s vorher im Vorschau-Feld (Ring, "from Rakel (bot)"). Hold/Swap (K3) kann ihn einmalig tauschen. Ein Curveball je Turm gleichzeitig, danach 6 s Immunität gegen Curveball.
- Sicher gegen Frust: Aufholhilfe der Leiste bleibt, Führender als Standardziel bleibt, niemand verliert Fundament.

## 3. Balance (Startwerte mit Begründung)
**Ausgangslage:** Gemessen (Entwicklertest, 1 Mensch per Skript + 3 Bots, 120 s): 10-17 Studs, also rund 0,08-0,14 Studs/s. Die Wurfpause ist nur 1,2 s (`WurfPause`), das Tempo wird also nicht von der Wurfrate begrenzt, sondern von Fehlwürfen, Perfect-Streng, Einsturz und Ruhezeit (1,2 s). Die gemessene Höhe ist nur ein Entwicklertest mit Skript-Spieler, kein menschlicher guter Spieler. Daher: Werte aus den Messungen herleiten, aber im Test (V1) nachziehen.

**Leitregel:** Ziel = ca. 1,6 x die Höhe, die ein sauberer Mensch in 60 s sicher baut. Und die besten Bots sollen die Linie nur knapp vor 120 s erreichen.

| Wert | v1.0-a2 | v1.1 Start | Begründung |
|---|---|---|---|
| `Ziel` (Cloud Line) | 22 | **30** | Gemessene Bots 10-17 in 120 s; ein guter Mensch soll 2-3 x so effizient sein wie Skript/Bot (weniger Fehlwürfe durch Hold/Swap und weicheres Perfect) = ca. 0,4 Studs/s, also 30 Studs in ca. 75 s. Die 22 sind für Rundenspannung zu leicht, wenn das Tempo steigt. Falls V1 weniger als 15 Studs/60 s zeigt, auf 24 senken. |
| `Zeit` | 120 | **120** | Haruns "Tempo passt" bleibt. Gute Spieler schaffen es in 60-90 s, der Rest erreicht Höhe ohne Ziel. Bis zum Rundenende läuft ohnehin ein Platzvergleich. |
| `KranSpeed` | 1.5 rad/s | **1.3** | Perfect-Toleranz 0,6 ist bei 1,5 vermutlich streng (offen, V5/V6). Langsamer Kran = mehr Treffer = mehr Höhe. Final Rush x1,25 bleibt. |
| `PerfektVersatz` | 0.6 | **0.8** | Perfect soll in ca. 40 % der Würfe eines guten Spielers klappen (Leiste füllt sich nach 4-7 Perfects, also alle 25-35 s eine Böe). |
| `RuheZeit` | 1.2 | **1.0** | Schnelleres Zählen der Höhe, kürzeres Warten. Perfect-Ruhe 0,5 bleibt. |
| `WurfPause` | 1.2 | **1.2** | bleibt |
| Bots | Kip 3.0/1.1, Nubo 1.0/2.8, Rakel 1.5/1.8 | **Kip 2.4/1.5, Nubo 0.9/2.4, Rakel 1.2/1.8** | Bots sollen knapp schlagbar bleiben, aber die Linie erreichbar machen: Ziel-Rate Rakel ca. 0,25-0,3 Studs/s (Linie bei ca. 100-115 s), Kip schwankend, Nubo sauber-langsam (ca. 0,2). `BotSkala` bleibt (Quote des Spielers skaliert). |
| Aufholhilfe | x1,5 ab 15 % | unverändert | |
| Gust-Stärke | 145 | 145 (nicht ändern) | Haruns Lob für die Böe, daher nicht anfassen. Brace regelt Abschwächung. |

Wichtig: Endwerte setzt der spieltester per V1-Messreihe. Er soll Studs/30 s für drei Profile (sauber, normal, schlampig) und für jeden Bot messen und die Tabelle hier mit Messwerten ergänzen. Zielwerte: sauber 60-90 s zur Linie, normal 90-120 s, schlampig Linie nicht erreicht (aber unter den besten 3), jeder Bot erreicht die Linie in 100-120 s oder gar nicht. Ein Rennen "typisch knapp" = Abstand Platz 1 zu 2 am Ende höchstens 6 Studs oder 12 s Zielzeit in mindestens 6 von 10 Runden.

## 4. Bau-Plan für einen Entwickler-Lauf
Alle Texte im Spiel Englisch. Nur Bordmittel, keine Toolbox-Assets/Uploads. Reihenfolge Pflicht: M1 zuerst.

### Muss
| Nr. | Inhalt | Akzeptanz (pruefer in Studio, Play, 1 Mensch + 3 Bots, falls nicht anders genannt) |
|---|---|---|
| M1 | **Balance-Werte** wie Abschnitt 3 in `Config.lua`; Messfunktion `Analytics` loggt je Runde Höhe nach 30/60/90/120 s je Turm in die Konsole | T1: Log zeigt 4 Werte je Turm und Runde. T2: 5 Runden sauber gespielt (Skript mit Zielgenauigkeit 0,4 Studs): Linie (30) in 60-90 s in mindestens 3 von 5 Runden. T3: Bots erreichen die Linie in 100-120 s oder gar nicht, nie unter 80 s |
| M2 | **Checkpoints** (Banner bei 10 und 20 Studs, abgeleitet aus `Ziel`/3 und 2/3) mit Leiste +25 für den Ersten und Namens-Aufleuchten | T4: erster Turm, der Höhe 10 ruht, bekommt +25 Leiste genau einmal. T5: zweiter Turm bekommt nichts. T6: Banner sichtbar, Text "First: <Name>" |
| M3 | **Hold/Swap** (Taste Q / Knopf): tauscht nächsten gegen übernächsten Block, 10 s Cooldown | T7: Tausch ändert die Vorschau; zweiter Tausch innerhalb 10 s wird mit Hinweis abgelehnt (0 Wirkung). T8: Reihenfolge im Seed bleibt für andere Türme unverändert |
| M4 | **Brace (K1)** bei eingehendem Gust: Knopf nur während der Vorwarnung sichtbar, Fenster und Reflektion wie oben; Bot-Brace-Quote | T9: Brace außerhalb des Fensters (vor Sekunde 2,4): keine Wirkung, Hinweis "too early". T10: im Mittelfenster Wirkung halbiert (gemessene Auslenkung ca. 50 % +/- 15 %). T11: im Perfektfenster trifft eine halbe Böe den Sender, Meldung "Reflected!". T12: Cooldown 20 s, Knopf danach wieder da. T13: Bots wehren 20-50 % der Böen ab (10 Böen Stichprobe) |
| M5 | **Curveball (K2)** als dritte Leistenwahl, Warnung und Immunität, Wedge/Heavy aus fester Reihenfolge | T14: Opfer sieht 3 s vorher Banner "Curveball from <Name>", nächster Block ist Wedge oder Heavy. T15: ein zweiter Curveball auf denselben Turm innerhalb 6 s wird abgelehnt. T16: Hold/Swap tauscht den Curveball-Block einmal weg. T17: Leiste verbraucht 100 |
| M6 | **Konsole sauber, HUD**: neue Knöpfe (Brace, Swap, Curveball-Chip) bei 1366x768, 1920x1080, Handy-quer ohne Überlappung | T18: keine neuen Fehler/Warnungen aus Spielcode. T19: Knöpfe erreichbar und nicht unter Chat/Topbar |

### Kann (nur wenn M1-M6 fertig und getestet)
| Nr. | Inhalt | Akzeptanz |
|---|---|---|
| C1 | **Quake + Calm** zusätzlich zu Breeze, 2 Ereignisse je Runde aus dem Seed, alle 3 s Vorwarnung | T20: je Ereignis Warnung 3 s, Dauer 4 s (Calm 10 s), Quake-Amplitude 0,4 +/- 0,1 Studs; Calm zeigt Combo +50 % im Log |
| C2 | **"Again?"** im Ergebnis, Mehrheit Ja startet Lobby sofort | T21: Ja-Mehrheit startet nach <= 3 s Lobby; sonst normale 8 s |
| C3 | **Overtime** bei Abstand Platz 1/2 < 2 Studs | T22: 15 s Overtime nur für die zwei Türme, danach Platz gesetzt |
| C4 | **Quick Reactions** (4 Texte, vordefiniert) | T23: Banner über dem Turm 2 s, nicht öfter als alle 3 s je Spieler |
| C5 | **Sound-Satz** erzeugen (WAV selbst synthetisiert, Upload durch Harun): combo_ping, gust_warnung, brace, reflect, curveball, checkpoint | T24: Hooks gesetzt, Dateien liegen in `sounds/`; ohne Upload keine Fehler |

Nicht in v1.1: Daily Race, Rangliste, Server-Krone, Erfolge, Thunder, Plank/Sticky, Moduswahl, Team Race, neue Karten, Käufe, Musik, neue Bibel-Figuren. Koop bleibt unverändert über `Config.Modus`.

## 5. Regeln (unverändert)
Nur Bordmittel, keine Toolbox-Assets, nur Sounds, die Harun hochlädt. Keine Zufallsbelohnungen, keine Käufe in v1.1, keine Dark Patterns (kein Zeitdruck-Angebot, keine Streak-Strafe). Curveball/Gust schaden nie dem Fundament und nicht Personen. Alle Freischaltungen sichtbar, deterministisch. Nutzertexte Englisch, bei Roblox Kinder-tauglich.

## 6. Ideen-Vorrat (für v1.2 und später)
- **Wolkenbläser/Windrichtung** pro Runde (K9)
- **Daily Race + Tafel-Rangliste**, 3 Tagesaufgaben
- **Thunder**, **Sticky**, **Plank** als Ereignis/Block
- **Mini-Boss-Böe** im Final Rush: ein Wind-Stoß für alle zugleich bei 110 s
- **Team Race 2v2** mit gemeinsamer Leiste
- **Kran-Skins und Landeeffekte** per Level, später Festpreis-Kosmetik (Freigabe 12)
- **Spiegel-Duell**: 1v1-Finale der Top 2 mit gleichen Blöcken und doppelter Böe
- **Wolken-Karten** (Nachtinsel, Sturmfeld) mit eigener Windbelegung
- **Replay-Clip** letzte 5 s als TikTok-Material
- **Block-Börse**: kurz vor Ende eine Runde, in der jeder einem Gegner einen Block schickt (Fairness-Variante des Curveballs)
- **Freundes-Einladung** (SocialService) und Server-Krone
- **Tutorial in 20 s** (Pfeile, Brace-Training mit Quake)
- **Zuschauer-Reaktionen** (Emotes) für Ausgeschiedene/Spät-Beitretende

## 7. Risiken
- **Balance bleibt Vermutung:** 10-17 Studs stammen aus einem Skript-Test, nicht aus Menschen. Wenn V1 mit echtem Mensch anders ausfällt, sofort `Ziel` und `KranSpeed` nachziehen, nicht Konzept ändern.
- **Brace-Fenster 0,3 s** kann auf Handy zu eng sein (Latenz). Bei Touch Fenster x1,5.
- **Zu viele Knöpfe auf kleinem Bildschirm:** Leiste, Brace, Swap, Overview. HUD-Test M6 ist Pflicht.
- **Curveball-Frust:** Immunität 6 s, Swap-Gegenmittel, nur Block-Typ (kein Totalverlust). Bei V-Test "Frust" Curveball abschwächen.
- **Ton fehlt weiter:** Spaß-Wirkung bleibt gedeckelt, solange das Spiel stumm ist (C5 oder Harun-Upload).
- **S1-Abbruchkriterium:** Spaß bleibt bei 3 nach dieser Version (zweite Iteration seit v0.6) -> rechte Hand/Harun entscheiden über Fortsetzung. Das ist laut Roadmap-Regel zu prüfen.
- **Mehrspieler weiter ungetestet** (V4, V12): in v1.1 mindestens einmal mit 2 Menschen testen.
