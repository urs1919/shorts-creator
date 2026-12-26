"""Anglerfish facing -Y, body ~3.4 wide / tall, origin at the body center. Pivots: jaw (rot X, + = open), lure (stalk root, rot X/Y),
bulb (glowing tip, child of lure), tail (rot Z), fin_l/r (rot Y), pupil_l/r (loc x/z = look).
make(k, color='#4A2A63', belly='#7A4A86', light='#8CFFF0')"""
import math


def make(k, color="#4A2A63", belly="#7A4A86", light="#8CFFF0"):
    root = k.empty(name="anglerfish")
    skin = k.pattern(color, "#5F3A7C", "noise", scale=1.4, amount=0.4)
    k.add("sphere", skin, loc=(0, 0.75, 0.25), size=(1.65, 1.9, 1.5), parent=root)
    for x, y, z, s in ((-0.9, 0.1, 1.2, 0.16), (0.7, 0.5, 1.5, 0.13), (1.4, 0.4, 0.5, 0.18), (-1.45, 0.7, 0.4, 0.14), (-0.3, 0.9, 1.72, 0.12), (1.1, -0.1, 1.1, 0.1)):
        k.add("sphere", belly, loc=(x, y, z), size=s, parent=root, finish=False)
    # mouth cavity + upper lip + teeth
    k.add("sphere", "#2A0A22", loc=(0, -0.55, -0.12), size=(1.32, 0.75, 0.72), parent=root, finish=False)
    arc = lambda r, d, z, a: (r * math.cos(a), -0.35 - d * math.sin(a), z)
    k.tube([arc(1.42, 1.0, 0.28 + 0.12 * math.sin(math.pi * i / 16), math.pi * i / 16) for i in range(17)], [0.1] + [0.2] * 15 + [0.1], color, parent=root, sides=12)
    for i in range(9):
        a = math.pi * (i + 1) / 10
        h = (0.5, 0.3, 0.42)[i % 3]
        k.add("cone", "#FFF6DC", loc=arc(1.36, 0.98, 0.2 - h / 2 + 0.08 * math.sin(a), a), size=(0.085, 0.085, h / 2), rot=(180, 0, 0), parent=root, finish=False, vertices=10)
    j = k.empty(loc=(0, 0.25, -0.35), name="jaw", parent=root)
    arj = lambda r, d, z, a: (r * math.cos(a), -0.6 - d * math.sin(a), z)
    k.add("sphere", belly, loc=(0, -0.55, -0.42), size=(1.42, 1.1, 0.42), parent=j)
    k.add("sphere", "#C2456B", loc=(0, -0.75, -0.12), size=(0.75, 0.75, 0.16), parent=j, finish=False)
    k.tube([arj(1.45, 1.12, -0.1, math.pi * i / 16) for i in range(17)], [0.1] + [0.19] * 15 + [0.1], belly, parent=j, sides=12)
    for i in range(8):
        a = math.pi * (i + 1) / 9
        h = (0.55, 0.34, 0.46)[i % 3]
        k.add("cone", "#FFF6DC", loc=arj(1.38, 1.08, h / 2, a), size=(0.085, 0.085, h / 2), parent=j, finish=False, vertices=10)
    for s, x in (("l", -1), ("r", 1)):
        k.add("sphere", color, loc=(x * 0.72, -0.62, 0.98), size=0.42, parent=root)
        k.add("sphere", "#FFF3B8", loc=(x * 0.74, -0.76, 1.0), size=0.35, parent=root, finish=False)
        p = k.empty(loc=(x * 0.7, -1.08, 1.0), name=f"pupil_{s}", parent=root)
        k.add("sphere", "ink", size=(0.14, 0.05, 0.17), parent=p, finish=False)
        k.add("sphere", k.glow("white", 1.2), loc=(0.05, -0.045, 0.06), size=0.035, parent=p, finish=False)
        k.tube([(x * 0.35, -0.98, 1.2), (x * 0.72, -1.05, 1.42), (x * 1.1, -0.85, 1.48)], [0.05, 0.09, 0.05], "#2F1842", parent=root, smooth=3)
        f = k.empty(loc=(x * 1.5, 0.9, -0.1), name=f"fin_{s}", parent=root)
        for i in range(5):
            a = math.radians(-50 + 25 * i)
            k.add("sphere", belly, loc=(x * 0.42 * math.cos(a), 0.1, 0.42 * math.sin(a)), size=(0.48, 0.05, 0.13), rot=(0, -x * math.degrees(a), 0), parent=f, finish=False)
    t = k.empty(loc=(0, 2.5, 0.25), name="tail", parent=root)
    for i in range(5):
        a = math.radians(-52 + 26 * i)
        k.add("sphere", belly, loc=(0, 0.6 * math.cos(a), 0.75 * math.sin(a)), size=(0.06, 0.75, 0.2), rot=(math.degrees(a), 0, 0), parent=t, finish=False)
    l = k.empty(loc=(0, -0.45, 1.6), name="lure", parent=root)
    k.tube([(0, 0, 0), (0, -0.35, 0.95), (0, -1.25, 1.25), (0, -1.9, 0.75)], [0.1, 0.075, 0.055, 0.045], color, parent=l, smooth=6)
    b = k.empty(loc=(0, -1.95, 0.55), name="bulb", parent=l)
    k.add("sphere", k.glow(light, 7), size=0.2, parent=b, finish=False)
    k.add("sphere", k.glass(light, 0.22), size=0.3, parent=b, finish=False).visible_shadow = False
    return root
