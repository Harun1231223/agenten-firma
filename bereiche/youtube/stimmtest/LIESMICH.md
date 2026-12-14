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

## Runde 2: Kokoro ohne Verbiegen + Parler-TTS (14.12., Freigabe Harun)

**Befehle** (portables Python):

    D:\Programme\python312\python.exe ...\stimmtest\runde2.py kokoro      (auch ki-kip-final)
    D:\Programme\python312\python.exe ...\stimmtest\runde2.py parler [--figur moss]   (HF_HOME=D:\hf-cache setzen)
    D:\Programme\python312\python.exe ...\stimmtest\vergleich2.py

**Parler-Installation:** Das portable Python (Embeddable) hat kein `venv`, deshalb wie bei Kokoro `pip install --target D:\Programme\parler\lib` (setuptools/wheel einmalig ins portable Python). PyTorch 2.15 CPU (Index download.pytorch.org/whl/cpu), transformers 4.46.1, `parler_tts` 0.2.2 direkt von GitHub (huggingface/parler-tts, Commit d108732). Modell `parler-tts/parler-tts-mini-v1` (Apache-2.0) im HF-Cache `D:\hf-cache`. PIP_CACHE_DIR=D:\pip-cache. Nichts auf C:.
**Größen:** `D:\Programme\parler` 1,4 GB, `D:\hf-cache` 3,3 GB, gesamt neu ca. 4,7 GB (Grenze 6 GB nicht erreicht). `varianten/` jetzt 37 MB.
**Laufzeit:** Kokoro 10 bis 14 s pro Variante. Parler (CPU, 3 Sätze) 90 bis 300 s pro Variante (Fiep am kürzesten, Nubo am längsten); Modell laden/Erstdownload (3,3 GB) zusätzlich ca. 20 min einmalig.
**Reproduzierbar:** Seeds und Beschreibungen stehen in `runde2.py` (`PARLER_VAR`) und in `HOERTEST.md`. Der Seed wird vor jedem Satz gesetzt; gleiche CPU/Software ergibt sehr wahrscheinlich dieselbe Stimme (nicht garantiert bitgleich).
**Nachbearbeitung:** nur Hochpass 70 Hz und -18 LUFS. Der optionale Fiep-Luft-/Windhauch als separates Geräusch darunter ist nicht eingebaut (erst, wenn Harun eine Fiep-Stimme wählt).
