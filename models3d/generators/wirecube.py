"""Wireframe box (12 edge bars + corner balls) to show a volume. Origin at center bottom.
make(k, w=1, d=None, h=None, thick=0.03, color='white')"""


def make(k, w=1.0, d=None, h=None, thick=0.03, color="white"):
    d = w if d is None else d
    h = w if h is None else h
    root = k.empty(name="wirecube")
    hw, hd = w / 2, d / 2
    for y in (-hd, hd):
        for z in (0, h):
            k.add("cube", color, loc=(0, y, z), size=(hw, thick, thick), parent=root, finish=False)
    for x in (-hw, hw):
        for z in (0, h):
            k.add("cube", color, loc=(x, 0, z), size=(thick, hd, thick), parent=root, finish=False)
        for y in (-hd, hd):
            k.add("cube", color, loc=(x, y, h / 2), size=(thick, thick, h / 2), parent=root, finish=False)
            for z in (0, h):
                k.add("sphere", color, loc=(x, y, z), size=thick * 1.8, parent=root, finish=False)
    return root
