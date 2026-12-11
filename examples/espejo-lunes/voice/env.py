# python3 env.py -> ../src/env.json: loudness of ../audio/voice.wav at 60 Hz (0..1). show.js opens the mouth with it,
# so the mouth is shut in every silence and moves with the real sound (the word marks alone start early after a pause).
import wave, json, numpy as np
w = wave.open("../audio/voice.wav"); sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
hop = sr // 60; win = sr // 40
env = np.array([float(np.sqrt((a[max(0, i - win // 2):i + win // 2] ** 2).mean())) for i in range(0, len(a), hop)])
env = np.clip(env / np.percentile(env[env > 0.01], 85), 0, 1)
json.dump([round(float(v), 3) for v in env], open("../src/env.json", "w")); print(len(env), "samples")
