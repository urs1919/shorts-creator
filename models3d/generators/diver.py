"""Diver = the hero character with a glass bubble helmet, brass collar, air tank and helmet lamp, facing -Y, ~2.3 tall, origin at feet.
All hero pivots work, plus: helmet (child of head), lamp (on the helmet, shines along local -Y), beam (visible light cone, scale 1 = on).
make(k, color='yellow', brass='#D99A3A', tank='red')"""
import math


def make(k, color="yellow", brass="#D99A3A", tank="red"):
    r = k.model("hero", color=color)
    r.name = "diver"
    head = k.part(r, "head")
    k.add("torus", brass, loc=(0, 0.02, 1.12), size=(0.36, 0.33, 0.36), parent=r, finish=False, major_radius=1, minor_radius=0.17)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        k.add("sphere", "#8A5A22", loc=(0.4 * math.cos(a), 0.02 + 0.37 * math.sin(a), 1.14), size=0.035, parent=r, finish=False)
    for x in (-0.13, 0.13):
        k.add("sphere", tank, loc=(x, 0.33, 0.82), size=(0.13, 0.13, 0.36), parent=r)
        k.add("cylinder", brass, loc=(x, 0.33, 1.18), size=(0.05, 0.05, 0.05), parent=r, finish=False)
    k.add("torus", "white", loc=(0, 0.33, 0.86), size=(0.28, 0.15, 0.2), parent=r, finish=False, major_radius=1, minor_radius=0.09)
    k.tube([(0.13, 0.33, 1.22), (0.42, 0.3, 1.32), (0.4, 0.12, 1.16)], 0.035, "ink", parent=r, smooth=4)
    h = k.empty(loc=(0, 0.02, 0.44), name="helmet", parent=head)
    g = k.add("sphere", k.glass("sky", 0.09), size=0.6, parent=h, finish=False)
    g.visible_shadow = False
    k.add("torus", brass, loc=(0, 0.1, 0), size=0.59, rot=(90, 0, 0), parent=h, finish=False, major_radius=1, minor_radius=0.055)
    for a0, a1 in ((118, 158), (104, 111)):
        pts = [(0.5 * math.cos(math.radians(a)), -0.36, 0.5 * math.sin(math.radians(a))) for a in (a0 + (a1 - a0) * i / 7 for i in range(8))]
        k.tube(pts, [0.003] + [0.013] * 6 + [0.003], k.glow("white", 1.3), parent=h)
    l = k.empty(loc=(0, -0.02, 0.66), name="lamp", parent=h)
    k.add("cylinder", brass, loc=(0, 0.02, 0), size=(0.13, 0.13, 0.13), rot=(90, 0, 0), parent=l)
    k.add("sphere", k.glow("#FFF2C0", 6), loc=(0, -0.12, 0), size=(0.105, 0.05, 0.105), parent=l, finish=False)
    return r
