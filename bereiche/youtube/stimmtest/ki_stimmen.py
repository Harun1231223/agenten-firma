#!/usr/bin/env python3
"""Stimmtest Stapelstadt: KI-Varianten (Kokoro, englisch) pro Figur erzeugen.

Aufruf (portables Python auf D:, nicht das System-Python):
  D:\\Programme\\python312\\python.exe ki_stimmen.py [--figur kip,moss] [--ausgabe ORDNER]

Liest die englischen Testsaetze direkt aus SPRECHZETTEL.md (Abschnitte "## 1 · Kip" ...),
erzeugt pro Figur 2 Varianten (siehe KI_PRESETS), schickt sie durch die gleiche
Nachbearbeitung wie stimmen.py (Lautheit -18 LUFS, optional Tonhoehe/EQ/Effekte)
und schreibt ki-<figur>-1.mp3, ki-<figur>-2.mp3 (+ .wav) nach varianten/.
Keine Stimme bildet eine echte Person nach (Kokoro-Stimmen sind feste, freie Stimmen).
"""
import argparse, re, sys, tempfile, time
from pathlib import Path

HIER = Path(__file__).resolve().parent
KOKORO = Path(r"D:\Programme\kokoro")
sys.path.insert(0, str(KOKORO / "lib"))
sys.path.insert(0, str(HIER))

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
import stimmen  # ff(), rb(), LAUTHEIT, FFMPEG

SR_OUT = 44100
# Pause zwischen den Saetzen in Sekunden (Moss spricht mit langen Pausen)
PAUSE = {"kip": 0.5, "nubo": 0.8, "rakel": 1.0, "fiep": 0.4, "moss": 1.6}

# Pro Figur 2 Varianten. voice = Kokoro-Stimme, speed = Tempo, lang = en-us / en-gb,
# pitch (Halbtoene, Formanten bleiben), eq/fx = ffmpeg-Filter wie in stimmen.py.
KI_PRESETS = {
    "kip": [
        dict(voice="af_bella", speed=1.20, lang="en-us", pitch=0, eq=[], fx=[]),
        # GESETZT (Haruns Urteil Runde 1): af_heart, Tempo 1.20 wie KI 1. Feste Kip-Stimme -> ki-kip-final.mp3
        dict(voice="af_heart", speed=1.20, lang="en-us", pitch=0, eq=["equalizer=f=3500:t=q:w=1:g=2"], fx=[]),
    ],
    "nubo": [
        dict(voice="am_puck", speed=0.95, lang="en-us", pitch=0, eq=[], fx=[]),
        dict(voice="am_michael", speed=0.92, lang="en-us", pitch=0, eq=[], fx=[]),
    ],
    "rakel": [
        dict(voice="bf_emma", speed=0.90, lang="en-gb", pitch=0, eq=[], fx=[]),
        dict(voice="af_nicole", speed=0.88, lang="en-us", pitch=0, eq=[], fx=[]),
    ],
    "fiep": [  # luftig: hoeher gestellt + leichter Flanger
        dict(voice="af_sky", speed=1.30, lang="en-us", pitch=3,
             eq=["equalizer=f=6000:t=q:w=1:g=3"], fx=["flanger=delay=2:depth=2:speed=0.4:width=60"]),
        dict(voice="af_bella", speed=1.30, lang="en-us", pitch=4,
             eq=["highpass=f=300", "equalizer=f=7000:t=q:w=1:g=3"], fx=["aphaser=in_gain=0.8:out_gain=0.9:delay=2:decay=0.4:speed=0.5"]),
    ],
    "moss": [  # tiefer + Hall
        dict(voice="bf_emma", speed=0.65, lang="en-gb", pitch=-3,
             eq=["equalizer=f=120:t=q:w=1:g=3", "equalizer=f=5000:t=q:w=1:g=-4"], fx=["aecho=0.8:0.8:60|140:0.35|0.2"]),
        dict(voice="bm_george", speed=0.65, lang="en-gb", pitch=-3,
             eq=["equalizer=f=100:t=q:w=1:g=3", "lowpass=f=5500"], fx=["aecho=0.8:0.85:90|230|400:0.4|0.3|0.2"]),
    ],
}
ORDER = ["kip", "nubo", "rakel", "fiep", "moss"]
NAMEN = {"kip": "Kip", "nubo": "Nubo", "rakel": "Rakel", "fiep": "Fiep", "moss": "Moss"}


def saetze_lesen():
    """Englische Testsaetze je Figur aus SPRECHZETTEL.md (Zeilen: 1. "Text")."""
    text = (HIER / "SPRECHZETTEL.md").read_text(encoding="utf-8")
    ergebnis, aktuell = {}, None
    for z in text.splitlines():
        m = re.match(r"##\s+\d\s+·\s+(\w+)", z)
        if m:
            aktuell = m.group(1).lower()
            continue
        m = re.match(r'\d+\.\s+"(.+)"\s*$', z)
        if m and aktuell in NAMEN:
            ergebnis.setdefault(aktuell, []).append(m.group(1).replace("…", "..."))
    return ergebnis


def filterkette(p):
    ket = []
    if p["pitch"]:
        ket.append(stimmen.rb(p["pitch"], "preserved"))
    ket += p["eq"] + p["fx"]
    ket.append(f"loudnorm=I={stimmen.LAUTHEIT}:TP=-2:LRA=11")
    return ",".join(ket)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ausgabe", default=HIER / "varianten", type=Path)
    ap.add_argument("--figur", help="nur diese Figuren, kommagetrennt")
    a = ap.parse_args()
    a.ausgabe.mkdir(parents=True, exist_ok=True)
    saetze = saetze_lesen()
    k = Kokoro(str(KOKORO / "modelle" / "kokoro-v1.0.onnx"), str(KOKORO / "modelle" / "voices-v1.0.bin"))
    vorhanden = set(k.get_voices())
    nur = a.figur.split(",") if a.figur else ORDER
    with tempfile.TemporaryDirectory(dir=r"D:\Downloads") as t:
        t = Path(t)
        for fig in ORDER:
            if fig not in nur:
                continue
            if fig not in saetze:
                print("keine Saetze:", fig)
                continue
            for nr, p in enumerate(KI_PRESETS[fig], 1):
                if p["voice"] not in vorhanden:
                    print(f"Stimme fehlt: {p['voice']} ({fig}-{nr}), uebersprungen")
                    continue
                t0 = time.time()
                teile, sr = [], 24000
                for s in saetze[fig]:
                    audio, sr = k.create(s, voice=p["voice"], speed=p["speed"], lang=p["lang"])
                    teile += [audio, np.zeros(int(sr * PAUSE[fig]), dtype=audio.dtype)]
                roh = t / f"ki-{fig}-{nr}-roh.wav"
                sf.write(roh, np.concatenate(teile[:-1]), sr)
                ziel = a.ausgabe / f"ki-{fig}-{nr}.wav"
                stimmen.ff("-i", roh, "-af", filterkette(p), "-ar", SR_OUT, "-ac", 1, ziel)
                stimmen.ff("-i", ziel, "-codec:a", "libmp3lame", "-q:a", 3, ziel.with_suffix(".mp3"))
                print(f"ok: ki-{fig}-{nr} ({p['voice']}, speed {p['speed']}) in {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
