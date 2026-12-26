"""Bow of a sunken 1912 ocean liner (no name, no markings), rusty, pointing -Y, resting on the seabed. Origin on the ground under the stem,
~11 wide, 15 tall, 34 long (runs back along +Y). Static: `k.join` it. make(k, color='#7A4630', rust='#B0602F', deck='#5E4A3A', seed=2)"""
import math
import random


def make(k, color="#7A4630", rust="#B0602F", deck="#5E4A3A", seed=2):
    root, rnd = k.empty(name="shipbow"), random.Random(seed)
    hull = k.pattern(color, rust, "noise", scale=0.55, amount=0.45, detail=6)
    wid = lambda y, z: 5.4 * (1 - math.exp(-max(0, y) / 6.5)) * (0.42 + 0.58 * min(1, max(0, z) / 9) ** 0.7) + 0.12
    top = lambda y: 13 + 1.6 * math.exp(-y / 7)
    ny, nz, L = 24, 12, 34
    for s in (-1, 1):
        vs = [(s * wid(y, z), y - 0.05 * z, z) for i in range(ny + 1) for y in (L * (i / ny) ** 1.5,) for j in range(nz + 1) for z in (top(y) * j / nz,)]
        fs = [(i * (nz + 1) + j, (i + 1) * (nz + 1) + j, (i + 1) * (nz + 1) + j + 1, i * (nz + 1) + j + 1) for i in range(ny) for j in range(nz)]
        o = k.mesh(vs, fs if s > 0 else [f[::-1] for f in fs], hull, parent=root, finish=False)
        for p in o.data.polygons:
            p.use_smooth = True
        ys = [L * (i / 16) ** 1.5 for i in range(17)]
        for dz, r, c in ((0, 0.16, "#D9B48A"), (-1.6, 0.09, rust), (-5.2, 0.09, rust)):
            k.tube([(s * (wid(y, top(y) + dz) + 0.04), y - 0.05 * (top(y) + dz), top(y) + dz) for y in ys], r, c, parent=root)
        for h in (0.5, 0.95):                                                       # railing
            k.tube([(s * wid(y, 13) * 0.98, y - 0.6, top(y) + h) for y in ys], 0.045, "#E3CDA8", parent=root)
        for i in range(26):
            y = L * (i / 26) ** 1.4
            k.add("cylinder", "#E3CDA8", loc=(s * wid(y, 13) * 0.98, y - 0.6, top(y) + 0.48), size=(0.045, 0.045, 0.5), parent=root, finish=False, vertices=6)
        for row, n in ((-2.7, 13), (-4.2, 15)):                                     # portholes
            for i in range(n):
                y = 3.2 + 2.0 * i
                z = top(y) + row
                q = k.empty(loc=(s * (wid(y, z) + 0.02), y - 0.05 * z, z), parent=root)
                k.add("torus", "#D9B48A", size=0.3, rot=(0, 90, 0), parent=q, finish=False, major_radius=1, minor_radius=0.22)
                k.add("sphere", "ink", size=(0.06, 0.28, 0.28), parent=q, finish=False)
        k.tube([(s * 1.15, 1.2, 10.6), (s * 1.35, 1.0, 9.4), (s * 1.35, 0.9, 8.3)], 0.2, "#4A342A", parent=root)        # anchor
        k.tube([(s * 1.0, 0.1, 8.7), (s * 1.42, 0.6, 8.1), (s * 1.95, 1.8, 8.7)], [0.08, 0.24, 0.08], "#4A342A", parent=root, smooth=3)
        for i in range(34):                                                         # rusticles
            y, z0 = rnd.uniform(0.2, 26), rnd.choice((0, -1.6, -5.2))
            z, h = top(y) + z0, rnd.uniform(0.5, 2.2)
            k.add("cone", rnd.choice((rust, "#C97A3A", "#8E4A28")), loc=(s * (wid(y, z - h / 2) + 0.07), y - 0.05 * z, z - h / 2), size=(0.1, 0.1, h / 2), rot=(180, 0, 0), parent=root, finish=False, vertices=7)
    ys = [L * (i / 16) ** 1.5 for i in range(17)]
    k.mesh([(s * wid(y, 13), y - 0.6, top(y) - 0.1) for y in ys for s in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(16)], deck, parent=root, finish=False)
    k.tube([(0, -0.62 - 0.0, 14.6), (0, -0.3, 7), (0, 0, 0)], 0.17, "#8E4A28", parent=root)
    k.tube([(0, 12, 13), (0, 13.5, 24)], [0.42, 0.24], rust, parent=root)            # leaning mast + stays
    for x in (-4, 4):
        k.tube([(0, 13.3, 23), (x, 18, 13)], 0.04, "#E3CDA8", parent=root)
    k.tube([(0, 13.3, 23), (0, 0.2, 14.8)], 0.04, "#E3CDA8", parent=root)
    k.add("cube", "#D8C3A0", loc=(0, 25, 15), size=(4, 4.5, 2.2), parent=root)
    return root
