# "La mosca": dialogue sketch. A light pizzicato bed (new theme, C major, 4/4) + effects under the character voices.
# python3 mix_f.py  -> mix_raw.wav (then loudnorm to -14 LUFS in assemble_f.py)
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; TL = json.load(open("../src/timeline.json")); FR = TL["total"]; TOTAL = FR / 30; N = int(TOTAL * SR)
L = TL["lines"]; B = {k: v["f"] for k, v in TL["beats"].items()}
wf = lambda i, k: round(L[i]["words"][k]["t"] * 30)
rng = np.random.default_rng(11)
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
tt = np.arange(N) / SR
semi = lambda k: 261.63 * 2 ** (k / 12)
# ---------- instruments ----------
def pizz(f, dur=0.35):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for h in range(1, 8): s += np.sin(2 * np.pi * f * h * t + h * 0.7) * np.exp(-t * (9 + 5 * h)) / h ** 1.2
    return s * np.minimum(1, t / 0.002) * 0.5
def xylo(f, dur=0.4):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 30) + 0.2 * np.sin(2 * np.pi * f * 2 * t)) * env(n, 0.001, 0.11) * 0.4
def bass(f, dur): n = int(dur * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)) * env(n, 0.004, 0.16)
def shaker(g=1.0): n = int(0.06 * SR); return hp(rng.standard_normal(n), 7000) * env(n, 0.001, 0.014) * g
def clave(): n = int(0.08 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * 1900 * t) * env(n, 0.0005, 0.012)
def choir(fs, dur):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        for d in (0.994, 1, 1.007): s += ((t * f * d + rng.random()) % 1) * 2 - 1
    s = bp(s, 600, 1100) + bp(s, 1000, 1400) * 0.6 + bp(s, 2400, 3000) * 0.25
    return s * np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.5) * (1 + 0.08 * np.sin(2 * np.pi * 5.2 * t)) * 0.12
# ---------- music: 112 bpm, 8-bar loop ----------
q = 60 / 112; e8 = q / 2; bar = 4 * q
prog = [(0, [4, 7, 12]), (0, [4, 7, 12]), (5, [5, 9, 12]), (7, [7, 11, 14]), (0, [4, 7, 12]), (-3, [0, 4, 9]), (2, [5, 9, 14]), (7, [7, 11, 17])]
mel = [[12, None, 16, 19, None, 16, 12, None], [14, 16, None, 12, None, None, 7, None], [17, None, 21, 24, None, 21, 17, None], [19, 17, None, 14, None, 11, None, None],
       [12, None, 16, 19, None, 16, 24, None], [21, 19, None, 16, None, None, 12, None], [14, None, 17, 21, 19, 17, 14, None], [19, None, 23, None, 24, None, None, None]]
mus = np.zeros(N); perc = np.zeros(N)
for b in range(int(TOTAL / bar) + 1):
    t0 = b * bar; root, ch = prog[b % 8]
    for k in (0, 2): at(mus, bass(semi(root - 24 + (7 if k else 0)), q * 0.9), t0 + k * q, 0.9)
    for k in (1, 3):
        for j, kk in enumerate(ch): at(mus, pizz(semi(kk - 12)), t0 + k * q + j * 0.005, 0.32)
    for i, m in enumerate(mel[b % 8]):
        if m is not None: at(mus, xylo(semi(m)), t0 + i * e8, 0.5)
    for i in range(8): at(perc, shaker(1.0 if i % 2 == 0 else 0.5), t0 + i * e8, 0.4)
    at(perc, clave(), t0 + 1.5 * q, 0.25); at(perc, clave(), t0 + 3 * q, 0.25)
# sections (frame a, b, music gain, percussion gain): the bed stops for the wait and comes back at "Veras"
V = L["L7"]["f0"]
SEC = [(0, L["L4"]["f0"] - 2, 1.0, 1.0), (L["L4"]["f0"] - 2, V - 4, 0.0, 0.0), (V - 4, B["runway"][0], 1.0, 1.0), (B["runway"][0], L["L10"]["f0"] - 2, 0.45, 0.0), (L["L10"]["f0"] - 2, FR, 1.0, 1.0)]
gm = np.zeros(N); gp = np.zeros(N)
for a, b, g1, g2 in SEC: m_ = (tt >= F(a)) & (tt < F(b)); gm[m_] = g1; gp[m_] = g2
mus = mus * lp(gm, 6) + perc * lp(gp, 6) * 0.5
pad = np.zeros(N)
at(pad, choir([semi(-12), semi(-5), semi(0)], 1.1), F(L["L4"]["f0"]), 0.5)          # Espera...
at(pad, choir([semi(0), semi(4), semi(7), semi(12)], 1.4), F(V - 2), 0.8)           # Veras
# ---------- effects ----------
sfx = np.zeros(N)
def thud(f=90, d=0.25):
    n = int(d * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t * np.exp(-t * 6)) * env(n, 0.001, 0.07) + lp(rng.standard_normal(n), 1500) * env(n, 0.001, 0.02) * 0.6
def whoosh(d=0.32, lo=400, hi=2600): n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), lo, hi) * np.sin(np.pi * t / d) ** 2 * 0.5
def clink(fs=(2650, 3910, 5200), d=0.06): n = int(0.35 * SR); t = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * t) for f in fs) / len(fs) * env(n, 0.001, d) * 0.4
def sparkle():
    out = np.zeros(int(0.7 * SR))
    for i, f in enumerate((3136, 3951, 4699, 6272, 7902)): at(out, clink((f, f * 2.01), 0.09), i * 0.055, 0.5)
    return out
def pop(): n = int(0.12 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (500 + 1800 * t / 0.12) * t) * env(n, 0.001, 0.03) * 0.6
def boing(): n = int(0.3 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (300 + 500 * t) * t) * env(n, 0.002, 0.07) * 0.5
def ding(f=1318): n = int(0.9 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * env(n, 0.002, 0.3) * 0.3
def beep(f=1500, d=0.05): n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.004) * np.minimum(1, (d - t) / 0.008) * 0.3
def buzz(d, f0=210):   # the fly
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + 30 * np.sin(2 * np.pi * 3.1 * t) + 14 * np.sin(2 * np.pi * 11 * t)
    return lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 1800) * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * t)) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.12) * 0.18
def step(g=1.0): n = int(0.09 * SR); return (lp(rng.standard_normal(n), 900) * env(n, 0.001, 0.018) + hp(rng.standard_normal(n), 3000) * env(n, 0.001, 0.006) * 0.3) * g
def whistle(notes, d=0.2):
    out = np.zeros(int((len(notes) * d + 0.3) * SR))
    for i, k in enumerate(notes):
        if k is None: continue
        n = int(d * 0.9 * SR); t = np.arange(n) / SR; f = semi(k + 24) * (1 + 0.006 * np.sin(2 * np.pi * 6 * t))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) + bp(rng.standard_normal(n), 2000, 5000) * 0.05
        at(out, s * np.minimum(1, t / 0.02) * np.minimum(1, (d * 0.9 - t) / 0.04) * 0.25, i * d)
    return out
def stream(d):   # water on porcelain
    n = int(d * SR); t = np.arange(n) / SR
    return (bp(rng.standard_normal(n), 1800, 6500) * (0.7 + 0.3 * lp(np.abs(rng.standard_normal(n)), 30) * 6) + bp(rng.standard_normal(n), 500, 1100) * 0.35) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.1) * 0.22
def drip(): n = int(0.08 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (900 + 2600 * t / 0.08) * t) * env(n, 0.001, 0.02) * 0.4
def slide_down(d=0.6, f0=1500, f1=260): n = int(d * SR); t = np.arange(n) / SR; f = f0 * (f1 / f0) ** (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05) * 0.3
def jet(d, rise=True):
    n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); k = t / d if rise else 1 - t / d
    whine = np.sin(2 * np.pi * np.cumsum(1400 + 1600 * k) / SR) * 0.05
    return (lp(x, 500) * 1.4 + bp(x, 1500, 4500) * 0.35 + whine) * (0.15 + 0.85 * k) ** 1.5 * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.15) * 0.5
def screech(d=0.45):
    n = int(d * SR); t = np.arange(n) / SR; f = 1900 - 500 * t / d + 60 * np.sin(2 * np.pi * 23 * t)
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 + bp(rng.standard_normal(n), 1500, 4000) * 0.5) * np.minimum(1, t / 0.01) * np.exp(-t / 0.2) * 0.5
def bone(f, dur, bend=0.0):
    n = int(dur * SR); t = np.arange(n) / SR; ff = f * (1 - bend * t / dur); ph = 2 * np.pi * np.cumsum(ff) / SR
    s = sum(np.sin(ph * h) / h for h in range(1, 7)); return lp(s, 1500) * np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.06) * 0.22
# 1 the shout, the fly, the whip along the row
at(sfx, thud(80, 0.3), F(2), 1.0)
m0 = wf("L1", 3) + 2; at(sfx, ding(1760), F(m0), 0.6); at(sfx, buzz(0.3), F(m0), 0.8)
t0 = wf("L1", 5); at(sfx, whoosh(0.5, 300, 3000), F(t0), 1.0); at(sfx, thud(120, 0.15), F(t0 + 15), 0.5)
# 2 one by one
for k, i in enumerate((3, 4, 5)): at(sfx, pop(), F(wf("L2", i)), 0.7); at(sfx, beep((1047, 1175, 1318)[k], 0.07), F(wf("L2", i)), 0.6)
# 3 clean toilets! the floor
at(sfx, thud(90, 0.25), F(L["L3"]["f0"]), 0.9)
mi = wf("L3", 4) - 1; at(sfx, whoosh(0.3, 200, 1500), F(mi), 0.8)
for k in range(5): at(sfx, drip(), F(mi + 8 + k * 6), 0.6)
at(sfx, bone(196, 0.5, 0.35), F(mi + 6), 0.7)
# 4 wait... and watch
at(sfx, pop(), F(L["L4"]["f0"] + 1), 0.6)
# 5 the traveller walks in whistling
e0 = B["enter"][0]
for f in np.arange(e0 + 2, e0 + 38, 7.5): at(sfx, step(), F(f), 0.9)
at(sfx, whistle([7, 12, 16, 12, 14, 11, 7, None], 0.17), F(e0 + 2), 0.9)
# 6 got you...: lock-on
f5 = L["L5"]["f0"] - 1; at(sfx, thud(60, 0.4), F(f5), 0.9); at(sfx, choir([semi(-12), semi(-11)], 0.9), F(f5), 0.6)
# 7 the target
a0 = B["aim"][0] + 4; hit = a0 + 15
for k, f in enumerate((a0, a0 + 5, a0 + 9, a0 + 12, a0 + 14)): at(sfx, beep(1200 + 150 * k, 0.045), F(f), 0.8)
at(sfx, beep(2400, 0.25), F(hit), 0.7); at(sfx, stream((L["L6"]["f0"] - 2 - hit) / 30), F(hit), 1.0); at(sfx, sparkle(), F(hit + 4), 0.6)
# 9 Veras ... and does not aim
at(sfx, ding(1568), F(V - 1), 0.5); ap = wf("L7", 10); at(sfx, sparkle(), F(ap + 2), 0.7); at(sfx, pop(), F(ap), 0.6)
# 10 the row
r0 = B["row"][0]; at(sfx, whoosh(1.0, 300, 1800), F(r0), 0.5)
for i in range(5): at(sfx, beep(1200 + 120 * i, 0.05), F(r0 + i * 2 + 3), 0.6); at(sfx, stream(0.6), F(r0 + 10 + i * 2), 0.45)
at(sfx, sparkle(), F(r0 + 22), 0.6)
# 11 the chart, flies everywhere
f8 = L["L8"]["f0"]; at(sfx, pop(), F(f8), 0.8); at(sfx, slide_down(0.62), F(f8 + 6), 0.6); at(sfx, ding(2093), F(f8 + 25), 0.5)
qf = wf("L8", 7) - 2; at(sfx, thud(100, 0.2), F(qf + 1), 0.9); at(sfx, sparkle(), F(qf + 3), 0.8); at(sfx, ding(1318), F(qf + 2), 0.4)
# 12-14 the runway, the pilot, touchdown on the fly
rw = B["runway"][0]; td = B["land"][0] + 9
at(sfx, jet((td - rw) / 30, True), F(rw), 1.0)
p0 = L["L9"]["f0"] - 1
for k in range(4): at(sfx, beep(880, 0.06), F(p0 + 2 + k * 5), 0.5)
at(sfx, thud(55, 0.5), F(td), 1.2); at(sfx, screech(), F(td), 1.0); at(sfx, screech(0.3), F(td + 5), 0.5); at(sfx, jet((L["L10"]["f0"] - 2 - td) / 30, False), F(td), 0.9)
at(sfx, buzz(0.35, 150), F(td + 6), 0.6)
# 15 Jos: the postcard, the shrug
am = wf("L10", 7) - 3; at(sfx, pop(), F(am), 0.7); at(sfx, ding(1760), F(am + 2), 0.4)
tv = wf("L10", 13) - 2; at(sfx, boing(), F(tv), 0.6)
at(sfx, buzz(0.5), F(B["end"][0] - 2), 0.7)
# ---------- mix: voices on top, music ducked under them ----------
venv = lp(np.abs(voice), 8); duck = 1 - 0.6 * np.clip(venv / (np.percentile(venv, 90) + 1e-9), 0, 1)
m = mus / (np.max(np.abs(mus)) + 1e-9) * 0.17 * duck + pad / (np.max(np.abs(pad)) + 1e-9) * 0.14 * (0.6 + 0.4 * duck)
s = sfx / (np.max(np.abs(sfx)) + 1e-9) * 0.42 * 10 ** (-5 / 20)
mix = voice * 0.85 + m + s
fade = np.ones(N); fade[-int(0.25 * SR):] = np.linspace(1, 0, int(0.25 * SR)); mix *= fade
mix = np.tanh(mix * 1.1) / 1.1
sf.write("mix_raw.wav", np.stack([mix, mix], 1), SR); sf.write("music.wav", m, SR); sf.write("sfx.wav", s, SR)
print("ok", round(N / SR, 2), "s; voice rms", round(float(np.sqrt((voice ** 2).mean())), 4), "music rms", round(float(np.sqrt((m ** 2).mean())), 4), "sfx rms", round(float(np.sqrt((s ** 2).mean())), 4))
