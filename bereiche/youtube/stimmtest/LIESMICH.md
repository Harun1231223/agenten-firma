# Stimmtest: Varianten erzeugen

**Befehl** (nach dem Ablegen der Aufnahmen `0-normal` ... `5-moss` in `aufnahmen/`):

    python D:\Firma\agenten-firma\bereiche\youtube\stimmtest\stimmen.py

Ergebnis in `varianten/`: `kip-A.mp3`, `kip-B.mp3`, `nubo-A/B`, `rakel-A/B`, `fiep-A/B`, `moss-A/B` (jeweils auch .wav), `normal.mp3` und `alle-figuren.mp3` (alles nacheinander, 1,5 s Pause; Reihenfolge: normal, kip-A, kip-B, nubo-A, ...).
Nur eine Figur neu: `... stimmen.py --figur moss`. Fehlende Aufnahmen werden übersprungen.

## Presets ändern
Oben in `stimmen.py`, Block `PRESETS` (eine Zeile pro Variante). Datei speichern, Befehl neu ausführen.

| Wert | Wirkung |
|---|---|
| `pitch` | Tonhöhe in Halbtönen (+ höher, - tiefer, 12 = Oktave) |
| `formant` | Klangfarbe des „Körpers“, unabhängig von der Tonhöhe: 0 = bleibt wie du, +3..+5 = kleiner/weiblicher, negativ = größer/tiefer |
| `tempo` | 1.0 normal, 0.85 = 15 % langsamer |
| `eq` | ffmpeg-Equalizer (`equalizer=f=Hz:t=q:w=1:g=dB`, `highpass`, `lowpass`) |
| `fx` | Effekte: `aecho` (Hall), `flanger`, `aphaser`, `tremolo`, `vibrato` |

Faustregel: klingt noch nach dir, dann `formant` erhöhen. Klingt nach Mickey Mouse/Roboter, dann `pitch` und `formant` verkleinern.
Nur ffmpeg (`D:\Programme\ffmpeg\bin\ffmpeg.exe`) und Python, nichts zu installieren. Aufnahmen und Varianten bleiben außerhalb von Git.
