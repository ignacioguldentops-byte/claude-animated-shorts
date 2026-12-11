# python clean_ref.py in.wav out.wav : remove the steady background (tones and hiss) of the reference clip by spectral subtraction;
# the background is estimated from the quietest frames of the clip itself
import sys, numpy as np, librosa, soundfile as sf
w, sr = librosa.load(sys.argv[1], sr=24000)
S = librosa.stft(w, n_fft=2048, hop_length=256); M, P = np.abs(S), np.angle(S)
e = (M ** 2).sum(0); q = e < np.percentile(e, 14)                       # quietest frames = gaps between phrases
N = np.percentile(M[:, q], 90, axis=1, keepdims=True)                   # background magnitude per bin
G = np.maximum(1 - (2.2 * N / np.maximum(M, 1e-9)) ** 2, 0.0) ** 0.5    # power subtraction with over-subtraction
import scipy.ndimage as nd
G = nd.median_filter(G, size=(3, 5)); G = np.maximum(G, 0.03)
y = librosa.istft(M * G * np.exp(1j * P), hop_length=256, length=len(w))
y = y / np.abs(y).max() * 0.8
sf.write(sys.argv[2], y, sr); print("quiet frames", int(q.sum()), "of", len(q), "rms before/after in quiet frames", float(np.sqrt((M[:, q] ** 2).mean())), float(np.sqrt(((M * G)[:, q] ** 2).mean())))
