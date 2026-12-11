# "El cerdito": one voice and effects, NO music (user's note of 2026-12-11: the reference has no music behind).
# python3 mix_c.py -> mix_raw.wav (loudness set to -14 LUFS afterwards with ffmpeg loudnorm)
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; TL = json.load(open("../src/timeline.json")); FR = TL["total"]; N = int(FR / 30 * SR)
rng = np.random.default_rng(23)
v, vsr = sf.read("voice.wav"); assert vsr == SR
voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, hi, o=2): return sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x)
def hp(x, lo, o=2): return sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def at(buf, sig, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(sig))
    if 0 <= i < len(buf): buf[i:j] += g * sig[:j - i]
F = lambda f: f / 30
def thud(f=90, d=0.25):
    n = int(d * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t * np.exp(-t * 6)) * env(n, 0.001, 0.07) + lp(rng.standard_normal(n), 1500) * env(n, 0.001, 0.02) * 0.6
def whoosh(d=0.32, lo=400, hi=2600): n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), lo, hi) * np.sin(np.pi * t / d) ** 2 * 0.5
def clink(fs=(2650, 3910, 5200), d=0.06): n = int(0.35 * SR); t = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * t) for f in fs) / len(fs) * env(n, 0.001, d) * 0.4
def coin():   # a coin dropping into ceramic: two bright rings and a hollow tock
    n = int(0.4 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 4100 * t) + 0.7 * np.sin(2 * np.pi * 6230 * t) + 0.4 * np.sin(2 * np.pi * 9100 * t)) * env(n, 0.0005, 0.05) * 0.25 + np.sin(2 * np.pi * 620 * t) * env(n, 0.001, 0.03) * 0.35
def tock(f=700): n = int(0.12 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.4 * t)) * env(n, 0.0005, 0.02) * 0.5
def sparkle(fs=(3136, 3951, 4699, 6272, 7902)):
    out = np.zeros(int(0.7 * SR))
    for i, f in enumerate(fs): at(out, clink((f, f * 2.01), 0.09), i * 0.055, 0.5)
    return out
def pop(k=0): n = int(0.12 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (500 + 250 * k + 1800 * t / 0.12) * t) * env(n, 0.001, 0.03) * 0.6
def ding(f=1318): n = int(0.9 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * env(n, 0.002, 0.3) * 0.3
def drip(): n = int(0.08 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (900 + 2600 * t / 0.08) * t) * env(n, 0.001, 0.02) * 0.4
def paper(d=0.3, g=1.0):   # rustle: crackly bursts of high noise
    n = int(d * SR); t = np.arange(n) / SR; x = hp(rng.standard_normal(n), 2500); m = lp((rng.random(n) > 0.9992).astype(float) * 60, 180)
    return x * np.clip(m, 0, 1.5) * np.sin(np.pi * t / d) ** 0.5 * 0.35 * g
def crash():   # ceramic: a hard crack, a hollow body, then many small tinkles
    n = int(1.3 * SR); out = np.zeros(n); t = np.arange(n) / SR
    k = int(0.25 * SR); out[:k] += hp(rng.standard_normal(k), 1200) * env(k, 0.0005, 0.045) * 1.0
    out += np.sin(2 * np.pi * 180 * t * np.exp(-t * 5)) * np.exp(-t / 0.06) * 0.8 + bp(rng.standard_normal(n), 500, 1500) * np.exp(-t / 0.08) * 0.5
    for i in range(46):
        t0 = abs(rng.normal(0, 0.28)) + 0.01; f = rng.uniform(2200, 8200); m = int(0.2 * SR); tt = np.arange(m) / SR
        at(out, (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.52 * tt)) * env(m, 0.0005, rng.uniform(0.012, 0.05)), t0, rng.uniform(0.12, 0.4) * np.exp(-t0 * 1.6))
    return out
def sniff(): n = int(0.22 * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 900, 3200) * np.sin(np.pi * t / 0.22) ** 2 * (0.5 + 0.5 * t / 0.22) * 0.35
sfx = np.zeros(N)
# A: the hammer goes up
at(sfx, whoosh(0.3, 300, 2200), F(29), 0.8); at(sfx, drip(), F(36), 0.35)
# B: three coins, two pats
for k, f in enumerate((73, 91, 107)): at(sfx, coin(), F(f), 0.9)
for f in (112, 118): at(sfx, tock(540), F(f), 0.55)
# C: counting on the fingers, the first tear
for k, f in enumerate((131, 166, 200)): at(sfx, pop(k), F(f), 0.6)
at(sfx, drip(), F(226), 0.5)
# D: arms up, the pumps, the whip to the map
at(sfx, whoosh(0.25, 500, 3500), F(245), 0.9); at(sfx, sparkle(), F(249), 0.6)
for f in (264, 269): at(sfx, whoosh(0.14, 600, 3000), F(f), 0.45)
at(sfx, whoosh(0.3, 400, 2400), F(294), 0.5)
at(sfx, whoosh(0.42, 250, 3200), F(308), 1.0); at(sfx, sparkle((2637, 3136, 3951, 5274, 6272)), F(319), 0.7); at(sfx, ding(1568), F(320), 0.5)
# E: wind-up and swing
at(sfx, whoosh(0.4, 200, 1500), F(384), 0.7); at(sfx, whoosh(0.2, 500, 4000), F(399), 1.0)
# the smash
at(sfx, crash(), F(405), 1.6); at(sfx, thud(70, 0.35), F(405), 1.2)
for f in (411, 414, 418, 423, 428): at(sfx, clink((rng.uniform(3000, 5000), rng.uniform(5000, 8000)), 0.03), F(f), 0.35)
at(sfx, tock(900), F(417), 0.4)     # the magnet lands
# G: the note
at(sfx, paper(0.25), F(459), 0.9); at(sfx, paper(0.4), F(465), 1.0)
at(sfx, paper(0.2), F(474), 0.7)
# reading: the blow
at(sfx, thud(60, 0.4), F(552), 0.9); at(sfx, ding(988), F(552), 0.25)
at(sfx, paper(0.2), F(592), 0.6)
for f in (608, 613): at(sfx, thud(110, 0.12), F(f), 0.45)   # the heart
# the magnet
at(sfx, sparkle(), F(623), 0.7); at(sfx, tock(1200), F(650), 0.5); at(sfx, whoosh(0.25, 500, 3000), F(652), 0.6)
# the end: tears
for f in (674, 690, 703, 716): at(sfx, drip(), F(f), 0.4)
at(sfx, sniff(), F(706), 0.8)
room = lp(rng.standard_normal(N), 400) * 0.0012
s = sfx / (np.max(np.abs(sfx)) + 1e-9) * 0.5
mix = voice * 0.9 + s + room
fade = np.ones(N); fade[-int(0.2 * SR):] = np.linspace(1, 0, int(0.2 * SR)); mix *= fade
mix = np.tanh(mix * 1.05) / 1.05
sf.write("mix_raw.wav", np.stack([mix, mix], 1), SR); sf.write("sfx.wav", s, SR)
print("ok", round(N / SR, 2), "s; voice rms", round(float(np.sqrt((voice ** 2).mean())), 4), "sfx rms", round(float(np.sqrt((s ** 2).mean())), 4), "peak", round(float(np.max(np.abs(mix))), 3))
