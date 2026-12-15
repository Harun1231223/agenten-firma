# Up Together / Sky Race: so startest du den Prototyp (Roblox Studio + Rojo)

## v1.2 (aktuell, 2026-12-15)
Build: `D:\Firma\roblox-builds\up-together-v1.2.rbxlx`. **Studio zeigt noch v1.1 und fragt beim Schliessen nach Speichern: dort "Don't Save" klicken**, dann die v1.2-Datei per Doppelklick oeffnen, **Home > Play**. Neu bauen: `cd spiel` dann `rojo build default.project.json -o D:\Firma\roblox-builds\up-together-v1.2.rbxlx`. Details: AENDERUNGEN-v1.2.md. v1.2 ist noch nie gelaufen (siehe dort), bitte Konsole (View > Output) beobachten und Fehler mit Text melden.
Neu gegenueber v1.1:
- **Emotes:** Tasten **1 bis 6** oder Knopf EMOTE (links unten): GG!, Wow!, Oops!, Nice one!, Catch me!, Whoosh!. Banner 2 s ueber dem Kran, 3 s Pause.
- **Mega Gust:** bei 1:40 Restzeit (100 s) Warnung, dann trifft eine Boee ALLE Tuerme. **F** im letzten Moment (Brace). Normale Gusts pausieren kurz davor.
- **Rival:** wer dich mit Gust/Curveball anvisiert, steht im Chip "Revenge: Name"; erster Gust auf ihn gibt +15 Wind.
- **Ergebnis:** Round Awards (z. B. Wind Magnet), Knoepfe "Rematch (same blocks)" / "New blocks" (Mehrheit startet nach 2 s), Serie "Series: You 2 - Kip (bot) 1", Krone ab 2 Siegen. Ticker-Zeile ueber dem Hoehenbalken zeigt Highlights.
- **Bots staerker** (Kip, Nubo, Rakel), HUD-Korrekturen (Leader-Chip, Warnring, Wind-Pfeil, Balken-Labels).
- **Invite friends**-Knopf (nur wenn Roblox das erlaubt) und "Friend"-Tag ueber Freunde-Tuermen.
- Ausgeschaltet vorbereitet (Config-Schalter, nichts passiert): `Config.Boards.Aktiv`, `Config.Party.Aktiv`, `Config.Shop.Aktiv`.
- Test-Haken (vor Veroeffentlichung entfernen): `Config.TestHaken` und `Rennen.test` (Zugriff im Play ueber `shared.SkyRaceTest`; `require` aus der Konsole liefert eine zweite Instanz und funktioniert nicht).

---
(Aeltere Anleitung, v1.1 und davor, unveraendert:)


Stand 2026-12-15 (**v1.1**, siehe unten; frueher v1.0-a). Aeltere Builds: `D:\Firma\roblox-builds\up-together-v1.0-a.rbxlx` (Doppelklick, Studio oeffnet, dann **Play** druecken; Rojo nicht noetig). Aeltere Builds (v0.5, v0.6) liegen daneben. Nichts davon veroeffentlicht etwas.

## 0. Schnellstart v1.1 (Sky Race)
Stand 2026-12-15, **v1.1** (siehe AENDERUNGEN-v1.1.md). Build: `D:\Firma\roblox-builds\up-together-v1.1.rbxlx` (Doppelklick, dann **Home > Play**; Rojo nicht noetig). Neu bauen: `cd spiel` dann `rojo build default.project.json -o D:\Firma\roblox-builds\up-together-v1.1.rbxlx`.
1. Play: nach 8 s Lobby startet ein Rennen, du gegen Kip, Nubo, Rakel (Bots). Ziel: Cloud Line bei **30 Studs** (ruhende Bloecke) oder nach 120 s der hoechste Turm.
2. Steuerung: **Klick / E / Leertaste / Tippen** Drop, **X** Swap (naechsten gegen uebernaechsten Block tauschen, 10 s Cooldown), bei voller Windleiste **Q** Gust, **R** Anchor, **C** Curveball (Wedge/Heavy fuer den Gegner), bei einer Gust-Warnung am eigenen Turm **F** Brace (in den letzten 0,6 s; Mitte = Reflektion), **Tab** Overview.
3. Checkpoints (Banner bei 10 und 20 Studs): wer zuerst ruhend ankommt, bekommt +25 Windleiste.
4. Konsole (View > Output): Zeilen `[Messung] ...` (Hoehe nach 30/60/90/120 s je Turm) und `[Brace] ...` am Rundenende.
5. Koop-Modus und Mehrspieler wie bei v1.0-a (siehe unten). Neue Geraeusche: WAV in `sounds/` (Upload durch Harun noetig, sonst still).

## 0b. Schnellstart v1.0-a (zur Erinnerung, Sky Race Grundlagen)
1. Build oeffnen, oben **Home > Play** (ein Spieler). Nach 8 s Lobby startet ein Rennen: du gegen 3 Bots (Kip orange, Nubo blau, Rakel violett, alle mit "(bot)").
2. Steuerung: **Klick / E / Leertaste / Tippen** = Block fallen lassen. **Q** = Gust (Standardziel: Fuehrender, Chips ueber der Windleiste waehlen anderes Ziel), **R** = Anchor (oberste 4 Bloecke 6 s verleimt), **Tab** = Overview-Kamera.
3. Ziel: zuerst die **Cloud Line** (60 Studs, ruhende Bloecke) oder nach 120 s der hoechste stabile Turm. Perfekte Landungen (Versatz unter 0,6, kaum Neigung) laden die Windleiste.
4. Ergebnis zeigt Podest, XP-Balken, Level, Rekorde. In der Lobby (links) siehst du Level, Titel, Rekorde und die Farbwahl (Farben schalten mit Level frei).
5. **Koop-Modus (Storm Tower)** wie v0.6: in `spiel/src/ReplicatedStorage/Config.lua` `Config.Modus = "koop"` setzen (Rojo synct, oder Build neu bauen). Im Koop-Modus gibt es kein XP.
6. Mehrere Spieler: Test > Players auf 2 bis 8 stellen > Start. Mehr als 8 schauen zu.
7. Speichern (XP/Level/Rekorde): braucht in Game Settings > Security "Enable Studio Access to API Services". Ohne laeuft alles im Speicher, mit Warnung "[Profil] DataStore nicht verfuegbar" im Output.
8. Bau neu erzeugen: `cd spiel` dann `rojo build default.project.json -o D:\Firma\roblox-builds\up-together-v1.0-a.rbxlx`.
Der Rest dieser Datei beschreibt den Rojo-Live-Weg und stammt aus v0.6 (Koop-Texte gelten nur fuer `Config.Modus = "koop"`).

## 1. Rojo-Server starten
1. Terminal (Git Bash oder PowerShell) öffnen.
2. `cd D:\Firma\agenten-firma\bereiche\spiele\roblox-test\spiel`
3. `rojo serve` (falls "nicht gefunden": `~/.rokit/bin/rojo serve`)
4. Es erscheint "Listening on port 34872". Fenster offen lassen.

## 2. In Studio verbinden
1. Roblox Studio öffnen, Vorlage **Baseplate** (oder leere Szene) wählen. Die Standard-Baseplate und den Spawn löscht das Spiel beim Start selbst.
2. Oben Reiter **Plugins > Rojo > Connect** (Port 34872). Auf **Connect** klicken, dann wird der Code in die Szene gesynct. Die Karte selbst entsteht erst beim Spielstart (alles per Code), im Editor siehst du sie noch nicht.
3. Optional: Datei > "Speichern unter" auf deinem PC, damit die Szene nicht verloren geht. Nicht veröffentlichen.

Ist das Rojo-Plugin da? In Studio muss oben im Reiter **Plugins** ein Rojo-Eintrag mit Knopf stehen. Fehlt er: Plugins > Plugins verwalten, oder Rojo-Plugin neu installieren (`rojo plugin install`).

## 3. DataStore in Studio erlauben (für Besuchstage und Denkmal)
Ohne das läuft das Spiel trotzdem, speichert aber nichts (Ausgabe-Fenster zeigt eine Warnung "[Daten] DataStore nicht verfügbar ...").
1. Home > **Game Settings** (Spieleinstellungen) > **Security**.
2. **Enable Studio Access to API Services** einschalten. Der Schalter geht meist nur für einen bei Roblox gespeicherten Place (Datei > Save to Roblox, ist erst privat, nichts wird öffentlich; erst nach deiner Entscheidung). Willst du das noch nicht, überspringe den Schritt, das Spiel läuft auch ohne Speicherung.
3. Ohne Speicherung kannst du die Gratis-Farbe trotzdem sehen: in `spiel/src/ReplicatedStorage/Config.lua` `Config.DebugZweiterTag = true` setzen (Rojo synct es sofort), nach dem Test wieder auf `false`.

## 4. Mit 2–3 Testspielern spielen
1. Reiter **Test**. Bei "Clients and Servers" die Zahl bei **Players** auf 2 (oder 3) stellen.
2. **Start** klicken. Studio öffnet Server plus 2–3 Client-Fenster. Alle gleichzeitig auf den Bildschirm legen (jeder Client ist ein Spieler).
3. Alternative zum Schnelltest: nur **Play** (ein Spieler). Nach 10 Sekunden starten 2 Bot-Kräne automatisch.

## 5. Was du ausprobieren sollst
- **Kran:** Dein Wagen fährt oben hin und her (Name "Du", weißer Zielstrahl nach unten). **Klick, Taste E, Tippen** oder der grüne Knopf lässt den Block fallen. Pause 1,2 s (Balken im Knopf), Kran deutlich schneller.
- **Block-Gefühl:** Fallen die Blöcke ruhig? Wackelt der Turm glaubwürdig? Kein Zittern, kein Wegschießen?
- **Wind:** Nach 35 s Windstoß (2 s Warnung, weißer Pfeil zeigt die Richtung), nach 75 s der Sturm. Rundenlänge ca. 90 bis 100 s. Ist er zu leicht oder zu hart? Seit v0.4 Stellschrauben: `Config.Runde.WindStaerke` (125, 150) und `Config.Wind` (Böen, Höhengewichtung, Tempo-Deckel), siehe AENDERUNGEN-v0.4.md. Alle Spielertexte sind jetzt Englisch.
- **Höhenlinie** (roter Rahmen, Ziel 26, bis zu 70 Blöcke): erreichbar, aber nicht trivial?
- **Rundenende:** Einsturz (6 Turm-Blöcke fallen von der Plattform; Fehlwürfe zählen nicht) oder Sturm überstanden, dann neue Runde nach ca. 12 s (7 s Pause plus 5 s Countdown; nach der ersten Runde kein Warten auf Mitspieler mehr).
- **Tagesturm:** Block-Reihenfolge ("Nächster Block") ist an einem Tag in jeder Runde gleich.
- **Denkmal** (rechts von der Plattform, bei x = 45): zeigt beim ersten Mal "Noch kein Turm von gestern". Mit aktivem DataStore erscheint es am nächsten UTC-Tag. Früher testbar: `Daten.meldeBester` wird nach jeder Runde aufgerufen (Ausgabe-Fenster prüfen).
- **Emotes** (links unten), **Farbwahl** (Mitte unten): am 2. Besuchstag erscheint "Gold" (vorher ausgegraut mit "ab Tag 2").
- **Leistung:** Läuft Studio flüssig (Bilder pro Sekunde, RAM unter 6 GB)? Notiere es.

## 6. Spaß bewerten (1–5)
Nach 3–4 Runden aus dem Bauch:
1 = langweilig/ärgerlich, 2 = geht so, 3 = nett für 1–2 Runden, 4 = "noch eine Runde", 5 = ich will es anderen zeigen.
Sag mir: Zahl, was zuerst Spaß machte, was nervte, wo du nicht wusstest, was zu tun ist (Verständnis!). Mit 2–3 Spielern bewerten, nicht nur mit Bots.

## Hinweise
- Verbindung weg? In Studio "Disconnect/Connect" neu, `rojo serve` laufen lassen.
- Eine .rbxl zum Öffnen ohne Rojo: zuerst den Ordner anlegen (`mkdir ..\build`, Rojo legt ihn nicht an), dann `rojo build default.project.json -o ..\build\GemeinsamHoch.rbxl` (Ordner `build/` ist nicht im Git).
- Ausgabe-Fenster in Studio (View > Output) zeigt Warnungen. Fehler bitte mit Text kopieren.
- Geräusche: 12 selbst erzeugte WAV liegen in `sounds/` (Lizenz dort), sind aber noch NICHT hochgeladen. Bis Harun sie bei Roblox hochlädt und die IDs in `Config.Sounds` einträgt, bleibt das Spiel still. Der Knopf "Sound: on/off" neben dem Wurfknopf schaltet später alles aus.
- HUD v0.6: "Next block" steht in der Mittelleiste, "Daily tower" unten mittig, oben links ist der Chat frei. Bitte bei kleinem Fenster prüfen.
