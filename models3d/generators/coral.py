"""Coral cluster, ~1.2 tall, origin at the base, grows along +Z (use k.orient on walls). kind: 'branch' | 'tube' | 'fan'. Static: k.join + k.clone.
make(k, color='pink', kind='branch', seed=1)"""
import math
import random


def make(k, color="pink", kind="branch", seed=1):
    r, rnd = k.empty(name="coral"), random.Random(seed)
    if kind == "tube":
        for i in range(7):
            a, h = i * 0.9, rnd.uniform(0.4, 1.1)
            x, y = 0.28 * math.cos(a) * (i > 0), 0.28 * math.sin(a) * (i > 0)
            k.tube([(x, y, 0), (x * 1.5, y * 1.5, h)], [0.1, 0.16], color, parent=r, sides=12)
            k.add("sphere", "ink", loc=(x * 1.5, y * 1.5, h), size=(0.12, 0.12, 0.03), parent=r, finish=False, segments=12, ring_count=6)
        return r

    def grow(p, d, w, n):
        q = [p[i] + d[i] * (0.34 + 0.08 * n) for i in range(3)]
        k.tube([p, q], [w, w * 0.78], color, parent=r, sides=8)
        k.add("sphere", color if n else "white", loc=q, size=w * 0.85, parent=r, finish=False, segments=10, ring_count=6)
        if n:
            for s in (-1, 1):
                e = [d[0] + s * rnd.uniform(0.35, 0.75), d[1] * 0.5 + (0 if kind == "fan" else rnd.uniform(-0.7, 0.7)), d[2] + 0.1]
                m = math.sqrt(sum(c * c for c in e))
                grow(q, [c / m for c in e], w * 0.76, n - 1)
    grow([0, 0, 0], [0, 0, 1], 0.11, 3)
    return r
