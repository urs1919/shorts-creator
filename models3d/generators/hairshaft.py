"""Single human hair under the microscope: overlapping cuticle scales whose free edges point to the tip, skin collar at the
root. Base at the origin, grows along +Z with a bend toward +X. One mesh after `k.join` -> clone a forest.
make(k, color='#7A4A2B', edge='#B98455', r=0.09, h=12, bend=2.0, step=0.085, seed=1)"""
import math
import random


def make(k, color="#7A4A2B", edge="#B98455", r=0.09, h=12.0, bend=2.0, step=0.085, seed=1):
    root = k.empty(name="hairshaft")
    rnd = random.Random(seed)
    n, rings = 20, int(h / step)
    ph = [[rnd.uniform(0, 6.28) for _ in range(3)] for _ in range(rings + 1)]
    vs, f1, f2 = [], [], []
    def c(z):
        return bend * (z / h) ** 2
    for j in range(rings):
        z0 = j * step
        for rr, dz in ((0.93, 0.0), (1.10, 1.25), (0.90, 1.27)):              # scale widens toward the tip, then drops
            for i in range(n):
                a = 2 * math.pi * i / n
                jag = 0.3 * math.sin(3 * a + ph[j][0]) + 0.22 * math.sin(5 * a + ph[j][1]) if dz else 0
                z = z0 + step * (dz + jag)
                vs.append((c(z) + r * rr * math.cos(a), r * rr * math.sin(a), z))
        b = j * 3 * n
        for i in range(n):
            q = (i + 1) % n
            f1.append((b + i, b + q, b + n + q, b + n + i))
            f2.append((b + n + i, b + n + q, b + 2 * n + q, b + 2 * n + i))
    for fs, col in ((f1, color), (f2, edge)):
        o = k.mesh(vs, fs, col, parent=root, finish=False)
        for p in o.data.polygons:
            p.use_smooth = True
    k.add("torus", "#E59C7C", loc=(0, 0, 0.0), size=(1, 1, 0.8), parent=root, finish=False, major_radius=r * 1.7, minor_radius=r * 0.75)
    return root
