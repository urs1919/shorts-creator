"""E. coli-like bacterium: see-through capsule 2.3 long x 1.0 wide along X (nose +X), origin at the center, with the DNA
nucleoid and ribosomes visible inside, short fimbriae and long left-handed helical flagella.
Pivots: flag_0..4 (spin rot X), body (all but the flagella).
make(k, color='green', dna='#FFD84D', flagella=5)"""
import math
import random


def make(k, color="green", dna="#FFD84D", flagella=5):
    root = k.empty(name="bacterium")
    body = k.empty(name="body", parent=root)
    rnd = random.Random(4)
    L, R = 0.65, 0.5
    def surf(s, a, r=R):
        """s along the capsule axis -1.15..1.15, a = angle"""
        if abs(s) <= L:
            x, q, nx = s, r, 0
        else:
            e = min(1, (abs(s) - L) / R)
            q, x = r * math.sqrt(1 - e * e), math.copysign(L + e * r, s)
        return x, q * math.cos(a), q * math.sin(a)
    def capsule(r, col):
        n, prof = 36, []
        for j in range(13):
            b = math.pi / 2 * j / 12
            prof.append((-L - r * math.cos(b), r * math.sin(b)))
        prof += [(-x, q) for x, q in reversed(prof)]
        vs = [(x, q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n)) for x, q in prof for i in range(n)]
        fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
        o = k.mesh(vs, fs, col, parent=body, finish=False)
        for p in o.data.polygons:
            p.use_smooth = True
        return o
    capsule(0.5, k.glass(color, 0.38)).visible_shadow = False
    capsule(0.455, k.glass(color, 0.45))
    pts, p = [], [0.0, 0.0, 0.0]                                    # nucleoid: one long folded loop
    for i in range(110):
        a = i * 0.9
        pts.append((0.62 * math.cos(i * 2 * math.pi / 110) + rnd.uniform(-0.07, 0.07), 0.2 * math.sin(a) + rnd.uniform(-0.05, 0.05),
                    0.2 * math.cos(a * 1.3) + rnd.uniform(-0.05, 0.05)))
    k.tube(pts + [pts[0]], 0.022, k.glow(dna, 1.6), parent=body, sides=6, smooth=2)
    for _ in range(90):                                             # ribosomes
        a, q = rnd.uniform(0, 6.28), rnd.uniform(0.27, 0.4)
        k.add("ico", rnd.choice(("orange", "white", "teal")), loc=(rnd.uniform(-0.95, 0.95) * 0.85, q * math.cos(a), q * math.sin(a)),
              size=0.02, parent=body, finish=False, subdivisions=1)
    for _ in range(150):                                            # fimbriae
        s, a = rnd.uniform(-1.12, 1.12), rnd.uniform(0, 6.28)
        x, y, z = surf(s, a, 0.495)
        nx = 0 if abs(s) < L else (x - math.copysign(L, s)) / R
        d = (nx, y / R, z / R)
        ln = rnd.uniform(0.07, 0.14)
        k.tube([(x, y, z), (x + d[0] * ln + rnd.uniform(-0.03, 0.03), y + d[1] * ln, z + d[2] * ln)], [0.009, 0.005], "#7FE3A0", parent=body, sides=5)
    for i in range(flagella):
        a = 2 * math.pi * i / flagella + 0.5
        x, y, z = -1.02, 0.3 * math.cos(a), 0.3 * math.sin(a)
        f = k.empty(loc=(x, y, z), name=f"flag_{i}", parent=root)
        k.add("sphere", "#1E8C4F", size=0.045, parent=f, finish=False)
        pts = []
        for j in range(90):
            u = j / 89
            t = u * 2 * math.pi * 2.2
            amp = 0.24 * min(1, u * 5)
            pts.append((-u * 5.4, amp * math.cos(t) + y * u * 0.9, amp * math.sin(t) + z * u * 0.9))   # moving to -x: left-handed
        k.tube(pts, 0.022, "#A8F0BE", parent=f, sides=7)
    return root
