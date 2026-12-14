"""Cartoon car facing +X, origin at base. make(k, color='red', l=2.2)"""


def make(k, color="red", l=2.2):
    root = k.empty(name="car")
    w, h = l * 0.42, l * 0.22
    k.add("cube", color, loc=(0, 0, h * 0.9), size=(l / 2, w / 2, h / 2), parent=root)
    k.add("cube", color, loc=(-l * 0.06, 0, h * 1.65), size=(l * 0.27, w * 0.46, h * 0.36), parent=root)
    for y in (-1, 1):
        k.add("cube", "sky", loc=(-l * 0.06, y * w * 0.47, h * 1.65), size=(l * 0.22, 0.01, h * 0.25), parent=root,
              finish=False)
    for x in (-l * 0.3, l * 0.3):
        for y in (-w / 2, w / 2):
            k.add("cylinder", "ink", loc=(x, y, h * 0.45), size=(h * 0.45, h * 0.45, w * 0.1), rot=(90, 0, 0), parent=root)
            k.add("cylinder", "grey", loc=(x, y * 1.06, h * 0.45), size=(h * 0.2, h * 0.2, 0.02), rot=(90, 0, 0),
                  parent=root, finish=False)
    k.add("cube", "yellow", loc=(l / 2 + 0.01, w * 0.3, h * 1.0), size=(0.02, w * 0.08, h * 0.1), parent=root, finish=False)
    k.add("cube", "yellow", loc=(l / 2 + 0.01, -w * 0.3, h * 1.0), size=(0.02, w * 0.08, h * 0.1), parent=root, finish=False)
    return root
