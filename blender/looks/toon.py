"""TOON: cel-shaded 3-step color + thick ink outlines + softly rounded edges, crisp shadows."""
import bpy

from ._nodes import bevel, world

DETAIL = {"sphere": (48, 24), "cyl": 48, "smooth": True}
OUTLINE = 0.03


def setup(k):
    sc = bpy.context.scene
    sc.eevee.taa_render_samples = 16 if k.quality == "final" else 4
    world("#14121A", 0.0)
    k.sun.data.energy = 4.0
    k.sun.data.angle = 0.02


def shade(k, nt, col, kind="obj"):
    steps = ((0.0, 0.72), (0.3, 1.0), (0.9, 1.0)) if kind == "backdrop" else ((0.0, 0.52), (0.22, 0.8), (0.6, 1.0))
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    while len(els) < len(steps):
        els.new(0.5)
    for e, (pos, v) in zip(els, steps):
        e.position, e.color = pos, (v, v, v, 1)
    nt.links.new(dif.outputs[0], s2r.inputs[0])
    nt.links.new(s2r.outputs[0], ramp.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    nt.links.new(ramp.outputs[0], mix.inputs[6])
    nt.links.new(col, mix.inputs[7])
    # rim light: thin bright edge on the lit side reads as "3D" without gloss
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.08
    rim = nt.nodes.new("ShaderNodeMath")
    rim.operation = "GREATER_THAN"
    rim.inputs[1].default_value = 0.7
    nt.links.new(lw.outputs["Facing"], rim.inputs[0])
    add = nt.nodes.new("ShaderNodeMix")
    add.data_type, add.blend_type = "RGBA", "SCREEN"
    nt.links.new(rim.outputs[0], add.inputs[0])
    nt.links.new(mix.outputs[2], add.inputs[6])
    add.inputs[7].default_value = (0.35, 0.35, 0.35, 1)
    if kind == "backdrop":
        add.inputs[0].default_value = 0
        nt.links.remove(add.inputs[0].links[0])
    emi = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(add.outputs[2], emi.inputs[0])
    return emi.outputs[0]


def finish(k, obj, kind, size):
    if kind in ("cube", "cylinder") and obj.type == "MESH":
        bevel(obj, 0.04 * min(1.0, size), 2)
    if kind != "text":
        k.outline(obj, OUTLINE * max(0.4, min(size, 3.0)))
