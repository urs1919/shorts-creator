"""Moon-flight capsule (cone + service module + engine), no markings, nose +X, ~4.9 long, radius 1, origin at mid-body.
Main round window at local +Z on the cone (roll = rot X). Static: k.join it before cloning.
make(k, color='#E6E9F0', accent='orange', window='#FFD88A')"""
import math


def make(k, color="#E6E9F0", accent="orange", window="#FFD88A"):
    r = k.empty(name="apollo")
    X = (0, 90, 0)
    k.add("cylinder", color, loc=(-0.75, 0, 0), rot=X, size=(1, 1, 1.3), parent=r)
    k.add("cylinder", accent, loc=(0.38, 0, 0), rot=X, size=(1.02, 1.02, 0.07), parent=r)
    k.add("cylinder", "grey", loc=(-1.9, 0, 0), rot=X, size=(1.02, 1.02, 0.06), parent=r)
    k.add("cylinder", "#8E96A8", loc=(0.54, 0, 0), rot=X, size=(0.93, 0.93, 0.08), parent=r)
    k.add("cone", "#CBD1DD", loc=(1.27, 0, 0), rot=X, size=1, parent=r, radius1=1.0, radius2=0.34, depth=1.35, vertices=48)
    k.add("cylinder", accent, loc=(2.0, 0, 0), rot=X, size=(0.33, 0.33, 0.1), parent=r)
    k.add("sphere", "grey", loc=(2.1, 0, 0), size=(0.14, 0.2, 0.2), parent=r)
    k.add("cone", "#6F7688", loc=(-2.35, 0, 0), rot=X, size=1, parent=r, radius1=0.66, radius2=0.24, depth=0.9, vertices=40)
    k.add("cylinder", "ink", loc=(-2.79, 0, 0), rot=X, size=(0.58, 0.58, 0.02), parent=r, finish=False)
    for i in range(6):                                    # radiator panels + seams
        p = k.empty(parent=r)
        p.rotation_euler = (math.radians(60 * i + 30), 0, 0)
        k.add("cube", "white" if i % 2 else "#AEB8CC", loc=(-0.95, 0, 0.985), size=(0.72, 0.3, 0.035), parent=p)
        for x in (-1.45, -0.95, -0.45):
            k.add("cube", "grey", loc=(x, 0, 1.02), size=(0.015, 0.28, 0.012), parent=p, finish=False)
    for i in range(4):                                    # thruster quads
        p = k.empty(parent=r)
        p.rotation_euler = (math.radians(90 * i + 45), 0, 0)
        k.add("cube", "grey", loc=(0.05, 0, 1.03), size=(0.12, 0.1, 0.06), parent=p)
        for dx, dy, rot in ((0.17, 0, (0, 90, 0)), (-0.17, 0, (0, 90, 0)), (0, 0.16, (90, 0, 0)), (0, -0.16, (90, 0, 0))):
            k.add("cylinder", accent, loc=(0.05 + dx, dy, 1.09), rot=rot, size=(0.045, 0.045, 0.06), parent=p, finish=False)
    slope = math.degrees(math.atan(0.66 / 1.35))
    for ang, s in ((0, 0.24), (62, 0.15), (-62, 0.15), (180, 0.15)):
        p = k.empty(parent=r)
        p.rotation_euler = (math.radians(ang), 0, 0)
        w = k.empty(loc=(1.12, 0, 0.745), parent=p)
        w.rotation_euler = (0, math.radians(slope), 0)
        k.add("cylinder", k.glow(window, 1.7), loc=(0, 0, 0.02), size=(s, s, 0.03), parent=w, finish=False)
        k.add("torus", "ink", loc=(0, 0, 0.04), size=s * 1.08, parent=w, finish=False, major_radius=1, minor_radius=0.2)
    k.tube([(-1.8, 0, -0.95), (-1.95, 0, -1.3)], 0.04, "grey", parent=r)      # dish antenna, looks backwards
    k.add("cube", "grey", loc=(-1.95, 0, -1.36), size=(0.04, 0.3, 0.05), parent=r)
    for y in (-0.24, 0.24):
        for z in (-1.14, -1.58):
            k.add("cone", "#C3CAD8", loc=(-2.03, y, z), rot=(0, 90, 0), size=1, parent=r, radius1=0.21, radius2=0.05, depth=0.1, vertices=28)
            k.add("sphere", accent, loc=(-2.12, y, z), size=0.035, parent=r, finish=False)
    return r
