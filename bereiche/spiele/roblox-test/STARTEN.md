# Gemeinsam hoch: so startest du den Prototyp (Roblox Studio + Rojo)

Stand 2026-12-14. Der Code liegt in `spiel/`. Du brauchst Roblox Studio und das Rojo-Plugin (beides ist bei dir installiert). Nichts davon veröffentlicht etwas.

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
3. Alternative zum Schnelltest: nur **Play** (ein Spieler). Nach 20 Sekunden starten 2 Bot-Kräne automatisch.

## 5. Was du ausprobieren sollst
- **Kran:** Dein Wagen fährt oben hin und her (Name "Du", weißer Zielstrahl nach unten). **Klick, Taste E, Tippen** oder der grüne Knopf lässt den Block fallen. Pause 3 s (Balken im Knopf).
- **Block-Gefühl:** Fallen die Blöcke ruhig? Wackelt der Turm glaubwürdig? Kein Zittern, kein Wegschießen?
- **Wind:** Nach 60 s Windstoß (3 s Warnung, weißer Pfeil zeigt die Richtung), nach 120 s der Sturm. Ist er zu leicht oder zu hart? Seit v0.4 Stellschrauben: `Config.Runde.WindStaerke` (125, 150) und `Config.Wind` (Böen, Höhengewichtung, Tempo-Deckel), siehe AENDERUNGEN-v0.4.md. Alle Spielertexte sind jetzt Englisch.
- **Höhenlinie** (roter Rahmen, Ziel 20): erreichbar, aber nicht trivial?
- **Rundenende:** Einsturz (6 Turm-Blöcke fallen von der Plattform; Fehlwürfe zählen nicht) oder Sturm überstanden, dann neue Runde nach ca. 20 s (12 s Pause plus 8 s Countdown; nach der ersten Runde kein Warten auf Mitspieler mehr).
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
- Geräusche sind nicht eingebaut (keine fremden Assets); es gibt Platzhalter in `Config.Sounds`.
