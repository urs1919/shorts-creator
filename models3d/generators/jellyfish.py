"""Glowing jellyfish, bell radius ~1, tentacles hang ~3 down, origin at the bell rim center. Static: `k.join`, then bake scale (x, y wide / z flat) = pulse.
make(k, color='#5CE1FF', core='#FF7BD5', arms=8)"""
import math


def make(k, color="#5CE1FF", core="#FF7BD5", arms=8):
    r = k.empty(name="jellyfish")
    n, m = 32, 9
    vs = [(math.sin(p) * math.cos(a) * (1 + 0.05 * math.cos(8 * a) * (j / m) ** 3), math.sin(p) * math.sin(a) * (1 + 0.05 * math.cos(8 * a) * (j / m) ** 3), 0.8 * math.cos(p))
          for j in range(m + 1) for p in (math.radians(2 + 100 * j / m),) for a in (2 * math.pi * i / n for i in range(n))]
    b = k.mesh(vs, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m) for i in range(n)], k.glass(color, 0.38), parent=r, finish=False)
    for p in b.data.polygons:
        p.use_smooth = True
    k.add("sphere", k.glow(core, 1.6), loc=(0, 0, 0.32), size=(0.42, 0.42, 0.26), parent=r, finish=False)
    k.tube([(math.cos(a) * 0.985, math.sin(a) * 0.985, -0.13) for a in (2 * math.pi * i / 32 for i in range(33))], 0.035, k.glow(color, 3), parent=r)
    for i in range(arms):
        a = 2 * math.pi * i / arms
        c, s = math.cos(a), math.sin(a)
        k.tube([(0.9 * c + 0.12 * math.sin(2.2 * q + i), 0.9 * s + 0.12 * math.cos(2.0 * q + i), -0.15 - q * (0.75 + 0.2 * (i % 3))) for q in (0, 0.6, 1.2, 1.8, 2.4, 3.0)],
               [0.03, 0.028, 0.024, 0.02, 0.014, 0.006], k.glow(color, 1.5), parent=r, sides=6)
    for i in range(4):
        a = math.pi / 4 + math.pi / 2 * i
        k.tube([(0.22 * math.cos(a) + 0.1 * math.sin(3 * q + i), 0.22 * math.sin(a), 0.2 - q) for q in (0, 0.4, 0.8, 1.2, 1.6)], [0.11, 0.12, 0.09, 0.06, 0.02], k.glow(core, 0.9), parent=r)
    return r
