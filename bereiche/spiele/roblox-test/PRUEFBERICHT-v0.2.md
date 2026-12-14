# Prüfbericht Prototyp v0.2 "Gemeinsam hoch" (Nachtest)

Stand 2026-12-14, Prüfer. Studio Play, 1 Spieler plus 2 Bot-Kräne, 6 Runden beobachtet (R7 angefangen), ca. 10 Minuten. Nichts gespeichert, kein Code geändert. Playtest beendet.

## Urteil: Mängelliste (nicht "bereit")
v0.2 ist stabil, und M1 (Fehlwürfe), M3 (Bots), M4 (Pause) sind behoben. Aber der Wind ist jetzt zu hart: der Sturm zerstört jeden Turm, und auch Windstoß 1 wirft oft einen großen Teil des Turms um. Ein Sieg ("Sturm überstanden") kam in 6 Runden nie vor. Harun kann 10 Minuten spielen (läuft fehlerfrei), sollte aber M2 kennen.

## Test-Hilfen (benannt)
- Server: Config.Runde.WarteAllein auf 2 s (erste Runde schneller gestartet, deshalb "erste Runde nach 20 s Warten" nicht geprüft).
- Server: Config.Runde.ZeitFaktor = 0.5 nur für R6 (Windzeiten 30 s/60 s). R1 bis R5 liefen mit Originalzeiten.
- Logger in ServerStorage; ab R3 warf eine Client-Schleife als "Spieler" über den Remote Wurf (alle ca. 3,2 s, nahe Kranmitte). R1 und R2 ganz ohne Spieleraktion (nur Bots).
- Konsolenmeldung "Kraene:153 attempt to index nil with GetAttribute (AssistantCommand)" stammt aus meinem Testcode, nicht aus dem Spiel.

## Ankunft der v0.2-Werte in Studio: bestanden
Per script_grep/script_read bestätigt: WindStaerke {130, 280}, BotAbstand {8, 12}, BotFenster 6, Flag imTurm (Runde.lua Z. 118/125), Wartelogik "rundenNummer > 0".

## Ergebnisse je Punkt
**M1 Fehlwürfe/Einsturz: Zählung bestanden; Sturm wird erreicht, aber nie überstanden (siehe M2).**
- Fehlwürfe: R4 vor dem Wind 5 Blöcke unter der Fallgrenze, Anzeige "Abgefallen" blieb 0/6. Es zählen nur Blöcke, die vorher im Turm lagen.
- Runden endeten nur nach Windstößen (A=6): R1 ca. 77 s, R2 ca. 83 s, R3 ca. 70 s (jeweils im/nach Stoß 1), R4 ca. 85 s (Stoß 1 überlebt mit A=5, dann ein weiterer Block), R6 im Sturm.
- Sturm (120 s) erreicht in R5 (Block-Limit 40 bei ca. 110 s erreicht, A=4 vorher). Ergebnis auch dort "einsturz" (A 4 auf 6, Höhe 9,4 auf 0). Ergebnis "sturm" in keiner Runde.

**M2 Wind: Mangel (zu stark).**
- Stoß 1 (130), Messung R4: Turm 17 Blöcke, Spitze 12,8, nach ca. 2 s Spitze 6,4 (Turm halbiert); Blockgeschwindigkeit bis 50 Studs/s; mittlere Turmposition ca. 1 Stud in X und 1,5 in Z verschoben; 3 Blöcke fielen sofort, 2 weitere bis Windende, danach Ruhe, Runde lief weiter. In R1, R2, R3 reichte Stoß 1 für 5 bis 6 Abgefallene (Rundenende ca. 5 s nach Stoßbeginn).
- Wirkung klar spürbar (v0.1 wirkungslos), aber "nicht sofort zerstörerisch" ist nicht erfüllt.
- Sturm (280): zerstört jeden beobachteten Turm in wenigen Sekunden (R5 Höhe 9,4 auf 0; R6 Spitze 12,1 auf 6,7, Abgefallen 1 auf 9). Nicht überlebbar.
- Vorschlag: WindStaerke[1] ca. 80 bis 100, Sturm ca. 150 bis 200, oder EinsturzAbgefallen von 6 auf ca. 10; danach nur diese Werte nachtesten.

**M3 Bots allein: bestanden.** R1 (nur Bots) Höhe 13,8; R2 (nur Bots) 10,1. Ziel 20 nie erreicht. Mit simuliertem Spieler maximal 12,9. Hinweis: Das Ziel 20 war auch mit Spieler nie erreichbar, ob zu schwer, bewertet Harun.

**M4 Pause: bestanden.** Ende bis Bau der nächsten Runde ca. 20 s (Log: Ende bei t=80, Countdown ab t=90, Bau t=100; Pause 12 s plus Countdown 8 s).

**Regression: bestanden.** Keine neuen Spiel-Fehler/Warnungen; nur AnalyticsService-Meldungen und weiter 3x "ContentId rbxassetid://203785492 ... Asset type does not match" (M5, vermutlich Studio-eigen). Kran, Blöcke (bleiben ruhend liegen), Rundenwechsel (R1 bis R7 sauber, Blöcke gelöscht), HUD (Windtimer, Höhe/Ziel, Blöcke, Abgefallen, Farbwahl, Emotes, Knopf) ok. Leistung grob: 363 Instanzen im Leerlauf, Block-Limit 40 erreicht ohne Auffälligkeit; FPS nicht gemessen.

**3D-Ansicht: diesmal prüfbar.** Screenshot mit Kamera (40,25,40): Plattform, Kranpfeiler, roter Spieler-Block, graue Bot-Blöcke, Zielrahmen "ZIEL" und HUD lesbar, nichts abgeschnitten. Nicht per Bild belegt: Windpfeil, Wind-Animation, Baumeister, Denkmal.

## Weitere Beobachtungen
- Auch ohne Wind fallen vereinzelt Turmblöcke (A=1 vor Stoß 1 in R3, R6); Bot-Blöcke liegen oft schräg.
- M6 (Meldung bei Zielerreichung) nicht neu geprüft, Ziel nie erreicht.

## Nicht geprüft
Mehrspieler, echte Eingaben (nur simulierter Remote-Wurf), Windpfeil-Bild, Denkmal, DataStore, 2. Besuchstag, FPS, erste Runde mit vollem 20-s-Warten, Spaß (Harun).
