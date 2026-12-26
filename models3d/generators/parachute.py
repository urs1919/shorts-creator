"""Round parachute: striped dome (alternating gores) + suspension lines that meet at the origin (harness point).
Origin at the bottom (where the load hangs). Dome radius r, lines h long. Pivot: canopy (dome center top of the
lines; scale it from ~0 to 1 for the opening). Also good as a small drogue chute (r=0.5).
make(k, r=2.5, h=None, color='orange', accent='white', gores=12, lines=8)"""
import math


def make(k, r=2.5, h=None, color="orange", accent="white", gores=12, lines=8):
    root = k.empty(name="parachute")
    h = h if h is not None else r * 1.5
    cp = k.empty(loc=(0, 0, h), name="canopy", parent=root)
    rings = 7
    rim = math.radians(78)
    for col, which in ((color, 0), (accent, 1)):
        verts, faces = [], []
        for g in range(gores):
            if g % 2 != which:
                continue
            base = len(verts)
            for i in range(rings + 1):
                phi = 0.08 + (rim - 0.08) * i / rings
                for j in (0, 1):
                    a = 2 * math.pi * (g + j) / gores
                    rr = r * math.sin(phi)
                    # slight scallop between the lines
                    sag = 1.0 - (0.04 if j == 0 else 0.0)
                    verts.append((rr * math.cos(a), rr * math.sin(a), r * 0.62 * math.cos(phi) * sag - r * 0.15))
            for i in range(rings):
                a0 = base + 2 * i
                faces.append((a0, a0 + 1, a0 + 3, a0 + 2))
        k.mesh(verts, faces, col, name=f"chute_{col}", parent=cp)
    k.add("cylinder", "ink", loc=(0, 0, r * 0.62 - r * 0.15), size=(r * 0.08, r * 0.08, 0.02), parent=cp,
          finish=False)                                                       # apex vent
    zr = r * 0.62 * math.cos(rim) - r * 0.15
    for i in range(lines):
        a = 2 * math.pi * (i + 0.5) / lines
        top = (r * math.sin(rim) * math.cos(a), r * math.sin(rim) * math.sin(a), h + zr)
        mid = (top[0] / 2, top[1] / 2, top[2] / 2)
        ln = math.sqrt(top[0] ** 2 + top[1] ** 2 + top[2] ** 2)
        e = k.empty(loc=mid, parent=root)
        k.orient(e, top)
        k.add("cylinder", "ink", size=(0.012 * max(1, r / 2.5), 0.012 * max(1, r / 2.5), ln / 2), parent=e,
              finish=False)
    return root
