"""Astronaut = the hero character in a spacesuit, facing -Y, ~2.15 tall, origin at feet. All hero pivots work, plus:
helmet (glass + shell, child of head), pack (chest box), tear (rip on the left upper arm, local -X = outward, scale 1 = open),
cheek_l/r (scale 1 = puffed cheeks).
make(k, color='white', accent='orange', skin='skin', hair='brown')"""
import math


def make(k, color="white", accent="orange", skin="skin", hair="brown"):
    r = k.model("hero", color=color, pants=color, shoes="grey", skin=skin, hair=hair)
    r.name = "astronaut"
    head = k.part(r, "head")
    # backpack + chest box
    k.add("cube", "paper", loc=(0, 0.34, 0.86), size=(0.27, 0.14, 0.34), parent=r)
    k.add("cube", accent, loc=(0, 0.35, 1.1), size=(0.2, 0.145, 0.04), parent=r)
    pk = k.empty(loc=(0, -0.29, 0.8), name="pack", parent=r)
    k.add("cube", "paper", size=(0.15, 0.06, 0.1), parent=pk)
    for x, z, c in ((-0.08, 0.04, "red"), (0, 0.04, "yellow"), (0.08, 0.04, "green")):
        k.add("sphere", c, loc=(x, -0.065, z), size=0.022, parent=pk, finish=False)
    k.add("cube", k.glow("teal", 1.2), loc=(0, -0.06, -0.035), size=(0.1, 0.008, 0.025), parent=pk, finish=False)
    # arms and legs: stripes, gloves
    for s, x in (("l", -1), ("r", 1)):
        a, f, g, l = (k.part(r, n + s) for n in ("arm_", "fore_", "finger_", "leg_"))
        k.add("torus", accent, loc=(0, 0, -0.2), size=0.088, parent=a, finish=False, major_radius=1, minor_radius=0.2)
        k.add("torus", "grey", loc=(0, 0, -0.19), size=0.082, parent=f, finish=False, major_radius=1, minor_radius=0.3)
        k.add("sphere", accent, loc=(0, 0, -0.295), size=(0.1, 0.085, 0.112), parent=f)
        k.add("sphere", accent, loc=(-x * 0.078, -0.035, -0.27), size=(0.042, 0.042, 0.07), rot=(0, x * 35, 0), parent=f)
        k.add("sphere", accent, loc=(0, 0, -0.09), size=(0.052, 0.052, 0.165), parent=g)
        k.add("torus", accent, loc=(0, 0, -0.2), size=0.125, parent=l, finish=False, major_radius=1, minor_radius=0.16)
        c = k.empty(loc=(x * 0.21, -0.27, 0.19), name=f"cheek_{s}", parent=head)
        k.add("sphere", "#F2A58C", size=(0.155, 0.13, 0.14), parent=c, finish=False)
        c.scale = (1e-4,) * 3
    # helmet
    k.add("torus", "grey", loc=(0, 0.02, 1.1), size=(0.33, 0.31, 0.33), parent=r, finish=False, major_radius=1, minor_radius=0.16)
    h = k.empty(loc=(0, 0.02, 0.44), name="helmet", parent=head)
    R, n, m = 0.62, 40, 14
    vs = [(R * math.sin(p) * math.cos(t), R * math.cos(p), R * math.sin(p) * math.sin(t))
          for p in (math.radians(2 + 82 * j / m) for j in range(m + 1)) for t in (2 * math.pi * i / n for i in range(n))]
    fs = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m) for i in range(n)]
    sh = k.mesh(vs, fs, color, parent=h, finish=False)
    for p in sh.data.polygons:
        p.use_smooth = True
    sh.visible_shadow = False
    k.add("torus", accent, loc=(0, 0.065, 0), size=0.62, rot=(90, 0, 0), parent=h, finish=False, major_radius=1, minor_radius=0.05)
    gl = k.add("sphere", k.glass("sky", 0.1), size=0.605, parent=h, finish=False)
    gl.visible_shadow = False
    for a0, a1, w in ((118, 158, 0.014), (104, 111, 0.012)):      # reflection streaks
        pts = [(0.5 * math.cos(math.radians(a)), -0.36, 0.5 * math.sin(math.radians(a))) for a in (a0 + (a1 - a0) * i / 7 for i in range(8))]
        k.tube(pts, [0.003] + [w] * 6 + [0.003], k.glow("white", 1.3), parent=h)
    # rip in the suit
    te = k.empty(loc=(-0.092, -0.03, -0.09), name="tear", parent=k.part(r, "arm_l"))
    for col, q, dx in ((k.glow("#FF5A36", 2.0), 1.0, 0.0), ("ink", 0.72, -0.012)):
        pts = [((0.05 if i % 2 else 0.115) * q * math.cos(i * math.pi / 6), (0.05 if i % 2 else 0.115) * q * math.sin(i * math.pi / 6)) for i in range(12)]
        k.mesh([(dx, 0, 0)] + [(dx, y * 0.8, z) for y, z in pts], [(0, 1 + (i + 1) % 12, 1 + i) for i in range(12)], col, parent=te, finish=False)
    return r
