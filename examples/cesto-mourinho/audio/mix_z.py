# "El cesto": the same tarantella theme as the Maradona-hair reel (A minor, 6/8, one catchy loop) + SFX, ducked under the voice.
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; FR = 1543; TOTAL = FR / 30; N = int(TOTAL * SR)   # cue frames are final frames
rng = np.random.default_rng(7)
import sys
VOICE = sys.argv[1] if len(sys.argv) > 1 else "/home/user/maradona/voice_z/voice.wav"; TAG = sys.argv[2] if len(sys.argv) > 2 else ""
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
SEC = [(0, 84, 1.0, 1.0), (84, 236, 0.8, 0.6), (236, 358, 0.95, 0.9), (358, 414, 0.7, 0.4), (414, 514, 0.85, 0.7), (514, 630, 0.45, 0.12), (630, 704, 0.8, 0.6),
       (704, 764, 0.0, 0.0), (764, 908, 0.9, 0.8), (908, 988, 0.55, 0.25), (988, 1032, 0.3, 0.0), (1032, 1146, 0.22, 0.0), (1146, 1226, 0.9, 0.8), (1226, 1278, 1.0, 1.0),
       (1278, 1350, 0.6, 0.3), (1350, 1454, 0.9, 0.8), (1454, 1488, 0.8, 0.6), (1488, 1512, 1.0, 1.0), (1512, 1543, 0.0, 0.0)]
gm = np.zeros(N); gp = np.zeros(N)
for a, b, g1, g2 in SEC: m_ = (tt >= F(a)) & (tt < F(b)); gm[m_] = g1; gp[m_] = g2
mus = mus * lp(gm, 6) + perc * lp(gp, 6) * 0.5
for kk in (0, 3, 7, 12): at(mus, pluck(semi(kk - 12), 1.4, 0.6), F(1494), 0.5)
at(mus, bass(semi(-24), 1.0), F(1494), 1.0)
pad = np.zeros(N)
at(pad, choir([semi(0), semi(3), semi(7)], 1.6), F(704), 0.6)                       # wait...
at(pad, choir([semi(0), semi(4), semi(7), semi(12)], 1.8), F(768), 0.8)             # Veras
at(pad, choir([semi(0), semi(4), semi(7), semi(12), semi(16)], 2.0), F(1430), 1.0)  # "I am special"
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
for f in (84, 138, 236, 302, 358, 414, 514, 630, 704, 764, 846, 908, 988, 1032, 1146, 1226, 1278, 1350, 1454): at(sfx, whoosh(), F(f) - 5 / 30, 0.45)
def tip(f, k, g=0.5): at(sfx, pluck(semi(k), 0.14, 0.7), F(f), g)          # pizzicato tiptoe
def squeak(f, g=0.35): at(sfx, chirp(), F(f), g)                              # a castor that needs oil
def beat(f, g=1.0): at(sfx, thud(58, 0.12), F(f), g); at(sfx, thud(50, 0.14), F(f + 4), g * 0.8)
# hook: the basket rattles
for k, f in enumerate(range(2, 44, 4)): at(sfx, thud(190 + 30 * (k % 3), 0.05), F(f), 0.7); at(sfx, scrub(0.08), F(f), 0.3)
at(sfx, boing(), F(6), 0.5); at(sfx, pop(), F(33), 0.9); at(sfx, bell(), F(34), 0.6); at(sfx, whoosh(0.25, 500, 3000), F(43), 0.8); at(sfx, thud(85, 0.3), F(47), 1.2); at(sfx, pop(), F(62), 0.7)
# the laundry
at(sfx, hum(4.6), F(86), 0.55); at(sfx, sparkle(), F(110), 0.5)
for k, f in enumerate(range(140, 164, 3)): at(sfx, pop(), F(f), 0.25 + 0.05 * (k % 3))
for f in (170, 176, 182, 188): at(sfx, boing(), F(f), 0.35); at(sfx, thud(320, 0.04), F(f + 10), 0.35)
at(sfx, tune([12, 15, 19, 15, 12, None], 0.14), F(204), 0.9)
# the dressing room
murmur(236, 358, 1.3); at(sfx, pop(), F(250), 0.8); at(sfx, pop(), F(305), 0.8); at(sfx, sparkle(), F(322), 0.7); at(sfx, whoosh(0.2, 800, 4000), F(337), 0.7); at(sfx, crash(), F(343), 0.8); at(sfx, thud(85, 0.3), F(343), 1.2)
# the manager; banned
at(sfx, thud(75, 0.4), F(386), 1.2); at(sfx, sparkle(), F(390), 0.6)
at(sfx, whistle(0.7), F(418), 1.2); at(sfx, pop(), F(472), 0.8); at(sfx, buzz(0.3), F(473), 0.9); at(sfx, pop(), F(494), 0.8); at(sfx, buzz(0.35), F(495), 1.0)
for f in range(416, 440, 8): at(sfx, thud(220, 0.06), F(f), 0.2)
# he sneaks in
for k, f in enumerate(range(518, 602, 7)): tip(f, [0, 3, 7, 3, 0, 3, 8, 3][k % 8], 0.55)
at(sfx, pop(), F(566), 0.7)
for k, f in enumerate(range(585, 627, 3)): at(sfx, thud(1100 + 300 * (k % 2), 0.012), F(f), 0.45)
at(sfx, whoosh(0.2, 800, 4000), F(602), 0.6); at(sfx, thud(140, 0.12), F(607), 0.9); at(sfx, ding(1568), F(626), 0.4)
# hidden; the players arrive
at(sfx, pop(), F(647), 0.5); murmur(656, 704, 1.6); at(sfx, pop(), F(674), 0.7); at(sfx, pop(), F(677), 0.6); at(sfx, laugh(1.0), F(686), 0.5)
# wait: knocks at the door
for f in (706, 710, 714, 733, 737): at(sfx, thud(150, 0.07), F(f), 1.3)
at(sfx, pop(), F(728), 0.8); at(sfx, drain(), F(742), 0.4)
# into the basket
for f in range(766, 790, 6): squeak(f, 0.3)
at(sfx, zipp(), F(788), 0.6); at(sfx, pop(), F(792), 0.7); at(sfx, boing(), F(800), 0.8); at(sfx, fall(0.4), F(802), 0.5); at(sfx, thud(80, 0.3), F(814), 1.4); at(sfx, scrub(0.3), F(814), 0.9)
for f in range(826, 846, 5): at(sfx, scrub(0.12), F(f), 0.5)
at(sfx, slide(0.5), F(848), 1.0); at(sfx, thud(200, 0.08), F(864), 0.6); at(sfx, whoosh(0.5, 300, 1800), F(888), 0.5); at(sfx, whoosh(0.5, 300, 1800), F(900), 0.4)
# the corridor
for f in range(910, 986, 9): squeak(f, 0.3)
at(sfx, tune([12, 14, 15, 12, 14, 15, 19, None], 0.13), F(912), 1.0)
for k, f in enumerate(range(943, 986, 6)): tip(f, [0, 1, 0, 1, 3, 1, 0, 1][k % 8] - 5, 0.5)
at(sfx, pop(), F(975), 0.8)
# the lid
at(sfx, thud(70, 0.35), F(1000), 1.8); at(sfx, bang(), F(1000), 0.5); at(sfx, scrub(0.2), F(1001), 0.8); at(sfx, tune([19, 15, 12, 15, 19, None], 0.12), F(1010), 1.0); at(sfx, pop(), F(1016), 0.6)
# inside: heartbeat getting faster, socks landing, no air
f = 1036.0; step = 22.0
while f < 1140: beat(f, 0.9 + 0.5 * (f - 1036) / 104); f += step; step = max(8.0, step * 0.9)
at(sfx, hum(3.6), F(1034), 0.35)
for k in range(5): at(sfx, fall(0.25), F(1056 + k * 5), 0.3); at(sfx, thud(300, 0.04), F(1065 + k * 5), 0.45)
at(sfx, whoosh(0.6, 300, 1500), F(1100), 0.6); at(sfx, whoosh(0.5, 300, 1500), F(1118), 0.7); at(sfx, drain(), F(1128), 0.5)
# the basket is opened
at(sfx, zipp(), F(1170), 0.7); at(sfx, whoosh(0.6, 300, 5000), F(1178), 1.0); at(sfx, pop(), F(1184), 0.8); at(sfx, thud(120, 0.2), F(1196), 0.9)
for f in (1200, 1206, 1213, 1219): at(sfx, chirp(), F(f), 0.6)
# 4-2
murmur(1226, 1278, 2.8); at(sfx, horn(0.9), F(1230), 0.5); at(sfx, pop(), F(1244), 0.9); at(sfx, ding(1568), F(1252), 0.9); at(sfx, laugh(1.2), F(1250), 0.5)
# fourteen years
for f in range(1290, 1320, 2): at(sfx, scrub(0.05), F(f), 0.45)
at(sfx, ding(1318), F(1320), 0.7); at(sfx, pop(), F(1326), 0.8); at(sfx, boing(), F(1330), 0.5)
# "I am special"
for f in range(1396, 1452, 5): at(sfx, shutter(), F(f), 0.5)
at(sfx, fall(0.25), F(1422), 0.5); at(sfx, ding(1568), F(1430), 0.9); at(sfx, sparkle(), F(1432), 0.9)
# away with the laundry
for f in range(1458, 1540, 9): squeak(f, 0.3)
at(sfx, tune([12, 14, 15, 12, 14, 15, 19, 15, 12, None], 0.115), F(1458), 1.3)
at(sfx, whoosh(0.25, 500, 3000), F(1486), 0.8); at(sfx, pop(), F(1492), 0.9); at(sfx, sparkle(), F(1496), 0.8)
# ---------- mix: duck music under the voice, music +3 dB, sfx -6 dB (skill standard) ----------
venv = lp(np.abs(voice), 8); duck = 1 - 0.55 * np.clip(venv / (np.percentile(venv, 90) + 1e-9), 0, 1)
m = mus / (np.max(np.abs(mus)) + 1e-9) * 0.2 * 10 ** (3 / 20) * duck + pad / (np.max(np.abs(pad)) + 1e-9) * 0.16 * (0.6 + 0.4 * duck)
s = sfx / (np.max(np.abs(sfx)) + 1e-9) * 0.45 * 10 ** (-6 / 20)
mix = voice * 0.8 + m + s
fade = np.ones(N); fade[-int(0.2 * SR):] = np.linspace(1, 0, int(0.2 * SR)); mix *= fade
mix = np.tanh(mix * 1.1) / 1.1
sf.write("mix_rawN.wav", np.stack([mix, mix], 1), SR)
sf.write("music.wav", m, SR); sf.write("sfx.wav", s, SR)
print("ok", N / SR)


