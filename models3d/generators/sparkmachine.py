"""Historic plate electrical machine (1830s): big glass disc with crank, wooden stand, brass conductor with ball. ~3.4 tall.
Origin: floor center; conductor points +X (ball at BALL). Pivot `plate` (spin rot Y). make(k, brass, wood)"""
import math

BALL = (2.35, 0, 2.0)


def make(k, brass="#E8B04A", wood="#7A4B2E"):
    root = k.empty(name="sparkmachine")
    k.add("cube", wood, loc=(0, 0, 0.12), size=(0.9, 0.7, 0.12), parent=root)
    for y in (-0.42, 0.42):
        k.add("cube", wood, loc=(0, y, 1.6), size=(0.11, 0.07, 1.45), parent=root)
    k.add("cube", wood, loc=(0, 0, 3.05), size=(0.16, 0.52, 0.08), parent=root)
    p = k.empty(loc=(0, 0, 2.0), name="plate", parent=root)
    k.add("cylinder", k.glass("#8FE0E8", 0.45), size=(1.15, 1.15, 0.035), rot=(90, 0, 0), parent=p, finish=False)
    k.add("torus", "#BFF3F2", size=1.15, rot=(90, 0, 0), parent=p, finish=False, major_radius=1, minor_radius=0.03)
    for i in range(6):
        a = math.pi * i / 3
        k.add("cube", "#D8F7F5", loc=(0.7 * math.cos(a), -0.045, 0.7 * math.sin(a)), size=(0.22, 0.008, 0.035), rot=(0, -math.degrees(a), 0), parent=p, finish=False)
    k.add("cylinder", brass, size=(0.12, 0.12, 0.62), rot=(90, 0, 0), parent=p)
    k.tube([(0, -0.6, 0), (0.4, -0.64, 0)], 0.045, brass, parent=p)
    k.tube([(0.4, -0.62, 0), (0.4, -0.95, 0)], 0.06, wood, parent=p, sides=12)
    for z in (0.95, 3.0):
        k.add("cube", "#B3423A", loc=(0, 0, z), size=(0.2, 0.16, 0.14), parent=root)
    k.tube([(1.2, 0, 2.0), (2.3, 0, 2.0)], 0.14, brass, parent=root, sides=20)
    for x in (1.2, 2.35):
        k.add("sphere", brass, loc=(x, 0, 2.0), size=0.24 if x > 2 else 0.17, parent=root)
    k.add("cylinder", k.glass("#9FE3D0", 0.55), loc=(1.75, 0, 0.98), size=(0.08, 0.08, 0.9), parent=root, finish=False)
    k.add("cylinder", wood, loc=(1.75, 0, 0.06), size=(0.35, 0.35, 0.06), parent=root)
    return root
