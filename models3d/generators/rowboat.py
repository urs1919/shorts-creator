"""Small wooden rowing boat, bow +X, ~3.2 long. Origin at the waterline center; the floor for a figure's feet is z=-0.1.
make(k, color='red', trim='white', wood='#C08A52')"""
import math


def make(k, color="red", trim="white", wood="#C08A52"):
    root = k.empty(name="rowboat")
    n, rings = 24, []
    for s, z in ((0.0, -0.32), (0.62, -0.3), (0.86, -0.05), (1.0, 0.4), (0.92, 0.4), (0.76, -0.02), (0.5, -0.12), (0.0, -0.12)):
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            c, q = math.cos(a), math.sin(a)
            bow = max(0, c) ** 3
            ring.append((s * 1.6 * c * (1 + 0.12 * bow), s * 0.72 * q * (1 - 0.35 * max(0, c) ** 2), z + (0.22 * bow + 0.08 * max(0, -c) ** 3 if s > 0.88 else 0)))
        rings.append(ring)

    def loft(rs, col):
        vs = [p for r in rs for p in r]
        o = k.mesh(vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rs) - 1) for i in range(n)], col, parent=root, finish=False)
        for p in o.data.polygons:
            p.use_smooth = True
    loft(rings[:4], color)
    loft(rings[4:], wood)
    k.tube(rings[3] + rings[3][:1], 0.055, trim, parent=root)
    for x in (-0.95, 0.85):
        k.add("cube", wood, loc=(x, 0, 0.2), size=(0.13, 0.5, 0.035), parent=root)
    for s in (-1, 1):
        k.tube([(-0.35, s * 0.66, 0.44), (-0.9, s * 1.25, 0.12)], 0.035, wood, parent=root)
        k.add("sphere", trim, loc=(-1.05, s * 1.42, 0.02), size=(0.25, 0.1, 0.05), rot=(0, 15, -s * 47), parent=root, finish=False)
    return root
