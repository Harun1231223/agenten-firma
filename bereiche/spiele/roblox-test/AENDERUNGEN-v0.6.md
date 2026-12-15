# Änderungen v0.6 "Tempo" (2026-12-15, game-entwickler)

Grundlage: KONZEPT-v0.6.md. Build: `D:\Firma\roblox-builds\up-together-v0.6.rbxlx` (v0.5 bleibt daneben liegen).

## Config.lua (`spiel/src/ReplicatedStorage/Config.lua`), alt -> neu
| Wert | v0.5 | v0.6 |
|---|---|---|
| WurfPause | 3 | 1.2 |
| Kran.Geschwindigkeit | 1.0 | 1.7 |
| BlockLimit | 40 | 70 |
| Runde.BotAbstand | {8,12} | {4,6} |
| Runde.WindZeiten | {60,120} | {35,75} |
| WindDauer / WindWarnung | 5 / 3 | 4 / 2 |
| Wind.PulsPeriode | 1.25 | 0.9 |
| Karte.ZielHoehe | 20 | 26 |
| Runde.Pause | 12 | 7 |
| Runde.Countdown | 8 | 5 |
| Runde.WarteAllein | 20 | 10 |
Unverändert: WindStaerke {145,160}, PulsAnteil 0.4. Optionales BalkenHoehe 30 nicht umgesetzt (bleibt 40, nicht gleichzeitig mehrere Dinge drehen).

## HUD (`Client.client.lua`)
- "Next block: ..." jetzt dritte Zeile in der mittigen Hauptleiste (Leiste 70 -> 92 px hoch, Wind-Banner und Toast 22 px nach unten).
- "Daily tower <Datum>" unten mittig (klein), nicht mehr oben links (Chat-Bereich ist frei).
- Neuer Knopf "Sound: on/off" rechts neben dem Wurfknopf.

## Sound-Gerüst
- `Config.Sounds` mit 12 Einträgen (11 aus dem Konzept, Countdown als `countdown` und `countdown_start`), alle leer: wurf, landung, perfekt, wackeln, boe_kommt, boe, einsturz, meilenstein, sieg, niederlage, countdown, countdown_start. Dazu `SoundLautstaerke` 0.5, `LandungMinTempo` 12, `LandungMinAbstand` 0.08.
- Client: `ton(name, tempo, laut)` spielt nur bei gesetzter ID und aktivem Schalter. Tonhöhe der Landung steigt mit der Turmhöhe (0.9 bis 1.3), Lautstärke nach Aufprallgeschwindigkeit, max. 1 Landung pro 80 ms. Meilensteine bei 25/50/75 % des Ziels (einmal pro Runde), Böen-Puls im Takt PulsPeriode, Wackeln als Loop nach Tempo der Turmspitze, Sieg/Einsturz/Niederlage bei Rundenende, Countdown 3-2-1 und Start.
- Alte Keys (wind, sturm, ende_erfolg, ende_einsturz) entfernt.
- Geräusche: `sounds/*.wav` (12 Dateien, 368 KB), Generator `sounds/erzeuge_sounds.py`, `sounds/LIZENZ.md`. Nichts hochgeladen.

## Offen / ungeprüft
- Studio war per MCP nicht verbunden: Build und Code sind NICHT in Studio getestet (kein Konsolen-Check). Rojo-Build lief fehlerfrei durch.
- Kamera-Ruck: im Konzept nur als Stichwort ohne Beschreibung, deshalb nicht gebaut.
- "Perfekt-Landung" (Key `perfekt`) hat noch keinen Auslöser im Code (optional im Konzept).
- Upload der WAVs und Eintragen der IDs: Harun nach Freigabe. Ob Audio-Upload Altersprüfung/Gebühr braucht, ist unbelegt.
- Balance-Messung (T1 bis T11): spieltester.
