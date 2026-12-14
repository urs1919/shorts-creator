"""Smartphone standing upright, screen (with app grid) facing -Y, ~1.5 tall. Origin at base.
make(k, color='ink', screen='blue', apps=True)"""


def make(k, color="ink", screen="blue", apps=True):
    root = k.empty(name="phone")
    k.add("cube", color, loc=(0, 0, 0.75), size=(0.37, 0.045, 0.75), parent=root)
    k.add("cube", screen, loc=(0, -0.047, 0.76), size=(0.32, 0.004, 0.67), parent=root, finish=False)
    k.add("cube", color, loc=(0, -0.052, 1.38), size=(0.09, 0.004, 0.022), parent=root, finish=False)   # notch
    k.add("cube", color, loc=(0.38, 0, 1.0), size=(0.012, 0.025, 0.09), parent=root, finish=False)     # button
    k.add("cube", color, loc=(-0.2, 0.05, 1.25), size=(0.1, 0.012, 0.13), parent=root)                  # camera bump
    if apps:
        cols = ["red", "yellow", "green", "white", "orange", "pink", "teal", "purple"]
        i = 0
        for r in range(4):
            for c in range(4):
                k.add("cube", cols[i % len(cols)], loc=(-0.21 + c * 0.14, -0.053, 1.28 - r * 0.17),
                      size=(0.045, 0.003, 0.045), parent=root, finish=False)
                i += 3
    return root
