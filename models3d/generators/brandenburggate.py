"""Brandenburg Gate (stylized), origin at ground center, front -Y, 10 wide, ~5.2 tall with the quadriga. ONE mesh.
make(k, color='#E8CFA2', shade='#C9A874', green='#4FA58B')"""


def make(k, color="#E8CFA2", shade="#C9A874", green="#4FA58B"):
    r = k.empty(name="brandenburggate")
    k.add("cube", shade, loc=(0, 0, 0.06), size=(4.3, 1.0, 0.06), parent=r)
    for i in range(6):
        x = (i - 2.5) * 1.42
        k.add("cube", shade, loc=(x, 0.1, 1.35), size=(0.13, 0.72, 1.3), parent=r)
        for y in (-0.72, 0.8):
            k.tube([(x, y, 0.1), (x, y, 1.3), (x, y, 2.55)], [0.23, 0.22, 0.18], color, parent=r, sides=18)
            k.add("cylinder", shade, loc=(x, y, 0.17), size=(0.29, 0.29, 0.06), parent=r)
            k.add("cylinder", shade, loc=(x, y, 2.58), size=(0.26, 0.26, 0.06), parent=r)
            for q in range(-2, 3):
                k.tube([(x + q * 0.075, y - 0.215 + abs(q) * 0.018, 0.3), (x + q * 0.06, y - 0.18 + abs(q) * 0.014, 2.45)], 0.012, shade, parent=r, sides=4)
    k.add("cube", color, loc=(0, 0, 2.8), size=(4.0, 1.02, 0.18), parent=r)
    k.add("cube", shade, loc=(0, 0, 3.01), size=(4.12, 1.1, 0.05), parent=r)
    for i in range(16):
        k.add("cube", shade if i % 2 else "#F4E3C2", loc=((i - 7.5) * 0.5, -1.03, 2.8), size=(0.17, 0.03, 0.12), parent=r)
    k.add("cube", color, loc=(0, 0, 3.3), size=(2.6, 0.85, 0.26), parent=r)
    k.add("cube", "#F4E3C2", loc=(0, -0.86, 3.3), size=(2.2, 0.03, 0.16), parent=r)
    k.add("cube", shade, loc=(0, 0, 3.6), size=(2.7, 0.92, 0.05), parent=r)
    k.add("cube", color, loc=(0, 0, 3.75), size=(1.1, 0.7, 0.12), parent=r)
    for s in (-1, 1):                                               # side houses
        k.add("cube", color, loc=(s * 4.55, 0.1, 0.95), size=(0.5, 0.95, 0.95), parent=r)
        k.add("cube", shade, loc=(s * 4.55, 0.1, 1.95), size=(0.56, 1.02, 0.07), parent=r)
        for x in (-0.3, 0.3):
            k.tube([(s * 4.55 + x, -0.92, 0.05), (s * 4.55 + x, -0.92, 1.85)], 0.1, "#F4E3C2", parent=r, sides=12)
    for x in (-0.66, -0.22, 0.22, 0.66):                            # quadriga: four horses, chariot, Victoria
        k.add("sphere", green, loc=(x, -0.3, 4.28), size=(0.13, 0.34, 0.16), parent=r)
        k.tube([(x, -0.55, 4.34), (x, -0.68, 4.6), (x, -0.7, 4.72)], [0.1, 0.075, 0.06], green, parent=r, sides=10)
        k.add("sphere", green, loc=(x, -0.79, 4.71), size=(0.06, 0.14, 0.065), rot=(25, 0, 0), parent=r)
        for y, dy in ((-0.52, -0.12), (-0.1, 0.05)):
            for dx in (-0.06, 0.06):
                k.tube([(x + dx, y, 4.22), (x + dx, y + dy, 4.03), (x + dx, y + dy * 0.4, 3.87)], 0.032, green, parent=r, sides=6)
    k.add("cube", green, loc=(0, 0.3, 4.12), size=(0.3, 0.2, 0.17), parent=r)
    for s in (-1, 1):
        k.add("cylinder", green, loc=(s * 0.34, 0.32, 4.05), size=(0.19, 0.19, 0.03), rot=(0, 90, 0), parent=r)
        k.add("sphere", green, loc=(s * 0.2, 0.42, 4.72), size=(0.2, 0.05, 0.3), rot=(0, s * 35, 0), parent=r)
    k.add("cone", green, loc=(0, 0.3, 4.5), size=(0.17, 0.15, 0.34), parent=r)
    k.add("sphere", green, loc=(0, 0.3, 4.9), size=0.1, parent=r)
    k.tube([(0.1, 0.25, 4.66), (0.34, 0.15, 4.8)], 0.035, green, parent=r, sides=6)
    k.tube([(0.34, 0.15, 4.1), (0.34, 0.15, 5.2)], 0.022, green, parent=r, sides=6)
    k.add("torus", green, loc=(0.34, 0.15, 5.12), size=0.12, rot=(90, 0, 0), parent=r, finish=False, major_radius=1, minor_radius=0.22)
    return k.join(r)
