"""Cratered Moon as one mesh with real relief, for low flights and orbit shots. Origin at the sphere CENTER, top at z=+radius.
Spin around X = the ground streams toward -Y without a seam. half = covered degrees left/right of the flight line (90 = whole Moon).
make(k, radius=60, color='#A3A7B5', dark='#878B9B', half=48, na=1200, nb=260, craters=1500, rmin=0.018, rmax=0.085, seed=3)"""
import math

import numpy as np


def make(k, color="#A3A7B5", radius=60.0, dark="#878B9B", half=48, na=1200, nb=260, craters=1500, rmin=0.018, rmax=0.085, seed=3):
    rng = np.random.default_rng(seed)
    a = np.linspace(0, 2 * math.pi, na, endpoint=False)
    b = np.radians(np.linspace(-half, half, nb + 1) * 0.9995)
    A, B = np.meshgrid(a, b, indexing="ij")
    d = np.stack([np.sin(B), np.cos(B) * np.sin(A), np.cos(B) * np.cos(A)], -1).reshape(-1, 3)
    h = 0.004 * (np.sin(9 * d[:, 0] + 4 * d[:, 1]) * np.sin(11 * d[:, 2] - 5 * d[:, 1]))
    lim = math.sin(math.radians(half))
    for i in range(craters):
        x = rng.uniform(-lim, lim)
        t = rng.uniform(0, 2 * math.pi)
        c = np.array([x, math.sqrt(1 - x * x) * math.sin(t), math.sqrt(1 - x * x) * math.cos(t)])
        r = rmin * (rmax / rmin) ** (rng.random() ** 2.2)
        idx = np.nonzero(d @ c > math.cos(min(3.0, 1.7 * r)))[0]
        q = np.arccos(np.clip(d[idx] @ c, -1, 1)) / r
        bowl = np.where(q < 1, -0.32 * (1 - q ** 2) ** 0.8, 0)
        h[idx] += r * (np.nan_to_num(bowl) + 0.10 * np.exp(-((q - 1) / 0.2) ** 2))
    v = d * (radius * (1 + h))[:, None]
    n = nb + 1
    faces = [(i * n + j, i * n + j + 1, ((i + 1) % na) * n + j + 1, ((i + 1) % na) * n + j) for i in range(na) for j in range(nb)]
    root = k.empty(name="moonscape")
    m = k.mesh(v.tolist(), faces, k.pattern(color, dark, "noise", scale=11.0 / radius, amount=0.42, detail=2, seed=seed), parent=root, finish=False)
    m.data.polygons.foreach_set("use_smooth", [True] * len(m.data.polygons))
    return root
