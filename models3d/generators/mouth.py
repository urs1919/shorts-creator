"""Wide open cartoon mouth seen from the front (-Y), ~5 wide, origin at the center: lips, teeth, tongue, throat.
Pivots: tongue, uvula. Tongue top is about z = -0.55 at y = -0.5.
make(k, skin='skin', lips='#E8607A')"""
import math
import random


def make(k, skin="skin", lips="#E8607A"):
    root = k.empty(name="mouth")
    rnd = random.Random(1)
    # throat: open bowl
    A, B = 48, 14
    vs = [(2.25 * math.cos(p) ** 0.6 * math.cos(t), 3.6 * math.sin(p), 2.05 * math.cos(p) ** 0.6 * math.sin(t))
          for p in (math.radians(89 * j / B) for j in range(B + 1)) for t in (2 * math.pi * i / A for i in range(A))]
    fs = [(j * A + i, (j + 1) * A + i, (j + 1) * A + (i + 1) % A, j * A + (i + 1) % A) for j in range(B) for i in range(A)]
    b = k.mesh(vs, fs, "#8E2440", parent=root, finish=False)
    for f in b.data.polygons:
        f.use_smooth = True
    b.visible_shadow = False
    # face around the mouth
    ring = [(q * 2.3 * math.cos(t), 0.12 if q > 1 else 0, q * 2.1 * math.sin(t)) for q in (1, 5) for t in (2 * math.pi * i / A for i in range(A))]
    k.mesh(ring, [(i, (i + 1) % A, A + (i + 1) % A, A + i) for i in range(A)], skin, parent=root, finish=False)
    k.add("torus", lips, rot=(90, 0, 0), size=(2.35, 2.15, 2.3), parent=root, finish=False, major_radius=1, minor_radius=0.15)
    # teeth on two arcs
    for up in (1, -1):
        for i in range(8):
            a = math.radians(-61 + i * 122 / 7)
            h = 0.36 if up > 0 else 0.28
            k.add("sphere", "white", loc=(1.75 * math.sin(a), 0.95 - 0.75 * math.cos(a), up * (1.62 - 0.42 * abs(math.sin(a)))),
                  size=(0.25, 0.17, h), rot=(0, 0, math.degrees(a)), parent=root)
    u = k.empty(loc=(0, 2.3, 1.3), name="uvula", parent=root)
    k.tube([(0, 0, 0), (0, 0, -0.35), (0, 0, -0.6)], [0.16, 0.13, 0.2], lips, parent=u)
    k.add("sphere", lips, loc=(0, 0, -0.62), size=0.2, parent=u)
    tg = k.empty(loc=(0, 0.7, -1.05), name="tongue", parent=root)
    k.add("sphere", k.pattern("#FF7F9C", "#F2688A", "noise", scale=3, amount=0.4), size=(1.35, 1.75, 0.5), parent=tg)
    k.tube([(0, -1.35, 0.3), (0, -0.8, 0.44), (0, 0.4, 0.49)], [0.01, 0.035, 0.01], "#C94668", parent=tg, smooth=3)
    for _ in range(90):
        x, y = rnd.uniform(-1.1, 1.1), rnd.uniform(-1.4, 0.9)
        q = 1 - (x / 1.35) ** 2 - (y / 1.75) ** 2
        if q > 0.08 and abs(x) > 0.1:
            k.add("sphere", "#FF9DB3", loc=(x, y, 0.5 * math.sqrt(q)), size=0.045, parent=tg, finish=False, segments=10, ring_count=6)
    return root
