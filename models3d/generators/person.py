"""Cute stylized character (big head, eyes, smile), ~1.8 tall. Origin at feet.
Children pivots: arm_l, arm_r (rotate around X to wave), head_pivot (nod/turn).
make(k, color='blue', skin='skin', hair='brown')"""
import math


def make(k, color="blue", skin="skin", hair="brown"):
    root = k.empty(name="person")
    for x in (-0.13, 0.13):
        k.add("cylinder", "ink", loc=(x, 0, 0.25), size=(0.085, 0.085, 0.22), parent=root)
        k.add("sphere", "ink", loc=(x, -0.05, 0.05), size=(0.11, 0.16, 0.07), parent=root)
    k.add("sphere", color, loc=(0, 0, 0.78), size=(0.33, 0.26, 0.38), parent=root)
    hp = k.empty(loc=(0, 0, 1.12), name="head_pivot", parent=root)
    k.add("sphere", skin, loc=(0, 0, 0.33), size=0.36, parent=hp)
    k.add("sphere", hair, loc=(0, 0.04, 0.47), size=(0.37, 0.36, 0.25), parent=hp)
    for x in (-0.12, 0.12):
        k.add("sphere", "white", loc=(x, -0.3, 0.36), size=(0.08, 0.05, 0.1), parent=hp, finish=False)
        k.add("sphere", "ink", loc=(x, -0.345, 0.35), size=0.045, parent=hp, finish=False)
    sm = k.add("torus", "ink", loc=(0, -0.33, 0.22), size=(0.08, 0.08, 0.08), rot=(90, 0, 0), parent=hp,
               finish=False, major_radius=1.0, minor_radius=0.18)
    sm.scale.y = 0.06  # flattened ring reads as a smile line
    for side, x in (("l", -0.36), ("r", 0.36)):
        piv = k.empty(loc=(x, 0, 1.0), name=f"arm_{side}", parent=root)
        k.add("cylinder", color, loc=(0, 0, -0.22), size=(0.07, 0.07, 0.22), parent=piv)
        k.add("sphere", skin, loc=(0, 0, -0.48), size=0.085, parent=piv)
    return root
