#!/usr/bin/env python3
"""Stimmtest Stapelstadt: aus Haruns Aufnahmen pro Figur 2 Varianten (A/B) erzeugen.

Aufruf:  python stimmen.py [--eingabe ORDNER] [--ausgabe ORDNER] [--figur kip,moss]
Standard: eingabe=aufnahmen/, ausgabe=varianten/. Nur ffmpeg noetig (kein pip).

PRESETS (unten) sind die Stellschrauben. Pro Variante:
  pitch   Tonhoehe in Halbtoenen (+ hoeher, - tiefer; 12 = eine Oktave)
  formant Formanten-Verschiebung in Halbtoenen, UNABHAENGIG von pitch.
          0 = Formanten bleiben (klingt nach Harun, nur anders hoch)
          +3..+5 = klingt nach kleinerem/weiblicherem Sprecher, -3 = groesser/tiefer
  tempo   1.0 = unveraendert, 0.9 = 10 % langsamer
  eq      Liste ffmpeg-Filter (Klangfarbe), z. B. "equalizer=f=3000:t=q:w=1:g=3"
  fx      Liste ffmpeg-Filter (Effekte: aecho=Hall, flanger, aphaser, tremolo ...)
"""
import argparse, shutil, subprocess, sys, tempfile
from pathlib import Path

FFMPEG = r"D:\Programme\ffmpeg\bin\ffmpeg.exe"
if not Path(FFMPEG).exists():
    FFMPEG = shutil.which("ffmpeg") or FFMPEG
HIER = Path(__file__).resolve().parent
PAUSE_S = 1.5          # Pause zwischen Varianten in alle-figuren.mp3
LAUTHEIT = -18         # Ziel in LUFS (Sprache, ohne Musik)

# ---------------------------------------------------------------- PRESETS
PRESETS = {
    "kip": {  # hell, energisch, weiblich
        "A": dict(pitch=+5, formant=+3, tempo=1.05, eq=["equalizer=f=3500:t=q:w=1:g=3"], fx=[]),
        "B": dict(pitch=+7, formant=+4, tempo=1.10, eq=["equalizer=f=4500:t=q:w=1:g=4", "equalizer=f=200:t=q:w=1:g=-3"], fx=[]),
    },
    "nubo": {  # weich, etwas hoeher als Harun, maennlich
        "A": dict(pitch=+2, formant=+1, tempo=0.97, eq=["equalizer=f=250:t=q:w=1:g=2", "equalizer=f=6000:t=q:w=1:g=-3"], fx=[]),
        "B": dict(pitch=+3, formant=+2, tempo=0.95, eq=["equalizer=f=300:t=q:w=1:g=2", "equalizer=f=5000:t=q:w=1:g=-4"], fx=[]),
    },
    "rakel": {  # kuehl, trocken, weiblich
        "A": dict(pitch=+4, formant=+3, tempo=0.97, eq=["equalizer=f=150:t=q:w=1:g=-4", "equalizer=f=3000:t=q:w=1:g=2"], fx=[]),
        "B": dict(pitch=+3, formant=+4, tempo=0.95, eq=["equalizer=f=180:t=q:w=1:g=-5", "equalizer=f=5000:t=q:w=1:g=3"], fx=[]),
    },
    "fiep": {  # hoch, luftig, Windwesen
        "A": dict(pitch=+9, formant=+5, tempo=1.10,
                  eq=["equalizer=f=6000:t=q:w=1:g=3"],
                  fx=["flanger=delay=2:depth=2:speed=0.4:width=60"]),
        "B": dict(pitch=+11, formant=+6, tempo=1.15,
                  eq=["highpass=f=300", "equalizer=f=7000:t=q:w=1:g=4"],
                  fx=["aphaser=in_gain=0.8:out_gain=0.9:delay=2:decay=0.4:speed=0.5", "tremolo=f=6:d=0.2"]),
    },
    "moss": {  # tief, langsam, steinig/hallig
        "A": dict(pitch=-5, formant=-3, tempo=0.85,
                  eq=["equalizer=f=120:t=q:w=1:g=3", "equalizer=f=5000:t=q:w=1:g=-4"],
                  fx=["aecho=0.8:0.8:60|140:0.35|0.2"]),
        "B": dict(pitch=-7, formant=-5, tempo=0.80,
                  eq=["equalizer=f=100:t=q:w=1:g=4", "lowpass=f=5500"],
                  fx=["aecho=0.8:0.85:90|230|400:0.4|0.3|0.2", "vibrato=f=4:d=0.03"]),
    },
}
ORDER = ["kip", "nubo", "rakel", "fiep", "moss"]
NUMMER = {"0": "normal", "1": "kip", "2": "nubo", "3": "rakel", "4": "fiep", "5": "moss"}
# ---------------------------------------------------------------------------


def ff(*args):
    r = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg-Fehler:\n{r.stderr}")


def basis_filter():
    """Normalisierung: Mono, Hochpass, leichtes Entrauschen, Lautheit."""
    return f"aformat=channel_layouts=mono,highpass=f=80,afftdn=nr=10:nf=-40,loudnorm=I={LAUTHEIT}:TP=-2:LRA=11"


def rb(pitch_st, formant_mode, tempo=1.0):
    return f"rubberband=pitch={2 ** (pitch_st / 12):.5f}:tempo={tempo}:formant={formant_mode}:pitchq=quality"


def figur_filter(p):
    ketten = []
    f, pit = p.get("formant", 0), p["pitch"]
    # Schritt 1: Formanten (und Tonhoehe) um f verschieben
    if f:
        ketten.append(rb(f, "shifted"))
    # Schritt 2: Rest der Tonhoehe + Tempo, Formanten bleiben
    if pit - f or p.get("tempo", 1.0) != 1.0:
        ketten.append(rb(pit - f, "preserved", p.get("tempo", 1.0)))
    ketten += p.get("eq", []) + p.get("fx", [])
    ketten.append(f"loudnorm=I={LAUTHEIT}:TP=-2:LRA=11")
    return ",".join(ketten)


def finde_aufnahmen(ordner):
    gefunden = {}
    for d in sorted(ordner.iterdir()):
        if d.is_file() and d.name[:1] in NUMMER and d.name[1:2] in "-_ .":
            gefunden[NUMMER[d.name[0]]] = d
    return gefunden


def schreibe(wav_in, filt, ziel_wav):
    ff("-i", wav_in, "-af", filt, "-ar", 44100, "-ac", 1, ziel_wav)
    ff("-i", ziel_wav, "-codec:a", "libmp3lame", "-q:a", 3, ziel_wav.with_suffix(".mp3"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eingabe", default=HIER / "aufnahmen", type=Path)
    ap.add_argument("--ausgabe", default=HIER / "varianten", type=Path)
    ap.add_argument("--figur", help="nur diese Figuren, kommagetrennt, z. B. kip,moss")
    a = ap.parse_args()
    a.eingabe, a.ausgabe = a.eingabe.resolve(), a.ausgabe.resolve()
    if not a.eingabe.is_dir():
        sys.exit(f"Eingabeordner fehlt: {a.eingabe}")
    aufn = finde_aufnahmen(a.eingabe)
    if not aufn:
        sys.exit(f"Keine Aufnahmen (0-normal, 1-kip ... 5-moss) in {a.eingabe}")
    a.ausgabe.mkdir(parents=True, exist_ok=True)
    nur = a.figur.split(",") if a.figur else None
    reihe = []  # (Name, mp3-Pfad) fuer alle-figuren
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        if "normal" in aufn:
            n = t / "normal.wav"
            ff("-i", aufn["normal"], "-af", basis_filter(), "-ar", 44100, "-ac", 1, n)
            schreibe(n, "anull", a.ausgabe / "normal.wav")
            reihe.append("normal")
        for fig in ORDER:
            if nur and fig not in nur:
                continue
            if fig not in aufn:
                print(f"uebersprungen (keine Aufnahme): {fig}")
                continue
            basis = t / f"{fig}-basis.wav"
            ff("-i", aufn[fig], "-af", basis_filter(), "-ar", 44100, "-ac", 1, basis)
            for v, p in PRESETS[fig].items():
                name = f"{fig}-{v}"
                schreibe(basis, figur_filter(p), a.ausgabe / f"{name}.wav")
                reihe.append(name)
                print("ok:", name)
        # alle-figuren.mp3: Ansage entfaellt, nur Reihenfolge normal, kip-A, kip-B, ...
        stille = t / "stille.wav"
        ff("-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", PAUSE_S, stille)
        liste = t / "liste.txt"
        zeilen = []
        for n in reihe:
            zeilen += [f"file '{(a.ausgabe / (n + '.wav')).as_posix()}'", f"file '{stille.as_posix()}'"]
        liste.write_text("\n".join(zeilen), encoding="utf-8")
        gesamt = a.ausgabe / "alle-figuren.wav"
        ff("-f", "concat", "-safe", 0, "-i", liste, "-ar", 44100, "-ac", 1, gesamt)
        ff("-i", gesamt, "-codec:a", "libmp3lame", "-q:a", 3, a.ausgabe / "alle-figuren.mp3")
        gesamt.unlink()
    print("Reihenfolge in alle-figuren.mp3:", ", ".join(reihe))


if __name__ == "__main__":
    main()
