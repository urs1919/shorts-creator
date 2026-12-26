"""Cross-section block of ground (diorama): grass on top, soil layers, embedded stones visible on the cut face (-Y).
Origin = center of the top surface (ground level z=0). make(k, w=10, d=3, depth=4, seed=0, tufts=True)
Layers (top->bottom): green grass, brown topsoil, orange clay, grey rock. Put small models on top (z=0)."""
import random


def make(k, w=10.0, d=3.0, depth=4.0, seed=0, tufts=True, color="green"):
    rnd = random.Random(seed)
    root = k.empty(name="soilcut")
    layers = [(color, "yellow", 0.06), ("brown", "orange", 0.30), ("orange", "brown", 0.30), ("grey", "ink", 0.34)]
    z = 0.0
    for i, (c1, c2, frac) in enumerate(layers):
        hh = depth * frac
        k.add("cube", k.pattern(c1, c2, kind="noise", scale=2.5, amount=0.18, seed=seed + i),
              loc=(0, 0, z - hh / 2), size=(w / 2, d / 2, hh / 2), parent=root)
        z -= hh
    # stones and pebbles half-sticking out of the cut face
    for i in range(int(w * 1.6)):
        zz = -rnd.uniform(0.1, 0.98) * depth
        col = "grey" if zz > -depth * 0.66 else "paper"
        r = rnd.uniform(0.07, 0.22) * (1.6 if zz < -depth * 0.66 else 1.0)
        k.add("ico", col, loc=(rnd.uniform(-w / 2 + 0.3, w / 2 - 0.3), -d / 2, zz), size=(r * 1.3, r, r),
              rot=(0, rnd.uniform(0, 90), 0), parent=root)
    # roots hanging into the topsoil
    for i in range(int(w * 0.8)):
        x = rnd.uniform(-w / 2 + 0.3, w / 2 - 0.3)
        L = rnd.uniform(0.25, 0.7)
        k.add("cylinder", "ink", loc=(x, -d / 2 - 0.01, -L / 2), size=(0.025, 0.025, L / 2), rot=(0, rnd.uniform(-20, 20), 0),
              parent=root, finish=False)
    if tufts:
        for i in range(int(w * d * 1.2)):
            x, y = rnd.uniform(-w / 2 + 0.2, w / 2 - 0.2), rnd.uniform(-d / 2 + 0.2, d / 2 - 0.2)
            k.add("cone", rnd.choice([color, "yellow"]), loc=(x, y, 0.1), size=(0.07, 0.07, 0.14),
                  rot=(rnd.uniform(-15, 15), rnd.uniform(-15, 15), 0), parent=root, finish=False)
    return root
