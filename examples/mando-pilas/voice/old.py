# python3 old.py -> the old man's lines (after the fast-forward: P6-P9) in an aged voice: Praat PSOLA lowers the pitch a little
# and widens its swings, and a slow tremble (5.5 Hz) goes on the loudness and the pitch. The words and their timing stay.
import parselmouth, numpy as np, soundfile as sf
from parselmouth.praat import call
for i in ["P6", "P7", "P8", "P9"]:
    s = parselmouth.Sound(f"fin/{i}.wav"); sr = s.sampling_frequency
    m = call(s, "To Manipulation", 0.01, 75, 500); pt = call(m, "Extract pitch tier")
    call(pt, "Multiply frequencies", s.xmin, s.xmax, 0.88)
    n = call(pt, "Get number of points")
    for k in range(1, n + 1):
        t = call(pt, "Get time from index", k); f = call(pt, "Get value at index", k)
        call(pt, "Remove point", k); call(pt, "Add point", t, f * (1 + 0.035 * np.sin(2 * np.pi * 5.5 * t)))
    call([pt, m], "Replace pitch tier"); out = call(m, "Get resynthesis (overlap-add)")
    y = out.values[0]; t = np.arange(len(y)) / sr; y = y * (1 - 0.12 * (0.5 + 0.5 * np.sin(2 * np.pi * 5.5 * t)))
    y = y * 0.085 / np.sqrt((y[np.abs(y) > 0.02] ** 2).mean()); sf.write(f"fin/{i}.wav", np.clip(y, -0.98, 0.98), int(sr), subtype="PCM_16")
    print(i, round(len(y) / sr, 2))
