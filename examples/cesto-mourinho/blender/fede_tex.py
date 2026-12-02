import sys
sys.path.insert(0, "/home/user/cesto")
import numpy as np
import bk

def wood_png(name="wood", c0=(0.36, 0.20, 0.10), c1=(0.22, 0.11, 0.05), N=1024, seed=2):
    y, x = np.mgrid[0:N, 0:N] / N
    n = bk.fbm(N, N, 5, seed=seed, base=3)
    rings = np.sin((y * 9 + n * 2.5 + 0.15 * np.sin(x * 6)) * 2 * np.pi * 4) * 0.5 + 0.5
    fine = bk.fbm(N, N, 3, seed=seed + 1, base=64)
    t = np.clip(rings ** 1.6 * 0.7 + fine * 0.3, 0, 1)[..., None]
    col = np.array(c0) * (1 - t) + np.array(c1) * t
    return bk.save_png(np.clip(col, 0, 1), name)

