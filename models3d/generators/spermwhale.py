"""Sperm whale, nose -Y, ~16 long, origin at the body center. Pivots: tail (rot X = fluke beat), jaw (rot X, + = open), fin_l/r (rot Y).
make(k, color='#3F5878', belly='#7F9AB5')"""
import math


def make(k, color="#3F5878", belly="#7F9AB5"):
    r = k.empty(name="spermwhale")
    skin = k.pattern(color, "#4C6789", "noise", scale=0.7, amount=0.35, detail=5)

    def loft(prof, parent, col):
        n, vs = 28, []
        for y, w, zb, zt in prof:
            for i in range(n):
                a = 2 * math.pi * i / n
                c, s = math.cos(a), math.sin(a)
                q = (abs(c) ** 2.6 + abs(s) ** 2.6) ** (-1 / 2.6)
                vs.append((w * q * c, y, (zb + zt) / 2 + (zt - zb) / 2 * q * s))
        fs = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(prof) - 1) for i in range(n)]
        o = k.mesh(vs, fs + [tuple(range(n)), tuple(range(len(vs) - 1, len(vs) - n - 1, -1))], col, parent=parent, finish=False)
        for p in o.data.polygons:
            p.use_smooth = len(p.vertices) == 4
        m = o.modifiers.new("s", "SUBSURF")
        m.levels = m.render_levels = 1
    loft([(-8.1, 0.5, -0.1, 1.2), (-7.95, 1.05, -0.65, 1.75), (-7, 1.4, -0.95, 2.05), (-4.5, 1.65, -1.25, 2.1), (-2, 1.8, -1.8, 2.0), (1, 1.7, -1.7, 1.75), (3.5, 1.2, -1.0, 1.35), (5.3, 0.7, -0.4, 0.95)], r, skin)
    t = k.empty(loc=(0, 5.0, 0.3), name="tail", parent=r)
    loft([(-0.1, 0.75, -0.75, 0.65), (1.4, 0.42, -0.35, 0.4), (2.7, 0.24, -0.15, 0.2)], t, skin)
    j = k.empty(loc=(0, -3.6, -1.35), name="jaw", parent=r)
    k.tube([(0, 0.2, 0.05), (0, -1.8, 0.0), (0, -3.5, 0.18)], [0.42, 0.3, 0.16], belly, parent=j, sides=14)
    for i in range(6):
        for x in (-0.13, 0.13):
            k.add("cone", "white", loc=(x, -1.2 - 0.38 * i, 0.32), size=(0.05, 0.05, 0.12), parent=j, finish=False, vertices=8)
    for s, x in (("l", -1), ("r", 1)):
        k.add("sphere", color, loc=(x * 1.35, 2.95, 0.05), size=(1.55, 0.62, 0.11), rot=(0, 0, x * 24), parent=t, finish=False)
        f = k.empty(loc=(x * 1.65, -1.9, -0.9), name=f"fin_{s}", parent=r)
        k.add("sphere", color, loc=(x * 0.6, 0.35, -0.15), size=(0.85, 0.42, 0.1), rot=(0, x * 18, x * 35), parent=f, finish=False)
        k.add("sphere", "#22344C", loc=(x * 1.62, -3.4, -0.35), size=(0.14, 0.24, 0.2), parent=r, finish=False)
        k.add("sphere", "white", loc=(x * 1.7, -3.42, -0.35), size=(0.1, 0.16, 0.15), parent=r, finish=False)
        k.add("sphere", "ink", loc=(x * 1.76, -3.46, -0.35), size=(0.07, 0.1, 0.1), parent=r, finish=False)
        for i in range(4):
            k.tube([(x * 1.52, -7 + 0.5 * i, 0.2 + 0.2 * (i % 2)), (x * 1.68, -6.0 + 0.5 * i, 0.7)], 0.03, belly, parent=r)
    for i in range(4):
        k.add("sphere", color, loc=(0, 1.6 + 0.9 * i, 1.72 - 0.17 * i), size=(0.2, 0.5, 0.26 - 0.04 * i), parent=r, finish=False)
    return r
