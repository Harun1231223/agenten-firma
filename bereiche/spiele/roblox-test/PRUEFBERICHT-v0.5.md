# Prüfbericht Prototyp v0.5 "Up Together" (Nachtest Wind-Band und Lost-Zähler)

Stand 2026-12-14, Prüfer. Studio Play, 1 simulierter Spieler plus 2 Bot-Kräne, 5 Runden (R1 bis R5, normale Windzeiten 60 s / 120 s). Nichts gespeichert, kein Code geändert, Playtest beendet.

## Urteil: bereit mit Hinweisen
Harun kann 10 Minuten spielen. Kein Absturz, kein Einsturz im Stoß 1 (v0.4: 3 von 5), Lost-Zähler korrekt, Englisch und Regression in Ordnung. Offen ist Balance, nicht Fehler: Stoß 1 wirkt bei Höhe unter ca. 10 gar nicht und bei Höhe ab ca. 12 stärker als geplant (2 bis 4 Blöcke, Turm verliert 3 bis 11 Studs). Das beurteilt Harun beim Spielen.

## Ankunft v0.5 (script_grep)
Config Z. 51 WindStaerke = { 145, 160 }, Runde.lua Z. 262 windAnwenden mit Band, Config.Wind.Band {7,10}, TempoMax {7,14}, TurmRuhe/TurmRand. Fehlerfrei geladen.

## Test-Hilfen
- Simulierter Spieler: Client-Schleife feuert Remote Wurf beim Kran-Nulldurchgang, Intervall je Runde 3 s (R1), 5 s (R2, R5), 9 s (R3), 12 s (R4). Dazu 2 Bot-Kräne. Die Höhe beim Stoß 1 ließ sich nur grob steuern (Bots werfen mit).
- Server-Logger jede Sekunde: Blöcke, Höhe, Lost, max. waagerechte Blockgeschwindigkeit (nur Blöcke mit |vy| unter 8). Zweiter Server-Beobachter (ab R3): für jeden gefallenen Block die längste Ruhezeit (Tempo unter 1,5, innerhalb 9,5) zur Kontrolle des Zählers.
- Alles nur im Play-Server (ServerStorage), nichts gespeichert.

## Ergebnisse
**Stoß 1** (Lost vorher/nachher, Höhe, max. Tempo)
| Runde | Höhe vorher | Lost | Höhe nachher | max. Tempo | Folge |
|---|---|---|---|---|---|
| R1 | ca. 20 | 1 auf 5 (+4) | 8,4 | 19 | kein Einsturz |
| R2 | 13,8 | 0 auf 4 (+4) | 5,0 | 31 | kein Einsturz (später Sturm-Einsturz) |
| R3 | 9,9 | 1 auf 1 (+0) | 9,9 | 0,7 | wirkungslos, kein Wackeln |
| R4 | 11,9 | 1 auf 4 (+3) | 9,9 | 23 | kein Einsturz |
| R5 | 12,8 | 3 auf 5 (+2) | 6,0 | 21 | kein Einsturz |
- Ziel "Lost 0 bis 3, Tempo bis ca. 8, nur oben wackeln" nur teilweise. Einsturz im Stoß 1: 0 von 5. Aber +4 in R1 und R2, Tempo 19 bis 31 (der Deckel stoppt nur weiteres Beschleunigen; Rutschen und Kettenstöße überschreiten ihn), bei Höhe ca. 10 passiert nichts. Wenn Blöcke rutschen, geht oft ein ganzer oberer Teil (3 bis 11 Studs) auf einmal.

**Lost vor dem Wind:** Fehlwürfe zählen nicht (Beobachter: alle Fehlwurf-Stürze mit Ruhezeit 0, Lost blieb gleich). Lost über 0 vor dem Wind kam nur vor, wenn ein 5 bis 12 s ruhender Turmblock von einem fallenden Block abgeschoben wurde (R1, R3, R4, R5). Das ist regelkonform.

**Sturm:** überstanden in 3 von 5 Runden (R1 mit Lost 7 von 8 knapp, R4, R5). Einsturz in R2 und R3 (R3: Höhe 16,8 auf 9,4 in 1 s, Lost 2 auf 8, Tempo 20). Hoher Turm (über ca. 15) bricht im Sturm, niedriger (8 bis 9) hält. Sturm-Tempo max: R4 4,9, R5 7,1, R3 20,7.

**HUD und Texte (Screenshot in der Wind-Phase):** "Wind gust!", "Height 13 / Goal 20  Blocks 22/40  Lost 3/8", "GUST!", "Daily tower Dec 14, 2026", "Next block: Slab", "Drop block", "Thumbs up! / Wow! / Oops!", "Day 2". Alles englisch, nichts abgeschnitten, lesbar. Frühere Kleinpunkte (Fallen, ISO-Datum) behoben. Nicht per Screenshot gesehen: Ende-Banner, Denkmal, 3D-Bild.

**Regression: bestanden.** Rundenwechsel R1 bis R5 sauber, Kran und Blöcke funktionieren, Bots allein erreichen das Ziel nicht, Pause/Countdown wie zuvor. Konsole: AnalyticsService-Meldungen, 3x bekanntes "ContentId rbxassetid://203785492 ... Asset type does not match" (Studio-eigen), ein Fehler aus meinem eigenen ersten Test-Skript (AssistantCommand), keiner aus dem Spielcode.

## Hinweise (stören 10 Minuten Spielen nicht)
1. (Balance) Stoß 1: bei Höhe ca. 10 wirkungslos, bei 13 bis 20 stärker als gedacht. Nur ändern, wenn Harun es beim Spielen auch so erlebt: Band[1] 5 oder WindStaerke[1] 140 gegen +4; Deckel auch gegen Rutschen (Impuls aussetzen, solange Block schneller als TempoMax ist); für niedrige Türme Band[1] 8.
2. (Balance) Sehr hohe Türme (über ca. 15) brechen im Sturm binnen 1 s. Eventuell WindStaerke[2] 150.
3. (klein) Einsturz-Text "The wind took the top blocks first" trifft bei Einsturz durch Abstöße nicht immer zu.
4. Nicht geprüft: Mehrspieler, echte Eingaben, 3D-Optik von Wind und Rutschen, Denkmal, DataStore, FPS, Spaß (Harun).
