"""Original upbeat BGM (synthesized, copyright-free) + quiz SFX, 13.5 s."""
import sys, wave
import numpy as np

SR = 44100
COUNT = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
TOTAL = float(sys.argv[3]) if len(sys.argv) > 3 else 13.5
BPM = 120
BEAT = 60 / BPM            # 0.5 s, so 2 beats per countdown second
rng = np.random.default_rng(7)
out = np.zeros(int((TOTAL + 1) * SR))

def t_(d): return np.arange(int(d * SR)) / SR
def add(at, sig, vol=1.0):
    i = int(at * SR); n = min(len(sig), len(out) - i)
    if n > 0: out[i:i + n] += sig[:n] * vol
def midi(n): return 440 * 2 ** ((n - 69) / 12)

def kick():
    t = t_(0.35); f = 45 + 90 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
def clap():
    t = t_(0.18); n = rng.standard_normal(len(t)); n = np.diff(n, prepend=0)
    return n * np.exp(-t * 28) * 0.5
def hat(open_=False):
    t = t_(0.12 if open_ else 0.04); n = np.diff(rng.standard_normal(len(t)), prepend=0)
    return n * np.exp(-t * (25 if open_ else 90)) * 0.25
def bass(note, d):
    t = t_(d); f = midi(note)
    s = np.tanh(2.2 * np.sin(2 * np.pi * f * t)) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    return s * np.minimum(1, t * 200) * np.exp(-t * 3) * 0.35
def pluck(notes, d=0.22):
    t = t_(d); s = 0
    for n in notes:
        f = midi(n); s = s + sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 2, 3))
    return s / len(notes) * np.exp(-t * 14) * 0.28
def mallet(note, d=0.3):
    t = t_(d); f = midi(note)
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 4 * f * t)) * np.exp(-t * 11) * 0.3

# progression C - G - Am - F (one bar = 4 beats = 2 s)
CH = {"C": (48, [60, 64, 67]), "G": (43, [59, 62, 67]), "Am": (45, [60, 64, 69]), "F": (41, [60, 65, 69])}
prog = (["C", "G", "Am", "F"] * 3)[:int(np.ceil(COUNT / (4 * BEAT)))]
melody = [72, 76, 79, 76, 74, 71, 74, 79, 76, 72, 69, 72, 77, 76, 74, 72, 76, 79, 84, 79]

for bar, name in enumerate(prog):                     # 0..10 s
    root, tri = CH[name]; b0 = bar * 4 * BEAT
    for b in range(4):
        tb = b0 + b * BEAT
        if tb >= COUNT - 1e-6: break
        add(tb, kick(), 0.9)
        if b in (1, 3): add(tb, clap(), 0.8)
        add(tb, hat(), 1); add(tb + BEAT / 2, hat(b == 3), 1)
        add(tb, bass(root, BEAT * 0.45)); add(tb + BEAT / 2, bass(root + 12, BEAT * 0.4), 0.8)
        add(tb + BEAT / 2, pluck(tri), 1)                       # off-beat "skank"
        add(tb, mallet(melody[(bar * 4 + b) % len(melody)]), 1 if bar < 4 else 0.7)

# 10.0 s: buzzer + stop ; 10.7 s: happy outro
t = t_(0.45); add(COUNT, (np.sign(np.sin(2 * np.pi * 140 * t)) * 0.5 + np.sin(2 * np.pi * 280 * t) * 0.3) * np.exp(-t * 4), 0.35)
o0 = COUNT + 0.45
for i, name in enumerate(["F", "G", "C"]):
    root, tri = CH[name]; tb = o0 + i * BEAT
    add(tb, kick(), 0.8); add(tb, bass(root, 0.4)); add(tb, pluck([n + 12 for n in tri], 0.35), 1.1)
for j, n in enumerate([72, 76, 79, 84]):
    add(o0 + 3 * BEAT + j * 0.09, mallet(n, 0.9), 1.2)
add(o0 + 3 * BEAT, pluck([72, 76, 79], 1.6), 1.2)
for i in range(4): add(o0 + 3 * BEAT + 0.5 + i * BEAT * 0.5, hat(True), 0.6)

# countdown ticks (quiet, on top)
tk = t_(0.06)
for s in range(int(COUNT)):
    f = 2000 if s >= COUNT - 3 else 1500
    add(s, np.sin(2 * np.pi * f * tk) * np.exp(-tk * 70), 0.18)

x = out[:int(TOTAL * SR)]
fade = int(0.4 * SR); x[-fade:] *= np.linspace(1, 0, fade)
x = np.tanh(x * 1.3)                      # gentle glue
x = x / np.max(np.abs(x)) * 0.89          # about -1 dBFS peak
pcm = (x * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("rms dBFS", round(20 * np.log10(np.sqrt(np.mean(x ** 2))), 1))
