import sys, os, numpy as np, librosa
for p in sys.argv[1:]:
    for x in sorted(os.listdir(p)):
        if not x.endswith(".wav"): continue
        w, _ = librosa.load(os.path.join(p, x), sr=16000)
        f, v, _ = librosa.pyin(w, fmin=70, fmax=420, sr=16000, frame_length=1024); e = librosa.feature.rms(y=w, frame_length=1024, hop_length=256)[0][:len(f)]; ff = f[v & ~np.isnan(f) & (e > 0.25 * e.max())]
        print(p.split("/")[-1], x, [int(v) for v in np.percentile(ff, [10, 50, 90])] if len(ff) else None)
