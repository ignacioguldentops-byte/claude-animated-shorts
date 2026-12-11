# python3 loud.py mix_raw.wav mix_final.wav : gain + look-ahead peak limiter, repeated until the file measures -14.0 LUFS
# (ffmpeg ebur128); the limiter works on the 4x oversampled signal, so the true peaks stay near -1.6 dBFS
import sys, subprocess, re, numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import resample_poly
x, sr = sf.read(sys.argv[1]); x = resample_poly(x, 4, 1, axis=0); LIM = 0.83; w = int(0.005 * sr * 4)
def limit(y):
    pk = maximum_filter1d(np.abs(y).max(axis=1), 2 * w + 1); g = np.minimum(1.0, LIM / np.maximum(pk, 1e-9)); g = uniform_filter1d(np.minimum(g, maximum_filter1d(-g, 2 * w + 1) * -1), w)
    return y * g[:, None]
def lufs(p):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1])
gdb = 9.0
for it in range(8):
    y = resample_poly(limit(x * 10 ** (gdb / 20)), 1, 4, axis=0); sf.write(sys.argv[2], y, sr, subtype="PCM_16"); I, pk = lufs(sys.argv[2]); print("gain", round(gdb, 2), "dB ->", I, "LUFS, true peak", pk, "dBFS")
    if abs(I + 14.0) < 0.06: break
    gdb += (-14.0 - I) * 1.25
