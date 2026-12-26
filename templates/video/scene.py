"""NNN title: sets & scale notes here (e.g. A = desk, 1 unit = 10 cm, at origin)."""
A = (0, 0, 0)


def v(o, x=0, y=0, z=0):
    return (o[0] + x, o[1] + y, o[2] + z)


def build(k):
    T = k.t
    s1, _ = k.seg("surprise")
    p0, _ = k.seg("payoff")
    l0, _ = k.seg("loop")

    k.stage(A, "cyc", "blue", size=2)

    # hook: frame 0 already moving + 3D headline slam
    hero = k.model("globe", loc=v(A, 0, 0, 1.5), radius=1.2)
    k.spin(hero, 0, k.duration, turns=0.3)
    k.title("HOOK?", 0.0, t1=s1, sfx=None)   # screen-space title: always fully in frame, hidden at s1

    # shots: one per sentence at least; last shot = first shot framing (loop)
    first = dict(pos=v(A, 1.5, -8, 1.0), look_at=v(A, 0, 0, 2.0), lens=28, drift=(0, 1.5, 0.5))
    k.shot(0.0, **first)
    k.shot(s1, pos=v(A, -3, -6, 3), look_at=v(A, 0, 0, 1.5), lens=40, drift=(1.5, 0.5, -0.5))
    k.shot(p0, cut="whip", pos=v(A, 3, -7, 0.5), look_at=v(A, 0, 0, 2), lens=24, drift=(-1, 1, 1))
    k.shot(l0, **first)
