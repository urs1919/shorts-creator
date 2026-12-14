import bpy


def hex_rgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree


def principled(nt, rgba, rough=0.5, spec=0.5):
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = rgba
    p.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in p.inputs:
        p.inputs["Specular IOR Level"].default_value = spec
    return p


def output(nt, shader_socket):
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(shader_socket, o.inputs[0])
    return o


def world(color_hex, strength):
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*hex_rgb(color_hex), 1)
    bg.inputs[1].default_value = strength
    bpy.context.scene.world = w


def bloom(strength=0.6, threshold=0.8):
    """Compositor bloom (Blender 5 API, best-effort)."""
    sc = bpy.context.scene
    try:
        tree = bpy.data.node_groups.new("comp", "CompositorNodeTree")
        sc.compositing_node_group = tree
        rl = tree.nodes.new("CompositorNodeRLayers")
        gl = tree.nodes.new("CompositorNodeGlare")
        for k, v in (("Type", "Bloom"), ("glare_type", "BLOOM")):
            if k in getattr(gl, "inputs", {}):
                gl.inputs[k].default_value = v
            elif hasattr(gl, k):
                setattr(gl, k, v)
        for k, v in (("Threshold", threshold), ("Strength", strength)):
            if k in gl.inputs:
                gl.inputs[k].default_value = v
        out = tree.nodes.new("NodeGroupOutput")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
        tree.links.new(gl.outputs["Image"], out.inputs[0])
    except Exception as e:
        print("bloom unavailable:", e)


def bevel(obj, width, segments=3):
    m = obj.modifiers.new("bevel", "BEVEL")
    m.width = width
    m.segments = segments
    m.limit_method = "ANGLE"
    m.harden_normals = True
    return m
