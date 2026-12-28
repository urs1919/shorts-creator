"""Royal throne facing -Y, origin at floor center, seat top at z=0.66 (seated `king`: root z = +0.12, legs rot X -88).
make(k, color='#B3203A', gold='#F2B632', wood='#6B3A2A')"""


def make(k, color="#B3203A", gold="#F2B632", wood="#6B3A2A"):
    r = k.empty(name="throne")
    k.add("cube", wood, loc=(0, 0.1, 0.3), size=(0.52, 0.42, 0.28), parent=r)
    k.add("sphere", color, loc=(0, 0.05, 0.58), size=(0.46, 0.42, 0.1), parent=r)
    k.add("cube", wood, loc=(0, 0.48, 1.35), size=(0.56, 0.09, 1.3), parent=r)
    k.add("cylinder", wood, loc=(0, 0.48, 2.65), size=(0.56, 0.56, 0.09), rot=(90, 0, 0), parent=r)
    k.add("cube", color, loc=(0, 0.4, 1.5), size=(0.42, 0.05, 1.0), parent=r)
    k.add("cylinder", color, loc=(0, 0.4, 2.5), size=(0.42, 0.42, 0.05), rot=(90, 0, 0), parent=r)
    for x in (-0.22, 0, 0.22):
        for z in (1.5, 1.9, 2.3):
            k.add("sphere", gold, loc=(x, 0.35, z), size=0.032, parent=r, finish=False)
    k.add("torus", gold, loc=(0, 0.4, 2.65), size=0.54, rot=(90, 0, 0), parent=r, finish=False, major_radius=1, minor_radius=0.09)
    k.add("sphere", gold, loc=(0, 0.45, 3.3), size=0.13, parent=r)
    k.add("sphere", "teal", loc=(0, 0.36, 2.98), size=(0.1, 0.05, 0.1), parent=r)
    for s in (-1, 1):
        k.tube([(s * 0.57, 0.46, 0), (s * 0.57, 0.46, 2.6)], 0.075, gold, parent=r, sides=14)
        k.add("sphere", gold, loc=(s * 0.57, 0.46, 2.7), size=0.13, parent=r)
        k.tube([(s * 0.55, 0.4, 0.98), (s * 0.57, -0.1, 0.98), (s * 0.57, -0.36, 0.95)], [0.06, 0.07, 0.09], gold, parent=r, sides=14, smooth=3)
        k.tube([(s * 0.57, -0.3, 0), (s * 0.57, -0.3, 0.95)], 0.06, gold, parent=r, sides=14)
        k.add("sphere", gold, loc=(s * 0.57, -0.38, 0.98), size=0.115, parent=r)
    return k.join(r)
