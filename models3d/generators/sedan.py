"""Chunky toy car with a real cabin (figures can sit inside), nose +X, ~5 long, 2.4 wide, 2.4 tall. Origin on the ground, center.
Driver seat = +Y side: put a `hero` at SEAT (0.95 size, rot z 90, legs rot X -90), passenger at y = -0.46.
Pivots: wheel_fl/fr/bl/br (spin rot Y), hoop_0..N (glowing metal-shell rings front to back, hidden: key scale 1), light_l/r.
make(k, color='red', roof='metal'|'soft', soft='#3B3550', cage='#7FE9FF')"""
import math

SEAT = (-0.3, 0.46, 0.14)
ST = [(-2.5, 0.80, 0.62, 1.0), (-2.42, 1.0, 0.48, 1.18), (-2.1, 1.12, 0.38, 1.27), (-1.5, 1.16, 0.34, 1.31), (-0.5, 1.18, 0.33, 1.32),
      (0.6, 1.18, 0.33, 1.32), (1.1, 1.16, 0.34, 1.29), (1.8, 1.13, 0.36, 1.2), (2.25, 1.05, 0.42, 1.08), (2.45, 0.9, 0.52, 0.95), (2.52, 0.7, 0.6, 0.85)]
RAIL = [(1.12, 1.02, 1.28), (0.48, 0.86, 2.2), (0.2, 0.84, 2.27), (-1.05, 0.84, 2.27), (-1.35, 0.86, 2.2), (-1.85, 1.02, 1.28)]


def ring(w, zb, zt, n=32, e=4.5, s=1.0):
    c, h, out = (zb + zt) / 2, (zt - zb) / 2, []
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        ca, sa = math.cos(a), math.sin(a)
        r = (abs(ca) ** e + abs(sa) ** e) ** (-1 / e)
        out.append((w * r * ca * s, c + h * r * sa * s))
    return out


def station(x):
    for a, b in zip(ST, ST[1:]):
        if a[0] <= x <= b[0]:
            u = (x - a[0]) / (b[0] - a[0])
            return [p + (q - p) * u for p, q in zip(a[1:], b[1:])]
    return ST[0][1:]


def rail_at(x):
    """(half width, height) of the roof line at x, None outside the cabin"""
    for a, b in zip(RAIL, RAIL[1:]):
        if b[0] <= x <= a[0]:
            u = (x - a[0]) / (b[0] - a[0])
            return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
    return None


def crown(y, w):
    return 0.13 * (1 - (y / w) ** 2)


def make(k, color="red", roof="metal", soft="#3B3550", cage="#7FE9FF"):
    root = k.empty(name="sedan")
    n, vs, fs = 32, [], []
    for x, w, zb, zt in ST:
        vs += [(x, y, z) for y, z in ring(w, zb, zt, n)]
    for j in range(len(ST) - 1):
        fs += [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for i in range(n)]
    fs += [tuple(range(n)), tuple(range(len(vs) - 1, len(vs) - n - 1, -1))]
    body = k.mesh(vs, [f[::-1] for f in fs], color, name="body", parent=root, finish=False)
    for p in body.data.polygons:
        p.use_smooth = True
    m = body.modifiers.new("sub", "SUBSURF")
    m.levels = m.render_levels = 1
    # cabin: dark deck, seats, dashboard, steering wheel
    k.add("cube", "#2A2438", loc=(-0.4, 0, 1.31), size=(1.4, 0.98, 0.02), parent=root)
    for y in (-0.46, 0.46):
        k.add("cube", "#6B4A3A", loc=(-0.86, y, 1.42), size=(0.11, 0.36, 0.3), rot=(0, -8, 0), parent=root)
        k.add("cube", "#6B4A3A", loc=(-0.93, y, 1.86), size=(0.08, 0.2, 0.13), rot=(0, -8, 0), parent=root)
    k.add("cube", "#3A3350", loc=(0.86, 0, 1.36), size=(0.2, 0.96, 0.1), parent=root)
    st = k.empty(loc=(0.55, 0.46, 1.42), name="steer", parent=root)
    st.rotation_euler = (0, math.radians(-62), 0)
    k.add("torus", "ink", size=0.22, parent=st, finish=False, major_radius=1, minor_radius=0.13)
    k.add("cube", "ink", size=(0.03, 0.2, 0.02), parent=st, finish=False)
    # frame, roof, glass
    top = color if roof == "metal" else soft
    for s in (-1, 1):
        k.tube([(x, s * y, z) for x, y, z in RAIL], 0.075, top, parent=root, sides=12, smooth=3)
        k.tube([(-0.42, s * 1.05, 1.28), (-0.42, s * 0.86, 2.26)], 0.06, top if roof == "metal" else "ink", parent=root, sides=10)
        k.mesh([(1.05, s * 1.0, 1.3), (0.46, s * 0.86, 2.2), (0.18, s * 0.84, 2.26), (-1.05, s * 0.84, 2.26), (-1.33, s * 0.86, 2.2), (-1.8, s * 1.0, 1.3)],
               [(0, 1, 2, 3, 4, 5)], k.glass("sky", 0.10), parent=root, finish=False)
    nx, ny, vs, fs = 10, 12, [], []
    for i in range(nx + 1):
        x = 0.50 - 1.87 * i / nx
        w, z = rail_at(x)
        rib = 0.035 * math.cos(i * math.pi) if roof != "metal" else 0
        for j in range(ny + 1):
            y = (-1 + 2 * j / ny) * w
            vs.append((x, y, z + crown(y, w) + rib))
    fs = [(i * (ny + 1) + j, i * (ny + 1) + j + 1, (i + 1) * (ny + 1) + j + 1, (i + 1) * (ny + 1) + j) for i in range(nx) for j in range(ny)]
    rf = k.mesh(vs, fs, top, name="roof", parent=root, finish=False)
    for p in rf.data.polygons:
        p.use_smooth = True
    m = rf.modifiers.new("solid", "SOLIDIFY")
    m.thickness = 0.07
    if roof != "metal":                                              # seams
        for x in (0.3, -0.42, -1.12):
            w, z = rail_at(x)
            k.tube([(x, y * w, z + crown(y * w, w) + 0.05) for y in (-0.98, -0.5, 0, 0.5, 0.98)], 0.022, "#8B82A8", parent=root, smooth=2)
    for x0, x1 in ((1.08, 0.5), (-1.8, -1.37)):
        (w0, z0), (w1, z1) = rail_at(x0), rail_at(x1)
        k.mesh([(x0, -w0, z0), (x0, w0, z0), (x1, w1, z1), (x1, 0, z1 + 0.12), (x1, -w1, z1)], [(0, 1, 2, 3, 4)], k.glass("sky", 0.10), parent=root, finish=False)
        k.tube([(x1, -w1, z1), (x1, 0, z1 + 0.13), (x1, w1, z1)], 0.06, top, parent=root, sides=10, smooth=3)
        k.tube([(x0, -w0, z0 + 0.02), (x0, w0, z0 + 0.02)], 0.05, "ink", parent=root)
    for y in (-0.45, 0.4):
        k.tube([(1.13, y, 1.36), (0.98, y + 0.42, 1.56)], 0.018, "ink", parent=root)
    # trim: doors, handles, bumpers, grille, lamps, mirrors, plate, antenna
    for s in (-1, 1):
        for x in (0.72, -0.42, -1.3):
            k.tube([(x, s * 1.19, 1.22), (x, s * 1.2, 0.85), (x + (0.1 if x > 0 else 0.05), s * 1.18, 0.5)], 0.012, "ink", parent=root, smooth=2)
        k.tube([(-1.5, s * 1.195, 0.62), (1.3, s * 1.19, 0.62)], 0.03, "white", parent=root)
        for x in (-0.18, -1.08):
            k.add("cube", "white", loc=(x, s * 1.2, 1.05), size=(0.12, 0.03, 0.025), parent=root)
        k.tube([(0.9, s * 1.05, 1.36), (0.86, s * 1.28, 1.44)], 0.03, "ink", parent=root)
        k.add("sphere", color, loc=(0.84, s * 1.36, 1.5), size=(0.08, 0.15, 0.11), parent=root)
        lp = k.empty(loc=(2.36, s * 0.7, 0.88), name="light_l" if s > 0 else "light_r", parent=root)
        k.add("sphere", "white", size=(0.16, 0.23, 0.2), parent=lp, finish=False)
        k.add("sphere", k.glow("#FFE9A8", 2.2), loc=(0.05, 0, 0), size=(0.135, 0.18, 0.155), parent=lp, finish=False)
        k.add("sphere", k.glow("#FF3B3B", 1.6), loc=(-2.4, s * 0.8, 0.92), size=(0.1, 0.16, 0.12), parent=root, finish=False)
    for x, w in ((2.44, 0.98), (-2.45, 0.96)):
        d = 1 if x > 0 else -1
        k.tube([(x - d * 0.3, -w - 0.1, 0.52), (x + d * 0.06, -w * 0.75, 0.5), (x + d * 0.13, 0, 0.5), (x + d * 0.06, w * 0.75, 0.5), (x - d * 0.3, w + 0.1, 0.52)],
               0.09, "white", parent=root, sides=12, smooth=4)
        k.add("cube", "paper", loc=(x + d * 0.24, 0, 0.5), size=(0.015, 0.27, 0.075), parent=root)
    for z in (0.74, 0.82, 0.9):
        k.tube([(2.53, -0.36, z), (2.56, 0, z), (2.53, 0.36, z)], 0.024, "ink", parent=root, smooth=2)
    k.tube([(-1.95, -0.75, 1.27), (-2.25, -0.8, 2.3)], [0.025, 0.01], "ink", parent=root)
    # wheels
    for name, x, s in (("fl", 1.55, 1), ("fr", 1.55, -1), ("bl", -1.5, 1), ("br", -1.5, -1)):
        k.add("cylinder", "#1A1722", loc=(x, s * 0.98, 0.52), size=(0.6, 0.6, 0.205), rot=(90, 0, 0), parent=root, finish=False)
        k.tube([(x + 0.6 * math.cos(math.radians(a)), s * 1.15, 0.52 + 0.6 * math.sin(math.radians(a))) for a in range(-12, 193, 12)],
               0.06, color, parent=root, sides=10)
        w = k.empty(loc=(x, s * 1.1, 0.48), name=f"wheel_{name}", parent=root)
        tire = k.empty(name=f"tire_{name}", parent=w)
        k.add("torus", "#2B2833", size=(1, 1, 1.25), rot=(90, 0, 0), parent=tire, finish=False, major_radius=0.35, minor_radius=0.135)
        for i in range(18):
            a = 2 * math.pi * i / 18
            k.add("cube", "#3A3644", loc=(0.47 * math.cos(a), 0, 0.47 * math.sin(a)), size=(0.02, 0.12, 0.035), rot=(0, -math.degrees(a), 0), parent=tire, finish=False)
        k.add("cylinder", "#C9CEDA", size=(0.26, 0.26, 0.1), rot=(90, 0, 0), parent=w)
        k.add("sphere", "white", loc=(0, s * 0.1, 0), size=(0.1, 0.05, 0.1), parent=w, finish=False)
        for i in range(5):
            a = 2 * math.pi * i / 5
            k.add("sphere", "#5B6072", loc=(0.17 * math.cos(a), s * 0.1, 0.17 * math.sin(a)), size=(0.045, 0.02, 0.045), parent=w, finish=False)
    # metal shell as glowing rings (front to back)
    g, xs = k.glow(cage, 3.0), [2.4, 2.05, 1.7, 1.35, 1.0, 0.72, 0.45, 0.1, -0.25, -0.6, -0.95, -1.3, -1.55, -1.8, -2.1, -2.38]
    for i, x in enumerate(xs):
        h = k.empty(name=f"hoop_{i}", parent=root)
        w, zb, zt = station(x)
        pts = [(x, y, z) for y, z in ring(w, zb, zt, 32, s=1.03)]
        rl = rail_at(x)
        if rl:
            rw, rz = rl
            low = [p for p in pts if p[2] < zt - 0.12 or abs(p[1]) > w * 0.93]
            low = sorted((p for p in low), key=lambda p: math.atan2(p[2] - 0.8, p[1]) if math.atan2(p[2] - 0.8, p[1]) <= math.pi / 2 else math.atan2(p[2] - 0.8, p[1]) - 2 * math.pi, reverse=True)
            arch = [(x, u * (rw + 0.09), rz + crown(u, 1) + 0.09 - 0.1 * u ** 8) for u in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)]
            pts = arch + low
        k.tube(pts + [pts[0]], 0.024, g, parent=h, sides=6)
        h.scale = (1e-4,) * 3
    return root
