# Shorten the long silences the voice leaves inside a line (at full stops): python3 tighten.py A B -> seg_B (speech untouched)
import os, sys, numpy as np, soundfile as sf
from lines import LINES, ESPERA
H = os.path.dirname(os.path.abspath(__file__)); A, B = sys.argv[1], sys.argv[2]; SR = 48000; os.makedirs(f"{H}/seg_{B}", exist_ok=True)
for i in range(len(LINES)):
    y, _ = sf.read(f"{H}/seg_{A}/{i:02d}.wav"); env = np.convolve(np.abs(y), np.ones(480) / 480, "same"); q = env < 0.015 * env.max()
    keep = 0.3 if i == ESPERA else 0.14; out = []; j = 0; n = len(y)
    while j < n:
        if q[j]:
            k = j
            while k < n and q[k]: k += 1
            L = k - j; m = int(keep * SR)
            if L > m: out.append(y[j:j + m // 2]); out.append(y[k - m // 2:k])
            else: out.append(y[j:k])
            j = k
        else:
            k = j
            while k < n and not q[k]: k += 1
            out.append(y[j:k]); j = k
    z = np.concatenate(out); sf.write(f"{H}/seg_{B}/{i:02d}.wav", z, SR); print(i, round(n / SR, 2), "->", round(len(z) / SR, 2))
