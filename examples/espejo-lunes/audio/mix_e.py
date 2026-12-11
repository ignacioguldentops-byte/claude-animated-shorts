# "El espejo": the cloned voice and effects, NO music (user's note of 2026-12-11: the reference has no music behind).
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

def scrub(d):   # a toothbrush: bursts of bright noise at the brushing rate
    n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 2500, 9000) * (0.5 + 0.5 * np.sin(2 * np.pi * 8.1 * t)) ** 2 * 0.25
def beeps(d, f=2400):   # an alarm: beep-beep, pause
    n = int(d * SR); t = np.arange(n) / SR; ph = (t % 0.5); g = ((ph < 0.08) | ((ph > 0.12) & (ph < 0.2))).astype(float); g = lp(g, 300)
    return np.sign(np.sin(2 * np.pi * f * t)) * 0.3 * g * 0.5
def buzz(d):    # a phone vibrating on marble
    n = int(d * SR); t = np.arange(n) / SR; g = lp(((t % 0.5) < 0.32).astype(float), 60); return lp(np.sign(np.sin(2 * np.pi * 150 * t)) + 0.3 * rng.standard_normal(n), 900) * g * 0.35
def waves(d):
    n = int(d * SR); t = np.arange(n) / SR; return lp(rng.standard_normal(n), 700) * (0.45 + 0.55 * np.sin(2 * np.pi * 0.28 * t) ** 2) * 0.05 + hp(rng.standard_normal(n), 3000) * np.sin(2 * np.pi * 0.28 * t) ** 8 * 0.012
def gull(): out = np.zeros(int(0.7 * SR)); [at(out, sweep(1900, 1300, 0.16, 0.03, 40), k * 0.19, 0.35) for k in range(3)]; return out
def chirp(): out = np.zeros(int(0.5 * SR)); [at(out, sweep(3400 + 300 * k, 4700, 0.06, 0, 7, 0.5), k * 0.09, 0.3) for k in range(3)]; return out
def slurp(d=0.5): n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 600, 2600) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 11 * t + 3 * np.sin(2 * np.pi * 3 * t)))) * np.sin(np.pi * t / d) * 0.4
def squeak(): n = int(0.3 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(1500 + 700 * t / 0.3 + 60 * np.sin(2 * np.pi * 31 * t)) / SR) * env(n, 0.01, 0.12) * 0.3
def bloop(f=500): n = int(0.18 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(f + 900 * t / 0.18) / SR) * env(n, 0.003, 0.05) * 0.5
sfx = np.zeros(N); bed = np.zeros(N)
ma = wf("P1", "ma")
at(sfx, scrub((ma - 7) / 30), 0, 0.9); at(sfx, pop(0), F(ma - 5), 0.35)
for k in range(int(N / SR / 1.4)): at(bed, drip(), 0.5 + k * 1.4 + 0.2 * np.sin(k), 0.12)        # the tap drips
B0 = BT["blink"][0]
at(sfx, tock(1700), F(B0 + 5), 0.25); at(sfx, sweep(110, 70, 0.7, 0.02, 5), F(B0 + 10), 0.45)
at(sfx, whoosh(0.2, 300, 1800), F(L0("R1") - 2), 0.3)
P2 = L0("P2")
at(sfx, whoosh(0.3, 400, 3500), F(P2 - 1), 0.9); at(sfx, whoosh(0.5, 900, 4200), F(P2 + 2), 0.4); at(sfx, zap(0.6), F(P2 + 1), 0.1); at(sfx, thud(85, 0.25), F(P2 + 15), 0.8); at(sfx, clink((3100, 4520)), F(P2 + 26), 0.4)
E0 = L0("R2") - 2
at(sfx, sweep(420, 880, 1.0, 0.03, 6), F(E0), 0.18); at(sfx, tock(2600), F(E0 + 2), 0.35); at(sfx, sparkle((3951, 4699, 5274)), F(E0 + 3), 0.25)
F0 = wf("R2", "aqu") - 2
at(sfx, ding(1760), F(F0 + 1), 0.55); at(sfx, sparkle(), F(F0 + 2), 0.5); at(bed, waves((N / SR) - F(F0)), F(F0), 1.0); at(sfx, gull(), F(F0 + 10), 0.5)
at(sfx, sparkle((5274, 6272, 7902)), F(L0("P3")), 0.4)
H0 = L1("P3")
at(sfx, sweep(300, 1400, 0.5, 0.04, 9), F(H0), 0.45); at(sfx, bloop(400), F(H0 + 3), 0.6); at(sfx, bloop(520), F(H0 + 9), 0.4); at(sfx, sparkle((3136, 4186, 5274, 6272)), F(H0 + 12), 0.4)
CL = L0("P4") + 5
at(sfx, whoosh(0.15, 800, 3000), F(CL - 4), 0.4); at(sfx, thud(120, 0.2), F(CL), 1.0); at(sfx, click(), F(CL), 0.8); at(sfx, sparkle(), F(CL + 1), 0.7); at(sfx, ding(2093), F(CL + 1), 0.5)
S0 = BT["swap"][0]
at(sfx, whoosh(1.2, 200, 2600), F(S0), 1.0); at(sfx, sweep(200, 1600, 0.6, 0.06, 11), F(S0 + 2), 0.5); at(sfx, sweep(1600, 300, 0.5, 0.06, 13), F(S0 + 20), 0.4); at(sfx, pop(2), F(S0 + 24), 0.6); at(sfx, thud(70, 0.25), F(S0 + 25), 0.6)
K0 = L0("R4") - 1
for k in range(5): at(sfx, thud(110, 0.12), F(K0 + 8.7 * (k + 1)), 0.25)
at(sfx, sparkle(), F(K0 + 3), 0.4)
D0, A0 = BT["dawn"][0], BT["alarm"][0]
at(sfx, sweep(150, 900, (A0 - D0) / 30, 0, 7, 0.6), F(D0), 0.12); at(sfx, chirp(), F(D0 + 18), 0.5); at(sfx, chirp(), F(D0 + 27), 0.35)
R5, P5 = L0("R5"), L0("P5")
at(sfx, buzz((R5 + 26 - A0) / 30), F(A0), 0.8); at(sfx, beeps((P5 - A0 - 2) / 30), F(A0), 0.55)
at(sfx, slurp(0.45), F(L1("P5") + 3), 0.5)
at(sfx, squeak(), F(L0("R6") - 2), 0.45); at(sfx, tock(2300), F(L0("R6") - 1), 0.3)
P6 = L1("P6")
at(sfx, tock(2600), F(P6 + 4), 0.3); at(sfx, whoosh(0.25, 2000, 7000), F(P6 + 12), 0.6); at(sfx, tock(500), F(P6 + 20), 0.7); at(sfx, tock(400), F(P6 + 22), 0.4)
R0 = BT["end"][0] + 22
at(sfx, buzz((N / SR) - F(R0)), F(R0), 0.7); at(sfx, beeps((N / SR) - F(R0)), F(R0), 0.5)
# waves only while the beach shows (behind the glass); quieter in the room, gone when the blind is down
g = np.ones(N); g[:int(F(F0) * SR)] = 0; g[int(F(D0) * SR):int(F(P5 - 2) * SR)] = 0.25; g[int(F(P6 + 20) * SR):] = 0; g = lp(g, 3); bed_w = bed * g
amb = lp(rng.standard_normal(N), 300) * 0.002 + bed_w
s = sfx / (np.max(np.abs(sfx)) + 1e-9) * 0.5
mix = voice * 0.9 + s + amb
fade = np.ones(N); fade[-int(0.2 * SR):] = np.linspace(1, 0, int(0.2 * SR)); mix *= fade
mix = np.tanh(mix * 1.05) / 1.05
sf.write("mix_raw.wav", np.stack([mix, mix], 1), SR)
print("ok", round(N / SR, 2), "s; voice rms", round(float(np.sqrt((voice ** 2).mean())), 4), "sfx rms", round(float(np.sqrt((s ** 2).mean())), 4), "peak", round(float(np.max(np.abs(mix))), 3))
