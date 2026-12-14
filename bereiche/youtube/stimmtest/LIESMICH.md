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

## KI-Stimmen (Kokoro, englisch) und Hörtest-Dateien

**Installiert auf D:** (14.12., Freigabe Harun): portables Python 3.12.10 in `D:\Programme\python312` (36 MB, MD5 gegen python.org geprüft), `kokoro-onnx` 0.6.1 + `soundfile` + `onnxruntime` in `D:\Programme\kokoro\lib`, Modell `kokoro-v1.0.onnx` (326 MB, fp32) und `voices-v1.0.bin` (28 MB) in `D:\Programme\kokoro\modelle` (Apache-2.0, Quelle: Release `model-files-v1.0` von thewh1teagle/kokoro-onnx). Gesamt Programme ca. 513 MB, pip-Cache `D:\pip-cache` 43 MB. Download-Reste in `D:\Downloads\python312-dl`, `getpip-dl` (löschbar).

**Befehle** (immer das portable Python):

    D:\Programme\python312\python.exe D:\Firma\agenten-firma\bereiche\youtube\stimmtest\ki_stimmen.py
    D:\Programme\python312\python.exe D:\Firma\agenten-firma\bereiche\youtube\stimmtest\vergleich.py

`ki_stimmen.py` liest die Sätze aus `SPRECHZETTEL.md`, erzeugt `ki-<figur>-1/2.mp3` (+ .wav) in `varianten/` (Nur eine Figur: `--figur moss`). Stimmen, Tempo, Tonhöhe, Effekte stehen oben im Block `KI_PRESETS`. `vergleich.py` baut `vergleich-<figur>.mp3` und `vergleich-alle.mp3` aus `<figur>-A/B` (stimmen.py) und `ki-<figur>-1/2`; fehlende Teile werden übersprungen. Reihenfolge: siehe `HOERTEST.md`.
Ablauf mit Haruns Aufnahmen: `stimmen.py` (nur mit Aufnahmen), dann `vergleich.py`.
Laufzeit: ca. 6 bis 13 s pro Variante auf der CPU. Größe `varianten/` ca. 14 MB.
