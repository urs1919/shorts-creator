"""Sugar cube, edge length 1, origin at center: pressed crystal grains, chipped soft edges, inner glow optional.
make(k, color='white', glow=0.0, grains=900, seed=1)"""
import random


def make(k, color="white", glow=0.0, grains=900, seed=1):
    rnd = random.Random(seed)
    root = k.empty(name="sugarcube")
    k.add("cube", k.pattern(color, "#DCE6F5", "noise", scale=14, amount=0.4, detail=6), size=0.475, parent=root)
    verts, faces = [], []
    for _ in range(grains):
        ax, sg = rnd.randrange(3), rnd.choice((-1, 1))
        c = [rnd.uniform(-0.45, 0.45) for _ in range(3)]
        c[ax] = sg * 0.468
        s = rnd.uniform(0.008, 0.02)
        b = len(verts)
        verts += [(c[0] + x * s, c[1] + y * s, c[2] + z * s) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        faces += [tuple(b + i for i in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    k.mesh(verts, faces, "white", parent=root, finish=False)
    if glow:
        for i in range(14):
            ax, c = i % 3, [rnd.uniform(-0.42, 0.42) for _ in range(3)]
            c[ax] = rnd.choice((-1, 1)) * 0.49
            k.add("cube", k.glow("yellow", glow), loc=c, size=0.018, parent=root, finish=False)
    return root
