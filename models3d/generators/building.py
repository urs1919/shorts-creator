"""Skyscraper with window bands, ledges, setback crown, roof units, antenna and entrance. Origin at base.
make(k, h=10, w=3, color='grey', windows='sky', seed=0)"""
import random


def make(k, color="grey", h=10.0, w=3.0, windows="sky", seed=0):
    rnd = random.Random(seed or int(h * 100 + w * 10))
    root = k.empty(name="building")
    body_h = h * 0.86
    k.add("cube", color, loc=(0, 0, body_h / 2), size=(w / 2, w / 2, body_h / 2), parent=root)
    floors = max(3, int(body_h / 0.9))
    for f in range(floors):
        z = (f + 0.62) * body_h / floors
        k.add("cube", windows, loc=(0, -w / 2 - 0.012, z), size=(w * 0.42, 0.012, body_h / floors * 0.26),
              parent=root, finish=False)
        if f % 4 == 3:
            k.add("cube", "white", loc=(0, 0, (f + 1) * body_h / floors), size=(w / 2 + 0.06, w / 2 + 0.06, 0.05),
                  parent=root, finish=False)
    k.add("cube", "ink", loc=(0, -w / 2 - 0.02, 0.35), size=(w * 0.15, 0.02, 0.35), parent=root, finish=False)
    crown = w * rnd.uniform(0.55, 0.75)
    k.add("cube", color, loc=(0, 0, body_h + h * 0.07), size=(crown / 2, crown / 2, h * 0.07), parent=root)
    k.add("cube", "white", loc=(crown * 0.2, crown * 0.1, h + 0.12), size=(crown * 0.15, crown * 0.12, 0.12), parent=root)
    if rnd.random() < 0.6:
        k.add("cylinder", "grey", loc=(-crown * 0.2, 0, h + h * 0.08), size=(0.04, 0.04, h * 0.08), parent=root)
        k.add("sphere", "red", loc=(-crown * 0.2, 0, h + h * 0.16), size=0.09, parent=root, finish=False)
    return root
