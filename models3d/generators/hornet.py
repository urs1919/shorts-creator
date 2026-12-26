"""Giant hornet (villain), facing -Y, ~3 long, ~3.8 wingspan. Origin at body center (hovering); feet at z=-0.95.
Pivots: head, wing_l/r (rot Y = flap), jaw_l/r (rot Z = open), pupil_l/r, lid_l/r (scale 1 = closed), brow_l/r, abdomen, legs.
make(k, color='#F28C1E', dark='#3B211A', lite=False)"""


def make(k, color="#F28C1E", dark="#3B211A", lite=False):
    root = k.empty(name="hornet")
    q = dict(segments=16, ring_count=10) if lite else dict(segments=40, ring_count=20)
    qs = dict(segments=10, ring_count=6) if lite else dict(segments=20, ring_count=12)

    def ball(c, loc, size, parent=root, rot=(0, 0, 0), kw=q):
        return k.add("sphere", c, loc=loc, size=size, rot=rot, parent=parent, finish=False, **kw)
    ball(dark, (0, 0, 0), (0.5, 0.6, 0.48))
    ball("#5A3323", (0, -0.08, 0.2), (0.38, 0.42, 0.33))
    for x in (-0.2, 0.2):
        ball(color, (x, 0.36, 0.3), (0.13, 0.12, 0.08), kw=qs)
    ball(dark, (0, 0.62, -0.03), (0.13, 0.2, 0.13), kw=qs)
    ab = k.empty(loc=(0, 0.72, -0.04), name="abdomen", parent=root)
    for i, (y, r) in enumerate(((0.1, 0.3), (0.28, 0.44), (0.48, 0.5), (0.69, 0.5), (0.9, 0.44), (1.09, 0.34), (1.25, 0.22))):
        ball(color if i % 2 == 0 else dark, (0, y, -0.16 * y), (r, 0.16, r * 0.92), ab)
    k.add("cone", "ink", loc=(0, 1.5, -0.27), size=1, rot=(-100, 0, 0), parent=ab, finish=False, radius1=0.055, radius2=0.004, depth=0.32, vertices=12)
    h = k.empty(loc=(0, -0.55, 0.12), name="head", parent=root)
    ball(color, (0, -0.25, 0.02), (0.56, 0.36, 0.52), h)
    ball("#FFB648", (0, -0.47, -0.2), (0.3, 0.16, 0.2), h)
    for s, x in (("l", -1), ("r", 1)):
        ball("#2A1512", (x * 0.36, -0.36, 0.13), (0.2, 0.2, 0.3), h, rot=(0, x * 16, 0))
        ball("#FFF3D6", (x * 0.31, -0.5, 0.12), (0.15, 0.08, 0.17), h, rot=(0, x * 16, 0))
        p = k.empty(loc=(x * 0.27, -0.58, 0.1), name=f"pupil_{s}", parent=h)
        ball("#C4161C", (0, 0, 0), (0.068, 0.025, 0.08), p, kw=qs)
        ball("ink", (0, -0.018, 0), (0.034, 0.016, 0.055), p, kw=qs)
        ld = k.empty(loc=(x * 0.31, -0.5, 0.12), name=f"lid_{s}", parent=h)
        ball(color, (0, 0, 0), (0.17, 0.12, 0.19), ld)
        ld.scale = (1e-4,) * 3
        b = k.empty(loc=(x * 0.29, -0.58, 0.33), name=f"brow_{s}", parent=h)
        k.tube([(-x * 0.2, -0.02, -0.09), (0, -0.03, 0.0), (x * 0.18, 0.04, 0.06)], [0.05, 0.055, 0.03], dark, parent=b, sides=10)
        k.tube([(x * 0.12, -0.45, 0.42), (x * 0.3, -0.75, 0.75), (x * 0.62, -1.0, 0.72)], [0.045, 0.04, 0.03], dark, parent=h, sides=8, smooth=3)
        j = k.empty(loc=(x * 0.2, -0.52, -0.33), name=f"jaw_{s}", parent=h)
        k.tube([(0, 0, 0), (x * 0.05, -0.14, -0.05), (-x * 0.08, -0.27, -0.09), (-x * 0.19, -0.3, -0.1)], [0.1, 0.085, 0.05, 0.012], "#7A2E16", parent=j, sides=10, smooth=3)
        w = k.empty(loc=(x * 0.26, -0.02, 0.4), name=f"wing_{s}", parent=root)
        w.rotation_euler = (0, -x * 0.3, 0)
        g = k.glass("#FFD9A0", 0.5)
        ball(g, (x * 0.88, 0.25, 0), (0.9, 0.27, 0.012), w, rot=(0, 0, x * 18), kw=qs)
        ball(g, (x * 0.6, 0.5, -0.02), (0.58, 0.2, 0.012), w, rot=(0, 0, x * 36), kw=qs)
        k.tube([(0, 0, 0.01), (x * 0.9, 0.18, 0.015), (x * 1.68, 0.45, 0.01)], [0.03, 0.02, 0.008], "#8A4A1C", parent=w, sides=6)
    lg = k.empty(name="legs", parent=root)
    for x in (-1, 1):
        for y, dy in ((-0.3, -0.45), (0.02, 0.0), (0.3, 0.5)):
            k.tube([(x * 0.3, y, -0.25), (x * 0.72, y + dy * 0.5, -0.2), (x * 0.85, y + dy, -0.8), (x * 0.95, y + dy * 1.2, -0.95)],
                   [0.085, 0.07, 0.05, 0.03], color if y else dark, parent=lg, sides=8)
    return root
