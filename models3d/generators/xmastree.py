"""Decorated Christmas tree in a pot, origin at base. Pivots lights_a / lights_b (scale to twinkle), star.
make(k, color='#1F8A55', h=3.2, seed=1)"""
import math
import random


def make(k, color="#1F8A55", h=3.2, seed=1):
    rnd = random.Random(seed)
    r = k.empty(name="xmastree")
    s = h / 3.2
    k.add("cylinder", "red", loc=(0, 0, 0.17 * s), size=(0.3 * s, 0.3 * s, 0.17 * s), parent=r)
    k.add("cylinder", "brown", loc=(0, 0, 0.42 * s), size=(0.1 * s, 0.1 * s, 0.2 * s), parent=r)
    la, lb = k.empty(name="lights_a", parent=r), k.empty(name="lights_b", parent=r)
    glows = [k.glow(c, 4) for c in ("#FFD36B", "#FFB347")]
    tiers = ((0.48, 1.0, 0.95), (0.98, 0.84, 0.9), (1.45, 0.66, 0.82), (1.9, 0.48, 0.72), (2.3, 0.31, 0.62))
    for ti, (z, rad, hh) in enumerate(tiers):
        n, rings = 64, 7
        lobes, ph = 11 - ti, rnd.random() * 6
        vs = []
        for j in range(rings + 1):
            u = j / rings
            for i in range(n):
                a = 2 * math.pi * i / n
                w = 1 + 0.09 * u * math.cos(lobes * a + ph)
                q = rad * (u ** 1.15) * w
                vs.append((q * math.cos(a) * s, q * math.sin(a) * s, (z + hh * (1 - u) - 0.06 * u * u * math.cos(lobes * a + ph)) * s))
        vs.append((0, 0, (z + 0.12) * s))
        fs = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(rings) for i in range(n)]
        fs += [(rings * n + i, len(vs) - 1, rings * n + (i + 1) % n) for i in range(n)]
        m = k.mesh(vs, fs, color if ti % 2 else "#249A60", parent=r, finish=False)
        for p in m.data.polygons:
            p.use_smooth = True
        cnt = 12 - 2 * ti
        for i in range(cnt):
            a = 2 * math.pi * (i + 0.5 * (ti % 2)) / cnt
            k.add("sphere", glows[i % 2], loc=(rad * 0.98 * math.cos(a) * s, rad * 0.98 * math.sin(a) * s, (z + 0.06) * s), size=0.045 * s,
                  parent=(la, lb)[i % 2], finish=False, segments=12, ring_count=8)
        for i in range(max(3, cnt - 4)):
            a = 2 * math.pi * (i + rnd.random() * 0.4) / max(3, cnt - 4) + ti
            q = rad * 0.72
            loc = (q * math.cos(a) * s, q * math.sin(a) * s, (z + hh * 0.27) * s)
            k.add("sphere", ("red", "yellow", "sky", "orange")[(i + ti) % 4], loc=loc, size=0.085 * s, parent=r, segments=20, ring_count=12)
    st = k.empty(loc=(0, 0, 3.05 * s), name="star", parent=r)
    pts = [((0.24 if i % 2 == 0 else 0.1) * s * math.sin(i * math.pi / 5), (0.24 if i % 2 == 0 else 0.1) * s * math.cos(i * math.pi / 5)) for i in range(10)]
    k.mesh([(0, -0.07 * s, 0), (0, 0.07 * s, 0)] + [(x, 0, z) for x, z in pts],
           [(0, 2 + i, 2 + (i + 1) % 10) for i in range(10)] + [(1, 2 + (i + 1) % 10, 2 + i) for i in range(10)], k.glow("#FFD84A", 2.5), parent=st, finish=False)
    return r
