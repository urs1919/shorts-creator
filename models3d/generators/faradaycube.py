"""Faraday's walk-in cube (1836): wooden frame, copper wire net, tin-foil bands, on glass feet. ~4.1 edge, open view from -Y.
Origin: floor center; inside floor at z = FLOOR. make(k, a=4.1, n=7, wood, wire)"""
FLOOR = 0.52


def make(k, a=4.1, n=7, wood="#8A5A36", wire="#E08A4A"):
    root = k.empty(name="faradaycube")
    h, z0, z1 = a / 2, FLOOR, FLOOR + a
    for x in (-h, h):
        for y in (-h, h):
            k.add("cylinder", k.glass("#9FE3D0", 0.55), loc=(x * 0.92, y * 0.92, z0 / 2 - 0.05), size=(0.13, 0.13, z0 / 2 - 0.05), parent=root, finish=False)
            k.add("cube", wood, loc=(x, y, (z0 + z1) / 2), size=(0.075, 0.075, h), parent=root)
    for z in (z0, z1):
        for s in (-h, h):
            k.add("cube", wood, loc=(0, s, z), size=(h + 0.075, 0.075, 0.075), parent=root)
            k.add("cube", wood, loc=(s, 0, z), size=(0.075, h, 0.075), parent=root)
    k.add("cube", "#A8764A", loc=(0, 0, z0), size=(h, h, 0.04), parent=root)
    for i in range(1, n):
        q = -h + a * i / n
        w = 0.016
        for s in (-1, 1):                                            # front/back, sides, top
            k.tube([(q, s * h, z0), (q, s * h, z1)], w, wire, parent=root, sides=6)
            k.tube([(-h, s * h, z0 + h + q), (h, s * h, z0 + h + q)], w, wire, parent=root, sides=6)
            k.tube([(s * h, q, z0), (s * h, q, z1)], w, wire, parent=root, sides=6)
            k.tube([(s * h, -h, z0 + h + q), (s * h, h, z0 + h + q)], w, wire, parent=root, sides=6)
        k.tube([(q, -h, z1), (q, h, z1)], w, wire, parent=root, sides=6)
        k.tube([(-h, q, z1), (h, q, z1)], w, wire, parent=root, sides=6)
    for i in (1, 3, 5):                                              # foil bands on the back wall and roof
        q = -h + a * (i + 0.5) / n
        k.add("cube", "#D5DCE8", loc=(q, h + 0.02, (z0 + z1) / 2), size=(0.13, 0.012, h), parent=root, finish=False)
        k.add("cube", "#D5DCE8", loc=(q, 0, z1 + 0.03), size=(0.13, h, 0.012), parent=root, finish=False)
    return root
