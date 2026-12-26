"""Coronavirus particle to scale: lipid envelope radius 1 (= 46 nm), 25 spike trimers ~20 nm long, small M/E proteins in the
membrane. Origin at the center. Static: `k.join` it.
make(k, color='purple', spike='#FF5A5F', spikes=25, seed=2)"""
import math
import random

from mathutils import Matrix, Vector


def make(k, color="purple", spike="#FF5A5F", spikes=25, seed=2):
    root = k.empty(name="virus")
    rnd = random.Random(seed)
    n, m = 96, 48
    vs, fs = [], []
    for j in range(m + 1):
        b = math.pi * j / m
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y, z = math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)
            r = 1 + 0.018 * math.sin(4 * x + 1) * math.cos(5 * y) + 0.014 * math.sin(6 * z + 2 * x)
            vs.append((r * x, r * y, r * z))
    for j in range(m):
        for i in range(n):
            q = (i + 1) % n
            fs.append((j * n + i, (j + 1) * n + i, (j + 1) * n + q, j * n + q))
    o = k.mesh(vs, fs, k.pattern(color, "#7B4BD1", "noise", scale=9, amount=0.5), parent=root, finish=False)
    for p in o.data.polygons:
        p.use_smooth = True
    GA = math.pi * (3 - math.sqrt(5))
    def fib(i, N):
        z = 1 - 2 * (i + 0.5) / N
        r = math.sqrt(1 - z * z)
        return Vector((r * math.cos(GA * i), r * math.sin(GA * i), z))
    # membrane proteins: one mesh of small knobs
    vs, fs = [], []
    for i in range(420):
        d = (fib(i, 420) + Vector((rnd.gauss(0, 0.02), rnd.gauss(0, 0.02), rnd.gauss(0, 0.02)))).normalized()
        M = d.to_track_quat("Z", "Y").to_matrix()
        b = len(vs)
        for rr, h in ((0.034, 0.99), (0.030, 1.03), (0.0, 1.045)):
            for q in range(7):
                a = 2 * math.pi * q / 7
                vs.append(M @ Vector((rr * math.cos(a), rr * math.sin(a), h)))
        for lv in range(2):
            for q in range(7):
                fs.append((b + lv * 7 + q, b + lv * 7 + (q + 1) % 7, b + (lv + 1) * 7 + (q + 1) % 7, b + (lv + 1) * 7 + q))
    o = k.mesh(vs, fs, "yellow", parent=root, finish=False)
    for p in o.data.polygons:
        p.use_smooth = True
    # spike trimer: thin flexible stalk + three-lobed crown
    for i in range(spikes):
        d = (fib(i, spikes) + Vector((rnd.gauss(0, 0.09), rnd.gauss(0, 0.09), rnd.gauss(0, 0.09)))).normalized()
        tilt = Vector((rnd.gauss(0, 0.2), rnd.gauss(0, 0.2), rnd.gauss(0, 0.2)))
        s = k.empty(loc=d * 0.99, parent=root)
        s.rotation_euler = (d + tilt).normalized().to_track_quat("Z", "Y").to_euler()
        k.tube([(0, 0, -0.05), (0, 0, 0.1), (0.0, 0, 0.24)], [0.035, 0.028, 0.045], "#FFB199", parent=s, sides=10)
        for q in range(3):
            a = 2 * math.pi * q / 3 + rnd.uniform(0, 0.3)
            c, sn = math.cos(a), math.sin(a)
            k.add("sphere", spike, loc=(0.05 * c, 0.05 * sn, 0.29), size=(0.058, 0.058, 0.1), rot=(0, 0, math.degrees(a)), parent=s,
                  finish=False, segments=14, ring_count=9)
            k.add("sphere", "#FF8A73", loc=(0.082 * c, 0.082 * sn, 0.375), size=(0.062, 0.062, 0.055), parent=s, finish=False,
                  segments=14, ring_count=9)
    return root
