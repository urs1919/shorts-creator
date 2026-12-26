"""Cute honeybee facing -Y, ~1.1 long, ~0.75 tall. Origin at feet. Static when joined (k.join -> k.clone for swarms).
Pivots: head, wing_l/r (rot Y = flap), pupil_l/r, lid_l/r (scale 1 = closed), smile/gasp (swap by scale), abdomen.
make(k, color='#F6AE2D', stripe='#4A2C1D', wings=20, lite=False)   wings = resting lift angle; lite = low-poly for crowds"""


def make(k, color="#F6AE2D", stripe="#4A2C1D", wings=20, lite=False):
    root = k.empty(name="bee")
    q = dict(segments=14, ring_count=8) if lite else dict(segments=28, ring_count=16)
    qs = dict(segments=8, ring_count=6) if lite else dict(segments=16, ring_count=10)

    def ball(c, loc, size, parent=root, rot=(0, 0, 0), kw=q):
        return k.add("sphere", c, loc=loc, size=size, rot=rot, parent=parent, finish=False, **kw)
    # fluffy thorax
    ball("#C97B22", (0, 0, 0.42), (0.21, 0.22, 0.2))
    for x, y, z, r in ((0, -0.13, 0.5, 0.13), (-0.12, -0.05, 0.52, 0.12), (0.12, -0.05, 0.52, 0.12), (0, 0.06, 0.55, 0.12),
                       (-0.14, 0.06, 0.42, 0.11), (0.14, 0.06, 0.42, 0.11), (0, -0.16, 0.38, 0.12)):
        ball("#FFD27A", (x, y, z), r, kw=qs)
    ab = k.empty(loc=(0, 0.16, 0.42), name="abdomen", parent=root)
    for i, (y, r) in enumerate(((0.06, 0.17), (0.16, 0.215), (0.27, 0.225), (0.38, 0.195), (0.48, 0.14), (0.55, 0.08))):
        ball(color if i % 2 == 0 else stripe, (0, y, -0.03 - 0.1 * y), (r, 0.085, r * 0.95), ab)
    h = k.empty(loc=(0, -0.2, 0.45), name="head", parent=root)
    ball(color, (0, -0.1, 0.02), (0.18, 0.15, 0.17), h)
    ball("#FFD27A", (0, -0.09, 0.15), (0.11, 0.09, 0.06), h, kw=qs)
    for s, x in (("l", -1), ("r", 1)):
        ball("white", (x * 0.095, -0.2, 0.06), (0.078, 0.05, 0.095), h)
        p = k.empty(loc=(x * 0.088, -0.242, 0.055), name=f"pupil_{s}", parent=h)
        ball("ink", (0, 0, 0), (0.045, 0.018, 0.06), p, kw=qs)
        if not lite:
            ball("white", (0.015, -0.016, 0.025), 0.014, p, kw=qs)
        ld = k.empty(loc=(x * 0.095, -0.2, 0.06), name=f"lid_{s}", parent=h)
        if not lite:
            ball(color, (0, 0, 0), (0.088, 0.068, 0.105), ld)
        ld.scale = (1e-4,) * 3
        k.tube([(x * 0.05, -0.12, 0.17), (x * 0.09, -0.2, 0.29), (x * 0.14, -0.3, 0.3)], [0.014, 0.012, 0.01], stripe, parent=h, sides=6)
        ball(stripe, (x * 0.14, -0.3, 0.3), 0.024, h, kw=qs)
        w = k.empty(loc=(x * 0.09, 0.02, 0.58), name=f"wing_{s}", parent=root)
        w.rotation_euler = (0, -x * wings * 0.01745, 0)
        g = k.glass("#E8F6FF", 0.5)
        ball(g, (x * 0.3, 0.12, 0), (0.3, 0.13, 0.008), w, rot=(0, 0, x * 25), kw=qs)
        ball(g, (x * 0.2, 0.24, -0.01), (0.19, 0.09, 0.008), w, rot=(0, 0, x * 48), kw=qs)
        for y, dy in ((-0.12, -0.12), (0.02, 0.0), (0.14, 0.14)):
            k.tube([(x * 0.12, y, 0.33), (x * 0.26, y + dy * 0.6, 0.3), (x * 0.3, y + dy, 0.0)], [0.026, 0.022, 0.018], stripe, parent=root, sides=6)
    if not lite:
        sm = k.empty(loc=(0, -0.235, -0.055), name="smile", parent=h)
        k.tube([(-0.05, 0.012, 0.015), (0, 0, -0.012), (0.05, 0.012, 0.015)], 0.01, "ink", parent=sm, smooth=3)
        gp = k.empty(loc=(0, -0.24, -0.065), name="gasp", parent=h)
        ball("#5B1A22", (0, 0, 0), (0.035, 0.016, 0.045), gp, kw=qs)
        gp.scale = (1e-4,) * 3
    return root
