"""Stylized tree: trunk + 3 stacked foliage blobs. Origin at base. make(k, h=3, color='green', trunk='brown', seed=0)"""
import random


def make(k, color="green", h=3.0, trunk="brown", seed=0):
    rnd = random.Random(seed)
    root = k.empty(name="tree")
    k.add("cylinder", trunk, loc=(0, 0, h * 0.22), size=(h * 0.06, h * 0.06, h * 0.22), parent=root)
    for i, (z, r) in enumerate(((0.52, 0.3), (0.72, 0.24), (0.88, 0.16))):
        k.add("sphere", color, loc=(rnd.uniform(-0.03, 0.03) * h, 0, z * h), size=(r * h, r * h, r * h * 0.85),
              parent=root)
    return root
