# Aenderungen v1.1 "Sky Race" (2026-12-15, game-entwickler)

Grundlage: KONZEPT-v1.1.md. Build: `D:\Firma\roblox-builds\up-together-v1.1.rbxlx` (aeltere Builds bleiben). Texte im Spiel Englisch.

## Gebaut / nicht gebaut
| Nr. | Stand | Kurz |
|---|---|---|
| M1 Balance + Messung | gebaut | Config: Ziel 30, KranSpeed 1.3, PerfektVersatz 0.8, RuheZeit 1.0, Bots Kip 2.4/1.5, Nubo 0.9/2.4, Rakel 1.2/1.8. `Analytics.messung` loggt je Runde und Turm `[Messung] Runde N <Name>: h30 h60 h90 h120 ziel perfects spitze` am Rundenende. Werte, die wegen frueherem Rundenende fehlen (oder bei exakt 120 s), sind mit `*` markiert und = Endhoehe |
| M2 Checkpoints | gebaut | Goldene Banner bei Ziel/3 und 2*Ziel/3 (10 und 20 Studs) auf jedem Turm, Label "CHECKPOINT 10"; der erste Turm, dessen ruhende Hoehe den Wert erreicht, bekommt genau einmal +25 Leiste (ohne Aufholfaktor), alle Banner zeigen "First: <Name>" in dessen Farbe; Toast, Ringwelle, Marken am Hoehenbalken; Info-Attribute `Checkpoint1/2` |
| M3 Hold/Swap | gebaut | Taste **X** / Knopf SWAP: naechster und uebernaechster Block tauschen nur fuer den eigenen Turm (`T.ueber`), 10 s Cooldown mit Hinweis "Swap is ready in N s", Knopf zeigt Restzeit. Gemeinsame Seed-Folge bleibt unveraendert. Waehrend Rebuild-Cubes abgelehnt |
| M4 Brace | gebaut | Taste **F** / Knopf BRACE (nur waehrend der 3-s-Vorwarnung am eigenen Turm). Fenster = letzte 0,6 s vor Windbeginn, Perfekt = mittlere 0,3 s. Zu frueh: "Too early!" + 1 s Sperre, kein Cooldown. Halb: Wirkung x0,5. Perfekt: Boee wirkt 0 und trifft den Sender als Reflektion x0,5 (3 s Warnung, "Reflected!" fuer den Sender; Reflektionen koennen nicht erneut reflektiert werden, Perfekt dort = x0,25). Cooldown 20 s. Touch: Fenster x1,5 (Client meldet Touch-Flag). Zeit serverseitig geprueft (Client-Zeit hoechstens 0,3 s zurueck). Bots: Brace-Quote Kip 20 %, Nubo 40 %, Rakel 50 %, davon 25 % perfekt; Log `[Brace] Runde N: Bots wehrten x von y Boeen ab` |
| M5 Curveball | gebaut | Taste **C** / Knopf CURVE als dritte Wahl bei voller Leiste (Zielchips wie Gust, Standard Fuehrender), Leiste 100 verbraucht. 3 s Warnung ("CURVEBALL from <Name> in N: Wedge next"), danach wird der naechste noch nicht geworfene Block Wedge (keil) oder Heavy (schwer, Dichte 1.6), abwechselnd je Sender (fest, kein Zufall). Anzeige in der "Next"-Zeile "(from <Name>)". Ein Curveball je Turm gleichzeitig (bis der Block geworfen ist), danach 6 s Immunitaet (ab Anwendung). Swap schiebt den Curveball-Block um einen Platz nach hinten (er verschwindet nicht). Bots nutzen Curveball mit Anteil (Kip 25 %, Nubo 20 %, Rakel 40 %) statt Gust |
| M6 HUD/Konsole | gebaut, teilweise geprueft | 5 Knoepfe in einer Reihe (662 breit, mittig), Brace mittig unter dem Warnring, Hinweistext verschwindet waehrend Brace. Layout rechnerisch fuer 1366x768 (Skala 1,2 -> 1138x640), 1920x1080 (1600x900) und 844x390 quer (Skala 0,65 -> 1298x600) ohne Ueberlappung; keine Bildschirmpruefung (Screenshot zeigt im Play-Modus nur die Oberflaeche nicht zuverlaessig). Keine Fehler/Warnungen aus Spielcode in Server- und Client-Konsole (2 Runden) |
| C1 Quake + Calm | nicht gebaut | |
| C2 "Again?" | nicht gebaut | |
| C3 Overtime | nicht gebaut | |
| C4 Quick Reactions | nicht gebaut | |
| C5 Sound-Satz | gebaut | 7 neue WAV (combo_ping, gust_warnung, brace, reflect, curveball, checkpoint, swap) via `sounds/erzeuge_sounds.py`, Lizenz in `sounds/LIZENZ.md`. Hooks in `Config.Sounds` (alle leer) und im Client gesetzt (`ton(...)`). Upload durch Harun offen |

## Abweichungen
- **Tasten:** Konzept nannte Q fuer Hold/Swap, Q ist aber Gust (von Harun gelobt). Belegung: Q Gust, R Anchor, C Curveball, X Swap, F Brace, Tab Overview, E/Leertaste/Klick Drop.
- Brace-Perfektfenster = Mitte des 0,6-s-Fensters (0,15 bis 0,45 s vor Windbeginn).
- Curveball-Block wird 3 s nach dem Senden angewendet (Block, der dann als naechster kommt), nicht schon in der Warnzeit.
- Test-Haken `Rennen.test` (am Ende von `Rennen.lua`: `zustand()`, `gust(von,ziel)`, `curve(von,ziel)`, `leiste(slot,wert)`) per `require(ServerScriptService.Module.Rennen).test` in execute_luau. Wirkungslos im normalen Spiel.

## Wichtige Werte
Config.Rennen: Zeit 120, Ziel 30, Checkpoints 1/3 + 2/3, KranSpeed 1.3 (Final Rush x1.25), PerfektVersatz 0.8, RuheZeit 1.0. Config.Meter (neu): CheckpointLeiste 25, TauschCooldown 10, BraceFenster 0.6, BracePerfekt 0.3, BraceFaktor 0.5, BraceReflekt 0.5, BraceCooldown 20, BraceSperre 1, BraceTouch 1.5, CurveWarnung 3, CurveImmun 6. Config.Formen: keil (Wedge 4x3x4), schwer (Heavy 4x3x4, Dichte 1.6).

## Eigener Kurztest (Studio MCP, Play, 1 Mensch per Skript + 3 Bots, 2 Runden)
- Konsole sauber (nur bekannte Studio-HTTP-403 und "User is moderated" fuer Roblox-Standardsounds).
- Messung (T1): je Runde 4 Werte je Turm im Log. Skript-Spieler (Drop bei |Versatz| < 0,35, kein Zielen) erreichte Ziel 30 nach 119,5 s (Runde 1) und 62,1 s (Runde 2). Bots in 120 s: Nubo 6-12, Kip 11-17, Rakel 16-24 Studs, erreichten die Linie nie (T3 "gar nicht" erfuellt). Bots sind damit eher zu langsam, Konzept wollte Rakel nahe 100-115 s an der Linie: spieltester soll Bot-Pausen/Fenster kalibrieren.
- Checkpoints (T4-T6): Toast "<Name> is first at checkpoint 1/2 (+25 wind)" je genau einmal je Runde, Skript-Mensch war erster.
- Swap (T7): Vorschau `platte:90,platte:0,...` -> `platte:0,platte:90,...`; zweiter Tausch nach 0,5 s: "Swap is ready in 9 s".
- Brace (T9/T11): zu frueh (2,67 s vor Wind): "Too early!"; bei 0,30 s: Perfekt, "Perfect brace! Gust reflected at Kip (bot)", Reflektion als neue Boee auf Kip. T10 (Halb-Auslenkung messen), T12, T13 (10-Boeen-Stichprobe der Bots: nur 1 Boee je Runde beobachtet, 0 von 1 / 1 von 1) nicht ausgemessen.
- Curveball (T14): Warnung "Curveball from Rakel (bot)" 3 s, danach Vorschau `keil:0,...`, nach dem Wurf wieder normal. T15 (zweiter Curveball innerhalb 6 s), T16 (Swap tauscht Curveball weg), T17 (Leiste -100) per Code-Lesung plausibel, nicht im Lauf geprueft.
- Nicht geprueft: Touch, HUD-Optik per Screenshot, Wedge-/Heavy-Physik im Stapeln (Optik), Mehrspieler.

## Offen / Probleme
- **Studio zeigt noch den ersten v1.1-Build**, nicht den letzten auf der Platte: `close_place` scheiterte an Studios Speichern-Dialog (`save_place` ist gesperrt, Studio-Prozess beenden wurde vom Auto-Modus verweigert). Unterschied: nur der Test-Haken am Ende von `Rennen.lua`, plus neue WAV-Dateien (nicht im Build). Zum Neuladen: Studio-Dialog mit "Don't Save" schliessen, dann `up-together-v1.1.rbxlx` oeffnen. Studio steht im Edit-Modus.
- C1 bis C4 nicht gebaut (Zeit und Risiko ohne Neuladen-Moeglichkeit zum Testen).
- Bots eher zu langsam und zu schwach gegen den Skript-Menschen (siehe oben), Kalibrierung fehlt. Mensch-gegen-Bot-Balance mit echtem Menschen offen.
- Curveball-Wedge ohne Tests mit Perfect-Bewertung (Hitbox-Annaeherung als Quader).
- Eingabe weiter ueber UserInputService (Best Practice empfiehlt Input Action System): bewusst nicht umgestellt, Umbau waere ein eigenes Paket.

## Hinweise fuer den pruefer
1. Studio erst neu laden (siehe oben), dann T1-T24. C1-C4 (T20-T23) entfallen, T24 teilweise (Hooks + WAV da).
2. Test-Haken nutzen: Brace-Halbtreffer messen (`gust(2,3)` auf einen Spieler, Brace per Client in 0,05-0,14 s bzw. 0,45-0,6 s vor Windbeginn), Curveball-Doppelsendung (`curve` zweimal), Leiste setzen (`leiste(slot,100)`).
3. Test-Skript des Entwicklers: Client sendet `remotes.Wurf:FireServer(GetServerTimeNow())` wenn Kran |s| < 0,35 (1,25 s Abstand).
4. Pruefe visuell: Checkpoint-Banner, Warnring + Brace-Knopf, Wedge/Heavy, Knopfreihe bei 1366x768 und Handy-quer.
