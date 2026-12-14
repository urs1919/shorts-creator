"""Cartoon rocket, nose up, origin at base. make(k, color='white', accent='red', h=3, flame=True)"""
import math


def make(k, color="white", accent="red", h=3.0, flame=True):
    root = k.empty(name="rocket")
    r = h * 0.14
    k.add("cylinder", color, loc=(0, 0, h * 0.45), size=(r, r, h * 0.3), parent=root)
    k.add("cone", accent, loc=(0, 0, h * 0.88), size=(r, r, h * 0.14), parent=root)
    k.add("cylinder", accent, loc=(0, 0, h * 0.2), size=(r * 1.02, r * 1.02, h * 0.04), parent=root)
    win = k.empty(loc=(0, -r * 0.97, h * 0.58), parent=root)
    k.orient(win, (0, -1, 0))
    k.add("torus", "grey", size=r * 0.34, parent=win, major_radius=1.0, minor_radius=0.2)
    k.add("sphere", "sky", size=(r * 0.3, r * 0.3, r * 0.12), parent=win)
    for a in (0, 120, 240):
        x, y = math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r
        k.add("cube", accent, loc=(x, y, h * 0.2), size=(r * 0.1, r * 0.55, h * 0.13), rot=(0, 0, a + 90), parent=root)
    k.add("cone", "grey", loc=(0, 0, h * 0.12), size=(r * 0.75, r * 0.75, h * 0.05), rot=(180, 0, 0), parent=root)
    if flame:
        f = k.add("cone", "orange", loc=(0, 0, -h * 0.02), size=(r * 0.6, r * 0.6, h * 0.14), rot=(180, 0, 0),
                  parent=root, finish=False)
        f.data.materials.clear()
        f.data.materials.append(k.glow("orange", 3.0))
        f2 = k.add("cone", "yellow", loc=(0, 0, 0.0), size=(r * 0.35, r * 0.35, h * 0.09), rot=(180, 0, 0),
                   parent=root, finish=False)
        f2.data.materials.clear()
        f2.data.materials.append(k.glow("yellow", 4.0))
    return root
