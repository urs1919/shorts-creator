"""Cutaway of an elephant foot + lower leg (sagittal cut, cut face toward -Y, toes toward -X).
Shows tiptoe bones, the big fat cushion under the heel and onion-like touch sensors (Pacinian corpuscles)
in toe and heel. Origin at sole center bottom, ~3 tall. Pivots: sensor_0..sensor_7 (centers on the cut face;
parent a k.glow sphere to one to light it up), bone_top (top of the leg bone, for a pulse travelling up).
make(k, color='grey', flesh='pink', pad='yellow', bone='paper', sensor='teal')"""
import math


def make(k, color="grey", flesh="pink", pad="yellow", bone="paper", sensor="teal"):
    root = k.empty(name="footcut")
    prof = [(0.0, 1.15), (0.12, 1.22), (0.45, 1.2), (0.9, 1.08), (1.6, 0.98), (3.0, 0.92)]
    n = 18
    # outer skin: back half of a lathe (y >= 0)
    verts, faces = [], []
    for z, r in prof:
        for j in range(n + 1):
            a = math.pi * j / n
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(prof) - 1):
        for j in range(n):
            a, b = i * (n + 1) + j, (i + 1) * (n + 1) + j
            faces.append((a, a + 1, b + 1, b))
    top = len(verts)
    verts.append((0, 0, prof[-1][0]))
    base = (len(prof) - 1) * (n + 1)
    for j in range(n):
        faces.append((top, base + j, base + j + 1))
    skin = k.pattern(color, "white", kind="noise", scale=4.0, amount=0.12, seed=3)
    k.mesh(verts, faces, skin, name="foot_skin", parent=root)
    # cut face (flat, toward -Y)
    cv, cf = [], []
    for z, r in prof:
        cv += [(-r + 0.06, -0.001, z), (r - 0.06, -0.001, z)]
    for i in range(len(prof) - 1):
        a = 2 * i
        cf.append((a, a + 1, a + 3, a + 2))
    k.mesh(cv, cf, flesh, name="foot_cut", parent=root)
    # thick sole
    k.add("cube", "ink", loc=(0, -0.02, 0.06), size=(1.12, 0.02, 0.06), parent=root, finish=False)
    # fat cushion under the heel / middle of the foot
    k.add("sphere", pad, loc=(0.22, -0.02, 0.5), size=(0.82, 0.025, 0.4), parent=root, finish=False)

    def bar(p, q, r):
        c = ((p[0] + q[0]) / 2, -0.04, (p[1] + q[1]) / 2)
        L = math.dist(p, q)
        th = math.degrees(math.atan2(q[0] - p[0], q[1] - p[1]))
        k.add("cylinder", bone, loc=c, size=(r, 0.02, L / 2), rot=(0, th, 0), parent=root, finish=False)
        for e in (p, q):
            k.add("sphere", bone, loc=(e[0], -0.045, e[1]), size=(r * 1.25, 0.022, r * 1.25), parent=root, finish=False)

    bar((0.12, 3.0), (0.05, 1.25), 0.24)                     # leg bones
    bar((0.05, 1.05), (0.42, 0.88), 0.16)                    # heel bone
    for dx, r in ((0.0, 0.1), (0.14, 0.09)):                 # toes (it walks on tiptoe)
        bar((-0.05 - dx, 1.0), (-0.72 - dx, 0.3), r)
    k.add("sphere", bone, loc=(0.0, -0.05, 1.05), size=(0.26, 0.02, 0.2), parent=root, finish=False)
    be = k.empty(loc=(0.12, -0.06, 2.9), name="bone_top", parent=root)
    # toenails on the outside
    for x, y in ((-1.1, 0.35), (-0.85, 0.78)):
        k.add("sphere", "white", loc=(x, y, 0.16), size=(0.12, 0.2, 0.13), parent=root)
    # onion-like touch sensors (Pacinian corpuscles): toe + heel clusters
    spots = [(-0.82, 0.2), (-0.55, 0.17), (-0.95, 0.42), (-0.3, 0.2),
             (0.35, 0.22), (0.62, 0.2), (0.85, 0.38), (0.12, 0.2)]
    for i, (x, z) in enumerate(spots):
        piv = k.empty(loc=(x, -0.06, z), name=f"sensor_{i}", parent=root)
        for s, c in ((0.1, "white"), (0.072, sensor), (0.045, "white"), (0.022, sensor)):
            k.add("sphere", c, loc=(0, -0.003 * (0.1 / s), 0), size=(s, 0.012, s * 0.75), parent=piv, finish=False)
    return root
