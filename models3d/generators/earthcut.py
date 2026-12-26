"""Earth cut in half, cut face toward -Y: crust, mantle, glowing outer core, inner core ball. Origin at center.
make(k, radius=4, seed=4)"""
import math
import random


def make(k, color="blue", radius=4.0, land="green", seed=4):
    R, rnd = radius, random.Random(seed)
    root = k.empty(name="earthcut")
    n, m, v, f = 48, 24, [], []
    for j in range(n + 1):
        th = math.pi * j / n
        for i in range(m + 1):
            ph = math.pi * i / m
            v.append((R * math.sin(th) * math.cos(ph), R * math.sin(th) * math.sin(ph), R * math.cos(th)))
    for j in range(n):
        for i in range(m):
            a = j * (m + 1) + i
            f.append((a, a + m + 1, a + m + 2, a + 1))
    shell = k.mesh(v, f, k.pattern(color, land, "noise", scale=1.3, amount=0.38, detail=4, seed=seed), parent=root, finish=False)
    for p in shell.data.polygons:
        p.use_smooth = True
    # stepped layers, each a bit deeper than the last (carved look); ocean/land rim outside
    hot = [(1.0, 0.94, k.pattern("#8D5A3B", "#6E4229", "noise", 3, 0.5)),
           (0.94, 0.72, k.pattern("#D9402F", "#F06A35", "noise", 1.2, 0.5, 5)),
           (0.72, 0.5, k.pattern("#F27A2E", "#FFA53A", "noise", 1.4, 0.5, 5))]
    y = 0.0
    for r1, r2, mat in hot:
        vs, fs, q = [], [], 72
        for r, yy in ((r1, y), (r2, y), (r2, y + 0.16)):
            vs += [(R * r * math.cos(2 * math.pi * i / q), yy * R / 4, R * r * math.sin(2 * math.pi * i / q)) for i in range(q)]
        for a in range(2):
            fs += [(a * q + i, a * q + (i + 1) % q, (a + 1) * q + (i + 1) % q, (a + 1) * q + i) for i in range(q)]
        k.mesh(vs, fs, mat, parent=root, finish=False)
        y += 0.16
    k.add("cylinder", k.glow("#FFB52E", 1.35), loc=(0, (y + 0.05) * R / 4, 0), size=(R * 0.5, R * 0.5, 0.05), rot=(90, 0, 0), parent=root, finish=False)
    k.add("sphere", k.glow("#FFF1B8", 1.7), loc=(0, y * R / 4, 0), size=R * 0.21, parent=root, finish=False)
    for _ in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        c = k.empty(loc=(R * 1.04 * math.cos(a), rnd.uniform(0.1, 0.9), R * 1.04 * math.sin(a)), parent=root)
        k.orient(c, (math.cos(a), 0, math.sin(a)))
        s = R * rnd.uniform(0.05, 0.08)
        for dx in (-1.2, 0, 1.2):
            k.add("sphere", "white", loc=(dx * s, 0, 0), size=(s * (1.3 if dx == 0 else 1), s, s * 0.6), parent=c, finish=False)
    return root
