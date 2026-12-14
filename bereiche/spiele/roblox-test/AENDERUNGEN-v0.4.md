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

# v0.5 – Stoß 1 stabilisiert, "Lost"-Zähler korrigiert (nach PRUEFBERICHT-v0.4)

Nicht im Spiel getestet (kein Playtest durch den Entwickler).

## Ursachen
- **Tempo-Deckel:** Er galt pro Block nur für den eigenen Wind-Impuls (Dot mit Windrichtung). Blöcke über 10 entstanden durch Stöße, Kippen und Ketteneffekte (ein rutschender oberer Block schiebt andere), nicht durch den Wind selbst. Jetzt zählt die waagerechte Gesamtgeschwindigkeit, und der Deckel ist niedriger.
- **Streuung:** Höhengewichtung relativ zur Turmhöhe (rel^1.5). Bei hohem Turm liegt ein ganzer Block-Stapel über der Rutschschwelle, bei niedrigem (Höhe 7,8, MinBezug 6) fast keiner, bei Spitze 125 und Puls/Hüllkurve oft unter der Haftgrenze 95–100. Daher: niedrig wirkungslos, hoch Einsturz.
- **Zähler (M1):** `imTurm` wurde schon nach einer einzigen Messung mit Tempo < 5 gesetzt. Fehlwürfe, die kurz am Plattformrand wippten (auch Blöcke im Landeanflug mit langsamer Phase, Grenze ±11 statt Plattform ±9), galten als "Turm" und zählten beim Abrutschen. Das passierte schon vor dem Wind (R5: 7 von 8).

## Änderungen
1. **Wind absolut statt relativ** (`Runde.windAnwenden`): Faktor = 0.1 + 0.9 * (1 − Abstand zur Spitze / Band). Nur die obersten Band-Studs spüren Wind, unabhängig von der Turmhöhe. Neu `Config.Wind.Band = {7, 10}`; `MinBezugHoehe` entfällt, `HoehenExponent` 1.
2. **Werte:** WindStaerke {145, 160} (v0.4: 125/150), TempoMax {7, 14} (v0.4: 10/16, jetzt auf waagerechte Gesamtgeschwindigkeit).
3. **Zähler:** Ein Block zählt als Turm erst, wenn er ≥ `Runde.TurmRuhe` = 2 s mit Tempo < 1,5 innerhalb `Runde.TurmRand` = 9,5 (Plattform ±9) ruht. Nur dann zählt sein Sturz in "Lost". Die Höhenmessung ist unverändert.
4. **HUD:** "Fallen" → "Lost 0/8". Datum in der Ecke englisch ("Dec 14, 2026", nur Anzeige; der Schlüssel bleibt ISO für Denkmal/DataStore).

## Rechnung (nicht gemessen)
Stoß 1: Spitzenblock Faktor ca. 0.8–0.9, zweiter Block (ca. 3 Studs tiefer) ca. 0.55 → bei 145 × Gust 0.85–1.15 × Hüllkurve × Puls nur in den Böenspitzen über der Haftgrenze 95–100: oberster Block rutscht, der zweite selten. Wird der oberste gelöst, ist der nächste die neue Spitze und kommt in den folgenden Böen dran. Erwartung: 0–3 Blöcke, Dauer über mehrere Böen, Tempo ≤ ca. 8. Sturm: Band 10, 160: oberste 2–3 Blöcke je Böe, mehrere Böen → Verluste wahrscheinlich, Einsturz (8) nur bei schmalem Turm.

## Messpunkte für den pruefer (je ≥ 4 Runden)
- Stoß 1 bei Höhe ca. 8, ca. 12 und über 17: Lost 0–3, sichtbares Rutschen, max. waagerechtes Blocktempo ≤ ca. 8, kein Einsturz im Stoß 1.
- "Lost" vor dem ersten Wind bleibt 0 (auch mit Fehlwürfen/Bots).
- Sturm: Anteil überstanden (v0.4: 2 von 2), Verluste über mehrere Böen.
- Regler: Stoß 1 zu schwach → WindStaerke[1] 155 oder Band[1] 9; zu stark → Band[1] 5 oder TempoMax[1] 6. Sturm zu mild → WindStaerke[2] 175; zu hart → 145 oder Band[2] 8. Zähler zu streng → TurmRuhe 1,5.
