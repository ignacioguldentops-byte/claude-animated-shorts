# "El mando": the cloned voice and effects, NO music (user's note of 2026-12-11: the reference has no music behind).
# python3 mix_e.py -> mix_raw.wav (the loudness is set to -14 LUFS afterwards with ffmpeg volume + limiter)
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
def wf(i, st): return round([w for w in LN[i]["words"] if w["w"].lower().strip("¿¡").startswith(st)][0]["t"] * 30)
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


def buzz(d):    # a phone vibrating
    n = int(d * SR); t = np.arange(n) / SR; g = lp(((t % 0.5) < 0.32).astype(float), 60); return lp(np.sign(np.sin(2 * np.pi * 150 * t)) + 0.3 * rng.standard_normal(n), 900) * g * 0.35
def bloop(f=700): n = int(0.25 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * (t < 0.1) + np.sin(2 * np.pi * f * 1.5 * t) * (t >= 0.1)) * env(n, 0.003, 0.12) * 0.35
def chirp(): out = np.zeros(int(0.5 * SR)); [at(out, sweep(3400 + 300 * k, 4700, 0.06, 0, 7, 0.5), k * 0.09, 0.3) for k in range(3)]; return out
def splash():   # coffee hitting the rug: a wet burst and a few drips
    n = int(0.6 * SR); t = np.arange(n) / SR; out = bp(rng.standard_normal(n), 300, 2500) * env(n, 0.003, 0.09) * 0.9
    for k in range(4): at(out, sweep(700 + 200 * k, 1700, 0.05, 0, 7, 0.5), 0.12 + k * 0.08, 0.3)
    return out
def tv(n):      # a TV murmuring in the room: band-limited babble gated like speech
    t = np.arange(n) / SR; x = bp(rng.standard_normal(n), 250, 2200); g = lp((np.sin(2 * np.pi * 3.1 * t + 2 * np.sin(2 * np.pi * 0.7 * t)) > -0.2).astype(float), 12)
    return x * (0.4 + 0.6 * g) * 0.03
def tapeRew(d): # a tape rewinding: a fast rising chirp that warbles
    n = int(d * SR); t = np.arange(n) / SR; f = 900 + 2600 * (t / d) + 500 * np.sin(2 * np.pi * 9 * t); return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.12 * np.sin(np.pi * t / d) ** 0.5 + bp(rng.standard_normal(n), 2000, 7000) * 0.15
def ffwd(d):    # time running: a squeal rising, chipmunk ticks
    n = int(d * SR); t = np.arange(n) / SR; f = 300 * (12 ** (t / d)); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + np.sign(np.sin(2 * np.pi * (8 + 30 * t / d) * t)) * 0.06) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.08)
def powerDown(d=0.7): n = int(d * SR); t = np.arange(n) / SR; f = 1400 * (0.08 ** (t / d)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - t / d) * 0.4
def meow(d=0.6):  # a cat: a harmonic tone that rises and falls, through a moving formant
    n = int(d * SR); t = np.arange(n) / SR; f0 = 520 + 380 * np.sin(np.pi * t / d) ** 1.5 - 120 * (t / d); ph = 2 * np.pi * np.cumsum(f0) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 9)); fm = 900 + 1500 * np.sin(np.pi * t / d)
    y = np.zeros(n); seg = int(0.02 * SR)
    for i in range(0, n, seg): c = fm[min(i, n - 1)]; y[i:i + seg] = bp(x[max(0, i - seg):i + seg], c * 0.7, c * 1.4)[-len(x[i:i + seg]):]
    return y * np.sin(np.pi * t / d) ** 0.7 * 0.5
sfx = np.zeros(N); bed = np.zeros(N)
P0, D0 = BT["pause"][0], BT["drop"][0]; FZ = P0 + 8
# the room: the TV and the clock; both stop while time is paused, and come back when the battery dies
bed += tv(N); g = np.ones(N); g[int(F(FZ) * SR):int(F(D0 + 3) * SR)] = 0.0; g = lp(g, 8); bed *= g
FF0, FF1 = BT["ff"]
for k in range(int(N / SR) + 1):
    tt = k * 1.0 + 0.3
    if F(FZ) <= tt < F(D0 + 3): continue
    at(sfx, tock(1500 if k % 2 else 1250), tt, 0.12)
for k in range(int((FF1 - FF0) / 30 * 14)): at(sfx, tock(1700), F(FF0) + k / 14, 0.1)
# A: digging in the cushions; the remote comes out with a sparkle
at(sfx, paper(0.5, 0.8), 0.05, 0.9); at(sfx, sparkle(), F(BT["dig"][0] + 14), 0.6); at(sfx, ding(1568), F(BT["dig"][0] + 16), 0.4)
# C/D: PAUSE - a click, everything freezes with a cold shimmer
at(sfx, click(), F(P0 + 4), 1.0); at(sfx, sweep(900, 140, 0.45, 0, 7, 0.4), F(P0 + 5), 0.5); at(sfx, sparkle((5274, 6272, 7902, 9397)), F(P0 + 6), 0.5); at(sfx, whoosh(0.3, 600, 3000), F(P0 + 1), 0.4)
at(sfx, meow(0.35), F(P0 + 1), 0.25)
# E: he jumps, the coffee flies
g2 = round([w for w in LN["P2"]["words"] if w["w"].lower().startswith("gato")][0]["t"] * 30) if any(w["w"].lower().startswith("gato") for w in LN["P2"]["words"]) else L1("P2") - 8
at(sfx, whoosh(0.3, 400, 3500), F(g2 - 4), 0.7); at(sfx, splash(), F(BT["spill"][1]), 0.8)
# F: REWIND - click, tape chirp, the coffee slurps back
R0, R1 = BT["rew"]
at(sfx, click(), F(R0 + 1), 1.0); at(sfx, tapeRew((R1 - R0) / 30), F(R0 + 2), 0.6); at(sfx, splash()[::-1], F(R0 + 8), 0.6); at(sfx, pop(1), F(R1 - 1), 0.5)
at(sfx, sparkle(), F(L0("P3")), 0.5)
# H: the boss texts
B0, B1 = BT["buzz"]
at(sfx, buzz((B1 - B0) / 30 + 0.2), F(B0), 0.8); at(sfx, bloop(700), F(B0 + 4), 0.5)
# J/K: FAST FORWARD - click, a rising squeal, days flick by with birds, the plant creaks
at(sfx, click(), F(L1("P5") - 1), 1.0); at(sfx, ffwd((FF1 - FF0) / 30), F(FF0), 0.7); at(sfx, whoosh(1.2, 300, 4000), F(FF0), 0.6)
for k in range(5): at(sfx, chirp(), F(FF0) + (k + 0.5) * (FF1 - FF0) / 30 / 5, 0.25)
at(sfx, ding(1046), F(FF1), 0.5); at(sfx, boing(0.4, 300, 200), F(FF1 + 1), 0.25)
# M: he hammers REWIND; low-battery beeps; the remote dies
d0 = BT["dead"][0]
for k in range(int((d0 - L0("P7")) / 8.4)): at(sfx, click(), F(L0("P7") + 2 + k * 8.4), 0.7)
for k in range(3): at(sfx, sweep(1800, 1700, 0.09), F(L0("P7") + 6) + k * 0.33, 0.35)
at(sfx, powerDown(0.7), F(d0), 0.8); at(sfx, poof(0.4), F(d0 + 3), 0.3)
# O: time comes back - the cat lands on his head
at(sfx, meow(0.7), F(D0 + 2), 0.9); at(sfx, whoosh(0.25, 500, 3000), F(D0 + 3), 0.5); at(sfx, thud(110, 0.22), F(D0 + 9), 1.0); at(sfx, boing(0.45, 500, 190), F(D0 + 9), 0.5); at(sfx, sparkle((3136, 3951, 4699)), F(D0 + 10), 0.35)
at(sfx, meow(0.4), F(BT["end"][0] + 10), 0.4)
amb = lp(rng.standard_normal(N), 300) * 0.002 + bed
s = sfx / (np.max(np.abs(sfx)) + 1e-9) * 0.5
mix = voice * 0.9 + s + amb
fade = np.ones(N); fade[-int(0.2 * SR):] = np.linspace(1, 0, int(0.2 * SR)); mix *= fade
mix = np.tanh(mix * 1.05) / 1.05
sf.write("mix_raw.wav", np.stack([mix, mix], 1), SR)
print("ok", round(N / SR, 2), "s; voice rms", round(float(np.sqrt((voice ** 2).mean())), 4), "sfx rms", round(float(np.sqrt((s ** 2).mean())), 4), "peak", round(float(np.max(np.abs(mix))), 3))
