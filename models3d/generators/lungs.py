"""Cartoon lungs with windpipe, facing -Y, ~2.6 tall, origin at the center. Pivots: lobe_l/r (scale to breathe),
cracks_l/r (glowing cracks on the surface, scale 1 = visible), all inside the lobes.
make(k, color='pink', vein='#FFB3C7')"""
import math
import random


def _surf(a, v, s):
    """Lobe surface: a = angle around z, v = -1 bottom .. 1 top, s = side."""
    w = math.sqrt(max(0, 1 - abs(v) ** 2.6)) * (0.72 - 0.26 * v)
    x, y = w * math.cos(a), 0.72 * w * math.sin(a)
    if x * s < 0:
        x *= 0.55                                    # flatter inner side
    return (x + 0.1 * s * (1 - v), y, 1.05 * v)


def make(k, color="pink", vein="#FFB3C7"):
    root = k.empty(name="lungs")
    rnd = random.Random(2)
    k.tube([(0, 0, 1.95), (0, 0, 1.4), (0, 0, 0.95)], 0.15, "paper", parent=root, sides=24)
    for i in range(7):
        k.add("torus", vein, loc=(0, 0, 1.9 - i * 0.14), size=0.155, parent=root, finish=False, major_radius=1, minor_radius=0.22)
    for s, n in ((-1, "l"), (1, "r")):
        k.tube([(0, 0, 1.0), (s * 0.2, 0, 0.75), (s * 0.5, 0, 0.5)], [0.14, 0.12, 0.1], "paper", parent=root, smooth=3)
        p = k.empty(loc=(s * 0.82, 0, -0.1), name=f"lobe_{n}", parent=root)
        A, B = 40, 28
        vs = [_surf(2 * math.pi * i / A, -math.cos(math.pi * j / B), s) for j in range(B + 1) for i in range(A)]
        fs = [(j * A + i, j * A + (i + 1) % A, (j + 1) * A + (i + 1) % A, (j + 1) * A + i) for j in range(B) for i in range(A)]
        o = k.mesh(vs, fs, k.pattern(color, "#F0708F", "noise", scale=2.4, amount=0.4), parent=p)
        for f in o.data.polygons:
            f.use_smooth = True

        def path(a, v, da, dv, m):
            out = []
            for _ in range(m):
                x, y, z = _surf(a, max(-0.92, min(0.92, v)), s)
                out.append((x * 1.01, y * 1.02, z))
                a += da + rnd.uniform(-0.12, 0.12)
                v += dv + rnd.uniform(-0.05, 0.05)
            return out
        for a, v, da, dv in ((-1.9, 0.5, 0.1, -0.16), (-1.3, 0.45, 0.09, -0.15), (-1.6, 0.2, -0.16, -0.12), (-1.5, -0.1, 0.16, -0.1)):
            k.tube(path(a, v, da, dv, 7), [0.03, 0.028, 0.024, 0.02, 0.016, 0.01, 0.004], vein, parent=p, smooth=2)
        c = k.empty(name=f"cracks_{n}", parent=p)
        for i in range(6):
            t = i * math.pi / 3
            pts = [(_x * 1.03, _y * 1.05, _z) for _x, _y, _z in
                   (_surf(-1.6 + 0.17 * j * math.cos(t) + rnd.uniform(-0.09, 0.09) * (j > 0), 0.05 + 0.13 * j * math.sin(t) + rnd.uniform(-0.05, 0.05) * (j > 0), s) for j in range(6))]
            k.tube(pts, [0.045, 0.04, 0.032, 0.024, 0.015, 0.004], k.glow("#FFE36B", 5), parent=c, sides=6)
        c.scale = (1e-4,) * 3
    return root
