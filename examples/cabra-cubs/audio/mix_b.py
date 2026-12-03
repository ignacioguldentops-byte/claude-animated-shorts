# "La cabra": the same tarantella theme as the Maradona-hair reel (A minor, 6/8, one catchy loop) + SFX, ducked under the voice.
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; FR = 1510; TOTAL = FR / 30; N = int(TOTAL * SR)   # cue frames are final frames
rng = np.random.default_rng(7)
import sys
VOICE = sys.argv[1] if len(sys.argv) > 1 else "/home/user/maradona/voice_b/voice.wav"; TAG = sys.argv[2] if len(sys.argv) > 2 else ""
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
# sections: (frame a, b, music gain, percussion gain)
SEC = [(0, 58, 1.0, 1.0), (58, 118, 0.9, 0.8), (118, 196, 0.8, 0.6), (196, 282, 0.7, 0.4), (282, 370, 0.95, 0.9), (370, 472, 0.8, 0.6), (472, 541, 0.7, 0.4),
       (541, 581, 0.5, 0.2), (581, 612, 0.9, 0.8), (612, 690, 0.0, 0.0), (690, 788, 0.6, 0.3), (788, 836, 0.5, 0.2), (836, 890, 0.3, 0.0), (890, 976, 0.9, 0.8),
       (976, 1086, 0.95, 0.9), (1086, 1112, 0.2, 0.0), (1112, 1194, 0.6, 0.3), (1194, 1228, 1.0, 1.0), (1228, 1305, 0.9, 0.8), (1305, 1350, 0.7, 0.5),
       (1350, 1416, 0.35, 0.0), (1416, 1476, 1.0, 1.0), (1476, 1510, 0.0, 0.0)]
gm = np.zeros(N); gp = np.zeros(N)
for a, b, g1, g2 in SEC: m_ = (tt >= F(a)) & (tt < F(b)); gm[m_] = g1; gp[m_] = g2
mus = mus * lp(gm, 6) + perc * lp(gp, 6) * 0.5
for kk in (0, 3, 7, 12): at(mus, pluck(semi(kk - 12), 1.4, 0.6), F(1462), 0.5)
at(mus, bass(semi(-24), 1.0), F(1462), 1.0)
pad = np.zeros(N)
at(pad, choir([semi(0), semi(3), semi(7)], 1.8), F(615), 0.6)                       # Espera...
at(pad, choir([semi(0), semi(4), semi(7), semi(12)], 1.8), F(695), 0.8)             # Veras
at(pad, choir([semi(0), semi(4), semi(7), semi(12), semi(16)], 1.6), F(1152), 0.7)  # 71 years later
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
for f in (58, 118, 196, 282, 370, 472, 541, 581, 687, 788, 836, 890, 976, 1112, 1194, 1228, 1305, 1350, 1416): at(sfx, whoosh(), F(f) - 5 / 30, 0.45)
# 1 hook: out! ... 2 the cloud and the 71 years
at(sfx, bleat(0.4), F(1), 0.8); at(sfx, whistle(0.45), F(9), 0.9); at(sfx, pop(), F(11), 0.7); at(sfx, thud(85, 0.3), F(25), 1.2); at(sfx, bleat(0.5, 400), F(27), 0.9); at(sfx, fall(0.4), F(42), 0.5)
at(sfx, thunder(), F(62), 1.2); at(sfx, thud(70, 0.35), F(68), 1.4); at(sfx, ding(1318), F(69), 0.5); at(sfx, thunder(), F(96), 0.9); at(sfx, bone(165, 0.6, 0.12), F(100), 0.6)
# 3 the tavern, 1945 ... 4 Billy and Murphy
murmur(118, 196, 1.4); at(sfx, pop(), F(143), 0.9); at(sfx, clink(), F(160), 0.7); at(sfx, laugh(1.0), F(170), 0.5)
at(sfx, pop(), F(205), 0.7); steps(231, 252, 5, 0.35); at(sfx, bell(), F(252), 0.5); at(sfx, bleat(0.6), F(264), 1.1); at(sfx, sparkle(), F(266), 0.8)
# 5 the final, and they are winning
murmur(282, 348, 2.0); murmur(348, 370, 3.2); at(sfx, pop(), F(291), 0.8); at(sfx, pop(), F(317), 0.8); at(sfx, ding(1568), F(348), 0.8); at(sfx, thud(85, 0.3), F(354), 1.1); at(sfx, horn(0.8), F(356), 0.5)
# 6 two tickets
at(sfx, pop(), F(393), 0.9); at(sfx, coin(0), F(399), 0.8); at(sfx, ding(1318), F(418), 0.5); at(sfx, whoosh(0.3, 600, 3200), F(444), 0.7); at(sfx, crunch(), F(459), 1.1); at(sfx, sparkle(), F(461), 0.7); at(sfx, bleat(0.35, 470), F(465), 0.8)
# 7 thrown out
murmur(472, 541, 1.5); at(sfx, buzz(1.3), F(474), 0.5); at(sfx, whistle(0.5), F(487), 1.0); at(sfx, thud(140, 0.12), F(491), 0.9); at(sfx, pop(), F(491), 0.7); at(sfx, bleat(0.4, 380), F(505), 0.7)
# 8 the reason? ... 9 the goat stinks
at(sfx, pop(), F(546), 0.9); at(sfx, boing(), F(548), 0.6)
at(sfx, buzz(0.9), F(583), 0.7); at(sfx, bone(98, 0.45, 0.25), F(599), 1.0); at(sfx, thud(85, 0.3), F(599), 1.0); at(sfx, bleat(0.4), F(607), 0.8)
# 10 wait... (silence: a cricket, a question mark, a bleat)
at(sfx, chirp(), F(628), 0.7); at(sfx, pop(), F(644), 0.9); at(sfx, chirp(), F(658), 0.6); at(sfx, bleat(0.5, 400), F(674), 0.7)
# 11 the curse ... 12 they will not win again
at(sfx, buzz(0.4), F(738), 0.8); at(sfx, thud(140, 0.12), F(740), 0.8); at(sfx, thunder(), F(774), 1.5); at(sfx, thud(70, 0.35), F(775), 1.2); at(sfx, bleat(0.45, 360), F(780), 0.8)
at(sfx, thunder(), F(790), 0.8); at(sfx, buzz(0.35), F(804), 1.0); at(sfx, thud(85, 0.3), F(822), 1.1)
# 13 they lose
at(sfx, thud(85, 0.3), F(845), 1.0); at(sfx, bone(196, 0.45, 0.06), F(848), 0.7); at(sfx, bone(185, 0.45, 0.06), F(861), 0.7); at(sfx, bone(165, 0.8, 0.12), F(874), 0.7)
for f in (852, 866, 880): at(sfx, fall(0.2), F(f), 0.35)
# 14 the telegram
at(sfx, scratch(0.7), F(899), 0.6)
for f in (919, 934): at(sfx, zipp(), F(f), 0.5); at(sfx, ding(2093), F(f + 2), 0.35)
at(sfx, pop(), F(948), 0.9); at(sfx, thud(85, 0.3), F(955), 1.0); at(sfx, laugh(1.0), F(957), 0.6); at(sfx, bleat(0.5), F(964), 1.0)
# 15 goats on the grass ... 16 nothing
steps(980, 1084, 6, 0.25)
for f in (990, 1012, 1034, 1056, 1078): at(sfx, clink((2100, 3150), 0.08), F(f), 0.5)
at(sfx, ding(1318), F(998), 0.5); at(sfx, bleat(0.45, 450), F(1036), 0.9); at(sfx, bleat(0.4, 390), F(1062), 0.8)
at(sfx, whoosh(0.8, 200, 1200), F(1086), 0.7); at(sfx, chirp(), F(1089), 0.5); at(sfx, buzz(0.3), F(1092), 0.9); at(sfx, thud(85, 0.3), F(1093), 0.9)
# 17 2016, 71 years later ... 18 champions
at(sfx, pop(), F(1117), 0.9); at(sfx, ding(1318), F(1131), 0.5); at(sfx, bone(110, 0.3, 0.1), F(1152), 0.7); at(sfx, pop(), F(1155), 0.8); at(sfx, sparkle(), F(1178), 0.7)
murmur(1194, 1228, 3.4); at(sfx, horn(0.9), F(1196), 0.6); at(sfx, thud(85, 0.3), F(1197), 1.2); at(sfx, sparkle(), F(1199), 0.9); at(sfx, pop(), F(1206), 0.7); at(sfx, pop(), F(1214), 0.7)
# 19 the tavern today ... 20 the sign
murmur(1228, 1305, 1.6); at(sfx, pop(), F(1235), 0.9)
for f in (1282, 1288, 1295): at(sfx, clink(), F(f), 0.7)
at(sfx, laugh(1.0), F(1284), 0.5)
at(sfx, thud(85, 0.3), F(1320), 1.1); at(sfx, ding(1568), F(1321), 0.8); at(sfx, sparkle(), F(1323), 0.8); at(sfx, bleat(0.4), F(1338), 0.7)
# 21 the goat that did not see the game ... 22 the star
at(sfx, bone(196, 0.5, 0.06), F(1362), 0.6); at(sfx, bone(175, 0.8, 0.1), F(1382), 0.6); at(sfx, fall(0.2), F(1394), 0.35); at(sfx, bleat(0.6, 330), F(1402), 0.7)
murmur(1416, 1476, 2.4); at(sfx, pop(), F(1421), 0.8); at(sfx, thud(85, 0.3), F(1434), 1.1); at(sfx, sparkle(), F(1435), 0.9); at(sfx, ding(1568), F(1436), 0.6)
for f in (1441, 1448, 1459, 1467): at(sfx, shutter(), F(f), 0.5)
at(sfx, pop(), F(1463), 0.8); at(sfx, sparkle(), F(1458), 0.7); at(sfx, bleat(0.7, 440), F(1474), 1.2)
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



