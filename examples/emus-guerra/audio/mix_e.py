# "La guerra de los emús": the same tarantella theme as the Maradona-hair reel (A minor, 6/8, one catchy loop) + SFX, ducked under the voice.
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; FR = 1093; TOTAL = FR / 30; N = int(TOTAL * SR)   # cue frames are final frames
rng = np.random.default_rng(7)
import sys
VOICE = sys.argv[1] if len(sys.argv) > 1 else "/home/user/emus/voice/voice.wav"; TAG = sys.argv[2] if len(sys.argv) > 2 else ""
v, vsr = sf.read(VOICE)
vi = np.interp(np.arange(int(len(v) * SR / vsr)) / SR, np.arange(len(v)) / vsr, v)
voice = np.zeros(N); voice[:min(N, len(vi))] = vi[:N]
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, hi, o=2): return sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x)
def hp(x, lo, o=2): return sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def at(buf, sig, t, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N: buf[i:j] += g * sig[:j - i]
F = lambda f: f / 30
tt = np.arange(N) / SR
semi = lambda k: 220.0 * 2 ** (k / 12)
# ---------- instruments ----------
def pluck(f, dur=0.5, bright=1.0):   # mandolin-ish double string
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for d in (1, 1.006):
        for h in range(1, 9): s += np.sin(2 * np.pi * f * d * h * t + h) * np.exp(-t * (5 + 2.2 * h) / bright) / h ** 1.1
    return s * np.minimum(1, t / 0.002) * 0.25
def trem(f, dur, rate=13.5):          # tremolo-picked long note
    out = np.zeros(int(dur * SR) + int(0.3 * SR)); k = 0
    while k / rate < dur: at2(out, pluck(f, 0.22), k / rate, 0.7 + 0.3 * (k % 2)); k += 1
    return out
def at2(buf, sig, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(sig))
    if i < len(buf): buf[i:j] += g * sig[:j - i]
def bass(f, dur): n = int(dur * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t)) * env(n, 0.004, 0.28)
def jingle(g=1.0): n = int(0.09 * SR); return hp(rng.standard_normal(n), 6500) * env(n, 0.001, 0.022) * g
def drum(): n = int(0.16 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * 150 * t * np.exp(-t * 9)) * env(n, 0.001, 0.05)
def choir(fs, dur):                   # "aah" pad: saws through vowel formants
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        for d in (0.994, 1, 1.007): s += ((t * f * d + rng.random()) % 1) * 2 - 1
    s = bp(s, 600, 1100) * 1.0 + bp(s, 1000, 1400) * 0.6 + bp(s, 2400, 3000) * 0.25
    return s * np.minimum(1, t / 0.35) * np.minimum(1, (dur - t) / 0.5) * (1 + 0.08 * np.sin(2 * np.pi * 5.2 * t)) * 0.12
# ---------- music: tarantella, 6/8, dotted quarter = 126 ----------
e8 = 60 / 126 / 3; bar = 6 * e8
prog = [(0, [0, 3, 7]), (0, [0, 3, 7]), (-5, [-5, -1, 2, 5]), (-5, [-5, -1, 2, 5]), (0, [0, 3, 7]), (5, [5, 8, 12]), (-5, [-5, -1, 2]), (0, [0, 3, 7])]
mel = [[12, 14, 15, 12, 14, 15], [19, 15, 12, 15, 14, 12], [11, 12, 14, 11, 12, 14], [17, 14, 11, 14, 12, 11],
       [12, 14, 15, 19, 17, 15], [17, 15, 14, 17, 20, 17], [16, 14, 11, 8, 11, 14], [12, None, 12, 12, None, None]]
mus = np.zeros(N); perc = np.zeros(N)
nbars = int(TOTAL / bar) + 1
for b in range(nbars):
    t0 = b * bar; root, ch = prog[b % 8]
    for k, beat in enumerate((0, 3)): at(mus, bass(semi(root - 24 + (7 if k else 0)), e8 * 2.6), t0 + beat * e8, 0.9)
    for beat in (1, 2, 4, 5):
        for j, kk in enumerate(ch): at(mus, pluck(semi(kk - 12), 0.3, 0.8), t0 + beat * e8 + j * 0.006, 0.20)
    for i, m in enumerate(mel[b % 8]):
        if m is not None: at(mus, pluck(semi(m), 0.34, 1.2), t0 + i * e8, 0.55)
    for i in range(6): at(perc, jingle(1.0 if i in (0, 3) else 0.45), t0 + i * e8, 0.5)
    at(perc, drum(), t0, 0.6); at(perc, drum(), t0 + 3 * e8, 0.35)
# sections: (frame a, b, music gain, percussion gain)
SEC = [(0, 622, 1.0, 1.0), (622, 703, 0.3, 0.0), (703, 712, 0.0, 0.0), (712, 1093, 1.0, 1.0)]
gm = np.zeros(N); gp = np.zeros(N)
for a, b, g1, g2 in SEC: m_ = (tt >= F(a)) & (tt < F(b)); gm[m_] = g1; gp[m_] = g2
mus = mus * lp(gm, 6) + perc * lp(gp, 6) * 0.5
for kk in (0, 3, 7, 12): at(mus, pluck(semi(kk - 12), 1.4, 0.6), F(1040), 0.5)
at(mus, bass(semi(-24), 1.0), F(1040), 1.0)
pad = np.zeros(N)
at(pad, choir([semi(0), semi(3), semi(7)], 1.6), F(625), 0.6)                       # Espera...
at(pad, choir([semi(0), semi(4), semi(7), semi(12)], 1.6), F(707), 0.8)             # Veras
at(pad, choir([semi(7), semi(12), semi(16)], 2.2), F(1026), 0.3)                    # the shield
def bone(f, dur, bend=0.0):
    n = int(dur * SR); t = np.arange(n) / SR; ff = f * (1 - bend * t / dur); ph = 2 * np.pi * np.cumsum(ff) / SR
    s = sum(np.sin(ph * h) / h for h in range(1, 7)); return lp(s, 1500) * np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.06) * 0.22
# ---------- sfx ----------
sfx = np.zeros(N)
def thud(f=90, d=0.25):
    n = int(d * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t * np.exp(-t * 6)) * env(n, 0.001, 0.07) + lp(rng.standard_normal(n), 1500) * env(n, 0.001, 0.02) * 0.6
def whoosh(d=0.32, lo=400, hi=2600): n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), lo, hi) * np.sin(np.pi * t / d) ** 2 * 0.5
def clink(fs=(2650, 3910, 5200), d=0.06): n = int(0.35 * SR); t = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * t) for f in fs) / len(fs) * env(n, 0.001, d) * 0.4
def sparkle():
    out = np.zeros(int(0.7 * SR))
    for i, f in enumerate((3136, 3951, 4699, 6272, 7902)): at2(out, clink((f, f * 2.01), 0.09), i * 0.055, 0.5)
    return out
def pop(): n = int(0.12 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (500 + 1800 * t / 0.12) * t) * env(n, 0.001, 0.03) * 0.6
def boing(): n = int(0.3 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (300 + 500 * t) * t) * env(n, 0.002, 0.07) * 0.5
def ding(f=1318): n = int(0.9 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * env(n, 0.002, 0.3) * 0.3
def bell(): n = int(1.2 * SR); t = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dd) for f, dd in ((1760, 4), (2637, 6), (3520, 9), (880, 3))) * 0.12
def buzz(d):
    n = int(d * SR); t = np.arange(n) / SR; f = 190 + 30 * np.sin(2 * np.pi * 3.1 * t) + 14 * np.sin(2 * np.pi * 11 * t)
    return lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 1800) * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * t)) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.25) * 0.18
def shutter(): n = int(0.1 * SR); return bp(rng.standard_normal(n), 2000, 8000) * (env(n, 0.001, 0.008) + 0.7 * np.roll(env(n, 0.001, 0.008), int(0.045 * SR))) * 0.6
def slide(d): n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 2500, 6000) * (1 - t / d) ** 0.5 * 0.14
def match(): n = int(0.35 * SR); t = np.arange(n) / SR; return hp(rng.standard_normal(n), 3000) * (np.exp(-t / 0.03) + 0.35 * np.exp(-((t - 0.12) / 0.08) ** 2)) * 0.3
def zipp(): n = int(0.25 * SR); t = np.arange(n) / SR; return np.sign(np.sin(2 * np.pi * (60 + 240 * t / 0.25) * t * 8)) * bp(rng.standard_normal(n), 1500, 5000) * 0.25
def murmur(a, b, g):
    n = int((F(b) - F(a)) * SR); x = bp(rng.standard_normal(n), 250, 1100) * (0.6 + 0.4 * lp(np.abs(rng.standard_normal(n)), 3) * 4)
    x += bp(rng.standard_normal(n), 1100, 2600) * 0.3; t = np.arange(n) / SR; d = n / SR
    at(sfx, x * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4) * 0.06, F(a), g)
def scratch(d):
    n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 2500, 7000) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 7 * t))) * 0.18
def scrub(d):
    n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 900, 4000) * (0.3 + 0.7 * np.abs(np.sin(2 * np.pi * 3 * t))) * 0.2
def splash(): n = int(0.6 * SR); t = np.arange(n) / SR; return (bp(rng.standard_normal(n), 400, 3500) * np.exp(-t / 0.12) + bp(rng.standard_normal(n), 2000, 7000) * np.exp(-t / 0.05) * 0.5) * 0.6
def drain(): n = int(0.8 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 2.2) + 200) / SR) * env(n, 0.005, 0.35) * 0.35
def chirp(): n = int(0.25 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(3200 + 1400 * np.sin(2 * np.pi * 14 * t)) / SR) * env(n, 0.005, 0.06) * 0.15
def fall(d=0.5): n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(1800 - 1400 * t / d) / SR) * np.minimum(1, t / 0.02) * 0.2
def bang(): n = int(1.0 * SR); t = np.arange(n) / SR; x = lp(rng.standard_normal(n), 900) * np.exp(-t / 0.08); x += hp(rng.standard_normal(n), 3000) * (rng.random(n) < 0.004) * np.exp(-t / 0.4) * 3; return x * 0.5
def whistle(d=0.7): n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(2800 + 120 * np.sign(np.sin(2 * np.pi * 30 * t))) / SR) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05) * 0.18
def hum(d): n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 110 * t) * 0.5 + bp(rng.standard_normal(n), 200, 900) * 0.6) * (0.6 + 0.4 * np.sin(2 * np.pi * 4 * t)) * 0.15
def horn(d=1.3): n = int(d * SR); t = np.arange(n) / SR; return lp(np.sign(np.sin(2 * np.pi * 98 * t)) * 0.6 + np.sin(2 * np.pi * 147 * t), 900) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.2) * 0.25
def gull(): n = int(0.45 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(1500 + 900 * np.sin(np.pi * t / 0.45) - 600 * t) / SR) * env(n, 0.01, 0.15) * 0.12
def laugh(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR; x = bp(rng.standard_normal(n), 300, 2200) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 5.5 * t))) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.3)
    return x * 0.3
def boo(d):
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for k in range(7): f0 = 150 + 22 * k + 6 * np.sin(2 * np.pi * (0.7 + 0.13 * k) * t + k); x += np.sin(2 * np.pi * np.cumsum(f0) / SR + k) * (0.6 + 0.4 * np.sin(2 * np.pi * (0.5 + 0.1 * k) * t + 2 * k))
    x = lp(x, 700) + bp(rng.standard_normal(n), 300, 900) * 0.5
    return x * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5) * 0.05
def oink():
    out = np.zeros(int(0.5 * SR))
    for j, t0 in enumerate((0.0, 0.2)):
        n = int(0.16 * SR); t = np.arange(n) / SR; f0 = 170 + 60 * np.sin(np.pi * t / 0.16)
        s = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / SR)) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * t)); s = bp(s, 500, 1600) * np.sin(np.pi * t / 0.16) ** 0.7
        at2(out, s, t0, 0.5)
    return out
def tune(notes, e=0.19):
    """whistled tune: sine with vibrato"""
    out = np.zeros(int((len(notes) * e + 0.3) * SR))
    for i, k in enumerate(notes):
        if k is None: continue
        n = int(e * 0.92 * SR); t = np.arange(n) / SR; f0 = semi(k + 12) * (1 + 0.012 * np.sin(2 * np.pi * 6 * t))
        at2(out, (np.sin(2 * np.pi * np.cumsum(f0) / SR) + 0.25 * bp(rng.standard_normal(n), 2000, 6000)) * np.minimum(1, t / 0.02) * np.minimum(1, (e * 0.92 - t) / 0.04) * 0.2, i * e, 1.0)
    return out
def crash(): n = int(0.9 * SR); t = np.arange(n) / SR; x = hp(rng.standard_normal(n), 2500) * np.exp(-t / 0.05); x += sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, d in ((3100, 0.12), (4350, 0.09), (5900, 0.07), (7200, 0.05))) * 0.25; x += hp(rng.standard_normal(n), 4000) * (rng.random(n) < 0.006) * np.exp(-t / 0.35) * 3; return x * 0.5
def crunch(g=1.0):
    n = int(0.22 * SR); x = np.zeros(n)
    for k, t0 in enumerate((0.0, 0.045, 0.1)):
        m = int(0.07 * SR); a = int(t0 * SR); x[a:a + m] += bp(rng.standard_normal(m), 1400, 6500) * env(m, 0.001, 0.012 + 0.004 * k) * (1 - 0.2 * k)
    return x * 0.6 * g
def coin(k=0): return clink((2900 + 260 * (k % 3), 4300 + 180 * (k % 2), 6100), 0.05)
def snore(): return bone(82, 0.7, 0.25) * 0.7
def bleat(d=0.55, f0=430, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.035 * np.sin(2 * np.pi * 9 * t)) * (1 - 0.14 * t / d); ph = np.cumsum(f) / SR
    x = (ph % 1) * 2 - 1; x = bp(x, 650, 1500) + 0.6 * bp(x, 1700, 3200)
    return x * (0.5 + 0.5 * np.sin(2 * np.pi * 9.5 * t)) * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.12) * 0.32 * g
def thunder(): n = int(1.3 * SR); t = np.arange(n) / SR; return (lp(rng.standard_normal(n), 300) * np.exp(-t / 0.45) * 2.2 + hp(rng.standard_normal(n), 2500) * np.exp(-t / 0.03) * 0.5) * 0.5
def steps(a, b, every=6, g=0.25):
    for f in range(a, b, every): at(sfx, thud(230, 0.05), F(f), g)
def run(a, b, every=3, g=0.3):
    for f in range(a, b, every): at(sfx, thud(260, 0.04), F(f), g)
def spring(): return boing() * 0.8 + whoosh(0.3, 300, 1800) * 0.6
def fw(f, g=0.5): at(sfx, bang() * 0.6, F(f), g); at(sfx, sparkle(), F(f) + 0.05, g * 0.8)
def birds(a, b):
    for f in range(a, b, 17): at(sfx, chirp(), F(f + (f * 7) % 5), 0.5)
def flap(d=0.6): n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 300, 3000) * (0.45 + 0.55 * np.abs(np.sin(2 * np.pi * 11 * t))) * np.sin(np.pi * t / d) ** 0.6 * 0.35
def gust(d=0.9): n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 250, 1600) * np.sin(np.pi * t / d) ** 2 * (0.7 + 0.3 * np.sin(2 * np.pi * 3 * t)) * 0.5
def sweep(d, f0, f1): n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * t / d) / SR) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05) * 0.18 + bp(rng.standard_normal(n), 1500, 6000) * 0.08
def crowd(a, b, g):
    n = int((F(b) - F(a)) * SR); t = np.arange(n) / SR; d = n / SR
    x = bp(rng.standard_normal(n), 300, 2500) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * t) ** 2)
    at(sfx, x * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.4) * 0.12, F(a), g)
def cheer(d=1.8): n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 400, 3000) * (np.minimum(1, t / 0.15) * np.exp(-t / 1.0)) * (0.8 + 0.2 * np.sin(2 * np.pi * 6 * t)) * 0.5
def hiss(d): n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 1500, 7000) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.08) * (0.5 + 0.5 * t / d) * 0.35
def deflate(): n = int(0.4 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * np.cumsum(700 * np.exp(-t * 4) + 120) / SR) * 0.5 + bp(rng.standard_normal(n), 800, 3000) * 0.3) * env(n, 0.005, 0.18) * 0.5
sfx = sfx if 'sfx' in dir() else np.zeros(N)
def wsh(f, g=0.9): at(sfx, whoosh(0.35, 300, 3000), F(f) - 5 / 30, g)
def shot(): n = int(0.11 * SR); t = np.arange(n) / SR; return (lp(rng.standard_normal(n), 2600) * np.exp(-t / 0.02) + np.sin(2 * np.pi * 110 * t) * np.exp(-t / 0.03) * 0.8) * 0.7
def burst(a, b, every=2, g=0.8):
    for f in range(a, b, every): at(sfx, shot(), F(f) + 0.004 * (f % 3), g * (0.85 + 0.15 * (f % 4 == 0)))
def honk(f0=300, d=0.28, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.25 * np.sin(np.pi * t / d)) * (1 - 0.3 * t / d); x = (np.cumsum(f) / SR % 1) * 2 - 1
    return (bp(x, 400, 1400) + 0.5 * bp(x, 1600, 3000)) * np.minimum(1, t / 0.015) * np.minimum(1, (d - t) / 0.05) * 0.35 * g
def boom(): return bone(72, 0.45, 0.15) * 1.2       # the emu's drumming
def engine(a, b, g=0.5, rate=13):
    n = int((F(b) - F(a)) * SR); t = np.arange(n) / SR; d = n / SR
    x = (np.sin(2 * np.pi * 52 * t) + 0.5 * np.sin(2 * np.pi * 104 * t)) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * rate * t))) + bp(rng.standard_normal(n), 120, 700) * 0.5
    at(sfx, lp(x, 900) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.3) * 0.22, F(a), g)
def ring(d=0.55): n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 1450 * t) + 0.6 * np.sin(2 * np.pi * 2210 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * t))) * np.minimum(1, (d - t) / 0.05) * 0.14
def brake(): n = int(0.5 * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 2600, 4200) * np.sin(np.pi * t / 0.5) * 0.4 + np.sin(2 * np.pi * 3100 * t) * np.sin(np.pi * t / 0.5) * 0.06
def clank():
    x = clink((900, 1530, 2380), 0.08) * 1.6; y = thud(160, 0.12) * 0.5; x[:len(y)] += y; return x
for k in range(0, 1093, 30): at(sfx, gust(1.2), F(k), 0.06)
birds(0, 1093)
for f in (116, 133, 192, 250, 298, 365, 436, 518, 625, 707, 831, 986): wsh(f)
# hook: the calendar, the gun firing, the emus don't care
at(sfx, shutter(), F(18), 0.8); at(sfx, pop(), F(19), 0.6); burst(30, 74); at(sfx, pop(), F(35), 0.5)
for f in (44, 56, 66): at(sfx, crunch(0.5), F(f), 0.4)
at(sfx, boom(), F(96), 0.7); at(sfx, honk(420, 0.22), F(100), 0.5); at(sfx, sparkle(), F(101), 0.5)
# y perdio: the white flag, the sad trombone, dazed stars
at(sfx, pop(), F(117), 0.6); at(sfx, bone(233, 0.28), F(119), 0.6); at(sfx, bone(220, 0.28), F(124), 0.6); at(sfx, bone(208, 0.6, 0.06), F(129), 0.6)
for f in (118, 126): at(sfx, chirp(), F(f), 0.6)
# Bill and his wheat
at(sfx, sparkle(), F(176), 0.6); at(sfx, ding(1568), F(180), 0.4)
# the herd
at(sfx, pop(), F(203), 0.7); at(sfx, ding(1318), F(205), 0.4); run(195, 232, 2, 0.35); at(sfx, gust(1.4), F(194), 0.6)
for f in (198, 212, 224): at(sfx, honk(280 + f % 60, 0.25), F(f), 0.5)
# pecking
for f in range(233, 249, 3): at(sfx, crunch(0.7), F(f), 0.5)
at(sfx, pop(), F(236), 0.7); at(sfx, whoosh(0.4, 300, 2000), F(238), 0.6)
# the telephone
for k in range(3): at(sfx, ring(0.18), F(251) + 0.24 * k, 0.8)
at(sfx, pop(), F(268), 0.7); at(sfx, honk(380, 0.2), F(282), 0.4)
# the truck arrives
engine(298, 360, 0.8); at(sfx, brake(), F(312), 0.7); at(sfx, thud(200, 0.06), F(318), 0.4)
at(sfx, sparkle(), F(317), 0.6); at(sfx, pop(), F(338), 0.7); at(sfx, pop(), F(344), 0.7); at(sfx, sparkle(), F(345), 0.5)
# dispara / scatter
burst(368, 396); at(sfx, pop(), F(380), 0.6); at(sfx, honk(500, 0.18), F(381), 0.5)
run(403, 436, 2, 0.35)
for f in (404, 410, 418, 427): at(sfx, honk(300 + 7 * (f % 30), 0.2), F(f), 0.45)
# the truck chase
engine(436, 518, 0.9, 16); burst(448, 470, 2, 0.6); run(436, 518, 3, 0.25)
at(sfx, whoosh(0.4, 400, 3000), F(484), 0.8); at(sfx, honk(460, 0.2), F(488), 0.5); at(sfx, whoosh(0.4, 400, 3000), F(496), 0.6)
# the dam
for f in range(520, 584, 11): at(sfx, splash() * 0.25, F(f), 0.3)
at(sfx, pop(), F(556), 0.7); at(sfx, ding(1318), F(558), 0.4); at(sfx, sparkle(), F(573), 0.5); at(sfx, laugh(0.9), F(574), 0.3)
# the jam
burst(584, 600, 2, 0.8); at(sfx, clank(), F(604), 0.6); at(sfx, clank(), F(609), 0.6); at(sfx, clank(), F(613), 0.9); at(sfx, spring(), F(613), 0.8); at(sfx, pop(), F(614), 0.5)
for f in range(616, 625, 2): at(sfx, thud(260, 0.04), F(f), 0.3)
at(sfx, honk(520, 0.2), F(617), 0.5)
# Espera
at(sfx, sweep(0.25, 300, 1400), F(625), 0.6); at(sfx, pop(), F(653), 0.7); at(sfx, pop(), F(694), 0.6); at(sfx, whoosh(0.3, 600, 3000), F(694), 0.6)
for f in range(640, 706, 10): at(sfx, thud(230, 0.05), F(f), 0.15)
# Veras: the lookout
at(sfx, boom(), F(707), 0.9); at(sfx, sparkle(), F(751), 0.6); at(sfx, ding(1568), F(756), 0.4)
for f in range(770, 790, 7): at(sfx, slide(0.15), F(f), 0.4)
at(sfx, pop(), F(790), 0.7)
for f in range(791, 822, 6): at(sfx, honk(560 - 3 * (f - 791), 0.22), F(f), 0.8)
run(815, 830, 2, 0.4); at(sfx, flap(0.6), F(800), 0.5)
# the army withdraws
engine(831, 893, 0.6, 10); at(sfx, bone(196, 0.5), F(872), 0.4); at(sfx, bone(185, 0.8, 0.08), F(878), 0.4)
for f in range(840, 890, 9): at(sfx, honk(400 + 5 * (f % 20), 0.16), F(f), 0.3)
# the dream
at(sfx, pop(), F(912), 0.6); at(sfx, sparkle(), F(914), 0.5); steps(939, 960, 5, 0.25); at(sfx, sparkle(), F(950), 0.6); at(sfx, ding(1568), F(962), 0.5)
# the shield
at(sfx, boom(), F(990), 0.6); at(sfx, pop(), F(1026), 0.8); at(sfx, bell(), F(1027), 0.7); at(sfx, sparkle(), F(1028), 0.7)
for f in (1030, 1036): at(sfx, pop(), F(f), 0.4)
at(sfx, honk(420, 0.25), F(1056), 0.5); at(sfx, sparkle(), F(1060), 0.5)
# ---------- mix: duck music under the voice, music +3 dB, sfx -6 dB (skill standard) ----------
venv = lp(np.abs(voice), 8); duck = 1 - 0.55 * np.clip(venv / (np.percentile(venv, 90) + 1e-9), 0, 1)
m = mus / (np.max(np.abs(mus)) + 1e-9) * 0.2 * 10 ** (3 / 20) * duck + pad / (np.max(np.abs(pad)) + 1e-9) * 0.16 * (0.6 + 0.4 * duck)
s = sfx / (np.max(np.abs(sfx)) + 1e-9) * 0.45 * 10 ** (-6 / 20)
mix = voice * 0.8 + m + s
fade = np.ones(N); fade[-int(0.2 * SR):] = np.linspace(1, 0, int(0.2 * SR)); mix *= fade
mix = np.tanh(mix * 1.1) / 1.1
sf.write("mix_raw.wav", np.stack([mix, mix], 1), SR)
sf.write("music.wav", m, SR); sf.write("sfx.wav", s, SR)
print("ok", N / SR)




