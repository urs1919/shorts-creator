"""Moon: mottled grey surface (noise maria) + raised crater rims facing -Y. Origin at center.
make(k, radius=1, color='grey', dark='#6E7180', seed=2)"""
import math
import random

from mathutils import Vector


def make(k, color="grey", radius=1.0, dark="#6E7180", seed=2):
    rnd = random.Random(seed)
    root = k.empty(name="moon")
    k.add("sphere", k.pattern(color, dark, "noise", scale=1.8, amount=0.35, detail=2, seed=seed), size=radius, parent=root)
    for _ in range(8):
        th, ph = rnd.uniform(-2.5, -0.6), rnd.uniform(-0.9, 0.9)
        n = Vector((math.cos(ph) * math.cos(th), math.cos(ph) * math.sin(th), math.sin(ph)))
        piv = k.empty(loc=n * radius * 0.985, parent=root)
        k.orient(piv, n)
        r = rnd.uniform(0.08, 0.2) * radius
        k.add("torus", color, size=(r, r, r * 0.9), parent=piv, major_radius=1.0, minor_radius=0.22)
        k.add("cylinder", dark, loc=(0, 0, -0.01 * radius), size=(r * 0.85, r * 0.85, 0.02 * radius), parent=piv)
    return root
