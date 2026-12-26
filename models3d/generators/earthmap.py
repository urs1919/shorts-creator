"""Earth with the REAL (simplified) continents as raised toy land. Origin at center, north = +Z, longitude 0 faces -Y,
east = +X: rot z = -lon turns a longitude to the camera. `globe` has made-up continents, use this one when geography matters.
Helper: from generators' point(lon, lat, r) -> local position (copy it: (cos lat sin lon, -cos lat cos lon, sin lat) * r).
make(k, radius=1.0, color='blue', land='green', ice='white', atmosphere=True)"""
import math

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

LAND = [
    # Eurasia
    [(-9, 43), (-2, 44), (-1, 48), (-4, 48.5), (3, 51), (8, 54), (9, 57), (12, 54), (20, 55), (24, 59), (30, 60), (22, 61), (25, 65), (18, 62), (17, 58),
     (13, 55.5), (6, 58.5), (5, 62), (14, 68), (25, 71), (40, 67), (45, 68), (60, 69), (68, 72), (80, 73), (105, 77), (113, 74), (130, 72), (150, 71),
     (170, 70), (182, 69), (190, 66), (180, 63), (170, 60), (163, 58), (161, 53), (157, 51), (156, 57), (163, 62), (155, 59), (142, 59), (136, 54), (141, 52),
     (139, 47), (131, 43), (129, 40), (129, 36), (126, 35), (125, 39), (121, 40), (118, 38.5), (122, 37), (119.5, 35), (122, 31), (119, 26), (114, 22.5), (109, 21),
     (106, 19), (109, 13), (105, 9), (101, 13), (100, 9), (103.5, 2), (101, 3), (98, 9), (97, 17), (92, 22), (87, 21), (80, 15), (80, 11), (77.5, 8), (73, 17),
     (72, 21), (67, 25), (57, 26), (50, 30), (52, 24), (59, 22), (55, 17), (44, 12.5), (39, 21), (35, 28), (36, 36), (28, 37), (27, 40), (35, 42), (41, 41.5),
     (38, 46), (31, 46), (28, 42), (23, 40), (23, 37), (19, 42), (13, 45), (18, 40), (16, 38), (11, 44), (4, 43.5), (-1, 38), (-6, 36.5), (-9, 38)],
    # Africa
    [(-6, 35.5), (10, 37), (11, 33.5), (20, 31), (32, 31), (37, 21), (43, 11.5), (51, 11.5), (42, -2), (40, -14), (35, -22), (32, -29), (26, -34), (18.5, -34.5),
     (12, -18), (13, -8), (9, 1), (9, 4.5), (-7, 4.5), (-15, 11), (-17, 20), (-10, 30)],
    # North + Central America
    [(-167, 66), (-156, 71), (-128, 70), (-110, 68), (-95, 69), (-85, 69), (-82, 67), (-94, 60), (-92, 57), (-82, 55), (-80, 51.5), (-78, 57), (-77, 62), (-70, 61),
     (-64, 59), (-56, 52), (-66, 50), (-61, 46), (-70, 43.5), (-74, 40), (-76, 35), (-81, 31), (-80.5, 25.5), (-83, 29.5), (-90, 29.5), (-97, 27), (-97, 21),
     (-94, 18), (-90, 21), (-87, 21), (-88, 16), (-83, 15), (-83, 10), (-77.5, 8.5), (-80, 7), (-86, 11), (-94, 16), (-105, 20), (-109, 26), (-114, 31), (-109.5, 23),
     (-115, 29), (-118, 34), (-124, 40), (-124, 48), (-133, 56), (-145, 60), (-153, 58), (-162, 55), (-157, 59), (-165, 62)],
    # South America
    [(-77, 8.5), (-72, 12), (-62, 10.5), (-51, 4), (-50, 0), (-35, -6), (-39, -17), (-48, -27), (-57, -37), (-65, -42), (-68, -54), (-74, -50), (-73, -37),
     (-70, -19), (-81, -6), (-80, 1)],
    # Australia, Greenland
    [(114, -22), (122, -17.5), (130, -12), (136, -12), (136, -16), (140, -17.5), (142.5, -11), (146, -19), (153, -26), (150, -37), (144, -38.5), (138, -34), (131, -31.5), (118, -35), (115, -33)],
    [(-73, 78), (-60, 82), (-30, 83), (-18, 77), (-23, 70), (-40, 65), (-44, 60), (-52, 65), (-54, 70), (-60, 76)],
    # islands: Japan, Taiwan, Philippines, Borneo, Sumatra, Java, Sulawesi, New Guinea, NZ, Madagascar, GB, Ireland, Iceland, Sakhalin, Baffin
    [(130, 33), (131, 31), (136, 34), (140, 35), (142, 39), (145, 43.5), (142, 45), (140, 41), (137, 37)], [(120, 23), (121.5, 25), (121, 22)],
    [(120, 17), (122, 18.5), (124, 13), (126, 7), (123, 7), (122, 12)], [(109, 1), (113, 3), (117, 7), (119, 5), (116, -4), (110, -3)],
    [(95, 5.5), (100, 2), (106, -4), (105, -6), (100, -2)], [(105, -6), (114, -7), (114, -8.5), (106, -7.5)], [(119, 0), (125, 1.5), (121, -1), (122, -5), (120, -5)],
    [(131, -1), (141, -2.5), (150, -10), (143, -9), (138, -8), (133, -4)], [(173, -35), (178, -38), (175, -41.5), (171, -46), (167, -46), (173, -41)],
    [(44, -17), (50, -13), (47, -25), (44, -24)], [(-5, 50), (1, 51), (0, 54), (-3, 58.5), (-5, 57), (-3, 54)], [(-10, 52), (-6, 53), (-7, 55), (-10, 54)],
    [(-24, 65), (-16, 66.5), (-14, 65), (-19, 63.5)], [(142, 46), (144, 49), (143, 54)], [(-80, 73), (-68, 70), (-62, 66), (-66, 62), (-73, 65), (-88, 72)],
]


def point(lon, lat, r=1.0):
    a, b = math.radians(lon), math.radians(lat)
    return Vector((math.cos(b) * math.sin(a), -math.cos(b) * math.cos(a), math.sin(b))) * r


def _round(p):
    """One Chaikin pass: rounded toy coastlines."""
    out = []
    for i, a in enumerate(p):
        b = p[(i + 1) % len(p)]
        out += [(a[0] * 0.78 + b[0] * 0.22, a[1] * 0.78 + b[1] * 0.22), (a[0] * 0.22 + b[0] * 0.78, a[1] * 0.22 + b[1] * 0.78)]
    return out


def _inside(x, y, p):
    c = False
    for i in range(len(p)):
        (x1, y1), (x2, y2) = p[i - 1], p[i]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def make(k, color="blue", radius=1.0, land="green", ice="white", atmosphere=True):
    root = k.empty(name="earthmap")
    k.add("sphere", color, size=radius, parent=root, finish=False, segments=96, ring_count=48)
    for li, raw in enumerate(LAND):
        p = _round(raw)
        n = len(p)
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        pts = [Vector(q) for q in p]
        x = min(xs) + 1.5
        while x < max(xs):
            y = min(ys) + 1.5
            while y < max(ys):
                if _inside(x, y, p):
                    pts.append(Vector((x, y)))
                y += 4
            x += 4
        vs, es, fs, *_ = delaunay_2d_cdt(pts, [(i, (i + 1) % n) for i in range(n)], [], 0, 1e-4)
        fs = [f for f in fs if _inside(sum(vs[i].x for i in f) / len(f), sum(vs[i].y for i in f) / len(f), p)]
        cnt = {}
        for f in fs:
            for a, b in zip(f, list(f[1:]) + [f[0]]):
                cnt[(a, b)] = 1
        m = len(vs)
        verts = [point(q.x, q.y, radius * 1.02) for q in vs] + [point(q.x, q.y, radius * 0.985) for q in vs]
        faces = [tuple(f) for f in fs] + [(b, a, a + m, b + m) for a, b in cnt if (b, a) not in cnt]
        k.mesh(verts, faces, ice if li == 5 else land, parent=root, finish=False)
    for s, w in ((1, 0.3), (-1, 0.4)):
        k.add("sphere", ice, loc=(0, 0, s * radius * 0.93), size=(radius * w, radius * w, radius * 0.1), parent=root, finish=False)
    if atmosphere:
        from importlib.util import module_from_spec, spec_from_file_location
        from pathlib import Path
        sp = spec_from_file_location("globe_gen", Path(__file__).with_name("globe.py"))
        g = module_from_spec(sp)
        sp.loader.exec_module(g)
        a = k.add("sphere", "sky", size=radius * 1.08, parent=root, finish=False)
        m = k.glow("sky", 0.6)
        a.data.materials.clear()
        a.data.materials.append(m)
        a.visible_shadow = False
        m.surface_render_method = "BLENDED"
        g._fresnel_alpha(m)
    return root
