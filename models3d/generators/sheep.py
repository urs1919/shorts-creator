"""Fluffy cartoon sheep facing -Y, ~1.5 tall. Origin at feet. Pivots: head, ear_l/r, jaw, pupil_l/r.
make(k, color='white', face='ink')"""
import math
import random


def make(k, color="white", face="#3A3440"):
    rnd = random.Random(5)
    root = k.empty(name="sheep")
    for x in (-0.26, 0.26):
        for y in (-0.3, 0.35):
            k.tube([(x, y, 0.5), (x, y, 0.03)], [0.09, 0.075], face, parent=root, sides=12)
    k.add("sphere", color, loc=(0, 0.05, 0.82), size=(0.5, 0.65, 0.44), parent=root)
    for i in range(46):                                 # wool puffs on a fibonacci sphere
        z = 1 - 2 * (i + 0.5) / 46
        a = i * 2.39996
        q = math.sqrt(1 - z * z)
        k.add("sphere", color, loc=(0.47 * q * math.cos(a), 0.05 + 0.62 * q * math.sin(a), 0.82 + 0.41 * z),
              size=rnd.uniform(0.14, 0.19), parent=root, finish=False, segments=14, ring_count=8)
    h = k.empty(loc=(0, -0.55, 1.1), name="head", parent=root)
    k.add("sphere", face, loc=(0, -0.16, 0.05), size=(0.23, 0.27, 0.27), parent=h)
    k.add("sphere", face, loc=(0, -0.33, -0.05), size=(0.16, 0.16, 0.14), parent=h)
    j = k.empty(loc=(0, -0.25, -0.13), name="jaw", parent=h)
    k.add("sphere", face, loc=(0, -0.09, -0.03), size=(0.12, 0.13, 0.06), parent=j)
    for s, x in (("l", -1), ("r", 1)):
        e = k.empty(loc=(x * 0.2, -0.08, 0.12), name=f"ear_{s}", parent=h)
        k.add("sphere", face, loc=(x * 0.14, 0, -0.02), size=(0.16, 0.05, 0.08), rot=(0, x * 18, 0), parent=e)
        k.add("sphere", "white", loc=(x * 0.12, -0.36, 0.13), size=(0.095, 0.06, 0.11), parent=h, finish=False)
        p = k.empty(loc=(x * 0.115, -0.415, 0.13), name=f"pupil_{s}", parent=h)
        k.add("sphere", "ink", size=(0.042, 0.02, 0.05), parent=p, finish=False)
        k.add("sphere", "ink", loc=(x * 0.05, -0.48, -0.03), size=0.018, parent=h, finish=False)
    for x, y, z in ((0, -0.05, 0.3), (-0.13, -0.02, 0.26), (0.13, -0.02, 0.26), (0, 0.08, 0.27)):
        k.add("sphere", color, loc=(x, y, z), size=0.13, parent=h, finish=False)
    return root
