# Estimate the frame at which each word of the narration starts: python3 words.py [tag]
# Inside a line the pauses found in the audio are matched to the punctuation; between pauses words share time by length.
import os, re, sys, json, numpy as np, soundfile as sf
from lines import LINES, PAUSE
H = os.path.dirname(os.path.abspath(__file__)); TAG = sys.argv[1] if len(sys.argv) > 1 else "B"; SR = 48000
t = 0.15; out = []
for i, (text, _) in enumerate(LINES):
    y, _sr = sf.read(f"{H}/seg_{TAG}/{i:02d}.wav"); n = len(y)
    env = np.convolve(np.abs(y), np.ones(960) / 960, "same"); quiet = env < 0.02 * env.max()
    gaps = []; j = 0
    while j < n:
        if quiet[j]:
            k = j
            while k < n and quiet[k]: k += 1
            if k - j > 0.09 * SR and j > 0.05 * SR and k < n - 0.05 * SR: gaps.append((j / SR, k / SR))
            j = k
        else: j += 1
    clauses = [c.strip() for c in re.split(r"(?<=[.,:?…])\s+|\.\.\.\s*", text) if c.strip()]
    gaps = sorted(sorted(gaps, key=lambda g: g[0] - g[1])[: len(clauses) - 1])
    bounds = [0.0] + [g[1] for g in gaps] + [n / SR]; ends = [g[0] for g in gaps] + [n / SR]
    if len(bounds) != len(clauses) + 1:   # fewer pauses than punctuation marks: treat the line as one clause
        clauses = [text]; bounds = [0.0, n / SR]; ends = [n / SR]
    for c, a, b in zip(clauses, bounds, ends):
        ws = c.split(); L = [len(re.sub(r"\W", "", w)) + 1.5 for w in ws]; s = 0
        for w, l in zip(ws, L): out.append((i, re.sub(r"[^\wáéíóúñü]", "", w.lower()), round((t + a + (b - a) * s / sum(L)) * 30))); s += l
    t += n / SR + PAUSE[i]
for i in range(len(LINES)): print(i, " ".join(f"{w}:{f}" for li, w, f in out if li == i))
