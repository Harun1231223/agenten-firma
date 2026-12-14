# v0.4 – Wind-Modell und Englisch (nach PRUEFBERICHT-v0.3)

Nichts davon wurde im Spiel getestet (kein Playtest durch den Entwickler). Werte: `spiel/src/ReplicatedStorage/Config.lua` (`Config.Wind`, `Config.Runde.WindStaerke`, `Config.Block`). Code: `Runde.lua` (`windAnwenden`, Windablauf).

## Teil 1 – Wind (M2)
**Problem:** Gleichmäßige Beschleunigung auf alle Blöcke = harte Schwelle (Haftgrenze bei Reibung 0.9 wirksam ca. 95–100).

**Neu (drei Mechanismen, zusammen):**
1. **Höhengewichtung:** Faktor = 0.1 + 0.9 * rel^1.5, rel = Blockhöhe / aktuelle Turmhöhe (mind. 6). Oberste Blöcke 1.0, Mitte (rel 0.5) ca. 0.41, Fuß 0.1.
2. **Böen statt Dauerwind:** in den 5 s Windzeit 4 Pulse (Periode 1.25 s, 40 % an, Sinusform), Hüllkurve 0.5–1.0. In den Pausen kommen Blöcke zur Ruhe, Haftreibung greift wieder.
3. **Tempo-Deckel:** Blöcke werden in Windrichtung nur bis 10 (Stoß 1) bzw. 16 (Sturm) Studs/s beschleunigt. Keine Katapult-Würfe, Einsturz ist ein Rutschen/Kippen.

**Werte:** WindStaerke {125, 150} (v0.3: {100, 190}); Wind.UntenFaktor 0.1, HoehenExponent 1.5, MinBezugHoehe 6, PulsPeriode 1.25, PulsAnteil 0.4, TempoMax {10, 16}; Block.Reibung 0.9 (unverändert, jetzt in Config).

**Plausibilität (Rechnung, nicht gemessen):** Haftgrenze ca. 95–100. Stoß 1: Spitze 125 × Gust 0.85–1.15 × Puls × Faktor. Wirksam nur bei Faktor über ca. 0.76, also rel über ca. 0.8: das oberste Fünftel des Turms rutscht, der Rest bleibt. Sturm: Spitze 150, Faktor über ca. 0.65 (rel über ca. 0.72): oberes Viertel bis Drittel rutscht, wenige Blöcke fallen von der Plattform (±9), Einsturz bei 8 Abgefallenen. Ein niedriger, breiter Turm hat wenige Blöcke im obersten Bereich und übersteht den Sturm eher; ein hoher schmaler verliert mehr. Der Einsturz-Text nennt den Grund (oberste Blöcke zuerst, unten breit bauen).

**Messpunkte für den pruefer (je ≥ 4 Runden, Logger wie in v0.3):**
- Stoß 1 bei Turm 12 Blöcke / Höhe 7–10: sichtbares Rutschen der obersten 1–3 Blöcke? Abgefallen 0–3? Turm nicht halbiert? Max. Blockgeschwindigkeit ≤ ca. 10.
- Sturm bei Turm ≥ 20 Blöcke: Anteil Runden mit Ergebnis "sturm" (Ziel: mindestens 1 von 4; gut gebauter, breiter Turm öfter als schmaler).
- Verlustzeitraum: Fallen die Blöcke über mehrere Pulse (nicht alle in 2 s)?
- Zu schwach (Stoß 1 ohne Bewegung): WindStaerke[1] auf 135 oder HoehenExponent 1.2. Zu stark (Sturm immer Einsturz): WindStaerke[2] auf 135 oder TempoMax[2] auf 12. Regler in Reihenfolge: WindStaerke, TempoMax, HoehenExponent, Block.Reibung.
- Konsole ohne neue Fehler (neue Config-Tabellen Block/Wind müssen gelesen werden).

## Teil 2 – Englisch (alle Spielertexte)
Code-Bezeichner, Kommentare, Konsolen-Logs bleiben deutsch. Analytics-Events/Funnel-Namen (Einstieg, RundeBeendet, ...) unverändert (Daten-Kontinuität, nur intern sichtbar).

| Bereich | Deutsch | Englisch |
|---|---|---|
| Titel (Config) | Gemeinsam hoch | Up Together |
| Formen | Würfel / Balken / Platte | Cube / Beam / Slab |
| Emote | Daumen hoch! | Thumbs up! |
| Katalog | Koralle / Sonne / Himmel / Mint / Gold | Coral / Sun / Sky / Mint / Gold |
| Farbknopf gesperrt | ab Tag N | Day N |
| Hinweis | Klick, Tippen oder Taste E lässt deinen Block fallen. Zielt auf die Plattform. Gemeinsam halten wir den Turm bis nach dem Sturm. | Click, tap or press E to drop your block. Aim at the platform. Together we keep the tower standing through the storm. |
| Wurf-Knopf | Block fallen lassen | Drop block |
| Warten | Warte auf Mitspieler ... | Waiting for players ... |
| Warten 2 | Ohne Mitspieler starten in %d s mit 2 Bot-Kränen | Starting in %d s with 2 bot cranes if nobody joins |
| Warten 3 | Der Server wartet auf den ersten Spieler | The server is waiting for the first player |
| Countdown | Runde startet in %d / Bereit machen! | Round starts in %d / Get ready! |
| Wind | STURM! Festhalten! / Windstoß! | STORM! Hold on! / Wind gust! |
| Wind-Vorschau | Der Sturm kommt in %d s / Nächster Windstoß in %d s | The storm is coming in %d s / Next gust in %d s |
| Banner | STURM in %d s / WINDSTOSS in %d s / STURM! / WINDSTOSS! | STORM in %d s / GUST in %d s / STORM! / GUST! |
| Mitten in Runde | Halt durch! | Hang in there! |
| HUD | Höhe / Ziel, Blöcke, Abgefallen | Height / Goal, Blocks, Fallen |
| Ende | Sturm überstanden! / Eingestürzt! / Runde beendet | Storm survived! / Tower fell! / Round over |
| Ende 2 | Höchste Höhe %.0f    Nächste Runde gleich ... | Highest point %.0f    Next round soon ... |
| Zuschauer | (Zuschauer) | (Spectating) |
| Ecke | Tagesturm / Nächster Block | Daily tower / Next block |
| Meldung Erfolg | Sturm überstanden und das Ziel erreicht. Stark! / ... knapp verfehlt. | Storm survived and goal reached. Great job! / Storm survived! We just missed the goal. |
| Meldung Einsturz | Der Turm ist eingestürzt. Gleich geht es neu los. | The tower fell. The wind took the top blocks first. Build wide at the bottom and stack neatly! New round soon. |
| Meldung voll | Alle 8 Kräne sind besetzt. Du schaust zu. | All 8 cranes are taken. You are watching. |
| Meldung Farbe | Neue Blockfarbe freigeschaltet: X! Danke fürs Wiederkommen. | New block color unlocked: X! Thanks for coming back. |
| Meldung Kran frei | Ein Kran ist frei, du spielst jetzt mit. | A crane is free, you are playing now. |
| Kran-Name | Bot-Kran / Du | Bot Crane / You |
| Denkmal | Bester Turm von gestern / Höhe / Noch kein Turm von gestern. Baut heute den ersten! | Best tower of yesterday / Height / No tower from yesterday yet. Build the first one today! |
| Zielschild | ZIEL | GOAL |
| Emotes | Wow! / Oops! | unverändert (schon englisch) |
