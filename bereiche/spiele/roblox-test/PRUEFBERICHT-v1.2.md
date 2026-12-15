# Pruefbericht Sky Race v1.2 (pruefer, 2026-12-15)

Build: D:\Firma\roblox-builds\up-together-v1.2.rbxlx, Studio-Play, 1 Mensch (Skript-Spieler, Wurf bei Kranabweichung unter 0,3 Studs, alle 1,35 s) + 3 Bots, 8 Runden (R1-R8, Messlog R1-R7). Nichts gespeichert, Studio wieder im Edit-Modus mit v1.2 offen. Pruef-Skripte nur im Play-DataModel (verschwunden). Erster echter Lauf von v1.2 ueberhaupt.

## Urteil: bereit mit Hinweisen (Spielbarkeit), Balance NICHT bestanden
Technisch laeuft alles: 0 Fehler, 0 Warnungen aus Spielcode ueber 8 Runden (nur Studio-HTTP-403 und "User is moderated" fuer Avatar-Animationen, wie in v1.1). Kein Blocker. Aber: **Die Bots sind jetzt zu stark, und die Mega Gust kommt in normalen Runden nie vor**, weil das Rennen nach ca. 35-50 s vorbei ist, nicht nach 95-115 s. Harun kann v1.2 spielen, sollte aber wissen: Rennen dauern 35-50 s.

## Testfaelle (C2 Overtime und C3 Quake nicht gebaut: T59 entfaellt)
| Test | Soll | Ist | Ergebnis |
|---|---|---|---|
| T30 Bots | mind. 1 von 5 Runden erreicht ein Bot die Linie, keiner vor 85 s | Bot erreichte die Linie in 6 von 7 Runden: R1 Rakel 70,1 s; R2 Rakel 34,3; R3 Nubo 34,3; R4 Nubo 39,3 und Rakel 35,7; R5 Nubo 37,5; R6 Nubo 49,3 (Mega-Test); R7 keiner | NICHT bestanden (zu stark, 34-37 s statt 95-115 s) |
| T31 Spitze bester Bot im Mittel >= 24 | Rakel R1-R7: 31,7 / 38,4 / 29,5 / 30,5 / 27,6 / 23,7 / 25,6; Nubo bis 35,5 | bestanden, Ziel weit ueberschossen |
| T32 HUD | siehe HUD | H1-H3 behoben, H4 teilweise | teilweise |
| T33 Rematch/New blocks, 8-s-Abstimmung | Screenshot: "Rematch (same blocks) 0", "New blocks 0", "Vote ends in 7 s", Zaehler zaehlt hoch | bestanden |
| T34 Mehrheit startet in <= 3 s | Log "Entscheidung same ..., Start in 2.0 s", dann Countdown, Bau | bestanden |
| T35 same = gleiche Folge | FolgeArt=same, Vorschau R6 "platte,wuerfel,balken"; R5 nicht aufgezeichnet | bestanden (indirekt, plus Seedtest des Entwicklers) |
| T36 new aendert >= 4 von 6 | sichtbar nur 3: R6 platte,wuerfel,balken -> R7 wuerfel,platte,balken (2 von 3 anders) | offen (Entwickler-Seedtest in 39 Folgen ok) |
| T37 Serie, Summe = Runden | nach 5 Runden 2+2+1+0=5, nach 6 Runden 3+2+1+0=6 | bestanden |
| T38 Krone nur ab 2 Siegen, nur Meister | SerieMeister leer bei 2:2, "nubo" bei 3 Siegen | bestanden (Schild im Bild nicht geprueft) |
| T39 Emote-Banner 2 s | EmoteBis-Dauer 2,00 s | bestanden |
| T40 Spam | 10 Versuche in 5 s ergaben 2 Banner (Abstand 3,05 s) | bestanden |
| T41 Fremd-String | "evil", Zahl, nil verworfen, keine Konsolenmeldung | bestanden |
| T42 3 Bot-Emotes in 5 Runden | gg, catch, wow, whoosh, jeweils im Runden-Log | bestanden (Oops!/Nice one! nicht gesehen) |
| T43 Emote-Knopf | links unten, frei; Rad/Touch nicht geprueft | Knopf bestanden, Rad offen |
| T44 Mega Gust 100 s | per Test-Haken bei 30,6 s: Warnung 3,0 s, gleichzeitig auf allen 4 Tuermen. Natuerlicher Start bei 100 s nie erreicht (Runden 34-50 s) | Warnung bestanden, Zeitpunkt praktisch nie |
| T45 Staerke | ohne Brace: Nubo 26,5->18,6; Rakel 22,7->9,7; Nabco 15,8->8,9 | bestanden, nicht zu schwach (Faktor 0,7 reicht, Sorge des Entwicklers unbegruendet) |
| T46 Perfect-Brace +15 | nicht ausgeloest (Skript braced nicht) | offen |
| T47 Fundament | kein Turm unter 6,9 Studs, kein Totaleinsturz (1 Runde) | bestanden |
| T48 Platztausch durch Mega | 1 Runde, keine aussagekraeftige Aenderung | offen |
| T49 Awards 1-4 Titel | alle Runden 2-3 Titel mit Namen, Screenshot R5 | bestanden |
| T50 Closest Brace nur mit Brace | R1-R3 ohne Brace: Titel fehlt | bestanden |
| T51 deterministisch | Hook nicht aufgerufen, Code rein statistisch | offen |
| T52 Ticker | im Code (Revenge, Reflektion, Einsturz), im Bild nicht festgehalten | teilweise |
| T53 Rival-Chip binnen 1 s | RivalName nach 1,0 s gesetzt, Chip "Revenge: Rakel (bot)" im Screenshot | bestanden |
| T54 +15 einmal | Leiste 20, Gust aufs Rival: 0 (Kosten) + 15 = 15; 2. Gust scheiterte an besetztem Ziel | 1. Teil bestanden, Limit nur per Code |
| T55 Chip weg am Rundenende | R8-Start leer | bestanden |
| T56 DataStore | keine Meldung; Bestenliste prueft Aktiv vor jedem Zugriff | bestanden |
| T57/T58 Freund-Tag, Invite | Invite-Knopf im Ergebnis sichtbar; Freund-Tag nur Code (1 Spieler) | Code ok, Lauf offen |
| T60/T62/T64/T65 AUS-Strukturen | Grep: kein MarketplaceService/Robux/ProductId/GamePassId (nur Kommentar in Katalog.lua); Boards/Party/Shop false; kein Shop-Knopf | bestanden |
| T63 Kontaktzeit | Rueckdatierung <= 0,15 s im Code; nicht gegen Skript-Brace getestet | Code ok |
| Konsole | 8 Runden, Server und Client, inkl. Fremd-Eingaben | 0 Fehler/Warnungen aus Spielcode | bestanden |

## Balance (Messlog, R1-R7)
Skript-Mensch erreichte die Linie in R4 (33,0 s) und R7 (34,8 s), sonst Einstuerze und Gust-Verluste. Bots: Rakel R1 70,1, R2 34,3, R4 35,7; Nubo R3 34,3, R4 39,3, R5 37,5, R6 49,3. Kip nie (Spitze 9-29, 1-2 Perfects je Runde).
- Ein Bot erreicht die Linie in 6 von 7 Runden (Soll 30-40 %), nach 34-70 s (Soll 95-115 s).
- Sieger R1-R7: Bot 5 (Rakel 2, Nubo 3), Skript-Mensch 2. Serie nach 6 Runden Nubo 3, Rakel 2, Mensch 1.
- Gegen ein Perfect-Skript sind die Rennen knapp (Abstaende oft unter 6 s). Ein echter Mensch ist langsamer als das Skript und verliert dauerhaft gegen Rakel und Nubo.
- Ursache: ca. 2 Studs je Block, Bot-Pause ca. 1,5-2,2 s; 15 Blocks reichen fuer die Linie.
Vorschlaege (zu testen): (a) Linie 30 -> 50 oder Blockhoehe halbieren, Ziel 80-100 s; (b) Bots: Rakel pause 1,5 -> 2,0, Nubo 2,0 -> 2,6, BotSkala.Min 0,6 -> 0,8; (c) Mega Gust relativ ausloesen (z. B. wenn der Fuehrende 70 % der Linie hat) statt fest bei 100 s.

## HUD (Screenshots 1758x812)
- H1 Leader-Chip: behoben (dunkel, weisse Schrift, lesbar).
- H2 Warnring: rechts neben dem Banner, ueberdeckt keinen Text. Behoben.
- H3 "WIND >>>": nicht mehr von DROP verdeckt, steht aber weit rechts am Rennbalken, nicht neben Brace. Lesbar.
- H4 Rennbalken-Labels: "You" und "Rakel" auf gleicher Hoehe ueberlagern sich noch. Teilweise behoben.
- Ergebnisfenster mit 4 Tuermen passt (Podest, Liste, XP, Awards, Serie, Knoepfe, Invite friends). Kleiner Textrest ("el") hinter der 1st-Karte. 8 Tuerme und 844x390 nicht pruefbar (1 Mensch).
- Die 3D-Ansicht war in den Screenshots schwarz: Turm, Kamera, Krone, Ticker und Mega-Kamera nicht visuell geprueft.

## Inhalt/Recht
Spielertexte Englisch. Keine fremden Marken, keine Toolbox-Assets, keine Kaeufe, kein MarketplaceService, keine Preise, keine Zufallsmechanik, kein freier Spielertext (Emotes fest, Fremd-Strings verworfen). Party, Boards, Shop sind aus. Bots tragen "(bot)". Hinweis: "Invite friends" ist eine soziale Funktion (Roblox-Fragebogen); Namensfrage Sky Race / Crane Clash vor Veroeffentlichung pruefen.

## Fehlerliste nach Schwere
1. (mittel, Balance) Bots zu stark, Rennen zu kurz (34-50 s). Mega Gust und Final Rush kommen praktisch nie vor.
2. (niedrig) H4 teilweise: Labels "You" und "Rakel" ueberlappen.
3. (niedrig) Textrest hinter der 1st-Karte im Ergebnis.
4. (Hinweis) Nicht geprueft: 8-Tuerme-Ergebnis, Touch-Rad, Mehrspieler, Krone, Ticker und Kamera im Bild, Perfect-Brace gegen Mega (T46), volle 6er-Folge bei "New blocks".
5. (Hinweis) Test-Haken (Config.TestHaken, Rennen.test) vor Veroeffentlichung entfernen. `shared` ist aus execute_luau nicht sichtbar; Zugriff nur ueber ein im Play angelegtes Script.

## Spaß-Gutachten
Ein Skript ist kein Mensch; Spass kann ich nur aus Ablauf und Zahlen schaetzen, Harun entscheidet.

1. **Note 3 von 5** (nett fuer 1-2 Runden, "noch eine Runde" nur bedingt). Positiv: Rennen sind knapp, Rematch/Serie/Krone laufen sofort (2 s bis zur naechsten Runde), die Mega Gust zerlegt alle Tuerme gleichzeitig (Spitzen minus 7 bis 13 Studs, echter Gemeinschafts-Schreck), Emotes und Awards geben Gespraechsstoff. Negativ: Die Runde ist nach 35 s vorbei; der Kern ist "zehnmal im richtigen Moment druecken", der Mensch kann Bots kaum bremsen, und die besten Neuheiten (Mega Gust, Final Rush) kommen im Normalfall nicht vor.
2. **Langweiligste/frustrierendste Momente:** (a) die ersten 15-20 s: nur Drop-Timing, kein Wind, kein Gegnereinfluss. (b) Nach dem eigenen Einsturz zuschauen, die Bots bauen weiter, keine Aufgabe. (c) Gust-Warnung: man wartet nur auf Brace, sonst stehen die Wuerfe still; Brace-Cooldown 20 s macht den zweiten Treffer unabwehrbar. Dazu: Bots gewinnen fast immer gegen echte Spieler.
3. **5 Vorschlaege fuer v1.3:**
   - Rennlaenge auf ca. 90 s (Linie 50 oder halbe Blockhoehe) und Mega Gust bei 60-70 % der Linie des Fuehrenden. Wirkung hoch (Comeback-Moment jede Runde), Aufwand klein.
   - Bots langsamer und fehleranfaelliger (Pausen +30 %, BotSkala.Min 0,8). Wirkung hoch (Mensch kann gewinnen), Aufwand klein.
   - Aufgabe fuer Eingestuerzte: Zuschauer-Aktion (z. B. "Cheer": +5 Wind fuer einen Freund) oder Wiederaufbau mit Bonus. Wirkung mittel bis hoch, Aufwand mittel.
   - Gemeinsame Momente ausbauen: zweite Mega Gust bei 85 %, Kamera-Zoom auf Perfect-Brace, Photo Finish/Overtime nachliefern. Wirkung hoch, Aufwand mittel.
   - Ziele ueber die Runde hinaus: "Best of 3" mit Pokal-Banner, Tagesrekord-Seed teilen ("Beat my tower"). Wirkung mittel, Aufwand mittel.
4. **Bei Freunden fehlt zum "noch eine Runde":** Mehrspieler wurde nie getestet; gegen Bots wirkt Rematch wie ein Pflichtknopf. Es fehlen ein gemeinsames Ziel (Team 2v2, gross), ein sichtbarer Gewinn gegen den Freund (Rekord-Duell "You beat Max's record", klein bis mittel), ein staerkerer Revanche-Grund (Rival gibt nur +15 Leiste) und mehr Ausdruck (6 Emote-Texte sind wenig).

Aktivitaet: pruefer hat v1.2 in Studio ueber 8 Runden gespielt (0 Fehler; Rematch, Emotes, Rival, Mega funktionieren), Balance nicht bestanden (Bots erreichen die Linie nach 34-50 s), PRUEFBERICHT-v1.2.md mit Spaß-Gutachten geschrieben.
