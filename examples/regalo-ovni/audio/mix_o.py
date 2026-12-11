# "El regalo": the cloned voice and effects, NO music (user's note of 2026-12-11: the reference has no music behind).
# python3 mix_o.py -> mix_raw.wav (the loudness is set to -14 LUFS afterwards with ffmpeg volume + limiter)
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
LN = TL["lines"]; BT = {k: v["f"] for k, v in TL["beats"].items()}
L0 = lambda i: LN[i]["f0"]; L1 = lambda i: LN[i]["f1"]
def wf(i, st): return round([w for w in LN[i]["words"] if w["w"].lower().startswith(st)][0]["t"] * 30)
def sweep(f0, f1, d, vib=0.0, vr=7.0, shape=1.0):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (f1 / f0) ** ((t / d) ** shape) * (1 + vib * np.sin(2 * np.pi * vr * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.sin(np.pi * np.minimum(1, t / d)) ** 0.5 * 0.4
def zap(d=0.55):   # electricity: buzzing noise chopped at mains rate, with crackles
    n = int(d * SR); t = np.arange(n) / SR; x = bp(rng.standard_normal(n), 700, 7000) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 52 * t))) + 0.5 * np.sign(np.sin(2 * np.pi * 104 * t + 3 * np.sin(2 * np.pi * 13 * t)))
    cr = lp((rng.random(n) > 0.9985).astype(float) * 40, 3000); return (lp(x, 6000) * 0.5 + hp(rng.standard_normal(n), 3000) * np.clip(cr, 0, 2) * 0.6) * np.minimum(1, t / 0.005) * np.minimum(1, (d - t) / 0.04)
def poof(d=0.6): n = int(d * SR); t = np.arange(n) / SR; return lp(rng.standard_normal(n), 900) * env(n, 0.01, 0.16) * 1.2 + bp(rng.standard_normal(n), 1500, 5000) * env(n, 0.02, 0.1) * 0.25
def click(): n = int(0.06 * SR); t = np.arange(n) / SR; return (hp(rng.standard_normal(n), 2500) * env(n, 0.0003, 0.004) + np.sin(2 * np.pi * 1900 * t) * env(n, 0.0005, 0.012) * 0.7 + np.sin(2 * np.pi * 320 * t) * env(n, 0.001, 0.02) * 0.6) * 0.7
def hum(d, f=82, g=1.0):   # the saucer: a low hum with a slow wobble and a thin whine
    n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t + 2.0 * np.sin(2 * np.pi * 5.5 * t)) * 0.5 + 0.12 * np.sin(2 * np.pi * f * 6.02 * t + np.sin(2 * np.pi * 0.8 * t))) * (0.8 + 0.2 * np.sin(2 * np.pi * 5.5 * t)) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.15) * g
def crickets(n):
    t = np.arange(n) / SR; out = np.zeros(n)
    for f, rate, ph, g in ((4300, 2.3, 0.0, 1.0), (4850, 1.7, 0.4, 0.7), (3900, 2.9, 0.7, 0.5)):
        gate = (np.sin(2 * np.pi * rate * t + ph * 6) > 0.55).astype(float); gate = lp(gate, 30); out += np.sin(2 * np.pi * f * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 34 * t))) * gate * g
    return out * 0.012
def boing(d=0.5, f0=520, f1=180): n = int(d * SR); t = np.arange(n) / SR; f = f0 * (f1 / f0) ** (t / d) * (1 + 0.12 * np.sin(2 * np.pi * 17 * t) * np.exp(-t * 5)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 0.2) * 0.4
sfx = np.zeros(N)
# A: a shooting star
at(sfx, sparkle((5274, 6272, 7902, 9397)), F(5), 0.22)
# B: the visitor is there; the slow look; the scream and the jump
T, SCR = BT["turn"][0], L0("P2")
at(sfx, pop(1), F(L0("A1") - 2), 0.35)
at(sfx, tock(1500), F(T + 3), 0.3); at(sfx, whoosh(0.16, 700, 3200), F(T + 9), 0.35)
at(sfx, whoosh(0.28, 400, 3500), F(SCR - 1), 0.9); at(sfx, thud(85, 0.25), F(SCR + 16), 0.8)
# C: the peace sign
at(sfx, pop(2), F(wf("A2", "vengo") - 3), 0.5)
# D: the gift pops up
POP = L0("A3") + 9
at(sfx, whoosh(0.2, 600, 3600), F(POP - 5), 0.5); at(sfx, pop(1), F(POP), 0.8); at(sfx, sparkle(), F(POP + 1), 0.7); at(sfx, ding(1568), F(POP + 2), 0.5)
# I: the hologram
I0 = L0("A3b")
at(sfx, sweep(240, 960, 0.35, 0.02), F(I0), 0.5); at(sfx, sparkle((2637, 3322, 3951, 5274, 6645)), F(I0 + 8), 0.45); at(sfx, hum(1.3, 220, 0.12), F(I0 + 6))
# E: hands on the cheeks
at(sfx, tock(420), F(L0("P3") + 2), 0.55)
# F: the finger gets closer
Pe, Bo, PRESS, ZAP = wf("A4", "pero"), wf("A4", "bot"), L0("P4") + 3, BT["zap"][0]
at(sfx, sweep(180, 420, (Bo + 5 - Pe) / 30, 0.01), F(Pe), 0.16)
# the insert: the button
for k in range(3): at(sfx, tock(1900 + 200 * k), F(Bo + 6 + k * 3), 0.16)
at(sfx, click(), F(PRESS), 1.2); at(sfx, thud(140, 0.1), F(PRESS), 0.5)
at(sfx, sweep(160, 2400, (ZAP + 4 - PRESS - 2) / 30, 0.04, 23, 1.6), F(PRESS + 2), 0.75)
# G: the zap, the heap, the gift falls
at(sfx, thud(55, 0.45), F(ZAP + 4), 1.5); at(sfx, zap(16 / 30), F(ZAP + 4), 1.25); at(sfx, sweep(2400, 300, 0.5, 0.06, 31), F(ZAP + 4), 0.3)
at(sfx, poof(0.7), F(ZAP + 20), 1.3); at(sfx, thud(70, 0.3), F(ZAP + 21), 0.9)
for k, f in enumerate((ZAP + 25, ZAP + 28)): at(sfx, pop(k), F(f), 0.35)                    # the antennae pop out
at(sfx, tock(700), F(ZAP + 39), 0.6); at(sfx, tock(820), F(ZAP + 45), 0.3)
n = int(1.6 * SR); at(sfx, hp(rng.standard_normal(n), 5000) * env(n, 0.3, 0.6) * 0.05, F(ZAP + 26))   # the ash sizzles
# H: he hides his hands; his eyes go up
at(sfx, whoosh(0.18, 500, 2500), F(L0("P5") + 6), 0.3); at(sfx, tock(1500), F(BT["look"][0] + 4), 0.3)
# U: the saucer
UC = BT["look"][0] + 16
at(sfx, hum((L0("P6") - 2 - UC) / 30, 82, 0.55), F(UC)); at(sfx, ding(2093), F(UC + 7), 0.5); at(sfx, sparkle((4186, 5274, 6272)), F(UC + 7), 0.4)
# H2: the shrug
at(sfx, pop(0), F(wf("P6", "que") - 2), 0.45)
# board: the beam
B0, D0, F0, E0 = BT["board"][0], L0("P7") - 1, BT["fly"][0], BT["end"][0]
at(sfx, sweep(260, 1040, (D0 - B0) / 30, 0.05, 9), F(B0), 0.6); at(sfx, hum((D0 - B0) / 30, 82, 0.4), F(B0))
# dome: flying
at(sfx, hum((F0 - D0) / 30, 110, 0.5), F(D0)); at(sfx, whoosh((F0 - D0) / 30, 300, 1800), F(D0), 0.5)
# fly: wind-up and gone
at(sfx, hum(0.25, 82, 0.5), F(F0)); at(sfx, sweep(500, 240, 0.22), F(F0), 0.45); at(sfx, sweep(300, 5200, 0.2, 0, 7, 2.0), F(F0 + 7), 0.8); at(sfx, whoosh(0.3, 600, 6000), F(F0 + 7), 1.0)
at(sfx, ding(2637), F(F0 + 13), 0.6); at(sfx, sparkle((5274, 6272, 7902)), F(F0 + 13), 0.4)
# end: one antenna gives up
at(sfx, boing(0.45), F(E0 + 12), 0.9); at(sfx, tock(600), F(E0 + 19), 0.4); at(sfx, poof(0.3), F(E0 + 14), 0.25)
amb = crickets(N) + lp(rng.standard_normal(N), 400) * 0.0012
s = sfx / (np.max(np.abs(sfx)) + 1e-9) * 0.5
mix = voice * 0.9 + s + amb
fade = np.ones(N); fade[-int(0.2 * SR):] = np.linspace(1, 0, int(0.2 * SR)); mix *= fade
mix = np.tanh(mix * 1.05) / 1.05
sf.write("mix_raw.wav", np.stack([mix, mix], 1), SR); sf.write("sfx.wav", s, SR)
print("ok", round(N / SR, 2), "s; voice rms", round(float(np.sqrt((voice ** 2).mean())), 4), "sfx rms", round(float(np.sqrt((s ** 2).mean())), 4), "peak", round(float(np.max(np.abs(mix))), 3))
