"""Big platform weighing scale with a round dial. Origin at base center, dial faces -Y, platform top at z=0.3*size.
Pivot "needle" (rotate around its local Z: rot=(0, 0, -angle) turns it clockwise seen from the front).
make(k, w=3, d=2.2, color='red', dial='white')"""
import math


def make(k, w=3.0, d=2.2, color="red", dial="white"):
    root = k.empty(name="scale")
    k.add("cube", "grey", loc=(0, 0, 0.12), size=(w / 2, d / 2, 0.12), parent=root)
    k.add("cube", color, loc=(0, 0, 0.27), size=(w / 2 * 0.96, d / 2 * 0.96, 0.03), parent=root)
    k.add("cube", k.pattern(color, "white", kind="stripes", scale=12, amount=0.25), loc=(0, 0, 0.305),
          size=(w / 2 * 0.85, d / 2 * 0.85, 0.008), parent=root, finish=False)
    k.add("cylinder", "grey", loc=(0, d / 2 + 0.15, 1.0), size=(0.12, 0.12, 0.9), parent=root)
    face = k.empty(loc=(0, d / 2 + 0.15, 2.15), name="dial", parent=root)
    k.orient(face, (0, -1, 0))
    k.add("cylinder", color, size=(0.72, 0.72, 0.1), parent=face)
    k.add("cylinder", dial, loc=(0, 0, 0.09), size=(0.62, 0.62, 0.03), parent=face, finish=False)
    for i in range(12):
        a = math.radians(i * 30)
        big = i % 3 == 0
        k.add("cube", "ink", loc=(math.sin(a) * 0.52, math.cos(a) * 0.52, 0.125),
              size=(0.015, 0.06 if big else 0.035, 0.01), rot=(0, 0, -i * 30), parent=face, finish=False)
    needle = k.empty(loc=(0, 0, 0.14), name="needle", parent=face)
    k.add("cube", "red", loc=(0, 0.22, 0), size=(0.025, 0.26, 0.012), parent=needle, finish=False)
    k.add("cylinder", "ink", size=(0.06, 0.06, 0.02), parent=needle, finish=False)
    return root
