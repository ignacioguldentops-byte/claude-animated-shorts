# "Panenka": the same tarantella theme as the Maradona-hair reel (A minor, 6/8, one catchy loop) + SFX, ducked under the voice.
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; FR = 1647; TOTAL = FR / 30; N = int(TOTAL * SR)
rng = np.random.default_rng(7)
import sys
VOICE = sys.argv[1] if len(sys.argv) > 1 else "/home/user/maradona/voice_s/voice.wav"; TAG = sys.argv[2] if len(sys.argv) > 2 else ""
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
SEC = [(0, 64, 1.0, 1.0), (64, 114, 0.9, 0.6), (114, 287, 0.8, 0.6), (287, 373, 0.8, 0.5), (373, 431, 0.9, 0.7), (431, 501, 0.75, 0.4), (501, 640, 0.45, 0.0),
       (640, 666, 0.7, 0.3), (666, 781, 0.85, 0.6), (781, 843, 0.95, 0.8), (843, 972, 1.0, 0.8), (972, 1052, 0.6, 0.3), (1052, 1154, 0.42, 0.0), (1154, 1200, 0.0, 0.0),
       (1200, 1247, 0.35, 0.0), (1247, 1316, 0.7, 0.5), (1316, 1360, 0.45, 0.0), (1360, 1499, 1.1, 1.0), (1499, 1612, 0.6, 0.3), (1612, 1640, 1.0, 1.0), (1640, FR, 0.0, 0.0)]
gm = np.zeros(N); gp = np.zeros(N)
for a, b, g1, g2 in SEC: m_ = (tt >= F(a)) & (tt < F(b)); gm[m_] = g1; gp[m_] = g2
mus = mus * lp(gm, 6) + perc * lp(gp, 6) * 0.5
for kk in (0, 3, 7, 12): at(mus, pluck(semi(kk - 12), 1.4, 0.6), F(1612), 0.5)
at(mus, bass(semi(-24), 1.0), F(1612), 1.0)
pad = np.zeros(N)
at(pad, choir([semi(0), semi(4), semi(7), semi(12)], 1.4), F(83), 0.7)              # the chocolate bar
at(pad, choir([semi(0), semi(4), semi(7), semi(12)], 1.4), F(640), 0.8)             # the idea
at(pad, choir([semi(0), semi(3), semi(7)], 1.4), F(1150), 0.6)                      # wait...
at(pad, choir([semi(0), semi(4), semi(7), semi(12), semi(16)], 2.6), F(1360), 1.0)  # goal
at(pad, choir([semi(0), semi(4), semi(7), semi(12), semi(16)], 1.6), F(1473), 0.8)  # Panenka
def bone(f, dur, bend=0.0):
    n = int(dur * SR); t = np.arange(n) / SR; ff = f * (1 - bend * t / dur); ph = 2 * np.pi * np.cumsum(ff) / SR
    s = sum(np.sin(ph * h) / h for h in range(1, 7)); return lp(s, 1500) * np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.06) * 0.22
for i, (k, d) in enumerate(((3, 0.18), (2, 0.18), (1, 0.18), (0, 0.55))): at(pad, bone(semi(k - 12), d, 0.04 if i < 3 else 0.16), F(482) + i * 0.17, 0.9)   # "y paga"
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
    n = int((b - a) / 30 * SR); x = bp(rng.standard_normal(n), 250, 1100) * (0.6 + 0.4 * lp(np.abs(rng.standard_normal(n)), 3) * 4)
    x += bp(rng.standard_normal(n), 1100, 2600) * 0.3; t = np.arange(n) / SR; d = n / SR
    at(sfx, x * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4) * 0.06, F(a), g)
def scratch(d):
    n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 2500, 7000) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 7 * t))) * 0.18
# crowds / ambiences
roar = (bp(rng.standard_normal(N), 300, 2500) * 0.08 + bp(rng.standard_normal(N), 120, 600) * 0.05)
rg = np.zeros(N)
for a_, b_, g_ in ((0, 64, 0.6), (843, 972, 0.7), (972, 1052, 0.35), (1052, 1154, 0.25), (1154, 1247, 0.2), (1247, 1316, 0.35), (1316, 1360, 0.2), (1360, 1380, 1.3), (1380, 1422, 1.1)):
    rg[(tt >= F(a_)) & (tt < F(b_))] = g_
sfx += roar * lp(rg, 4) * 2.0
def tock(g=1.0): return thud(200, 0.07) * g
def swish(): n = int(0.5 * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 900, 5000) * np.exp(-t / 0.12) * 0.45
def tick(): return clink((2400, 3100), 0.01)
def heart():
    a = np.zeros(int(0.5 * SR)); at2(a, thud(55, 0.2), 0, 1.0); at2(a, thud(50, 0.2), 0.18, 0.7); return a
for f in (64, 114, 176, 287, 373, 431, 501, 666, 781, 843, 941, 972, 1052, 1154, 1247, 1316, 1380, 1422, 1499, 1594): at(sfx, whoosh(), F(f - 5), 0.45)
# hook: slow-motion whoosh, the ball hits the net
at(sfx, whoosh(1.2, 200, 1200), F(4), 0.8); at(sfx, swish(), F(52), 1.0); at(sfx, sparkle(), F(56), 0.7)
# chocolate bar lands
at(sfx, whoosh(0.4, 1500, 5000), F(70), 0.5); at(sfx, thud(240, 0.1), F(83), 0.9); at(sfx, boing(), F(86), 0.5); at(sfx, sparkle(), F(85), 0.8)
# keepie-ups, then the hard penalty and the save
for f in range(114, 150, 12): at(sfx, tock(0.5), F(f), 1.0)
for f in range(226, 250, 5): at(sfx, thud(300, 0.04), F(f), 0.15)
at(sfx, thud(150, 0.12), F(250), 1.0); at(sfx, whoosh(0.25, 600, 3000), F(251), 0.5); at(sfx, thud(110, 0.15), F(257), 0.9); at(sfx, thud(80, 0.25), F(262), 0.6)
# the bet
at(sfx, pop(), F(327), 0.7); at(sfx, clink(), F(330), 0.6); at(sfx, pop(), F(346), 0.7); at(sfx, scratch(0.3), F(348), 0.6)
# save, save
for k in (386, 410): at(sfx, thud(150, 0.12), F(k), 1.0); at(sfx, thud(110, 0.15), F(k + 7), 0.9); at(sfx, thud(80, 0.25), F(k + 11), 0.5)
# pays
for i, k in enumerate((446, 463, 480)): at(sfx, whoosh(0.18, 1500, 5000), F(k), 0.4); at(sfx, clink() if i == 1 else thud(260, 0.08), F(k + 5), 0.8); at(sfx, pop(), F(k + 5), 0.4)
# night: the clock, the idea
for f in range(503, 640, 15): at(sfx, tick(), F(f), 0.5)
at(sfx, whoosh(0.3, 400, 2000), F(600), 0.4); at(sfx, ding(), F(640), 0.9); at(sfx, sparkle(), F(642), 0.8)
# the chip at training
for f in range(707, 733, 5): at(sfx, thud(300, 0.04), F(f), 0.15)
at(sfx, whoosh(0.3, 400, 2000), F(727), 0.5); at(sfx, thud(80, 0.25), F(738), 0.6); at(sfx, tock(0.5), F(733), 1.0); at(sfx, swish(), F(772), 0.9); at(sfx, sparkle(), F(770), 0.6)
# the chocolate changes sides
for i in range(8): at(sfx, pop(), F(789 + i * 5), 0.35); at(sfx, thud(260, 0.06), F(797 + i * 5), 0.3)
# the final
at(sfx, whoosh(2.5, 200, 1500), F(850), 0.6)
for f in range(845, 970, 6): at(sfx, shutter(), F(f + rng.random() * 4), 0.25)
at(sfx, thud(70, 0.4), F(951), 0.9)
for f in range(1008, 1052, 8): at(sfx, thud(260, 0.05), F(f), 0.15)
for f in np.arange(1060, 1154, 22): at(sfx, heart(), F(f), 0.7)
at(sfx, thud(60, 0.5), F(1133), 0.9); at(sfx, clink((700, 1100), 0.05), F(1135), 0.6)
at(sfx, pop(), F(1207), 0.7)
# the run-up, the dive, the chip, the slow float, the net
for f in range(1268, 1298, 5): at(sfx, thud(300, 0.04), F(f), 0.18)
at(sfx, whoosh(0.35, 400, 2000), F(1288), 0.6); at(sfx, tock(0.5), F(1298), 1.0)
at(sfx, whoosh(1.4, 150, 900), F(1318), 0.7); at(sfx, swish(), F(1360), 1.1); at(sfx, sparkle(), F(1362), 0.9)
for f in range(1380, 1420, 5): at(sfx, shutter(), F(f + rng.random() * 3), 0.3)
# today: the kid's chip
at(sfx, tock(0.4), F(1440), 1.0); at(sfx, swish(), F(1474), 0.6); at(sfx, sparkle(), F(1473), 0.7)
# darts
for k in (1534, 1562, 1606): at(sfx, whoosh(0.15, 1500, 5000), F(k), 0.5); at(sfx, thud(400, 0.05), F(k + 5), 0.9); at(sfx, clink((1200, 1900), 0.02), F(k + 5), 0.4)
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
