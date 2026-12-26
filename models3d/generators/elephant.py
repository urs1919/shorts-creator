"""Cute cartoon elephant, ~1.6 tall, ~2.4 long. Origin at feet center, faces -Y (like person).
Pivots (k.part(root, name)): head (tilt), trunk_pivot (rotate around X to raise the trunk), ear_l/ear_r (flap around Z),
tail_pivot, legs leg_fl/leg_fr/leg_bl/leg_br at hip height z=0.62 (l = -X side; lift: move up + rotate X).
make(k, color='grey', ear='pink', tusk='white')"""


def make(k, color="grey", ear="pink", tusk="white"):
    root = k.empty(name="elephant")
    body = color   # patterns posterize into blotches in toon: keep the skin clean
    k.add("sphere", body, loc=(0, 0.15, 0.95), size=(0.62, 0.95, 0.58), parent=root)
    for x in (-0.36, 0.36):
        for y in (-0.45, 0.72):
            leg = k.empty(loc=(x, y, 0.62), name=f"leg_{'f' if y < 0 else 'b'}{'l' if x < 0 else 'r'}", parent=root)
            k.add("cylinder", color, loc=(0, 0, -0.30), size=(0.19, 0.19, 0.34), parent=leg)
            k.add("cylinder", "paper", loc=(0, -0.02, -0.59), size=(0.2, 0.2, 0.035), parent=leg)
            for dx in (-0.09, 0, 0.09):      # toenails
                k.add("sphere", "white", loc=(dx, -0.19, -0.56), size=0.045, parent=leg, finish=False)
    head = k.empty(loc=(0, -0.85, 1.25), name="head", parent=root)
    k.add("sphere", color, loc=(0, 0, 0), size=(0.48, 0.44, 0.46), parent=head)
    for side, x in (("l", -0.42), ("r", 0.42)):
        piv = k.empty(loc=(x, 0.12, 0.05), name=f"ear_{side}", parent=head)
        s = 1 if x > 0 else -1
        k.add("sphere", color, loc=(s * 0.28, 0.02, -0.02), size=(0.34, 0.06, 0.42), rot=(0, 0, s * -18), parent=piv)
        k.add("sphere", ear, loc=(s * 0.27, -0.03, -0.02), size=(0.25, 0.03, 0.32), rot=(0, 0, s * -18),
              parent=piv, finish=False)
        k.add("sphere", "white", loc=(s * 0.2, -0.38, 0.12), size=(0.09, 0.05, 0.11), parent=head, finish=False)
        k.add("sphere", "ink", loc=(s * 0.19, -0.425, 0.11), size=0.05, parent=head, finish=False)
        k.add("cone", tusk, loc=(s * 0.17, -0.42, -0.28), size=(0.05, 0.05, 0.16), rot=(-120, 0, 0), parent=head)
    tp = k.empty(loc=(0, -0.38, -0.05), name="trunk_pivot", parent=head)
    pts = [(0, -0.05, 0.0, 0.17), (0, -0.12, -0.2, 0.15), (0, -0.16, -0.4, 0.13), (0, -0.16, -0.6, 0.11),
           (0, -0.12, -0.78, 0.1), (0, -0.2, -0.9, 0.09)]
    for x, y, z, r in pts:
        k.add("sphere", color, loc=(x, y, z), size=r, parent=tp)
    tl = k.empty(loc=(0, 1.08, 1.0), name="tail_pivot", parent=root)
    k.add("cylinder", color, loc=(0, 0.08, -0.22), size=(0.03, 0.03, 0.24), rot=(-20, 0, 0), parent=tl)
    k.add("sphere", "ink", loc=(0, 0.16, -0.46), size=(0.06, 0.06, 0.09), parent=tl)
    return root
