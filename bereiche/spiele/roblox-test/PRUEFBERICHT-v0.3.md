# Prüfbericht Prototyp v0.3 "Gemeinsam hoch" (Nachtest nur Wind, M2)

Stand 2026-12-14, Prüfer. Studio Play, 1 simulierter Spieler plus 2 Bot-Kräne, 4 Runden komplett (R1 bis R4, je ca. 130 s Spielzeit), ca. 10 Minuten. Nichts gespeichert, kein Code geändert. Playtest beendet.

## Urteil: Mängelliste (nicht "bereit")
Der Wind ist zweigeteilt: Stoß 1 (100) ist praktisch wirkungslos, der Sturm (190) zerstört jeden Turm in 1 bis 3 Sekunden. Sieg "sturm" in 0 von 4 Runden. Das Spiel läuft fehlerfrei und Harun kann es 10 Minuten spielen, aber Spannung (Stoß 1) und Überstehbarkeit (Sturm) fehlen.

## Ankunft der Werte
Per script_grep bestätigt: WindStaerke = {100, 190} (Config Z. 41), EinsturzAbgefallen = 8 (Config Z. 44; Runde.lua Z. 192/264 nutzen den Wert).

## Test-Hilfen (benannt)
- Simulierter Spieler: Server-Schleife meldet jeden Nulldurchgang des Spieler-Krans, Client-Schleife feuert dann den Remote Wurf (ca. alle 3 s, nahe Kranmitte). Dazu 2 Bot-Kräne.
- Logger (alle 0,5 s: Blöcke, Höhe, Spitze, Abgefallen, max. Blockgeschwindigkeit, Turmschwerpunkt) nur im Server-Testcode.
- WarteAllein/ZeitFaktor per Testcode gesetzt, wirkten aber nicht: Windzeiten blieben 60 s/120 s (Rundenende 130 s). Alle 4 Runden liefen mit Originalzeiten. Das 20-s-Warten der ersten Runde wurde nicht geprüft.
- Blockgeschwindigkeit über ca. 30 stammt meist von frisch geworfenen Blöcken, nicht vom Wind.

## Ergebnisse
**Stoß 1 (100): wirkungslos bis minimal (Mangel).**
- R1: 12 Blöcke, Höhe 6,7 vorher, 6,6 nachher, max. Geschwindigkeit 0, Schwerpunkt unverändert. Unter der Haftgrenze.
- R2: 12 Blöcke, Spitze 8,2 auf 8,1, Schwerpunkt X 4,1 auf 4,5 (leichtes Verrutschen, Geschwindigkeit nur 3), Abgefallen unverändert 2.
- R3: 12 Blöcke, Höhe 6,9 auf 7,0, Geschwindigkeit 0, Schwerpunkt unverändert.
- R4: 12 Blöcke, Höhe 6,9 auf 7,0, Geschwindigkeit 0, Abgefallen 1 bleibt 1.
- Halbiert den Turm nicht (erfüllt), "wackelt sichtbar" aber nicht erfüllt (nur R2 minimal). Spieler merken nur Windpfeil und Baumeister-Animation.

**Sturm (190): nie überstanden (Mangel).**
- R1: 24 Blöcke, Höhe 9,6, Abgefallen 1 auf 8 in ca. 3 s, Höhe 0, Ende "einsturz".
- R2: 24 Blöcke, Höhe 9,0 (Spitze 9,4), Abgefallen 3 auf 9 in ca. 2 s, Einsturz.
- R3: 24 Blöcke, Höhe 8,4 (Spitze 13,8), Abgefallen 1 auf 8 in ca. 2 s, Einsturz.
- R4: 24 Blöcke, Höhe 12,1, Abgefallen 1 auf 8 in ca. 2 s, Einsturz.
- Sieg "sturm" in 0 von 4. Kein Zwischenzustand (Wackeln, Teilverlust): alles kippt gleichzeitig.
- Das Verhalten ist eine Schwelle: 100 bewegt nichts, 130 (v0.2) halbierte einen 17-Block-Turm, 190 zerstört alles. Das wirksame Fenster liegt grob bei 110 bis 140.

**Regression: bestanden.** Keine Spiel-Fehler oder Warnungen. Konsole nur AnalyticsService-Meldungen und 3x "ContentId rbxassetid://203785492 ... Asset type does not match" (M5, bekannt, vermutlich Studio-eigen). Rundenwechsel R1 bis R4 sauber, Einsturz-Zählung (nur Turmblöcke) und Rundenende nach Einsturz funktionieren.

## Vorschlag für neue Werte (danach nur Wind nachtesten)
- WindStaerke = { 115, 135 }: Stoß 1 soll wackeln und einzelne Blöcke kosten (130 halbierte in v0.2 einen 17-Block-Turm, daher etwas darunter), Sturm nur wenig darüber.
- Falls die Schwelle zu scharf bleibt: Reibung der Blöcke (CustomPhysicalProperties) oder hoehenFaktor in Runde.lua anpassen, damit die Wirkung weicher ansteigt. Das wäre eine Code-Änderung, nur nach Rücksprache.
- Danach 4 Runden mit gut gebautem Turm (mindestens 12 Blöcke, Höhe über 10) erneut messen.

## Nicht geprüft
Mehrspieler, echte Eingaben, 3D-Bild des Winds (Windpfeil, Animation), Denkmal, DataStore, FPS, 20-s-Warten der ersten Runde, M6 (Ziel nie erreicht, Maximum Spitze 13,8), Spaß (Harun).
