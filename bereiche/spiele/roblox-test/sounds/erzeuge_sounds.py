"""Erzeugt die Soundeffekte fuer Up Together v0.6 (nur Standardbibliothek).
Aufruf: python erzeuge_sounds.py   (schreibt WAV neben das Skript). Mono, 22050 Hz, 16 Bit."""
import wave, math, struct, random, os

SR = 22050
random.seed(7)
HIER = os.path.dirname(os.path.abspath(__file__))

def speichern(name, samples, gain=0.8):
    peak = max(1e-9, max(abs(s) for s in samples))
    daten = b"".join(struct.pack("<h", int(max(-1, min(1, s / peak * gain)) * 32767)) for s in samples)
    with wave.open(os.path.join(HIER, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(daten)

def n(dauer): return int(SR * dauer)

def huell(i, total, a=0.005, r=0.5):
    t = i / SR; d = total / SR
    att = min(1, t / a) if a > 0 else 1
    rel = max(0, 1 - max(0, t - d * (1 - r)) / (d * r))
    return att * rel

def sinus(f0, f1, dauer, a=0.003, r=0.7):
    out = []; ph = 0
    N = n(dauer)
    for i in range(N):
        f = f0 + (f1 - f0) * i / N
        ph += 2 * math.pi * f / SR
        out.append(math.sin(ph) * huell(i, N, a, r))
    return out

def rauschen_tief(dauer, grenze, a=0.003, r=0.8):
    out = []; y = 0; N = n(dauer)
    k = min(1, 2 * math.pi * grenze / SR)
    for i in range(N):
        y += k * (random.uniform(-1, 1) - y)
        out.append(y * huell(i, N, a, r))
    return out

def mische(*spuren):
    L = max(len(s) for s in spuren)
    return [sum(s[i] if i < len(s) else 0 for s in spuren) for i in range(L)]

def hintereinander(*spuren, luecke=0.0):
    out = []
    for s in spuren:
        out += s + [0] * n(luecke)
    return out

def skaliere(s, f): return [x * f for x in s]

def ton_note(f, dauer): return sinus(f, f, dauer, 0.005, 0.6)

# 1 Wurf: kurzes Tick, 900 Hz fallend, 60 ms
speichern("wurf", sinus(900, 500, 0.06, 0.002, 0.8))
# 2 Landung: Thunk, gefiltertes Rauschen + 120 Hz, 120 ms
speichern("landung", mische(skaliere(rauschen_tief(0.12, 400), 1.0), skaliere(sinus(120, 70, 0.12, 0.002, 0.9), 0.9)))
# 3 Perfekt: heller Ping 200 ms
speichern("perfekt", mische(sinus(1568, 1568, 0.2, 0.002, 0.9), skaliere(sinus(2352, 2352, 0.2, 0.002, 0.9), 0.3)))
# 4 Wackeln: Knarren, Rauschen mit Tremolo, 1 s (loop-faehig)
w = rauschen_tief(1.0, 180, 0.0, 0.0001)
speichern("wackeln", [x * (0.6 + 0.4 * math.sin(2 * math.pi * 9 * i / SR)) for i, x in enumerate(w)], 0.5)
# 5 Boe kommt: Rauschen anschwellend 2 s
b = rauschen_tief(2.0, 900, 0.0, 0.0001)
speichern("boe_kommt", [x * (i / len(b)) ** 1.5 for i, x in enumerate(b)], 0.7)
# 6 Boe/Puls: Wusch 0.5 s (Rauschen, Filter faehrt hoch und runter)
N = n(0.5); y = 0; o = []
for i in range(N):
    p = i / N; k = 0.02 + 0.25 * math.sin(math.pi * p)
    y += k * (random.uniform(-1, 1) - y)
    o.append(y * math.sin(math.pi * p) ** 1.5)
speichern("boe", o, 0.7)
# 7 Einsturz: Reihe Thunks plus Rumpeln, 1.5 s
einsturz = [0] * n(1.5)
for t0 in [0.0, 0.12, 0.25, 0.4, 0.55, 0.75, 0.95]:
    th = mische(rauschen_tief(0.14, 300), skaliere(sinus(90, 50, 0.14, 0.002, 0.9), 0.9))
    th = skaliere(th, 1.0 - t0 * 0.4)
    s = n(t0)
    for i, x in enumerate(th):
        einsturz[s + i] += x
rumpel = rauschen_tief(1.5, 120, 0.02, 0.6)
speichern("einsturz", mische(einsturz, skaliere(rumpel, 2.5)))
# 8 Meilenstein: aufsteigender Zweiklang 250 ms
speichern("meilenstein", hintereinander(ton_note(660, 0.11), ton_note(880, 0.14)))
# 9 Sieg: Fanfare C-E-G 1 s
speichern("sieg", hintereinander(ton_note(523, 0.18), ton_note(659, 0.18), mische(ton_note(784, 0.64), skaliere(ton_note(1047, 0.64), 0.4))))
# 10 Niederlage: fallender Zweiklang 0.7 s
speichern("niederlage", hintereinander(ton_note(392, 0.3), ton_note(262, 0.4)))
# 11 Countdown: Beep 440 Hz; Start: 880 Hz
speichern("countdown", ton_note(440, 0.18))
speichern("countdown_start", ton_note(880, 0.35))
# v1.1 (Hooks in Config.Sounds: combo_ping, gust_warnung, brace, reflect, curveball, checkpoint, swap)
# combo_ping: kurzer heller Doppelping 150 ms
speichern("combo_ping", hintereinander(ton_note(1175, 0.06), ton_note(1568, 0.09)))
# gust_warnung: dumpfer Doppelton, 2 x 180 ms
speichern("gust_warnung", hintereinander(ton_note(330, 0.18), ton_note(330, 0.18), luecke=0.08))
# brace: kurzer tiefer Schlag + Klick 140 ms
speichern("brace", mische(sinus(200, 110, 0.14, 0.002, 0.8), skaliere(rauschen_tief(0.14, 900, 0.001, 0.6), 0.5)))
# reflect: aufsteigender Glissando-Ping 300 ms
speichern("reflect", mische(sinus(600, 1800, 0.3, 0.003, 0.6), skaliere(sinus(1200, 3600, 0.3, 0.003, 0.6), 0.25)))
# curveball: wackelnder Ton (Vibrato) 400 ms
speichern("curveball", [math.sin(2 * math.pi * 440 * i / SR + 6 * math.sin(2 * math.pi * 12 * i / SR)) * (1 - i / n(0.4)) for i in range(n(0.4))])
# checkpoint: Dreiklang aufwaerts 300 ms
speichern("checkpoint", hintereinander(ton_note(523, 0.09), ton_note(659, 0.09), ton_note(784, 0.14)))
# swap: zwei kurze Klicks 120 ms
speichern("swap", hintereinander(sinus(700, 500, 0.04, 0.001, 0.8), sinus(500, 700, 0.05, 0.001, 0.8), luecke=0.03))
print("fertig")

# v1.2 (Hooks in Config.Sounds: emote, mega_warnung, mega, award, rematch)
# emote: kurzes freundliches Doppel-Pling 150 ms
speichern("emote", hintereinander(ton_note(880, 0.05), ton_note(1175, 0.09)))
# mega_warnung: tiefes Brummen mit steigendem Ton, 1,2 s
speichern("mega_warnung", mische(skaliere(sinus(90, 220, 1.2, 0.05, 0.4), 1.0), skaliere(rauschen_tief(1.2, 300, 0.05, 0.4), 0.5)))
# mega: Windstoss 900 ms
speichern("mega", mische(skaliere(rauschen_tief(0.9, 900, 0.1, 0.6), 1.0), skaliere(sinus(160, 60, 0.9, 0.05, 0.6), 0.6)))
# award: Fanfare aufwaerts 400 ms
speichern("award", hintereinander(ton_note(523, 0.08), ton_note(659, 0.08), ton_note(784, 0.08), ton_note(1047, 0.18)))
# rematch: zwei Klicks aufwaerts 120 ms
speichern("rematch", hintereinander(sinus(500, 700, 0.04, 0.001, 0.8), sinus(700, 950, 0.05, 0.001, 0.8), luecke=0.02))
