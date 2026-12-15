# Aenderungen v1.0-a "Sky Race" Paket A (2026-12-15, game-entwickler)

Grundlage: KONZEPT-v1-VISION.md, Abschnitt 7 Paket A. Build: `D:\Firma\roblox-builds\up-together-v1.0-a.rbxlx` (v0.5/v0.6 bleiben daneben). Texte im Spiel Englisch, Arbeitstitel im Code weiter "Up Together".

## Gebaut / nicht gebaut
| Nr. | Stand | Kurz |
|---|---|---|
| A1 Rennen mit eigenen Tuermen | gebaut | 4 bis 8 Plattformen im Halbkreis (Radius 60, 18x18, pro Runde neu gebaut, Mitte-nach-aussen belegt), je ein Kran (Hoehe = Turmspitze + 18, folgt der Hoehe), gleiche Block-Reihenfolge (Seed aus Datum + Rundennummer, 240 Bloecke), Hoehenmessung nur fuer Bloecke, die 1,2 s ruhen, Cloud Line 60, 120 s, Final Rush ab 100 s oder 10 s nach dem ersten Ziel (Kran x1,25, Gust ohne Immunitaet), Platzberechnung (Ziel-Zeit, sonst Hoehe), Ergebnis mit Podest. Lobby 8 s, Countdown 3 s, Ergebnis 8 s. Server misst alles, Client meldet nur den Wurfzeitpunkt (wie v0.6) |
| A2 Foundation Lock | gebaut | ruhende Bloecke tiefer als Spitze - 14 werden `Anchored`; mehr als 28 unverankerte pro Turm: aelteste ruhende werden zusaetzlich verankert |
| A3 Perfect/Combo, Windleiste, Gust, Anchor | gebaut | Perfect: ruhend 0,5 s, Versatz zum Block darunter <= 0,6 (erster Block: <= 1,5 zur Plattformmitte), Neigung <= 5 Grad. Leiste +20 Perfect, +6 solide, +5 je Combo-Stufe ab 2 (max. x5), +30 Rebuild. Gust: 3 s Vorwarnung (Ring, Randpfeil, Banner, Windpfeil ueber dem Turm), 2,5 s Wind nur oberes Band, 6 s Immunitaet, 1 Gust je Turm gleichzeitig. Anchor: oberste 4 Bloecke 6 s verleimt. Aufholhilfe x1,5 ab 15 % Rueckstand. Zielwahl: Standard Fuehrender, Chips ueber der Leiste. Einsturz (5 Bloecke in 4 s von der Plattform): Hitstop 0,25 s, Rebuild-Bonus (4 Cubes, Reibung 1,2, Leiste +30) |
| A4 Bots | gebaut | Kip (#F28C28), Nubo (#5BC0EB), Rakel (#7B4FD6), Namen mit "(bot)". Auffuellen auf 4 Tuerme, weichen bei mehr Menschen. Zielen auf die Mitte des obersten ruhenden Blocks. Genauigkeit skaliert mit der Perfekt-Quote des Spielers (Mittel der letzten 5 Runden, Faktor 0,7 bis 1,4 auf das Fenster). Bot-Gust nur auf den Fuehrenden, hoechstens alle 25 s; fuehrender Bot nutzt Anchor |
| A5 Juice-Kern | gebaut, ohne Ton | Folgekamera + Overview (Tab/Knopf), Photo-Finish-Weitung ab 10 s, Staub aus Parts (Standard-Partikeltextur bewusst vermieden), Block-Aufheller und Kamera-Ruck, "PERFECT xN" mit Ring-Welle und FOV +3, Wackel-Highlight (rot) an der Spitze, Gust-Fluglinie (Trail), Hitstop + Entsaettigung + Vignette + Kamera-Zoom beim Einsturz, Hoehenbalken mit Markern aller Spieler, Lichtstimmung nach Hoehe (Morgen/Gold/Sonnenuntergang/Nacht), Konfetti, Breeze-Ereignis bei 40 s und 80 s (3 s Warnung, 4 s, Staerke 100, alle Tuerme). Sound-Hooks: 10 neue Keys in `Config.Sounds` (combo_ping, gust_senden, gust_warnung, anchor, quake, thunder, finish_tick, levelup, ui_klick, podest), alle leer; neue WAV nicht erzeugt |
| A6 XP/Level/Titel | gebaut | `Fortschritt.lua` (Formel Level n -> n+1 braucht 100 + 40n XP, Level 1 bis 30, 6 Titel, 8 Farben als Freischaltungen, alles vorab sichtbar), `Profil.lua` (DataStore "SkyRace_Profil_v1", Schluessel `User_<UserId>` mit userIds fuer RTBF, UpdateAsync mit XP-Zuwachs, alles in pcall, Speicher-Fallback, kein Speichern nach Ladefehler). XP: 20 + Hoehe + 2 je Perfect + Platzbonus (40/25/15/10). Ergebnis zeigt XP-Balken, Level-up, neue Freischaltungen, "New record!" (Hoehe, Combo, Perfects, schnellste Cloud Line). Lobby-Karte mit Profil und Farbwahl |
| A7 HUD/Modus | gebaut | `Config.Modus` ("rennen" / "koop"), HUD mit UIScale (65 bis 120 %) fuer kleine Fenster/Handy, Knoepfe unten mittig, Chat-Ecke oben links frei, Touch: Tippen, Drop/Gust/Anchor-Knopf, Overview-Knopf |
| Storm Tower (Koop) | erhalten | alter Pfad unveraendert (`Runde.lua`, `Kraene.lua`, `Welt.lua`, `ClientKoop.client.lua`), Umschalten ueber `Config.Modus = "koop"`. Nicht neu getestet, keine Moduswahl-Abstimmung (Paket B4), kein XP im Koop |

## Wichtige Werte (alle Startwerte, spieltester kalibriert)
`Config.Rennen`: Zeit 120, Ziel 60, RuheZeit 1.2, KranAufschlag 18, KranSpeed 1.5 (v0.6: 1.7, bei allen gleich), FinalRush 100 (x1.25), LockAbstand 14, BlockLimitTurm 28, Perfekt 0.6 / 5 Grad / 0.5 s, EinsturzBloecke 5 in 4 s. `Config.Meter`: 20 / 6 / +5, Gust 145, Warnung 3, Dauer 2.5, Immun 6, Anchor 6 (4 Bloecke), Aufholhilfe x1.5 ab 15 %. Bots: Kip Fenster 3.0 / Pause 1.1, Rakel 1.5 / 1.8, Nubo 1.0 / 2.8 (Pausen von der Vorgabe abweichend, damit die Wurfraten Kip > Rakel > Nubo ausfallen).

## Abweichungen und Auslegungen
- "Innerhalb 0,5 s" beim Perfect als: Block muss 0,5 s ruhen, dann wird bewertet.
- Cloud Line zaehlt als erreicht, sobald ein ruhender Block die Hoehe 60 hat (Messung alle 0,2 s).
- Rangfolge: wer die Linie erreicht hat nach Zeit, danach nach aktueller Hoehe, dann Perfects. XP/Rekord-Hoehe nutzen die hoechste stabile Hoehe der Runde.
- Einsturz = viele Bloecke fallen von der Plattform, nicht "Hoehe sinkt" (robuster gegen Wackeln).
- Rennen ohne Tagesturm: Seed = Datum + Rundennummer (Daily Race ist Paket B).
- Einsturz-Hitstop friert nur die noch losen Bloecke des betroffenen Turms 0,25 s ein.
- Emotes und Denkmal sind im Rennen nicht aktiv (nur Koop).

## Dateien
Neu: `ReplicatedStorage/Fortschritt.lua`, `ServerScriptService/Module/Arena.lua`, `Rennen.lua`, `Profil.lua`, `StarterPlayerScripts/ClientRennen.client.lua`. Geaendert: `Config.lua`, `Kran.lua`, `Tagesfolge.lua`, `Main.server.lua`. Umbenannt: `Client.client.lua` -> `ClientKoop.client.lua`.

## Eigener Kurztest (Studio MCP, Play, 1 Mensch + 3 Bots)
Build in Studio geoeffnet, Play, 1 Runde komplett (Lobby, Countdown, 120 s Bau, Ergebnis, neue Lobby) mit 1 Mensch (per Skript gesteuerter Test-Spieler) + Kip, Nubo, Rakel. Ergebnis: keine Fehler und keine Warnungen aus Spielcode in Server- und Client-Konsole (nur bekannte Studio-HTTP-403-Meldungen zu Standard-Animationen/Sounds). Beobachtet: 4 Tuerme gebaut, Perfects und Combo (bis x6) zaehlen, Windleiste laedt, Bots werfen und nutzen Gust (Kip), Ranglisten-Attribute und Platz im HUD stimmen, Ergebnis wird gesendet und XP gutgeschrieben (61 XP = 20 + 19 Hoehe + 12 Perfects + 10 Platz 4), Profil-Anzeige und Farbwahl in der Lobby sichtbar, XP-Formel geprueft (Level 1->2 bei 140 XP, 2->3 bei 180, max 30). Screenshot des HUD (Bau und Lobby) gemacht. Nicht geprueft: Level-up-Anzeige, Cloud-Line-Sieg, Einsturz-Look, Gust gegen den Menschen, Foundation Lock (Tuerme blieben unter 20 Studs, Lock greift erst ab 14 unter der Spitze und wurde nicht ausgeloest), 3D-Optik (Screenshot zeigt im Play-Modus keine 3D-Szene). Tempo-Eindruck: Bots erreichen in 120 s nur ca. 10 bis 17 Studs, Cloud Line 60 ist so kaum erreichbar, V1 (40 bis 60 %) wird vermutlich verfehlt: Werte ziehen (Ziel senken oder Kran-Tempo/Pause) nach V1.

## Offen / fuer zweiten Lauf
- Paket B komplett: Ereignisse Quake/Thunder/Calm, Spezialbloecke, Daily Race + Rangliste (OrderedDataStore), Moduswahl, Einladungs-Knopf, "Again?", Server-Krone, mehr Freischaltungen, Erfolge.
- Neue Sounds nicht erzeugt (nur Hooks); Upload der Sounds durch Harun offen.
- 3D-Optik nur ueber Daten geprueft: der Studio-Screenshot zeigt im Play-Modus nur die Oberflaeche, nicht die 3D-Szene. Bitte Harun/spieltester Kamera, Staub, Ringe, Konfetti, Podest-Ansicht, Lesbarkeit der Turm-Namen visuell pruefen.
- Podest ist eine Oberflaechen-Ansicht (kein 3D-Podest). Zuschauerkamera ist nur Overview (kein Wechsel zwischen Tuermen).
- Mehrspieler (2 bis 8 Menschen) und Handy-Touch nicht getestet; V4 (FPS mit 8 Tuermen) und V12 (Beitritt mitten in der Runde) offen. Bot-Aufstockung auf mehr als 3 Bots ist nicht vorgesehen (nur Kip, Nubo, Rakel).
- Perfekt-Toleranz 0,6 bei Kran-Tempo 1,5 ist vermutlich streng: V5/V6 messen.

## Nachtrag rechte Hand (2026-12-15)
- `Config.Rennen.Ziel` (Cloud Line) vorläufig 60 → 22, weil Türme im Entwicklertest in 120 s nur 10–17 Studs erreichten. Build `D:\Firma\roblox-builds\up-together-v1.0-a2.rbxlx`. Endwert kalibriert der spieltester (V1).
