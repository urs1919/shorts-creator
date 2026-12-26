"""Wooden table that can shatter. Origin on the floor under the middle. Pre-cut into shards that look like one table.
Pivots: shard_0..N (top, origin = shard center), tleg_0..3. root['shards'] = N.
make(k, w=7, d=4.4, h=4.4, thick=0.32, n=34, hit=(0,0), color='#C98A52', seed=2)"""
import math
import random


def _clip(poly, a, b, c):
    """Keep the part of poly where a*x + b*y <= c."""
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        dp, dq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if dp <= 0:
            out.append(p)
        if dp * dq < 0:
            t = dp / (dp - dq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def make(k, color="#C98A52", w=7.0, d=4.4, h=4.4, thick=0.32, n=34, hit=(0, 0), seed=2):
    rnd = random.Random(seed)
    root = k.empty(name="breaktable")
    pts = []
    for i in range(n):                               # denser near the hit point
        if i < n * 0.45:
            a, r = rnd.uniform(0, 6.28), rnd.uniform(0.1, 1.3)
            pts.append((hit[0] + r * math.cos(a), hit[1] + r * math.sin(a)))
        else:
            pts.append((rnd.uniform(-w / 2, w / 2), rnd.uniform(-d / 2, d / 2)))
    c = 0.45
    base = []
    for cx, cy, a0 in ((w / 2 - c, d / 2 - c, 0), (-w / 2 + c, d / 2 - c, 90), (-w / 2 + c, -d / 2 + c, 180), (w / 2 - c, -d / 2 + c, 270)):
        base += [(cx + c * math.cos(math.radians(a0 + s * 18)), cy + c * math.sin(math.radians(a0 + s * 18))) for s in range(6)]
    cnt = 0
    for i, p in enumerate(pts):
        poly = base
        for j, q in enumerate(pts):
            if i != j and poly:
                a, b = q[0] - p[0], q[1] - p[1]
                poly = _clip(poly, a, b, (q[0] ** 2 + q[1] ** 2 - p[0] ** 2 - p[1] ** 2) / 2)
        if len(poly) < 3:
            continue
        cx, cy = sum(x for x, _ in poly) / len(poly), sum(y for _, y in poly) / len(poly)
        m, t = len(poly), thick / 2
        piv = k.empty(loc=(cx, cy, h - t), name=f"shard_{cnt}", parent=root)
        top = [(x - cx, y - cy, t) for x, y in poly]
        bot = [(x - cx, y - cy, -t) for x, y in poly]
        k.mesh(top + bot, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))], color, parent=piv, finish=False)
        k.mesh(top + bot, [(q_, m + q_, m + (q_ + 1) % m, (q_ + 1) % m) for q_ in range(m)], "#A96C3A", parent=piv, finish=False)
        # plank grooves running along X, clipped to the shard
        for g in (-1.45, -0.7, 0.05, 0.8, 1.5):
            xs = []
            for q_ in range(m):
                (x1, y1), (x2, y2) = poly[q_], poly[(q_ + 1) % m]
                if (y1 - g) * (y2 - g) < 0:
                    xs.append(x1 + (g - y1) / (y2 - y1) * (x2 - x1))
            if len(xs) == 2:
                x1, x2 = sorted(xs)
                k.mesh([(x1 - cx, g - cy - 0.014, t + 0.004), (x2 - cx, g - cy - 0.014, t + 0.004),
                        (x2 - cx, g - cy + 0.014, t + 0.004), (x1 - cx, g - cy + 0.014, t + 0.004)],
                       [(0, 1, 2, 3)], "#8A5528", parent=piv, finish=False)
        cnt += 1
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        p = k.empty(loc=(sx * (w / 2 - 0.5), sy * (d / 2 - 0.5), (h - thick) / 2), name=f"tleg_{i}", parent=root)
        z = (h - thick) / 2
        k.tube([(0, 0, z), (0, 0, z * 0.6), (sx * 0.08, sy * 0.08, -z)], [0.2, 0.2, 0.11], "#A96C3A", parent=p, sides=16)
    root["shards"] = cnt
    return root
