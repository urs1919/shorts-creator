"""STUDIO: designer-toy render. Soft key light + cool rim light, smooth matte materials with a fresnel edge,
rounded bevels, gentle bloom on glowing things. Richer than toon, no ink outlines."""
import math

import bpy

from ._nodes import bevel, bloom, hex_rgb, principled, world

DETAIL = {"sphere": (40, 20), "cyl": 40, "smooth": True}


def setup(k):
    sc = bpy.context.scene
    sc.eevee.taa_render_samples = 20 if k.quality == "final" else 8
    world("#A9BEFF", 0.55)
    k.sun.data.energy = 3.3
    k.sun.data.angle = 0.12
    k.sun.data.color = hex_rgb("#FFF0DC")
    d = bpy.data.lights.new("rim", "SUN")
    d.energy, d.color, d.use_shadow = 1.5, hex_rgb("#9FC2FF"), False
    o = bpy.data.objects.new("rim", d)
    o.rotation_euler = [math.radians(a) for a in (-58, 0, -30)]     # from behind
    sc.collection.objects.link(o)
    bloom(0.35, 1.15)


def shade(k, nt, col, kind="obj"):
    back = kind == "backdrop"
    p = principled(nt, (1, 1, 1, 1), rough=0.95 if back else 0.48, spec=0.05 if back else 0.35)
    nt.links.new(col, p.inputs["Base Color"])
    if back:
        return p.outputs[0]
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.22
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.45
    nt.links.new(lw.outputs["Facing"], mul.inputs[0])
    nt.links.new(col, p.inputs["Emission Color"])
    nt.links.new(mul.outputs[0], p.inputs["Emission Strength"])
    return p.outputs[0]


def finish(k, obj, kind, size):
    if obj.type != "MESH" or kind not in ("cube", "cylinder"):
        return
    # bake the scale into the mesh so bevels stay even on stretched boxes
    s = obj.scale.copy()
    for v in obj.data.vertices:
        v.co = (v.co.x * s.x, v.co.y * s.y, v.co.z * s.z)
    obj.scale = (1, 1, 1)
    m = min(abs(s.x), abs(s.y), abs(s.z))
    bevel(obj, m * (0.22 if kind == "cube" else 0.16), 3)
