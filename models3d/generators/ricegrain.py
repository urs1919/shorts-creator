"""One polished rice grain, length 1 along X, origin at center. ONE light mesh: copy it with k.clone.
make(k, color='#FFF6E0', sides=10, rings=9)
Helper: grain_mesh(sides, rings) -> (verts, faces) for scenes that merge many grains into one mesh."""
import math


def grain_mesh(sides=6, rings=5):
    v, f = [(-0.5, 0, 0)], []
    for i in range(1, rings):
        u = i / rings
        r = 0.17 * math.sin(math.pi * u) ** 0.6
        x, bend = -0.5 * math.cos(math.pi * u), 0.05 * math.sin(math.pi * u)
        v += [(x, r * math.cos(2 * math.pi * j / sides), 0.82 * r * math.sin(2 * math.pi * j / sides) + bend) for j in range(sides)]
    v.append((0.5, 0, 0))
    n = len(v) - 1
    for j in range(sides):
        a, b = 1 + j, 1 + (j + 1) % sides
        f.append((0, b, a))
        for i in range(rings - 2):
            f.append((a + i * sides, b + i * sides, b + (i + 1) * sides, a + (i + 1) * sides))
        f.append((n, n - sides + j, n - sides + (j + 1) % sides))
    return v, f


def scatter(places, sides=6, rings=5):
    """places: [(location, 3x3 matrix or Euler, length)] -> (verts, faces) of all grains in one mesh"""
    from mathutils import Vector
    gv, gf = grain_mesh(sides, rings)
    gv = [Vector(p) for p in gv]
    vs, fs = [], []
    for p, m, s in places:
        b = len(vs)
        m = m.to_matrix() if hasattr(m, "to_matrix") else m
        p = Vector(p)
        vs += [p + m @ (q * s) for q in gv]
        fs += [tuple(b + i for i in q) for q in gf]
    return vs, fs


def make(k, color="#FFF6E0", sides=20, rings=14):
    o = k.mesh(*grain_mesh(sides, rings), color, name="ricegrain", finish=False)
    for p in o.data.polygons:
        p.use_smooth = True
    return o
