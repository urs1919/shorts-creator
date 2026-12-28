"""Descent module of a 1990s Jupiter probe (no markings), ~2 wide, origin at the body center, instruments face -Y.
Pivots: lamp (glowing signal lamp on top, scale 1e-4 = off), dish (top antenna). Hang it on a `parachute` (harness at z=1.25).
make(k, color='#E9B44C', shell='white')"""
import math


def make(k, color="#E9B44C", shell="white"):
    r = k.empty(name="galileoprobe")
    k.add("sphere", k.pattern(color, "#C98F28", "noise", scale=3.5, amount=0.45), size=(0.95, 0.95, 0.82), parent=r)
    k.add("torus", shell, loc=(0, 0, 0.05), size=0.97, parent=r, finish=False, major_radius=1, minor_radius=0.1)
    k.add("torus", "grey", loc=(0, 0, -0.42), size=0.8, parent=r, finish=False, major_radius=1, minor_radius=0.05)
    k.add("cylinder", shell, loc=(0, 0, 0.72), size=(0.62, 0.62, 0.1), parent=r)
    d = k.empty(loc=(0, 0, 0.84), name="dish", parent=r)
    k.add("cylinder", "grey", size=(0.4, 0.4, 0.05), parent=d)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        k.tube([(0.75 * math.cos(a), 0.75 * math.sin(a), 0.5), (0, 0, 1.25)], 0.022, "ink", parent=r)
    for i in range(12):                                              # bolts on the ring
        a = 2 * math.pi * i / 12
        k.add("sphere", "grey", loc=(1.07 * math.cos(a), 1.07 * math.sin(a), 0.05), size=0.035, parent=r, finish=False)
    for x, z, s in ((-0.42, 0.33, 0.13), (0.4, 0.33, 0.1), (0.0, -0.18, 0.17)):    # instrument ports
        y = -0.95 * math.sqrt(max(0, 1 - (x / 0.95) ** 2 - (z / 0.82) ** 2))
        k.add("cylinder", shell, loc=(x, y, z), size=(s, s, 0.06), rot=(90, 0, 0), parent=r)
        k.add("sphere", "#1D3B6B", loc=(x, y - 0.05, z), size=(s * 0.72, 0.05, s * 0.72), parent=r, finish=False)
        k.add("sphere", k.glow("white", 1.5), loc=(x - s * 0.25, y - 0.1, z + s * 0.25), size=s * 0.14, parent=r, finish=False)
    k.tube([(0.9, -0.3, -0.1), (1.35, -0.45, -0.2)], 0.035, "grey", parent=r)
    k.add("sphere", "orange", loc=(1.38, -0.46, -0.2), size=0.075, parent=r, finish=False)
    k.add("cylinder", "ink", loc=(0, -0.45, 0.86), size=(0.1, 0.1, 0.06), parent=r)
    l = k.empty(loc=(0, -0.45, 0.98), name="lamp", parent=r)
    k.add("sphere", k.glow("#FF4A3A", 6), size=0.13, parent=l, finish=False)
    return r
