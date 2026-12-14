"""Glowing sun with rays (emissive in every look). Origin at center. make(k, radius=1, color='yellow', rays=12)"""
import math


def make(k, color="yellow", radius=1.0, rays=12):
    root = k.empty(name="sun")
    b = k.add("sphere", color, size=radius, parent=root, finish=False)
    b.data.materials.clear()
    b.data.materials.append(k.glow(color, 2.5))
    for i in range(rays):
        a = 2 * math.pi * i / rays
        piv = k.empty(parent=root)
        k.orient(piv, (math.cos(a), 0, math.sin(a)))
        ray = k.add("cone", "orange", loc=(0, 0, radius * 1.35), size=(radius * 0.14, radius * 0.14, radius * 0.25),
                    parent=piv, finish=False)
        ray.data.materials.clear()
        ray.data.materials.append(k.glow("orange", 2.0))
    return root
