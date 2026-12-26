"""Small reef fish facing -Y, ~1.2 long, origin at center. Pivot: tail (rot Z). Schools: k.join + k.clone.
make(k, color='yellow', stripe='purple', fin='orange')"""


def make(k, color="yellow", stripe="purple", fin="orange"):
    r = k.empty(name="fish")
    kw = dict(finish=False, segments=20, ring_count=12)
    k.add("sphere", color, size=(0.17, 0.46, 0.31), parent=r, **kw)
    for y, s in ((-0.2, 0.272), (0.12, 0.3)):
        k.add("torus", stripe, loc=(0, y, 0), rot=(90, 0, 0), size=(0.155 * s / 0.3, s, 0.35), parent=r, finish=False, major_radius=1, minor_radius=0.12)
    t = k.empty(loc=(0, 0.42, 0), name="tail", parent=r)
    for z in (-1, 1):
        k.add("sphere", fin, loc=(0, 0.17, z * 0.13), size=(0.03, 0.24, 0.1), rot=(z * 38, 0, 0), parent=t, **kw)
    k.add("sphere", fin, loc=(0, 0.08, 0.31), size=(0.03, 0.26, 0.12), rot=(-10, 0, 0), parent=r, **kw)
    for x in (-1, 1):
        k.add("sphere", fin, loc=(x * 0.2, 0.0, -0.06), size=(0.12, 0.1, 0.03), rot=(0, x * 35, 0), parent=r, **kw)
        k.add("sphere", "white", loc=(x * 0.115, -0.31, 0.08), size=0.075, parent=r, **kw)
        k.add("sphere", "ink", loc=(x * 0.155, -0.345, 0.085), size=0.045, parent=r, **kw)
    return r
