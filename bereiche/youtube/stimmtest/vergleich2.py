#!/usr/bin/env python3
"""Runde 2: vergleich2-<figur>.mp3 und vergleich2-alle.mp3.

Je Figur (Nubo, Rakel, Fiep, Moss): 1 Piep = kokoro-1, 2 = kokoro-2, 3 = parler-1, 4 = parler-2.
vergleich2-alle: zuerst ki-kip-final (Referenz), dann alle Figuren, langer Ton vor jeder Figur.
Aufruf: python vergleich2.py   (nur ffmpeg)
"""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import stimmen
from vergleich import ton, stille, concat, mp3

ORDER = ["nubo", "rakel", "fiep", "moss"]
ABSCHNITTE = [("kokoro-{f}-1", 1), ("kokoro-{f}-2", 2), ("parler-{f}-1", 3), ("parler-{f}-2", 4)]

def main():
    o = Path(__file__).resolve().parent / "varianten"
    with tempfile.TemporaryDirectory(dir=r"D:\Downloads") as tt:
        t = Path(tt)
        piep, kurz, mittel = ton(t, "piep.wav", 0.18, 880), stille(t, "s-kurz.wav", 0.25), stille(t, "s-mittel.wav", 1.0)
        lang, gross = ton(t, "lang.wav", 0.8, 440), stille(t, "s-gross.wav", 2.5)
        alle = []
        ref = o / "ki-kip-final.wav"
        if ref.exists():
            alle += [lang, mittel, ref, gross]
        for f in ORDER:
            teile = []
            for muster, n in ABSCHNITTE:
                name = muster.format(f=f); wav = o / f"{name}.wav"
                if not wav.exists():
                    print("fehlt:", name); continue
                for _ in range(n):
                    teile += [piep, kurz]
                teile += [mittel, wav, stille(t, f"s-{name}.wav", 2.0)]
            if not teile: continue
            z = o / f"vergleich2-{f}.wav"
            concat(t, teile, z); mp3(z); z.unlink()
            alle += [lang, mittel] + teile + [gross]
            print("ok: vergleich2-" + f)
        z = o / "vergleich2-alle.wav"
        concat(t, alle, z); mp3(z); z.unlink()
        print("ok: vergleich2-alle")

if __name__ == "__main__":
    main()
