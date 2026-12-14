"""Earth: noise-pattern continents (look-shaded), polar caps, cloud puffs, glow atmosphere. Origin at center.
make(k, radius=1.5, color='blue', land='green', clouds=True, atmosphere=True, seed=4)"""
import math
import random

from mathutils import Vector


def make(k, color="blue", radius=1.5, land="green", clouds=True, atmosphere=True, seed=4):
    rnd = random.Random(seed)
    root = k.empty(name="globe")
    k.add("sphere", k.pattern(color, land, "noise", scale=1.3, amount=0.38, detail=4, seed=seed),
          size=radius, parent=root)
    for z in (1, -1):
        cap = k.add("sphere", "white", loc=(0, 0, z * radius * 0.9), size=(radius * 0.42, radius * 0.42, radius * 0.16),
                    parent=root)
    if clouds:
        for _ in range(7):
            th, ph = rnd.uniform(0, 2 * math.pi), rnd.uniform(-1.0, 1.0)
            n = Vector((math.cos(ph) * math.cos(th), math.cos(ph) * math.sin(th), math.sin(ph)))
            piv = k.empty(loc=n * radius * 1.02, parent=root)
            k.orient(piv, n)
            s = radius * rnd.uniform(0.07, 0.11)
            for dx in (-1.2, 0, 1.2):
                k.add("sphere", "white", loc=(dx * s, 0, 0), size=(s * (1.3 if dx == 0 else 1), s, s * 0.55), parent=piv)
    if atmosphere:
        a = k.add("sphere", "sky", size=radius * 1.1, parent=root, finish=False)
        m = k.glow("sky", 0.6)
        a.data.materials.clear()
        a.data.materials.append(m)
        a.visible_shadow = False
        for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(m, attr, val)
                break
            except (AttributeError, TypeError):
                pass
        _fresnel_alpha(m)
    return root


def _fresnel_alpha(m):
    nt = m.node_tree
    if any(n.type == "LAYER_WEIGHT" for n in nt.nodes):
        return
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    emi = [n for n in nt.nodes if n.type == "EMISSION"][0]
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.25
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(emi.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
