# python speech_only.py in.wav out.wav : keep only the spoken stretches of the (cleaned) reference, joined with short fades
import sys, numpy as np, librosa, soundfile as sf
w, sr = librosa.load(sys.argv[1], sr=24000); hop = 240
e = librosa.feature.rms(y=w, frame_length=960, hop_length=hop)[0]; th = 0.12 * np.percentile(e, 95)
on = e > th
import scipy.ndimage as nd
on = nd.binary_closing(on, structure=np.ones(18)); on = nd.binary_opening(on, structure=np.ones(12)); on = nd.binary_dilation(on, structure=np.ones(7))
segs = []; i = 0
while i < len(on):
    if on[i]:
        j = i
        while j < len(on) and on[j]: j += 1
        segs.append((i * hop, min(len(w), j * hop))); i = j
    else: i += 1
segs = [(a, min(b, int(7.24 * sr))) if a < 7.24 * sr < b else (a, b) for a, b in segs]   # 7.3-7.9 s is a yell, not speech
out = []; f = int(0.012 * sr)
for a, b in segs:
    s = w[a:b].copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); out += [s, np.zeros(int(0.09 * sr), dtype=np.float32)]
y = np.concatenate(out); sf.write(sys.argv[2], y, sr); print([(round(a / sr, 2), round(b / sr, 2)) for a, b in segs], "total", round(len(y) / sr, 2))
