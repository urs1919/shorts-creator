"""Heap of rice with real grains on its surface, origin at base center. ONE mesh: scale it to let it grow, copy it with k.clone.
make(k, r=1, h=0.62, grain=0.1, n=1500, color='#FFF6E0', base='#EBD9B4', seed=1)
Helper: height(d, r, h) = surface height at distance d from the center (place half-buried figures)."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def height(d, r=1.0, h=0.62):
    u = min(1.0, d / r)
    return h * (1 - u) * (1 - 0.18 * math.exp(-9 * u)) if u < 1 else 0.0


def make(k, r=1.0, h=0.62, grain=0.1, n=1500, color="#FFF6E0", base="#EBD9B4", seed=1):
    from mathutils import Matrix, Vector, noise

    from ricegrain import scatter
    rnd = random.Random(seed)

    def bump(x, y):
        return 0.05 * h * noise.noise(Vector((3 * x / r, 3 * y / r, seed)))

    def surf(a, d):
        x, y = d * math.cos(a), d * math.sin(a)
        return Vector((x, y, height(d, r, h) + bump(x, y) * min(1, 6 * (1 - d / r))))
    N, M = 40, 14
    vs = [tuple(surf(0, 0))] + [tuple(surf(2 * math.pi * i / N, r * j / M)) for j in range(1, M + 1) for i in range(N)]
    fs = [(0, 1 + i, 1 + (i + 1) % N) for i in range(N)]
    fs += [(1 + j * N + i, 1 + (j + 1) * N + i, 1 + (j + 1) * N + (i + 1) % N, 1 + j * N + (i + 1) % N) for j in range(M - 1) for i in range(N)]
    root = k.empty(name="riceheap")
    m = k.mesh(vs, fs, base, parent=root, finish=False)
    slope = math.atan2(h, r)
    pl = []
    for i in range(n):
        out = i > 0.94 * n                                          # a few loose grains around the foot
        d = r * (rnd.uniform(0.98, 1.16) if out else math.sqrt(rnd.random()))
        a = rnd.uniform(0, 2 * math.pi)
        p = Vector((d * math.cos(a), d * math.sin(a), 0.1 * grain)) if out else surf(a, d)
        tilt = Matrix.Rotation(0 if out else slope, 3, Vector((-math.sin(a), math.cos(a), 0)))
        pl.append((p + Vector((0, 0, 0.06 * grain)), tilt @ Matrix.Rotation(rnd.uniform(0, 6.28), 3, "Z") @ Matrix.Rotation(rnd.uniform(-0.45, 0.45), 3, "Y"), grain * rnd.uniform(0.85, 1.15)))
    g = k.mesh(*scatter(pl), color, parent=root, finish=False)
    for o in (m, g):
        for p in o.data.polygons:
            p.use_smooth = True
    return k.join(root)
