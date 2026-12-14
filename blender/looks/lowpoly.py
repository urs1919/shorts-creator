"""LOWPOLY: faceted flat-shaded geometry, crisp sun shadows, bright sky ambience."""
import bpy

from ._nodes import principled, world

DETAIL = {"sphere": (14, 8), "cyl": 10, "smooth": False}


def setup(k):
    sc = bpy.context.scene
    sc.eevee.taa_render_samples = 16 if k.quality == "final" else 4
    world("#A8D8F0", 0.7)
    k.sun.data.energy = 4.0
    k.sun.data.angle = 0.03


def shade(k, nt, col, kind="obj"):
    p = principled(nt, (1, 1, 1, 1), rough=1.0 if kind == "backdrop" else 0.95, spec=0.0 if kind == "backdrop" else 0.1)
    nt.links.new(col, p.inputs["Base Color"])
    return p.outputs[0]


def finish(k, obj, kind, size):
    if obj.type == "MESH":
        for poly in obj.data.polygons:
            poly.use_smooth = False
