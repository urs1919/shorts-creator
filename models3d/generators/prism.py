"""Glass prism (triangular, cross-section in the X-Z plane, extruded along Y) on a small dark stand.
Origin at the bottom center of the stand; the glass triangle sits on top (apex up at z=0.12+h).
Light comes in from -X onto the left face and fans out to +X. Glass edges glow faintly.
make(k, w=1.6, h=1.4, d=0.8, stand='ink', edge='white')"""
import math


def make(k, w=1.6, h=1.4, d=0.8, stand="ink", edge="white"):
    root = k.empty(name="prism")
    z0 = 0.12
    k.add("cylinder", stand, loc=(0, 0, z0 / 2), size=(w * 0.55, d * 0.75, z0 / 2), parent=root)
    k.add("cylinder", "grey", loc=(0, 0, z0 + 0.005), size=(w * 0.5, d * 0.68, 0.01), parent=root, finish=False)
    tri = [(-w / 2, z0), (w / 2, z0), (0, z0 + h)]
    verts = [(x, y, z) for y in (-d / 2, d / 2) for x, z in tri]
    faces = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    k.mesh(verts, faces, k.glass("white", alpha=0.28), name="prism_glass", parent=root, finish=False)
    # glowing edges (front and back triangle + 3 long edges)
    for y in (-d / 2, d / 2):
        for (x1, z1), (x2, z2) in zip(tri, tri[1:] + tri[:1]):
            L = math.hypot(x2 - x1, z2 - z1)
            ang = math.degrees(math.atan2(x2 - x1, z2 - z1))
            k.add("cylinder", k.glow(edge, 2.0), loc=((x1 + x2) / 2, y, (z1 + z2) / 2), size=(0.022, 0.022, L / 2),
                  rot=(0, ang, 0), parent=root, finish=False)
    for x, z in tri:
        k.add("cylinder", k.glow(edge, 2.0), loc=(x, 0, z), size=(0.022, 0.022, d / 2), rot=(90, 0, 0),
              parent=root, finish=False)
    return root
