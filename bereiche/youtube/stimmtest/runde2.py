#!/usr/bin/env python3
"""Stimmtest Stapelstadt, Runde 2: Kokoro ohne Verbiegen + Parler-TTS Mini.

Aufruf (portables Python auf D:):
  D:\\Programme\\python312\\python.exe runde2.py kokoro [--figur nubo,moss]   (+ ki-kip-final)
  D:\\Programme\\python312\\python.exe runde2.py parler [--figur fiep]

Ausgabe in varianten/: kokoro-<figur>-1/2, parler-<figur>-1/2, ki-kip-final (.wav + .mp3).
Nachbearbeitung nur: Hochpass 70 Hz, Lautheit -18 LUFS. Kein Pitch/Formant/Modulation.
Parler: Seeds fest (SEEDS), Beschreibungen ohne Namen echter Sprecher.
"""
import argparse, os, sys, tempfile, time
from pathlib import Path

HIER = Path(__file__).resolve().parent
os.environ.setdefault("HF_HOME", r"D:\hf-cache")
os.environ.setdefault("TMP", r"D:\Downloads")
os.environ.setdefault("TEMP", r"D:\Downloads")
sys.path.insert(0, str(HIER))
if "parler" in sys.argv[1:2]:
    sys.path.insert(0, r"D:\Programme\parler\lib")  # eigene numpy/torch/soundfile fuer Parler
sys.path.append(r"D:\Programme\kokoro\lib")  # sonst numpy/soundfile von Kokoro
import numpy as np
import soundfile as sf
import stimmen
from ki_stimmen import saetze_lesen, PAUSE, ORDER, KI_PRESETS

SR_OUT = 44100
KOKORO = Path(r"D:\Programme\kokoro")
PARLER = Path(r"D:\Programme\parler")

# --- Kokoro: Text mit Zoegern/Pausen ueber Satzzeichen, Tempo nahe 1.0, kein Verbiegen
KOKORO_TEXT = {
    "nubo": [
        "That's... crooked. Two millimeters. I— I measured it. Twice.",
        "We're pretty high up, right? Very... high. I'm, um, not looking down.",
        "Kip, that's not a plan. That's... a feeling. With a rope.",
    ],
    "rakel": [
        "Click. Hear that? That's what a block sounds like... when it fits.",
        "Nice try. Really. I would've just... done everything differently.",
        "I don't need help. I just need... a moment.",
    ],
    "fiep": [
        "Hee-hee! Mine! No, yours! No, no, no... mine!",
        "Whooosh! Faster, faster! Again, again, again!",
        "I didn't take anything! I just borrowed it. Forever!",
    ],
    "moss": [
        "You came fast. ... I was already here.",
        "The stack is listening. ... Are you, listening, to it?",
        "Not up. ... Down is where everything begins.",
    ],
}
KOKORO_VAR = {
    "nubo": [dict(voice="am_adam", speed=0.95, lang="en-us"), dict(voice="am_echo", speed=0.97, lang="en-us")],
    "rakel": [dict(voice="af_sarah", speed=0.95, lang="en-us"), dict(voice="bf_isabella", speed=0.95, lang="en-gb")],
    "fiep": [dict(voice="af_nova", speed=1.10, lang="en-us"), dict(voice="af_sky", speed=1.08, lang="en-us")],
    "moss": [dict(voice="bf_lily", speed=0.92, lang="en-gb"), dict(voice="bf_alice", speed=0.92, lang="en-gb")],
}
PAUSE2 = {"nubo": 0.7, "rakel": 0.9, "fiep": 0.4, "moss": 1.4}

# --- Parler: Beschreibung + Seed pro Variante (reproduzierbar)
PARLER_VAR = {
    "nubo": [
        ("A young man speaks in a soft, slightly nervous voice at a moderate pace, hesitant and careful, with a mid-low pitch. Very close-sounding recording, no background noise.", 101),
        ("A young man with a gentle, anxious delivery, quiet and a little breathy, speaking carefully with small pauses. Clear, close recording, no background noise.", 102),
    ],
    "rakel": [
        ("A woman in her twenties speaks calmly with a dry, cool and controlled delivery, slightly slow, low-mid pitch, monotone with subtle irony. Very clear, close recording, no background noise.", 201),
        ("A confident young woman speaks in a quiet, composed and slightly sarcastic way, measured pace, smooth voice. Very close-sounding recording, no background noise.", 202),
    ],
    "fiep": [
        ("A young woman speaks with a high pitch, a playful, giggly and very animated delivery, fast speed, light and breathy. Very clear, close recording, no background noise.", 301),
        ("A cheerful girl with a bright, high-pitched, bubbly and energetic voice, speaking quickly and laughing a little. Clear, close recording, no background noise.", 302),
    ],
    "moss": [
        ("A very old woman speaks slowly and softly with a warm, low, slightly raspy voice, long pauses, very close-sounding recording, no background noise.", 401),
        ("An elderly woman speaks very slowly in a deep, gentle, gravelly whisper-like voice, calm and wise, with long pauses. Very close recording, no background noise.", 402),
    ],
}


def nachbearbeiten(roh, ziel):
    stimmen.ff("-i", roh, "-af", f"highpass=f=70,loudnorm=I={stimmen.LAUTHEIT}:TP=-2:LRA=11",
               "-ar", SR_OUT, "-ac", 1, ziel)
    stimmen.ff("-i", ziel, "-codec:a", "libmp3lame", "-q:a", 3, ziel.with_suffix(".mp3"))


def kokoro(figuren, aus):
    sys.path.insert(0, str(KOKORO / "lib"))
    from kokoro_onnx import Kokoro
    k = Kokoro(str(KOKORO / "modelle" / "kokoro-v1.0.onnx"), str(KOKORO / "modelle" / "voices-v1.0.bin"))
    vorh = set(k.get_voices())
    with tempfile.TemporaryDirectory(dir=r"D:\Downloads") as t:
        t = Path(t)
        jobs = []
        if "kip" in figuren:  # feste Kip-Stimme
            p = KI_PRESETS["kip"][1]
            jobs.append(("ki-kip-final", saetze_lesen()["kip"], p["voice"], p["speed"], p["lang"], PAUSE["kip"]))
        for f in figuren:
            for nr, p in enumerate(KOKORO_VAR.get(f, []), 1):
                if p["voice"] not in vorh:
                    print("Stimme fehlt:", p["voice"]); continue
                jobs.append((f"kokoro-{f}-{nr}", KOKORO_TEXT[f], p["voice"], p["speed"], p["lang"], PAUSE2[f]))
        for name, saetze, voice, speed, lang, pause in jobs:
            t0, teile, sr = time.time(), [], 24000
            for s in saetze:
                a, sr = k.create(s, voice=voice, speed=speed, lang=lang)
                teile += [a, np.zeros(int(sr * pause), dtype=a.dtype)]
            roh = t / f"{name}.wav"
            sf.write(roh, np.concatenate(teile[:-1]), sr)
            nachbearbeiten(roh, aus / f"{name}.wav")
            print(f"ok: {name} ({voice}, {speed}) {time.time() - t0:.1f} s")


def parler(figuren, aus):
    sys.path.insert(0, str(PARLER / "lib"))
    import torch
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer
    torch.set_num_threads(max(1, os.cpu_count() or 2))
    mid = "parler-tts/parler-tts-mini-v1"
    modell = ParlerTTSForConditionalGeneration.from_pretrained(mid)
    tok = AutoTokenizer.from_pretrained(mid)
    sr = modell.config.sampling_rate
    saetze = saetze_lesen()
    with tempfile.TemporaryDirectory(dir=r"D:\Downloads") as t:
        t = Path(t)
        for f in figuren:
            for nr, (beschr, seed) in enumerate(PARLER_VAR.get(f, []), 1):
                t0, teile = time.time(), []
                d = tok(beschr, return_tensors="pt")
                for i, s in enumerate(saetze[f]):
                    torch.manual_seed(seed)  # gleicher Seed pro Satz = gleiche Stimmlage
                    p = tok(s.replace("...", ","), return_tensors="pt")
                    with torch.no_grad():
                        g = modell.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                                            prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask,
                                            do_sample=True, temperature=1.0)
                    a = g.cpu().numpy().squeeze().astype("float32")
                    teile += [a, np.zeros(int(sr * PAUSE2[f]), dtype="float32")]
                roh = t / f"parler-{f}-{nr}.wav"
                sf.write(roh, np.concatenate(teile[:-1]), sr)
                nachbearbeiten(roh, aus / f"parler-{f}-{nr}.wav")
                print(f"ok: parler-{f}-{nr} seed {seed} {time.time() - t0:.1f} s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("engine", choices=["kokoro", "parler"])
    ap.add_argument("--figur", default="kip,nubo,rakel,fiep,moss")
    a = ap.parse_args()
    aus = HIER / "varianten"
    figs = a.figur.split(",")
    (kokoro if a.engine == "kokoro" else parler)(figs, aus)
