"""Generic twin-engine airliner (no real type, no markings), nose +X, ~12 long, ~12 span. Origin: fuselage center line.
gear=True adds landing gear: ground is then at z = -1.9. night=True: glowing cabin windows and landing lights.
Pivots: fan_l / fan_r (spin local X). Static otherwise: `k.join` it for clones and flights.
make(k, color='white', accent='teal', belly='#C9D3E0', gear=False, night=True)"""
import math


def slab(k, pts, color, parent, plane="xy", off=(0.0, 0.0), t=0.06):
    """Flat tapered polygon; off = plane height at the first and the last half of the points (dihedral)."""
    n = len(pts)
    o = [off[0] if i < 1 or i == n - 1 else off[1] for i in range(n)]
    if plane == "xy":
        vs = [(x, y, o[i] + t) for i, (x, y) in enumerate(pts)] + [(x, y, o[i] - t) for i, (x, y) in enumerate(pts)]
    else:
        vs = [(x, t, z) for x, z in pts] + [(x, -t, z) for x, z in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return k.mesh(vs, f, color, parent=parent)


# x, radius, center height
PROF = [(6.0, 0.02, -0.16), (5.93, 0.2, -0.15), (5.7, 0.42, -0.12), (5.3, 0.62, -0.07), (4.7, 0.76, -0.02), (4.0, 0.8, 0),
        (0, 0.8, 0), (-2.6, 0.8, 0), (-3.8, 0.7, 0.1), (-4.9, 0.46, 0.3), (-5.7, 0.22, 0.46), (-6.0, 0.05, 0.5)]


def surf(x):
    for (a, ra, za), (b, rb, zb) in zip(PROF, PROF[1:]):
        if b <= x <= a:
            u = (a - x) / (a - b)
            return ra + (rb - ra) * u, za + (zb - za) * u
    return 0.8, 0.0


def shell(k, color, parent, a0, a1, grow=0.0, n=40):
    """Part of the fuselage skin between two angles (0 = +Y side, 90 = top)."""
    vs, fs = [], []
    for x, r, z in PROF:
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            vs.append((x, (r + grow) * math.cos(a), z + (r + grow) * math.sin(a)))
    for j in range(len(PROF) - 1):
        for i in range(n):
            b = j * (n + 1) + i
            fs.append((b, b + 1, b + n + 2, b + n + 1))
    o = k.mesh(vs, fs, color, parent=parent, finish=False)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def make(k, color="white", accent="teal", belly="#C9D3E0", gear=False, night=True):
    root = k.empty(name="airliner")
    shell(k, color, root, -30, 210)
    shell(k, belly, root, 210, 330)
    for a in (-22, 194):                                  # cheat line on both sides
        shell(k, accent, root, a, a + 8, grow=0.012, n=4)
    win = k.glow("#FFD98A", 2.2) if night else "ink"
    for s in (-1, 1):
        for i in range(19):
            x = 3.9 - i * 0.38
            if abs(x - 0.1) < 0.1:
                continue
            r, z = surf(x)
            k.add("sphere", win, loc=(x, s * (r * 0.985), z + 0.17), size=(0.085, 0.035, 0.12), parent=root, finish=False, segments=12, ring_count=8)
        for x in (4.45, -3.35):                           # doors
            r, z = surf(x)
            k.add("cube", "#9FB0C6", loc=(x, s * (r - 0.02), z + 0.1), size=(0.16, 0.03, 0.3), parent=root, finish=False)
        # cockpit windows
        for x, y, zz, rz, w in ((5.42, 0.17, 0.33, 78, 0.16), (5.2, 0.46, 0.27, 40, 0.17), (4.92, 0.6, 0.28, 18, 0.14)):
            k.add("sphere", "ink", loc=(x, s * y, zz), size=(w, 0.05, 0.12), rot=(s * 28, 0, -s * rz), parent=root, finish=False)
        # wing, winglet, engine
        slab(k, [(1.7, s * 0.55), (-1.55, s * 5.9), (-2.35, s * 5.9), (-1.3, s * 2.2), (-1.35, s * 0.55)], belly, root, off=(-0.42, 0.12), t=0.075)
        w = slab(k, [(-1.5, 0.1), (-2.2, 1.0), (-2.6, 1.0), (-2.38, 0.1)], accent, root, plane="xz", t=0.05)
        w.location = (0, s * 5.92, 0)
        k.add("sphere", k.glow("green" if s < 0 else "red", 4), loc=(-1.6, s * 5.97, 0.14), size=0.07, parent=root, finish=False)
        ex, ey, ez = 0.75, s * 2.15, -0.75
        k.add("cube", belly, loc=(ex - 0.55, ey, ez + 0.42), size=(0.7, 0.07, 0.22), parent=root)
        k.add("cylinder", accent, loc=(ex, ey, ez), size=(0.46, 0.46, 0.62), rot=(0, 90, 0), parent=root)
        k.add("cone", belly, loc=(ex - 0.95, ey, ez), size=(0.44, 0.44, 0.35), rot=(0, -90, 0), parent=root)
        k.add("torus", color, loc=(ex + 0.62, ey, ez), size=(0.42, 0.42, 0.5), rot=(0, 90, 0), parent=root, finish=False, major_radius=1, minor_radius=0.16)
        k.add("cylinder", "ink", loc=(ex + 0.625, ey, ez), size=(0.38, 0.38, 0.01), rot=(0, 90, 0), parent=root, finish=False)
        f = k.empty(loc=(ex + 0.65, ey, ez), name="fan_r" if s < 0 else "fan_l", parent=root)
        for i in range(10):
            k.add("cube", "grey", loc=(0, 0.19 * math.cos(i * 0.628), 0.19 * math.sin(i * 0.628)), size=(0.012, 0.18, 0.035),
                  rot=(i * 36, 0, 0), parent=f, finish=False)
        k.add("sphere", "white", size=(0.12, 0.09, 0.09), parent=f, finish=False)
        slab(k, [(-4.2, s * 0.35), (-5.4, s * 2.2), (-5.95, s * 2.2), (-5.5, s * 0.25)], belly, root, off=(0.4, 0.5), t=0.055)
        if night:
            k.add("sphere", k.glow("white", 9), loc=(1.55, s * 0.95, -0.4), size=0.1, parent=root, finish=False)
    # fin
    slab(k, [(-3.5, 0.7), (-5.2, 3.0), (-6.05, 3.0), (-5.65, 0.6)], accent, root, plane="xz", t=0.08)
    slab(k, [(-4.31, 1.8), (-4.68, 2.3), (-5.93, 2.3), (-5.83, 1.8)], "yellow", root, plane="xz", t=0.09)
    if gear:
        for x, y in ((4.3, 0), (-0.75, -1.0), (-0.75, 1.0)):
            k.add("cylinder", "grey", loc=(x, y, -1.1), size=(0.07, 0.07, 0.55), parent=root)
            for d in (-0.17, 0.17):
                k.add("cylinder", "ink", loc=(x, y + d, -1.6), size=(0.3, 0.3, 0.1), rot=(90, 0, 0), parent=root)
                k.add("cylinder", "white", loc=(x, y + d * 1.62, -1.6), size=(0.13, 0.13, 0.01), rot=(90, 0, 0), parent=root, finish=False)
    return root
