"""Savanna acacia: leaning trunk that forks into branches under a wide, flat umbrella canopy. Origin at base.
make(k, h=4, color='green', trunk='brown', seed=0)"""
import math
import random


def make(k, color="green", h=4.0, trunk="brown", seed=0):
    rnd = random.Random(seed)
    root = k.empty(name="acacia")
    leaf = k.pattern(color, "yellow", kind="noise", scale=3.0, amount=0.12, seed=seed)

    def limb(a, theta, phi, length, r):
        d = (math.sin(math.radians(theta)) * math.cos(math.radians(phi)),
             math.sin(math.radians(theta)) * math.sin(math.radians(phi)), math.cos(math.radians(theta)))
        c = tuple(a[i] + d[i] * length / 2 for i in range(3))
        k.add("cylinder", trunk, loc=c, size=(r, r, length / 2), rot=(0, theta, phi), parent=root)
        return tuple(a[i] + d[i] * length for i in range(3))

    lean = rnd.uniform(4, 10)
    top = limb((0, 0, 0), lean, rnd.uniform(0, 360), h * 0.45, h * 0.045)
    k.add("sphere", trunk, loc=top, size=h * 0.05, parent=root)
    ends = []
    for i in range(3):
        phi = i * 120 + rnd.uniform(-25, 25)
        ends.append(limb(top, rnd.uniform(28, 42), phi, h * 0.42, h * 0.028))
    cz = max(e[2] for e in ends) + h * 0.02
    cx = sum(e[0] for e in ends) / 3
    cy = sum(e[1] for e in ends) / 3
    k.add("sphere", leaf, loc=(cx, cy, cz + h * 0.04), size=(h * 0.5, h * 0.42, h * 0.1), parent=root)
    for e in ends:                       # lumpy underside so the silhouette isn't a perfect disc
        k.add("sphere", leaf, loc=(e[0] * 1.15, e[1] * 1.15, cz - h * 0.01), size=(h * 0.26, h * 0.24, h * 0.08),
              parent=root)
    return root
