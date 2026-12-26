"""Expressive main character (designer-toy proportions), ~1.95 tall, facing -Y. Origin at feet.
Pivots: head, brow_l/r (loc z = raise, rot Y = tilt), pupil_l/r (loc x/z = look), lid_l/r (scale 1 = closed),
smile / gasp (mouths: swap by scale), arm_l/r + fore_l/r (hang down; arm rot X -90 = forward, rot Y = sideways),
finger_r (scale 1 = pointing), leg_l/r.
make(k, color='yellow', skin='skin', hair='brown', pants='blue', shoes='red')"""
import math


def make(k, color="yellow", skin="skin", hair="brown", pants="blue", shoes="red"):
    root = k.empty(name="hero")
    for s, x in (("l", -0.14), ("r", 0.14)):
        p = k.empty(loc=(x, 0, 0.55), name=f"leg_{s}", parent=root)
        k.tube([(0, 0, 0.05), (0, 0, -0.2), (0, 0, -0.42)], [0.13, 0.115, 0.105], pants, parent=p, sides=20)
        k.add("torus", "sky", loc=(0, 0, -0.42), size=0.1, parent=p, finish=False, major_radius=1, minor_radius=0.2)
        k.add("sphere", shoes, loc=(0, -0.06, -0.47), size=(0.115, 0.19, 0.09), parent=p)
        k.add("sphere", "white", loc=(0, -0.06, -0.525), size=(0.125, 0.2, 0.035), parent=p)
        for y in (-0.12, -0.17):
            k.add("cube", "white", loc=(0, y, -0.395 - (-0.12 - y) * 0.5), size=(0.05, 0.012, 0.01), parent=p, finish=False)
    k.add("sphere", pants, loc=(0, 0, 0.58), size=(0.27, 0.21, 0.13), parent=root)
    prof = [(0.0, 0.5), (0.24, 0.52), (0.30, 0.6), (0.31, 0.72), (0.27, 0.9), (0.2, 1.05), (0.1, 1.13), (0.0, 1.14)]
    n, verts, faces = 32, [], []
    for r, z in prof:
        verts += [(r * math.cos(2 * math.pi * i / n), 0.8 * r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for j in range(len(prof) - 1):
        faces += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    body = k.mesh(verts, faces, color, name="body", parent=root)
    for f in body.data.polygons:
        f.use_smooth = True
    m = body.modifiers.new("sub", "SUBSURF")
    m.levels = m.render_levels = 1
    k.add("torus", color, loc=(0, 0.02, 1.08), size=(0.19, 0.17, 0.2), parent=root, finish=False, major_radius=1, minor_radius=0.3)
    k.tube([(-0.15, -0.235, 0.66), (0, -0.262, 0.64), (0.15, -0.235, 0.66)], 0.014, "white", parent=root)
    k.tube([(-0.15, -0.235, 0.66), (-0.11, -0.232, 0.8), (0.11, -0.232, 0.8), (0.15, -0.235, 0.66)], 0.014, "white", parent=root)
    for x in (-0.06, 0.06):
        k.tube([(x, -0.19, 1.04), (x * 1.15, -0.225, 0.95), (x * 1.1, -0.235, 0.87)], 0.012, "white", parent=root)
    for s, x in (("l", -1), ("r", 1)):
        a = k.empty(loc=(x * 0.25, 0, 0.99), name=f"arm_{s}", parent=root)
        k.add("sphere", color, size=0.105, parent=a)
        k.tube([(0, 0, 0), (0, 0, -0.13), (0, 0, -0.25)], [0.1, 0.09, 0.08], color, parent=a, sides=20)
        f = k.empty(loc=(0, 0, -0.25), name=f"fore_{s}", parent=a)
        k.add("sphere", color, size=0.082, parent=f)
        k.tube([(0, 0, 0), (0, 0, -0.12), (0, 0, -0.2)], [0.08, 0.077, 0.082], color, parent=f, sides=20)
        k.add("torus", "white", loc=(0, 0, -0.2), size=0.07, parent=f, finish=False, major_radius=1, minor_radius=0.25)
        k.add("sphere", skin, loc=(0, 0, -0.29), size=(0.08, 0.065, 0.095), parent=f)
        k.add("sphere", skin, loc=(-x * 0.065, -0.03, -0.27), size=(0.03, 0.03, 0.055), rot=(0, x * 35, 0), parent=f)
        g = k.empty(loc=(0, -0.01, -0.35), name=f"finger_{s}", parent=f)
        k.add("sphere", skin, loc=(0, 0, -0.09), size=(0.042, 0.042, 0.15), parent=g)
        g.scale = (1e-4,) * 3
    h = k.empty(loc=(0, 0, 1.12), name="head", parent=root)
    k.add("sphere", skin, loc=(0, 0, 0.38), size=(0.41, 0.37, 0.39), parent=h)
    k.add("sphere", skin, loc=(0, -0.07, 0.24), size=(0.32, 0.27, 0.22), parent=h)
    for s, x in (("l", -1), ("r", 1)):
        k.add("sphere", skin, loc=(x * 0.4, 0.02, 0.34), size=(0.06, 0.08, 0.1), parent=h)
        k.add("sphere", "#F0A088", loc=(x * 0.235, -0.272, 0.2), size=(0.055, 0.02, 0.035), rot=(0, 0, x * 30), parent=h, finish=False)
        k.add("sphere", "white", loc=(x * 0.145, -0.295, 0.39), size=(0.105, 0.075, 0.125), parent=h, finish=False)
        p = k.empty(loc=(x * 0.14, -0.352, 0.39), name=f"pupil_{s}", parent=h)
        k.add("sphere", "teal", size=(0.062, 0.022, 0.07), parent=p, finish=False)
        k.add("sphere", "ink", loc=(0, -0.012, 0), size=(0.042, 0.016, 0.048), parent=p, finish=False)
        k.add("sphere", k.glow("white", 1.0), loc=(0.022, -0.024, 0.025), size=0.014, parent=p, finish=False)
        l = k.empty(loc=(x * 0.145, -0.295, 0.53), name=f"lid_{s}", parent=h)   # hinge at the top: closes downward
        k.add("sphere", skin, loc=(0, 0, -0.135), size=(0.118, 0.092, 0.14), parent=l)
        k.tube([(x_ * 0.1, -0.095 + 0.35 * x_ * x_ * 0.1, -0.2 - 0.025 * (1 - x_ * x_)) for x_ in (-1, -0.5, 0, 0.5, 1)],
               0.01, "ink", parent=l)
        l.scale = (1e-4,) * 3
        b = k.empty(loc=(x * 0.15, -0.33, 0.565), name=f"brow_{s}", parent=h)
        k.tube([(-0.085, 0.02, -0.012), (0, -0.012, 0.012), (0.085, 0.02, -0.012)], [0.02, 0.028, 0.02], hair, parent=b)
    k.add("sphere", skin, loc=(0, -0.37, 0.29), size=(0.05, 0.05, 0.043), parent=h)
    sm = k.empty(loc=(0, -0.335, 0.175), name="smile", parent=h)
    k.tube([(x, -0.005 + 1.4 * x * x, 2.8 * x * x - 0.02) for x in (-0.12, -0.08, -0.04, 0, 0.04, 0.08, 0.12)], 0.013, "ink", parent=sm, smooth=2)
    ga = k.empty(loc=(0, -0.325, 0.14), name="gasp", parent=h)
    k.add("sphere", "#5A1524", size=(0.075, 0.03, 0.095), parent=ga, finish=False)
    k.add("sphere", "red", loc=(0, -0.012, -0.05), size=(0.05, 0.022, 0.035), parent=ga, finish=False)
    ga.scale = (1e-4,) * 3
    # hair: cap + chunky swept locks
    k.add("sphere", hair, loc=(0, 0.075, 0.47), size=(0.425, 0.36, 0.36), parent=h)
    for x, y, z, sx, sz, r in ((-0.27, -0.2, 0.66, 0.16, 0.1, -30), (-0.1, -0.25, 0.73, 0.17, 0.1, -14),
                               (0.1, -0.24, 0.75, 0.19, 0.115, 12), (0.27, -0.16, 0.68, 0.16, 0.11, 34),
                               (0.02, -0.08, 0.84, 0.2, 0.11, 10), (0.16, 0.06, 0.86, 0.15, 0.11, 28)):
        k.add("sphere", hair, loc=(x, y, z), size=(sx, 0.15, sz), rot=(0, r, 0), parent=h)
    return root
