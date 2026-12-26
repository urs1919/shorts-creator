"""Carbon atom the modern way: no orbits, but an electron cloud of glowing specks (density follows 1s and 2s/2p), radius ~1,
and a nucleus of 6 protons + 6 neutrons. Origin at the center. Pivots: cloud_0..2 (spin / pulse them), nucleus.
The real nucleus is ~1/30,000 of the atom: scale it to a speck; nucleus geometry has radius ~1.
make(k, n=5200, seed=5, core=0.02)"""
import math
import random

from mathutils import Vector


def make(k, n=5200, seed=5, core=0.02):
    root = k.empty(name="atom")
    rnd = random.Random(seed)
    for c, (col, st, frac) in enumerate((("#4FC3FF", 2.6, 0.5), ("#9B7BFF", 2.6, 0.3), ("#E9F7FF", 3.4, 0.2))):
        p = k.empty(name=f"cloud_{c}", parent=root)
        vs, fs = [], []
        for _ in range(int(n * frac)):
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
            r = rnd.gammavariate(2.6, 0.045) if c == 2 else rnd.gauss(0.66 if c == 0 else 0.55, 0.15)
            if not 0.03 < r < 1.1:
                continue
            q, s, b = d * r, rnd.uniform(0.004, 0.0095), len(vs)
            vs += [q + Vector(e) * s for e in ((1, 1, 1), (-1, -1, 1), (-1, 1, -1), (1, -1, -1))]
            fs += [(b, b + 1, b + 2), (b, b + 3, b + 1), (b, b + 2, b + 3), (b + 1, b + 3, b + 2)]
        o = k.mesh(vs, fs, k.glow(col, st), parent=p, finish=False)
        o.visible_shadow = False
    s = k.add("sphere", k.glass("#5C8DFF", 0.10), size=0.95, parent=root, finish=False)
    s.visible_shadow = False
    nu = k.empty(name="nucleus", parent=root)
    GA = math.pi * (3 - math.sqrt(5))
    for i in range(12):
        z = 1 - 2 * (i + 0.5) / 12
        r = math.sqrt(1 - z * z)
        k.add("sphere", k.glow("#FF6A4D" if i % 2 else "#FFE36B", 3.5), loc=(0.6 * r * math.cos(GA * i), 0.6 * r * math.sin(GA * i), 0.6 * z),
              size=0.42, parent=nu, finish=False, segments=16, ring_count=10)
    nu.scale = (core,) * 3
    return root
