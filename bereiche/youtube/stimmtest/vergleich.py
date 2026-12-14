#!/usr/bin/env python3
"""Hoertest-Dateien bauen: vergleich-<figur>.mp3 und vergleich-alle.mp3.

Aufruf:  python vergleich.py [--ordner varianten]      (nur ffmpeg noetig)

Reihenfolge je Figur: Haruns Variante A, Haruns Variante B, KI 1, KI 2.
Vor jedem Abschnitt kommen Piepse als Ansage: 1 Piep = A, 2 = B, 3 = KI 1, 4 = KI 2.
Fehlende Teile (z. B. Haruns Aufnahmen) werden uebersprungen, ohne Abbruch; die Piepse
zaehlen trotzdem die feste Position (A=1 ... KI 2=4), damit die Zuordnung immer gleich bleibt.
vergleich-alle.mp3: alle Figuren nacheinander (Kip, Nubo, Rakel, Fiep, Moss) mit langem Ton dazwischen.
"""
import argparse, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stimmen

ORDER = ["kip", "nubo", "rakel", "fiep", "moss"]
ABSCHNITTE = [("{f}-A", 1), ("{f}-B", 2), ("ki-{f}-1", 3), ("ki-{f}-2", 4)]


def ton(t, name, dauer, freq):
    p = t / name
    stimmen.ff("-f", "lavfi", "-i", f"sine=frequency={freq}:duration={dauer}:sample_rate=44100",
               "-af", "volume=0.25,aformat=channel_layouts=mono", p)
    return p


def stille(t, name, dauer):
    p = t / name
    stimmen.ff("-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono", "-t", dauer, p)
    return p


def concat(t, teile, ziel_wav):
    liste = t / (ziel_wav.stem + "-liste.txt")
    liste.write_text("\n".join(f"file '{p.as_posix()}'" for p in teile), encoding="utf-8")
    stimmen.ff("-f", "concat", "-safe", 0, "-i", liste, "-ar", 44100, "-ac", 1, ziel_wav)


def mp3(wav):
    stimmen.ff("-i", wav, "-codec:a", "libmp3lame", "-q:a", 3, wav.with_suffix(".mp3"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ordner", default=Path(__file__).resolve().parent / "varianten", type=Path)
    a = ap.parse_args()
    o = a.ordner.resolve()
    with tempfile.TemporaryDirectory(dir=r"D:\Downloads") as tt:
        t = Path(tt)
        piep, kurz, mittel = ton(t, "piep.wav", 0.18, 880), stille(t, "s-kurz.wav", 0.25), stille(t, "s-mittel.wav", 1.0)
        lang, gross = ton(t, "lang.wav", 0.8, 440), stille(t, "s-gross.wav", 2.5)
        alle, ohne = [], []
        for f in ORDER:
            teile = []
            for muster, anzahl in ABSCHNITTE:
                name = muster.format(f=f)
                wav = o / f"{name}.wav"
                if not wav.exists():
                    ohne.append(name)
                    continue
                for _ in range(anzahl):
                    teile += [piep, kurz]
                teile += [mittel, wav, stille(t, f"s-{name}.wav", 2.0)]
            if not teile:
                continue
            ziel = o / f"vergleich-{f}.wav"
            concat(t, teile, ziel)
            mp3(ziel)
            alle += [lang, mittel] + teile + [gross]
            ziel.unlink()
            print("ok: vergleich-" + f)
        if alle:
            ziel = o / "vergleich-alle.wav"
            concat(t, alle, ziel)
            mp3(ziel)
            ziel.unlink()
            print("ok: vergleich-alle")
        if ohne:
            print("fehlende Teile (uebersprungen):", ", ".join(ohne))


if __name__ == "__main__":
    main()
