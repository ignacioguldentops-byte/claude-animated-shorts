# "La camiseta rosa": the same tarantella theme as the Maradona-hair reel (A minor, 6/8, one catchy loop) + SFX, ducked under the voice.
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; FR = 1521; TOTAL = FR / 30; N = int(TOTAL * SR)
rng = np.random.default_rng(7)
import sys
VOICE = sys.argv[1] if len(sys.argv) > 1 else "/home/user/maradona/voice_j2/voice.wav"; TAG = sys.argv[2] if len(sys.argv) > 2 else ""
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
SEC = [(0, 113, 1.0, 1.0), (113, 276, 0.85, 0.7), (276, 360, 0.7, 0.4), (360, 410, 0.85, 0.6), (410, 471, 0.5, 0.0), (471, 559, 0.8, 0.5), (559, 661, 0.6, 0.2),
       (661, 729, 0.85, 0.6), (729, 760, 0.0, 0.0), (760, 805, 0.35, 0.0), (805, 969, 0.95, 0.8), (969, 1065, 1.0, 0.9), (1065, 1163, 1.1, 1.0), (1163, 1319, 1.0, 0.8),
       (1319, 1450, 0.8, 0.5), (1450, 1478, 0.6, 0.3), (1478, 1500, 1.0, 1.0), (1500, FR, 0.0, 0.0)]
gm = np.zeros(N); gp = np.zeros(N)
for a, b, g1, g2 in SEC: m_ = (tt >= F(a)) & (tt < F(b)); gm[m_] = g1; gp[m_] = g2
mus = mus * lp(gm, 6) + perc * lp(gp, 6) * 0.5
for kk in (0, 3, 7, 12): at(mus, pluck(semi(kk - 12), 1.4, 0.6), F(1478), 0.5)
at(mus, bass(semi(-24), 1.0), F(1478), 1.0)
pad = np.zeros(N)
at(pad, choir([semi(0), semi(3), semi(7)], 1.2), F(87), 0.6)                         # it faded
at(pad, choir([semi(0), semi(4), semi(7), semi(12)], 1.4), F(241), 0.8)             # they play in pink
at(pad, choir([semi(0), semi(3), semi(7)], 1.4), F(729), 0.6)                       # wait...
at(pad, choir([semi(0), semi(4), semi(7), semi(12), semi(16)], 2.2), F(1101), 1.0)  # more titles than anyone
at(pad, choir([semi(0), semi(4), semi(7), semi(12)], 1.6), F(1236), 0.8)            # invited Notts County
at(pad, choir([semi(0), semi(4), semi(7), semi(12), semi(16)], 1.6), F(1466), 0.9)  # doesn't fade
def bone(f, dur, bend=0.0):
    n = int(dur * SR); t = np.arange(n) / SR; ff = f * (1 - bend * t / dur); ph = 2 * np.pi * np.cumsum(ff) / SR
    s = sum(np.sin(ph * h) / h for h in range(1, 7)); return lp(s, 1500) * np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.06) * 0.22
for i, (k, d) in enumerate(((3, 0.2), (2, 0.2), (1, 0.2), (0, 0.6))): at(pad, bone(semi(k - 12), d, 0.04 if i < 3 else 0.16), F(432) + i * 0.19, 0.9)   # the pink is gone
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
def scrub(d):
    n = int(d * SR); t = np.arange(n) / SR; return bp(rng.standard_normal(n), 900, 4000) * (0.3 + 0.7 * np.abs(np.sin(2 * np.pi * 3 * t))) * 0.2
def splash(): n = int(0.6 * SR); t = np.arange(n) / SR; return (bp(rng.standard_normal(n), 400, 3500) * np.exp(-t / 0.12) + bp(rng.standard_normal(n), 2000, 7000) * np.exp(-t / 0.05) * 0.5) * 0.6
def drain(): n = int(0.8 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 2.2) + 200) / SR) * env(n, 0.005, 0.35) * 0.35
def chirp(): n = int(0.25 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(3200 + 1400 * np.sin(2 * np.pi * 14 * t)) / SR) * env(n, 0.005, 0.06) * 0.15
def fall(d=0.5): n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(1800 - 1400 * t / d) / SR) * np.minimum(1, t / 0.02) * 0.2
def bang(): n = int(1.0 * SR); t = np.arange(n) / SR; x = lp(rng.standard_normal(n), 900) * np.exp(-t / 0.08); x += hp(rng.standard_normal(n), 3000) * (rng.random(n) < 0.004) * np.exp(-t / 0.4) * 3; return x * 0.5
def whistle(d=0.7): n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(2800 + 120 * np.sign(np.sin(2 * np.pi * 30 * t))) / SR) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05) * 0.18
def hum(d): n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 110 * t) * 0.5 + bp(rng.standard_normal(n), 200, 900) * 0.6) * (0.6 + 0.4 * np.sin(2 * np.pi * 4 * t)) * 0.15
roar = (bp(rng.standard_normal(N), 300, 2500) * 0.08 + bp(rng.standard_normal(N), 120, 600) * 0.05)
rg = np.zeros(N)
for a_, b_, g_ in ((1065, 1163, 0.9), (1163, 1236, 1.0), (1236, 1319, 0.6), (1319, 1450, 0.6)): rg[(tt >= F(a_)) & (tt < F(b_))] = g_
sfx += roar * lp(rg, 4) * 2.0
for f in (113, 276, 410, 471, 559, 661, 729, 805, 873, 969, 1065, 1163, 1236, 1319, 1450): at(sfx, whoosh(), F(f - 5), 0.45)
# hook
at(sfx, sparkle(), F(8), 0.7); at(sfx, whoosh(0.25, 800, 4000), F(64), 0.6); at(sfx, drain(), F(87), 1.0)
for f in (90, 96, 103, 110): at(sfx, pop(), F(f), 0.3)
for f in (120, 150, 190, 228, 262): at(sfx, chirp(), F(f), 0.8)
for f in (240, 246): at(sfx, pop(), F(f), 0.3)
# washing
at(sfx, scrub(2.7), F(278), 0.9); at(sfx, splash(), F(358), 1.0); at(sfx, splash(), F(381), 1.0)
for f in (364, 370, 388, 395): at(sfx, pop(), F(f), 0.25)
for f in (420, 455): at(sfx, chirp(), F(f), 0.5)
at(sfx, pop(), F(488), 0.4); at(sfx, clink((2400, 3600), 0.08), F(531), 0.8)
# the letter
at(sfx, scratch(2.4), F(568), 1.0); at(sfx, sparkle(), F(614), 0.5); at(sfx, whoosh(0.4, 1200, 5000), F(645), 0.7)
# the crate falls, opens
at(sfx, fall(0.45), F(694), 1.0); at(sfx, thud(90, 0.3), F(707), 1.1); at(sfx, clink((900, 1400), 0.02), F(707), 0.5)
at(sfx, clink((500, 800), 0.05), F(735), 0.6)
for f in (738, 744, 750, 756): at(sfx, whoosh(0.2, 1500, 5000), F(f), 0.4)
at(sfx, pop(), F(776), 0.8)
# Nottingham
at(sfx, sparkle(), F(812), 0.5)
for f in (884, 900, 928): at(sfx, thud(260, 0.08), F(f + 7), 0.6)
at(sfx, clink((2200, 3000), 0.05), F(918), 0.6); at(sfx, thud(150, 0.12), F(950), 0.8)
# proud stripes; the crate is kicked away
at(sfx, sparkle(), F(975), 0.7); at(sfx, thud(150, 0.12), F(1024), 0.9); at(sfx, whoosh(0.4, 600, 3000), F(1026), 0.6)
# trophies
for i in range(6): at(sfx, clink((1760 * 2 ** (i / 12), 2637), 0.1), F(1101 + i * 8), 0.7); at(sfx, thud(200, 0.06), F(1101 + i * 8), 0.4)
# fireworks, handshake, whistle
for k in range(7): at(sfx, bang(), F(1166 + k * 9 + 2), 0.6)
at(sfx, pop(), F(1236), 0.5); at(sfx, whistle(0.8), F(1293), 1.0)
at(sfx, sparkle(), F(1336), 0.8)
# washing machine
at(sfx, hum(0.35), F(1450), 0.9); at(sfx, ding(1568), F(1458), 0.8); at(sfx, whoosh(0.3, 600, 3000), F(1460), 0.5); at(sfx, sparkle(), F(1468), 1.0)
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
