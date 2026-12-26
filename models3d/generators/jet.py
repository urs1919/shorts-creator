"""Generic stylized fighter jet (no real type, no markings), nose toward +X, ~11 long.
Origin at the fuselage center line. Pivots: canopy (rear hinge; rot Y negative = opens), flame (afterburner,
points -X; scale it to hide/show), seat (where an ejectseat's origin goes: world = loc + seat * size).
gear=True adds landing gear: ground is then at z = -1.7 (put loc z = ground + 1.7).
make(k, color='grey', accent='orange', flame=True, gear=False)"""
import math

SEAT = (2.45, 0.0, -0.18)


def slab(k, pts, color, parent, plane="xy", off=0.0, t=0.06):
    """Extruded flat polygon. plane xy: pts=(x,y) at z=off; plane xz: pts=(x,z) at y=off."""
    n = len(pts)
    if plane == "xy":
        verts = [(x, y, off + t) for x, y in pts] + [(x, y, off - t) for x, y in pts]
    else:
        verts = [(x, off + t, z) for x, z in pts] + [(x, off - t, z) for x, z in pts]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return k.mesh(verts, faces, color, parent=parent)


def make(k, color="grey", accent="orange", flame=True, gear=False):
    root = k.empty(name="jet")
    skin = k.pattern(color, "white", kind="noise", scale=0.8, amount=0.04, seed=7)
    # fuselage, spine, nose
    k.add("sphere", skin, loc=(0, 0, 0), size=(5.0, 0.75, 0.68), parent=root)
    k.add("sphere", skin, loc=(-0.8, 0, 0.3), size=(3.4, 0.5, 0.48), parent=root)
    k.add("cone", color, loc=(5.15, 0, 0.0), size=(0.37, 0.34, 0.85), rot=(0, 90, 0), parent=root)
    k.add("cone", "ink", loc=(5.95, 0, 0.0), size=(0.1, 0.1, 0.12), rot=(0, 90, 0), parent=root)
    k.add("cylinder", "ink", loc=(6.2, 0, 0.0), size=(0.015, 0.015, 0.2), rot=(0, 90, 0), parent=root,
          finish=False)
    k.add("cylinder", accent, loc=(3.75, 0, 0.0), size=(0.46, 0.5, 0.07), rot=(0, 90, 0), parent=root)
    # cockpit tub + canopy (see-through)
    k.add("sphere", "ink", loc=(2.55, 0, 0.42), size=(1.25, 0.42, 0.18), parent=root, finish=False)
    k.add("cube", "grey", loc=(1.25, 0, 0.55), size=(0.25, 0.3, 0.12), parent=root)       # instrument coaming
    cp = k.empty(loc=(1.35, 0, 0.45), name="canopy", parent=root)
    k.add("sphere", k.glass("sky", 0.28), loc=(1.25, 0, 0.08), size=(1.5, 0.5, 0.56), parent=cp, finish=False)
    k.add("torus", "ink", loc=(0.55, 0, 0.1), size=(0.47, 0.44, 0.47), rot=(0, 90, 0), parent=cp,
          major_radius=1.0, minor_radius=0.07)
    k.add("cube", "ink", loc=(1.25, 0, -0.04), size=(1.45, 0.47, 0.03), parent=cp, finish=False)  # sill
    # intakes
    for s in (-1, 1):
        k.add("cube", color, loc=(1.0, s * 0.72, -0.12), size=(1.15, 0.22, 0.32), parent=root)
        k.add("cube", "ink", loc=(2.16, s * 0.72, -0.12), size=(0.03, 0.17, 0.26), parent=root, finish=False)
    # wings, tailplanes, fin
    for s in (-1, 1):
        slab(k, [(1.6, s * 0.6), (-2.6, s * 4.3), (-3.5, s * 4.3), (-3.2, s * 0.6)], color, root, off=-0.1, t=0.07)
        slab(k, [(-2.3, s * 4.1), (-2.6, s * 4.32), (-3.5, s * 4.32), (-3.45, s * 4.1)], accent, root, off=-0.1,
             t=0.08)
        k.add("sphere", k.glow("red" if s < 0 else "green", 3.0), loc=(-3.05, s * 4.34, -0.1), size=0.07,
              parent=root, finish=False)
        slab(k, [(-3.4, s * 0.5), (-4.9, s * 2.0), (-5.5, s * 2.0), (-5.3, s * 0.5)], color, root, off=0.05, t=0.05)
    slab(k, [(-2.8, 0.45), (-4.5, 2.6), (-5.2, 2.6), (-5.0, 0.45)], color, root, plane="xz", t=0.06)
    slab(k, [(-4.25, 2.25), (-4.5, 2.6), (-5.2, 2.6), (-5.15, 2.25)], accent, root, plane="xz", t=0.075)
    # engine nozzle + afterburner
    k.add("cylinder", "ink", loc=(-5.0, 0, 0.02), size=(0.42, 0.42, 0.3), rot=(0, 90, 0), parent=root)
    k.add("cylinder", "grey", loc=(-5.32, 0, 0.02), size=(0.36, 0.36, 0.03), rot=(0, 90, 0), parent=root)
    disk = k.add("cylinder", "orange", loc=(-5.36, 0, 0.02), size=(0.28, 0.28, 0.02), rot=(0, 90, 0),
                 parent=root, finish=False)
    disk.data.materials.clear()
    disk.data.materials.append(k.glow("orange", 4.0))
    fl = k.empty(loc=(-5.35, 0, 0.02), name="flame", parent=root)
    k.add("cone", k.glow("orange", 3.5), loc=(-0.9, 0, 0), size=(0.3, 0.3, 0.9), rot=(0, -90, 0), parent=fl,
          finish=False)
    k.add("cone", k.glow("yellow", 5.0), loc=(-0.5, 0, 0), size=(0.18, 0.18, 0.5), rot=(0, -90, 0), parent=fl,
          finish=False)
    if not flame:
        fl.scale = (1e-4,) * 3
    k.empty(loc=SEAT, name="seat", parent=root)
    if gear:
        for x, y, h in ((3.4, 0, 1.05), (-1.3, -1.15, 1.25), (-1.3, 1.15, 1.25)):
            top = -0.55 if y == 0 else -0.2
            k.add("cylinder", "grey", loc=(x, y, top - (1.48 + top) / 2), size=(0.05, 0.05, (1.48 + top) / 2 + 0.02),
                  parent=root)
            for dy in ((0,) if y == 0 else (-0.09, 0.09)):
                k.add("cylinder", "ink", loc=(x, y + dy, -1.48), size=(0.22, 0.22, 0.07), rot=(90, 0, 0), parent=root)
                k.add("cylinder", "grey", loc=(x, y + dy - math.copysign(0.075, dy or -1), -1.48),
                      size=(0.1, 0.1, 0.01), rot=(90, 0, 0), parent=root, finish=False)
    return root
