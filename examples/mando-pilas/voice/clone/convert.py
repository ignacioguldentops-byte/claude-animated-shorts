# python convert.py <reference.wav> <out_dir> <src1.wav> [src2.wav ...]
# Speech-to-speech voice conversion with Chatterbox's S3Gen (MIT): words, timing and acting come from the source take,
# the voice from the reference clip (first 10 s). Output: 24 kHz mono, same length as the source. The model's own
# provenance watermark (Resemble "Perth") is applied to every file.
import sys, os, types, importlib, time
import numpy as np, torch, librosa, soundfile as sf
sp = [p for p in sys.path if p.endswith("site-packages")][0]
pkg = types.ModuleType("chatterbox"); pkg.__path__ = [os.path.join(sp, "chatterbox")]; sys.modules["chatterbox"] = pkg   # skip the package __init__ (it imports the TTS parts)
vc = importlib.import_module("chatterbox.vc")
STEPS = 16
ref, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
t0 = time.time()
m = vc.ChatterboxVC.from_local(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cb"), "cpu"); m.set_target_voice(ref); print("model ready", round(time.time() - t0, 1), "s")
for src in sys.argv[3:]:
    t = time.time(); a, _ = librosa.load(src, sr=16000); n = len(a)
    a = np.concatenate([np.zeros(3200, dtype=np.float32), a, np.zeros(4800, dtype=np.float32)])        # pad: very short lines convert badly without context
    with torch.inference_mode():
        tok, _ = m.s3gen.tokenizer(torch.from_numpy(a)[None]); torch.manual_seed(0)
        w, _ = m.s3gen.inference(speech_tokens=tok, ref_dict=m.ref_dict, n_cfm_timesteps=STEPS)
    w = w.squeeze(0).numpy(); w = w[int(0.2 * 24000):][:int(n * 1.5)]
    w = np.pad(w, (0, max(0, int(n * 1.5) - len(w))))
    w = m.watermarker.apply_watermark(w, sample_rate=m.sr)
    o = os.path.join(out, os.path.splitext(os.path.basename(src))[0] + ".wav"); sf.write(o, w, m.sr); print(o, round(len(w) / m.sr, 2), "s in", round(time.time() - t, 1), "s")
