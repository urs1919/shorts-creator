"""Football stadium, outer radius ~10 x 8, origin at pitch level center. ONE mesh (static, cloneable).
Two seating tiers with a colorful crowd, roof ring, striped pitch with lines and goals, 4 floodlights.
make(k, crowd=4200, seed=3)"""
import math
import random


def make(k, crowd=4200, seed=3):
    rnd = random.Random(seed)
    root = k.empty(name="stadium")
    n = 72

    def ring(prof, color):
        """prof: (dx, z) offsets from the pitch oval, swept around."""
        v, f = [], []
        for dx, z in prof:
            for i in range(n):
                a = 2 * math.pi * i / n
                e = 0.62                                         # superellipse: rounded rectangle
                ca, sa = math.cos(a), math.sin(a)
                v.append(((5.6 + dx) * math.copysign(abs(ca) ** e, ca), (3.9 + dx) * math.copysign(abs(sa) ** e, sa), z))
        for j in range(len(prof) - 1):
            f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
        return k.mesh(v, f, color, parent=root, finish=False)

    def steps(x0, z0, x1, z1, m):
        out = []
        for i in range(m):
            out += [(x0 + (x1 - x0) * i / m, z0 + (z1 - z0) * (i + 1) / m), (x0 + (x1 - x0) * (i + 1) / m, z0 + (z1 - z0) * (i + 1) / m)]
        return out
    ring([(0, 0), (0, 0.25)], "white")
    ring([(0, 0.25)] + steps(0, 0.25, 1.6, 1.15, 7), "blue")
    ring([(1.6, 1.15), (1.6, 1.6)], "white")
    ring([(1.6, 1.6)] + steps(1.6, 1.6, 3.1, 2.9, 7), "red")
    ring([(3.1, 2.9), (3.5, 3.1), (3.6, 0)], "grey")
    ring([(3.6, 3.3), (1.9, 3.75), (1.9, 3.82), (3.7, 3.4), (3.6, 3.3)], "white")
    for i in range(24):
        a = 2 * math.pi * i / 24
        ca, sa = math.cos(a), math.sin(a)
        x, y = 9.25 * math.copysign(abs(ca) ** 0.62, ca), 7.55 * math.copysign(abs(sa) ** 0.62, sa)
        k.tube([(x, y, 0), (x, y, 3.4)], 0.09, "white", parent=root, sides=6)
    # crowd: rows of little people (box body + round head), merged per color
    heads = ([], [])
    for ci, c in enumerate(("yellow", "white", "orange", "sky", "pink")):
        v, f = [], []
        for _ in range(crowd // 5):
            a, tier = 2 * math.pi * rnd.randrange(300) / 300, rnd.random() < 0.45
            q = rnd.randrange(7)
            x0, z0, dx, dz = (0, 0.25, 1.6, 0.9) if tier else (1.6, 1.6, 1.5, 1.3)
            d, z = x0 + dx * (q + 0.5) / 7, z0 + dz * (q + 1) / 7
            ca, sa = math.cos(a), math.sin(a)
            x, y = (5.6 + d) * math.copysign(abs(ca) ** 0.62, ca), (3.9 + d) * math.copysign(abs(sa) ** 0.62, sa)
            z += rnd.uniform(0, 0.02)
            b = len(v)
            for zz, w in ((z, 0.05), (z + 0.12, 0.035)):
                v += [(x + w * math.cos(j * math.pi / 3), y + w * math.sin(j * math.pi / 3), zz) for j in range(6)]
            f += [(b + j, b + (j + 1) % 6, b + 6 + (j + 1) % 6, b + 6 + j) for j in range(6)] + [tuple(b + 6 + j for j in range(6))]
            hv, hf = heads
            b, zc = len(hv), z + 0.155
            for zz, w in ((-0.03, 0.028), (0.005, 0.042), (0.035, 0.028)):
                hv += [(x + w * math.cos(j * math.pi / 3), y + w * math.sin(j * math.pi / 3), zc + zz) for j in range(6)]
            for l in (0, 6):
                hf += [(b + l + j, b + l + (j + 1) % 6, b + l + 6 + (j + 1) % 6, b + l + 6 + j) for j in range(6)]
            hf.append(tuple(b + 12 + j for j in range(6)))
        k.mesh(v, f, c, parent=root, finish=False)
    k.mesh(*heads, "skin", parent=root, finish=False)
    # pitch
    for i in range(12):
        k.add("cube", "green" if i % 2 else "#27B862", loc=(-4.58 + i * 0.833, 0, -0.03), size=(0.4166, 3.6, 0.03), parent=root, finish=False)
    k.add("cylinder", "#1F9E54", loc=(0, 0, -0.08), size=(7, 5.4, 0.04), parent=root, finish=False)
    L = 0.012

    def line(x0, y0, x1, y1):
        k.add("cube", "white", loc=((x0 + x1) / 2, (y0 + y1) / 2, L), size=(abs(x1 - x0) / 2 + 0.03, abs(y1 - y0) / 2 + 0.03, 0.006), parent=root, finish=False)
    for s in (-1, 1):
        line(-4.6, s * 3.2, 4.6, s * 3.2)
        line(s * 4.6, -3.2, s * 4.6, 3.2)
        line(s * 3.3, -1.6, s * 3.3, 1.6)
        for q in (-1, 1):
            line(s * 3.3, q * 1.6, s * 4.6, q * 1.6)
        k.tube([(s * 4.62, -0.45, 0), (s * 4.62, -0.45, 0.4), (s * 4.62, 0.45, 0.4), (s * 4.62, 0.45, 0)], 0.04, "white", parent=root, sides=6)
    line(0, -3.2, 0, 3.2)
    k.add("torus", "white", loc=(0, 0, L), size=(1, 1, 0.2), parent=root, finish=False, major_radius=0.95, minor_radius=0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 9.0, sy * 7.3
            k.tube([(x, y, 0), (x, y, 5.6)], [0.16, 0.09], "grey", parent=root)
            k.add("cube", "ink", loc=(x, y, 5.9), size=(0.62, 0.14, 0.4), rot=(0, 0, -sx * sy * 40), parent=root, finish=False)
            for i in range(6):
                dx = (i % 3 - 1) * 0.38
                a = math.radians(-sx * sy * 40)
                k.add("sphere", k.glow("yellow", 5), loc=(x + dx * math.cos(a) - sx * 0.12, y + dx * math.sin(a) - sy * 0.12, 5.75 + 0.33 * (i // 3)),
                      size=0.14, parent=root, finish=False, segments=10, ring_count=6)
    return k.join(root)
