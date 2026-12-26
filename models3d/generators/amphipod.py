"""Cute deep-sea amphipod (shrimp-like), facing -Y, ~1.6 long, feet at z=0. Pivots: head, pupil_l/r, ant_l/r (antennae), arm_l/r (waving front legs).
lite=True + k.join -> crowds with k.clone. make(k, color='#FFB08A', shell='#FF8F70', lite=False)"""
import math


def make(k, color="#FFB08A", shell="#FF8F70", lite=False):
    r = k.empty(name="amphipod")
    kw = dict(finish=False, **(dict(segments=16, ring_count=10) if lite else {}))
    n = 8
    for i in range(n):
        u = i / (n - 1)
        a = math.radians(105 * u)
        y, z = 0.05 + 0.85 * math.sin(a), 0.42 + 0.36 * math.cos(a * 1.35) - 0.12 * u
        s = 0.34 * (1 - 0.55 * u)
        k.add("sphere", shell if i % 2 else color, loc=(0, y, z), size=(s * 0.85, 0.17, s * 1.12), rot=(-60 * u, 0, 0), parent=r, **kw)
        if i < 6:
            for x in (-1, 1):
                k.tube([(x * s * 0.6, y, z - s * 0.5), (x * (0.3 + 0.05 * i), y - 0.05, 0.2), (x * 0.26, y + 0.08, 0.0)], [0.045, 0.035, 0.02], color, parent=r, sides=6)
    for x in (-0.07, 0, 0.07):
        k.tube([(x, 0.86, 0.1), (x * 2.5, 1.12, 0.12)], [0.05, 0.015], shell, parent=r, sides=6)
    h = k.empty(loc=(0, -0.12, 0.76), name="head", parent=r)
    k.add("sphere", color, size=(0.33, 0.29, 0.31), parent=h, **kw)
    k.add("sphere", "#FFD9C2", loc=(0, -0.13, -0.09), size=(0.23, 0.18, 0.16), parent=h, **kw)
    k.tube([(-0.07, -0.3, -0.07), (0, -0.318, -0.105), (0.07, -0.3, -0.07)], 0.014, "ink", parent=h, sides=6)
    for s, x in (("l", -1), ("r", 1)):
        k.add("sphere", "white", loc=(x * 0.165, -0.19, 0.12), size=(0.13, 0.11, 0.15), parent=h, **kw)
        p = k.empty(loc=(x * 0.155, -0.285, 0.12), name=f"pupil_{s}", parent=h)
        k.add("sphere", "ink", size=(0.075, 0.025, 0.09), parent=p, **kw)
        k.add("sphere", k.glow("white", 1.2), loc=(0.025, -0.024, 0.035), size=0.022, parent=p, **kw)
        t = k.empty(loc=(x * 0.1, -0.08, 0.26), name=f"ant_{s}", parent=h)
        k.tube([(0, 0, 0), (x * 0.18, -0.12, 0.35), (x * 0.5, -0.15, 0.55), (x * 0.8, -0.05, 0.5)], [0.035, 0.028, 0.018, 0.01], shell, parent=t, sides=6, smooth=0 if lite else 3)
        a = k.empty(loc=(x * 0.24, -0.1, 0.5), name=f"arm_{s}", parent=r)
        k.tube([(0, 0, 0), (x * 0.14, -0.14, 0.0), (x * 0.12, -0.26, 0.12)], [0.05, 0.045, 0.06], shell, parent=a, sides=8)
    return r
