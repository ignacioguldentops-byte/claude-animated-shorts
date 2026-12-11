# python make_ref.py <reference audio, 24 kHz mono> <out.wav> : the conversion reference used for the mirror sketch -
# only the five clean speech stretches of the user's reference recording (no laughter, no yell, no music), joined with
# 0.1 s of silence. Measured with segsim.py: these stretches agree with each other best.
import sys, numpy as np, soundfile as sf
x, sr = sf.read(sys.argv[1]); x = x.mean(1) if x.ndim > 1 else x
S = [(0.14, 2.14), (4.30, 5.62), (6.02, 7.24), (8.26, 9.08), (9.94, 11.15)]; out = []; f = int(0.012 * sr)
for a, b in S:
    s = x[int(a * sr):int(b * sr)].copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); out += [s, np.zeros(int(0.10 * sr))]
sf.write(sys.argv[2], np.concatenate(out).astype(np.float32), sr)
