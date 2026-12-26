"""1960s vacuum test chamber: open toward -Y, floor at z=0, ~9 wide, 8 high, back wall at y=5. Origin = floor center.
Pivots: door (round hatch, hinge on the left, rot Z -100 = open), glare (light behind the door, scale 1 = on),
lamp_0..3 (light strips, scale 1 = on), window view at (2.75, 5, 4.9): put people at y=5.6.
make(k, color='#7C93A8', accent='orange')"""
import math


def make(k, color="#7C93A8", accent="orange"):
    root = k.empty(name="vacchamber")
    R, CZ, Y0, Y1, n = 4.4, 3.2, -5.0, 5.0, 48
    vs = [(R * math.cos(a), y, CZ + R * math.sin(a)) for y in (Y0, Y1) for a in (2 * math.pi * i / n for i in range(n))]
    sh = k.mesh(vs, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], color, parent=root, finish=False)
    for f in sh.data.polygons:
        f.use_smooth = True
    sh.visible_shadow = False
    for y in (-2.6, -0.2, 2.2, 4.6):
        t = k.add("torus", "#5F768C", loc=(0, y, CZ), rot=(90, 0, 0), size=R, parent=root, finish=False, major_radius=0.985, minor_radius=0.035)
        t.visible_shadow = False
    k.add("cube", k.pattern("#4B5C70", "#56697F", "checker", scale=1.2), loc=(0, -3.5, -0.06), size=(3.4, 8.5, 0.1), parent=root, finish=False)
    for x in (-3.05, 3.05):
        k.add("cube", k.pattern("yellow", "ink", "stripes", scale=1.2, amount=0.5, stripes_axis="DIAGONAL"), loc=(x, 0, 0.04), size=(0.12, 5, 0.02), parent=root, finish=False)
    # back wall with a hole for hatch and window, built from a ring + strips
    HX, HZ, HR = -0.9, 2.3, 1.75
    wx, wz, ww, wh = 2.45, 4.55, 0.95, 0.65
    ring = []
    for i in range(n):
        a = 2 * math.pi * i / n
        ring.append((HX + HR * math.cos(a), 5, HZ + HR * math.sin(a)))
    for i in range(n):
        a = 2 * math.pi * i / n
        dx, dz = math.cos(a), math.sin(a)
        bx, bz = HX, HZ - CZ
        b = bx * dx + bz * dz
        q = -b + math.sqrt(b * b - (bx * bx + bz * bz - R * R))
        ring.append((HX + q * dx, 5, HZ + q * dz))
    w = k.mesh(ring, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], "#8FA5B8", parent=root, finish=False)
    w.visible_shadow = False
    k.add("torus", accent, loc=(HX, 4.95, HZ), rot=(90, 0, 0), size=HR, parent=root, major_radius=1.02, minor_radius=0.07)
    g = k.empty(loc=(HX, 5.9, HZ), name="glare", parent=root)
    k.add("cylinder", k.glow("#FFDf9A", 1.15), rot=(90, 0, 0), size=(2.1, 2.1, 0.02), parent=g, finish=False)
    g.scale = (1e-4,) * 3
    d = k.empty(loc=(HX - HR, 4.8, HZ), name="door", parent=root)
    k.add("cylinder", "#A9BBCB", loc=(HR, 0, 0), rot=(90, 0, 0), size=(HR * 0.99, HR * 0.99, 0.12), parent=d)
    k.add("torus", "grey", loc=(HR, -0.16, 0), rot=(90, 0, 0), size=0.6, parent=d, major_radius=1, minor_radius=0.1)
    for i in range(3):
        a = math.pi * i / 3
        k.tube([(HR - 0.6 * math.cos(a), -0.16, -0.6 * math.sin(a)), (HR + 0.6 * math.cos(a), -0.16, 0.6 * math.sin(a))], 0.045, "grey", parent=d)
    for i in range(12):
        a = math.pi * i / 6
        k.add("sphere", "grey", loc=(HR + 1.45 * math.cos(a), -0.13, 1.45 * math.sin(a)), size=0.075, parent=d, finish=False)
    # control room window: bright panel in front of the wall, people stand right before it
    k.add("cube", "#33475C", loc=(wx, 4.93, wz), size=(ww + 0.16, 0.06, wh + 0.16), parent=root)
    k.add("cube", k.glow("#FFD98A", 1.1), loc=(wx, 4.86, wz), size=(ww, 0.02, wh), parent=root, finish=False)
    # pipes, gauges, light strips
    for x, c in ((-3.55, accent), (-3.3, "#D9E2EA")):
        k.tube([(x, 4.7, 5.2), (x, -4.5, 5.2)], 0.11, c, parent=root)
    for i in range(3):
        k.add("cylinder", "white", loc=(3.25, 4.8 - i * 0.02, 1.3 + i * 0.8), rot=(90, 0, 0), size=(0.3, 0.3, 0.05), parent=root)
        k.tube([(3.25, 4.7, 1.3 + i * 0.8), (3.25 + 0.15 * math.cos(i * 2), 4.7, 1.3 + i * 0.8 + 0.17)], 0.025, "red", parent=root)
    for i, y in enumerate((4.1, 1.6, -0.8, -3.2)):
        l = k.empty(loc=(0, y, CZ + R - 0.35), name=f"lamp_{i}", parent=root)
        k.add("cube", k.glow("#F4FBFF", 4), size=(1.3, 0.16, 0.05), parent=l, finish=False)
        k.add("cube", "ink", loc=(0, 0, 0.1), size=(1.42, 0.22, 0.06), parent=l, finish=False)
    return root
