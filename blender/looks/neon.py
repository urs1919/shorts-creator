"""NEON: dark glossy world, glowing rim-lit objects, reflective floor, bloom."""
import bpy

from ._nodes import bloom, principled, world

DETAIL = {"sphere": (64, 32), "cyl": 64, "smooth": True}
DOME_DIM = 0.06


def setup(k):
    sc = bpy.context.scene
    sc.eevee.taa_render_samples = 24 if k.quality == "final" else 6
    try:
        sc.eevee.use_raytracing = True
    except AttributeError:
        pass
    world("#07081A", 0.25)
    k.sun.data.energy = 1.2
    k.sun.data.angle = 0.1
    bloom(0.35, 1.2)


def _scale(nt, col, f):
    m = nt.nodes.new("ShaderNodeMix")
    m.data_type, m.blend_type = "RGBA", "MULTIPLY"
    m.inputs[0].default_value = 1.0
    nt.links.new(col, m.inputs[6])
    m.inputs[7].default_value = (f, f, f, 1)
    return m.outputs[2]


def shade(k, nt, col, kind="obj"):
    if kind == "backdrop":
        p = principled(nt, (1, 1, 1, 1), rough=0.22, spec=0.7)
        nt.links.new(_scale(nt, col, 0.08), p.inputs["Base Color"])
        return p.outputs[0]
    p = principled(nt, (1, 1, 1, 1), rough=0.3, spec=0.6)
    nt.links.new(_scale(nt, col, 0.35), p.inputs["Base Color"])
    nt.links.new(col, p.inputs["Emission Color"])
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.35
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 6.0
    nt.links.new(lw.outputs["Facing"], mul.inputs[0])
    nt.links.new(mul.outputs[0], p.inputs["Emission Strength"])
    return p.outputs[0]


def finish(k, obj, kind, size):
    pass
