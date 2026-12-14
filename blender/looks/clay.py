"""CLAY: soft matte toy/clay materials, rounded bevels, soft shadows + ambient light."""
import bpy

from ._nodes import bevel, principled, world

DETAIL = {"sphere": (64, 32), "cyl": 64, "smooth": True}


def setup(k):
    sc = bpy.context.scene
    sc.eevee.taa_render_samples = 32 if k.quality == "final" else 6
    try:
        sc.eevee.use_raytracing = True
    except AttributeError:
        pass
    world("#BFC8D6", 0.9)
    k.sun.data.energy = 3.2
    k.sun.data.angle = 0.25


def shade(k, nt, col, kind="obj"):
    p = principled(nt, (1, 1, 1, 1), rough=0.9 if kind == "backdrop" else 0.55, spec=0.1 if kind == "backdrop" else 0.25)
    nt.links.new(col, p.inputs["Base Color"])
    if kind != "backdrop" and "Subsurface Weight" in p.inputs:
        p.inputs["Subsurface Weight"].default_value = 0.06
    return p.outputs[0]


def finish(k, obj, kind, size):
    if kind in ("cube", "cylinder", "cone") and obj.type == "MESH":
        bevel(obj, 0.12 * min(1.0, size), 4)
