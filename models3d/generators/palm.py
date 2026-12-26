"""Palm tree: curved ringed trunk, arched fronds, coconuts. Origin at base. make(k, h=6, color='green', trunk='#A9744A', seed=0)"""
import math
import random

from mathutils import Vector


def make(k, color="green", h=6.0, trunk="#A9744A", seed=0):
    rnd = random.Random(seed)
    root = k.empty(name="palm")
    lean = rnd.uniform(-0.12, 0.12) * h
    path = [Vector((lean * (i / 8) ** 2, 0, h * i / 8)) for i in range(9)]
    k.tube(path, [h * (0.045 - 0.018 * i / 8) for i in range(9)], trunk, parent=root, sides=14)
    for i in range(1, 8):
        k.add("torus", "#8A5B38", loc=path[i], size=h * (0.046 - 0.018 * i / 8), parent=root, finish=False, major_radius=1, minor_radius=0.14)
    top = path[-1]
    for i in range(11):
        a = i * 2.39996 + rnd.uniform(-0.2, 0.2)
        L, lift = h * rnd.uniform(0.38, 0.46), rnd.uniform(0.35, 1.0)
        d, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        vs, fs, n = [], [], 9
        for j in range(n + 1):
            u = j / n
            c = top + d * L * u + Vector((0, 0, L * (lift * u - 1.35 * u * u)))
            w = L * 0.17 * math.sin(math.pi * min(1, 0.12 + 0.88 * u)) ** 0.7 * (1 if j % 2 else 0.72)
            vs += [c - side * w - Vector((0, 0, w * 0.55)), c, c + side * w - Vector((0, 0, w * 0.55))]
        for j in range(n):
            b = j * 3
            fs += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4)]
        k.mesh(vs, fs, color if i % 3 else "#57C46B", parent=root, finish=False)
    for a in (0.4, 2.5, 4.4):
        k.add("sphere", "brown", loc=top + Vector((0.035 * h * math.cos(a), 0.035 * h * math.sin(a), -0.03 * h)), size=h * 0.03, parent=root)
    return root
