# v0.2 – Änderungen (nach PRUEFBERICHT-v0.1)

Nichts davon wurde im Spiel getestet (kein Playtest durch den Entwickler). Alle Werte stehen in `spiel/src/ReplicatedStorage/Config.lua` (Config.Runde).

| Mangel | Änderung | Datei | Neue Werte |
|---|---|---|---|
| M1 Einsturz | Nur Blöcke zählen, die vorher ruhend im Turm lagen (Flag `imTurm` in `messen()`) und dann unter die Fallgrenze fallen. Fehlwürfe zählen nicht mehr. | Runde.lua (messen) | EinsturzAbgefallen weiter 6 |
| M2 Wind | Stärke deutlich erhöht. Grund: Reibung 0,9 hält Blöcke bis ca. 100–180 Studs/s² fest, 26 konnte nichts bewegen. Kipp-Schwelle Würfel ca. 100. | Config.lua | WindStaerke {130, 280} (vorher {26, 50}) |
| M3 Bots | Bots werfen seltener und ungenauer. Annahme: Bots sollen Lücken füllen, das Ziel 20 aber nicht allein schaffen (Konzept: "Team gegen Wind", keine Zahl vorgegeben). | Config.lua, Runde.lua | BotAbstand {8, 12} s (vorher 3,5–6,5), BotFenster 6 (vorher 3,5) |
| M4 Pause | Nach der ersten Runde startet die nächste auch allein ohne 20-s-Warten. Pause 12 s + Countdown 8 s = ca. 20 s. STARTEN.md angepasst. | Runde.lua (warteAufStart) | – |
| M5 ContentId 203785492 | Keine Ursache im Code (keine Treffer, Sounds leer). Nicht geändert, vermutlich Studio-eigen. | – | – |

## Gezielt prüfen (pruefer)
1. Stehender Turm, Windstoß 1 (60 s): sichtbar wackeln/Verschieben, aber Turm nicht sofort komplett umgeworfen? Falls zu schwach/stark: nur WindStaerke[1] ändern.
2. Sturm (280): erreicht eine Runde den Sturm (120 s)? Fällt ein normaler Turm? Ergebnis "sturm" vs "einsturz" in mehreren Runden.
3. Fehlwürfe (Blöcke neben die Plattform): Anzeige "Abgefallen x/6" bleibt unverändert.
4. Nur Bots, ohne Spielerwürfe: erreicht der Turm Höhe 20? (Soll nicht.)
5. Einzelspieler: Pause zwischen Runde 1 und 2 ca. 20 s; Start der allerersten Runde weiter nach 20 s Warten.
6. Konsole ohne neue Fehler.

## v0.3 (2026-12-14, rechte Hand, nach PRUEFBERICHT-v0.2)
- M2 Wind zu hart: `WindStaerke` von {130, 280} auf {100, 190}. `EinsturzAbgefallen` von 6 auf 8.
- Gezielt nachtesten: Stoß 1 wackelt sichtbar, halbiert den Turm aber nicht. Der Sturm ist mit einem gut gebauten Turm überstehbar (Sieg „sturm“ mindestens einmal erreicht). Ist Stoß 1 wieder wirkungslos (unter der Haftgrenze), auf ca. 110 erhöhen.
