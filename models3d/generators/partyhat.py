"""Striped party hat with pompom, ~0.5 tall. Origin at the rim center. On `hero`: parent to pivot `head` at (0, 0.03, 0.7).
make(k, color='pink', stripe='yellow', pom='white')"""
import math


def make(k, color="pink", stripe="yellow", pom="white"):
    root = k.empty(name="partyhat")
    n, m, vs = 28, 7, []
    for j in range(m + 1):
        r, z = 0.235 * (1 - j / m) + 0.012, 0.5 * j / m
        vs += [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for part, col in ((0, color), (1, stripe)):
        o = k.mesh(vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n) if j % 2 == part], col, parent=root, finish=False)
        for p in o.data.polygons:
            p.use_smooth = True
    k.add("sphere", pom, loc=(0, 0, 0.52), size=0.075, parent=root)
    k.add("torus", pom, size=0.24, parent=root, finish=False, major_radius=1, minor_radius=0.09)
    return root
