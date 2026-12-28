"""King: the `hero` with red robe, fur collar, white beard and golden crown. ~2.3 tall, feet at origin, facing -Y.
All hero pivots work (`Actor(k, model="king")`), plus `crown` (parented to `head`, rest loc CROWN: let it hop or fly).
make(k, color='#C22A45', hair='#E9E4DC', gold='#F7B92E')"""
import math

CROWN = (0, 0.03, 0.74)


def make(k, color="#C22A45", hair="#E9E4DC", gold="#F7B92E"):
    root = k.model("hero", color=color, hair=hair, pants="#5B2A6E", shoes=gold)
    root.name = "king"
    head = k.part(root, "head")
    for i in range(11):                                             # fur collar
        a = 2 * math.pi * i / 11
        k.add("sphere", "white", loc=(0.25 * math.cos(a), 0.21 * math.sin(a), 1.06), size=0.095, parent=root, finish=False)
        k.add("sphere", "ink", loc=(0.33 * math.cos(a), 0.29 * math.sin(a), 1.07), size=(0.018, 0.018, 0.03), parent=root, finish=False)
    k.add("sphere", gold, loc=(0, -0.27, 0.94), size=(0.075, 0.03, 0.075), parent=root)
    k.add("sphere", "teal", loc=(0, -0.295, 0.94), size=(0.04, 0.02, 0.04), parent=root, finish=False)
    k.add("torus", gold, loc=(0, 0, 0.64), size=(0.31, 0.25, 0.3), parent=root, finish=False, major_radius=1, minor_radius=0.12)
    for x, z, s in ((-0.27, 0.13, 0.11), (-0.18, 0.02, 0.13), (0, -0.05, 0.16), (0.18, 0.02, 0.13), (0.27, 0.13, 0.11), (-0.1, -0.13, 0.1), (0.1, -0.13, 0.1), (0, -0.2, 0.09)):
        k.add("sphere", hair, loc=(x, -0.24 + 0.5 * abs(x) * abs(x), z), size=(s, 0.1, s * 1.05), parent=head)
    for s in (-1, 1):                                               # moustache
        k.add("sphere", hair, loc=(s * 0.09, -0.36, 0.225), size=(0.1, 0.05, 0.036), rot=(0, s * 16, 0), parent=head)
    c = k.empty(loc=CROWN, name="crown", parent=head)
    n, v, f = 40, [], []
    for i in range(n):
        a, z = 2 * math.pi * i / n, 0.17 + 0.15 * abs(((i / n * 8) % 1) - 0.5) * 2
        for r, zz in ((0.3, 0), (0.34, z), (0.31, z), (0.27, 0)):
            v.append((r * math.cos(a), r * math.sin(a), zz))
    for i in range(n):
        j = (i + 1) % n
        f += [(4 * i + q, 4 * j + q, 4 * j + (q + 1) % 4, 4 * i + (q + 1) % 4) for q in range(4)]
    k.mesh(v, f, gold, parent=c)
    k.add("torus", "#FFD766", size=(0.31, 0.31, 0.3), parent=c, finish=False, major_radius=1, minor_radius=0.1)
    for i in range(8):
        a = 2 * math.pi * i / 8
        k.add("sphere", gold, loc=(0.345 * math.cos(a), 0.345 * math.sin(a), 0.34), size=0.036, parent=c, finish=False)
        k.add("sphere", ("red", "teal")[i % 2], loc=(0.325 * math.cos(a + 0.39), 0.325 * math.sin(a + 0.39), 0.1), size=0.034, parent=c, finish=False)
    return root
