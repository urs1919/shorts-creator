"""Puffy cloud (cluster of spheres, flat bottom feel). Origin at center. make(k, size=1, color='white', seed=1)"""
import random


def make(k, color="white", size=1.0, seed=1):
    rnd = random.Random(seed)
    root = k.empty(name="cloud")
    for x, z, r in ((-0.9, 0, 0.55), (0, 0.25, 0.8), (0.9, 0.05, 0.6), (0.45, -0.1, 0.5), (-0.4, -0.12, 0.5)):
        rr = r * size * rnd.uniform(0.9, 1.1)
        k.add("sphere", color, loc=(x * size, rnd.uniform(-0.1, 0.1) * size, z * size), size=(rr, rr * 0.85, rr * 0.8),
              parent=root)
    return root
