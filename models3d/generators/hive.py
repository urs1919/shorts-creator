"""Japanese box hive (stacked wooden boxes, roof), hollow, entrance in the bottom box facing -Y. Origin: entrance floor, front wall (y=0).
11 wide, 9 deep (y 0..9), ~12 tall; bees are ~1 long. Entrance 6 x 4. Honeycomb wall inside at y=8. Landing board to y=-7.
make(k, color='#C98A4B', roof='#7A4A2B', board=True)"""
import math


def make(k, color="#C98A4B", roof="#7A4A2B", board=True):
    root = k.empty(name="hive")
    wood = k.pattern(color, "#B97A3D", "stripes", scale=0.5, amount=0.45, stripes_axis="Z")
    dark = "#4A2A18"

    def box(c, loc, size, **kw):
        return k.add("cube", c, loc=loc, size=size, parent=root, **kw)
    # bottom box: front wall around the entrance
    for x in (-4.25, 4.25):
        box(wood, (x, 0.25, 2.5), (1.25, 0.25, 2.5))
    box(wood, (0, 0.25, 4.5), (3.05, 0.25, 0.5))
    for x in (-5.25, 5.25):
        box(wood, (x, 4.5, 2.5), (0.25, 4.25, 2.5))
    for x, z, sx, sz in ((-3.1, 2.05, 0.14, 2.05), (3.1, 2.05, 0.14, 2.05), (0, 4.1, 3.24, 0.14)):       # entrance frame
        box("#E7B36B", (x, -0.06, z), (sx, 0.14, sz))
    box(dark, (0, 8.8, 2.5), (5.4, 0.2, 2.5))
    box(dark, (0, 4.5, -0.25), (5.5, 4.5, 0.25))
    box(dark, (0, 4.5, 5.1), (5.3, 4.3, 0.12))
    # upper box, roof
    box(wood, (0, 4.5, 7.6), (5.5, 4.5, 2.4))
    for z in (5.1, 10.0):
        box("#A96C3A", (0, 4.5, z), (5.65, 4.65, 0.14))
    for x in (-5.0, 5.0):
        box("#A96C3A", (x, -0.05, 7.6), (0.22, 0.12, 2.3))
    box("#A96C3A", (0, -0.12, 7.6), (1.5, 0.14, 0.22))
    for i in range(4):
        box(roof, (0, 4.2 + (i - 1.5) * 2.9, 10.75 - abs(i - 1.5) * 0.3), (6.5, 1.55, 0.18), rot=((i - 1.5) * -6, 0, 0))
    for x in (-3, 3):
        k.add("sphere", "#9AA3A8", loc=(x, 2.5, 11.3), size=(1.1, 0.9, 0.5), parent=root, finish=False)
    # honeycomb at the back
    for r in range(6):
        for c in range(11):
            x, z = (c - 5) * 0.92 + (0.46 if r % 2 else 0), 0.45 + r * 0.8
            if abs(x) < 5:
                k.add("cylinder", "#F6B93B", loc=(x, 8.3, z), size=(0.5, 0.5, 0.2), rot=(90, 0, 0), parent=root, finish=False, vertices=6)
                k.add("cylinder", "#A85B14", loc=(x, 8.08, z), size=(0.36, 0.36, 0.02), rot=(90, 0, 0), parent=root, finish=False, vertices=6)
    if board:
        for i in range(5):
            box("#DDA45F" if i % 2 else "#D3984F", (-4 + i * 2, -3.5, -0.18), (0.97, 3.5, 0.18))
        for x in (-3.5, 3.5):
            box("#8E5830", (x, -3, -0.6), (0.3, 3, 0.25))
    return root
