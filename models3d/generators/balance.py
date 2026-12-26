"""Big two-pan balance. Origin at floor center, beam hub at z=h. Drive it with pose_balance-style keys:
pivots `beam` (rot Y), `pan_l`, `pan_r` (hang points: key loc = hub +/- arm*(cos, sin)). Pan floor is at local z=-drop.
make(k, color='orange', h=7.2, arm=2.35, drop=3.2, pan=1.25)"""
import math


def make(k, color="orange", h=7.2, arm=2.35, drop=3.2, pan=1.25):
    root = k.empty(name="balance")
    k.add("cylinder", "ink", loc=(0, 0.5, 0.12), size=(1.5, 1.1, 0.12), parent=root)
    k.add("cylinder", color, loc=(0, 0.5, 0.34), size=(1.15, 0.85, 0.12), parent=root)
    k.tube([(0, 0.5, 0.4), (0, 0.5, 1.0), (0, 0.5, h * 0.5), (0, 0.5, h + 0.2)], [0.42, 0.2, 0.15, 0.13], color, parent=root, sides=24)
    k.add("sphere", "ink", loc=(0, 0.5, h * 0.5), size=(0.24, 0.24, 0.16), parent=root)
    k.add("sphere", "ink", loc=(0, 0.5, h + 0.42), size=0.24, parent=root)
    b = k.empty(loc=(0, 0.2, h), name="beam", parent=root)
    k.tube([(-arm, 0, 0), (-arm * 0.5, 0, 0.2), (0, 0, 0.27), (arm * 0.5, 0, 0.2), (arm, 0, 0)], [0.08, 0.13, 0.17, 0.13, 0.08], color, parent=b, sides=16)
    k.add("cylinder", "ink", loc=(0, -0.15, 0.2), size=(0.3, 0.3, 0.08), rot=(90, 0, 0), parent=b)
    k.add("cylinder", "white", loc=(0, -0.24, 0.2), size=(0.17, 0.17, 0.04), rot=(90, 0, 0), parent=b)
    for s, sx in (("l", -1), ("r", 1)):
        k.add("sphere", "ink", loc=(sx * arm, 0, 0), size=0.13, parent=b)
        p = k.empty(loc=(sx * arm, 0.2, h), name=f"pan_{s}", parent=root)
        for i in range(3):
            a = math.radians(90 + 120 * i)
            k.tube([(0, 0, 0), (pan * math.cos(a), pan * math.sin(a), -drop + 0.28)], 0.022, "ink", parent=p, sides=6)
        prof = [(0, 0), (pan * 0.75, 0.02), (pan, 0.28), (pan + 0.06, 0.28), (pan * 0.8, -0.07), (0, -0.1)]
        n, v, f = 40, [], []
        for r, z in prof:
            v += [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z - drop) for j in range(n)]
        for q in range(len(prof) - 1):
            f += [(q * n + j, q * n + (j + 1) % n, (q + 1) * n + (j + 1) % n, (q + 1) * n + j) for j in range(n)]
        m = k.mesh(v, f, "yellow", parent=p, finish=False)
        for poly in m.data.polygons:
            poly.use_smooth = True
    return root
