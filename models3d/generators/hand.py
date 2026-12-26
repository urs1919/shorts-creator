"""Open human left hand, palm up (+Z), fingers toward +Y, thumb at -X, hoodie cuff at the wrist. Units = cm (~19 long);
origin = palm center on the skin surface. Fine skin ridges (0.45 mm apart, real spacing) come from a bump + tint shader.
Fingertip pads (cm): root["tips"]. One mesh plus the cuff: static, `k.join` works.
make(k, color='skin', crease='#D98C6C', cuff='yellow')"""
import math

import bpy

FINGERS = (   # base x, y -> tip x, y, radius base / tip, curl height
    (-3.0, 4.6, -3.9, 11.2, 0.95, 0.74, 1.5),
    (-1.0, 5.1, -1.2, 12.6, 0.97, 0.76, 1.3),
    (1.0, 4.9, 1.4, 11.8, 0.94, 0.73, 1.5),
    (2.9, 4.1, 3.9, 9.6, 0.82, 0.62, 1.7))
CREASES = (((-3.7, 1.2), (-1.8, 1.9), (0.6, 1.7), (2.6, 0.7), (3.7, -0.4)),
           ((-1.4, 4.0), (0.2, 3.1), (2.0, 2.7), (4.0, 2.6)),
           ((-3.6, 1.4), (-2.0, 0.4), (-1.1, -1.4), (-1.2, -2.6)))


def ridged(k, obj, color, dark, spacing=0.045, depth=0.35):
    """Skin with fingerprint-like ridges: distorted wave bands drive bump and a light tint."""
    m = k.mat(color).copy()
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    tc, w = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexWave")
    w.inputs["Scale"].default_value = 0.314 / spacing
    w.bands_direction = "DIAGONAL"
    w.inputs["Distortion"].default_value = 9.0
    w.inputs["Detail"].default_value = 0.0
    w.inputs["Detail Scale"].default_value = 0.05
    l.new(tc.outputs["Object"], w.inputs["Vector"])
    b = n.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = depth
    b.inputs["Distance"].default_value = spacing * 0.6
    l.new(w.outputs["Fac"], b.inputs["Height"])
    mx = n.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    from shortkit.style import PALETTE
    def rgb(c):
        c = PALETTE.get(c, c).lstrip("#")
        return tuple((int(c[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
    mx.inputs[6].default_value, mx.inputs[7].default_value = rgb(dark), rgb(color)
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.55
    l.new(w.outputs["Fac"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], mx.inputs[0])
    for p in [q for q in n if q.type == "BSDF_PRINCIPLED"]:
        l.new(mx.outputs[2], p.inputs["Base Color"])
        l.new(mx.outputs[2], p.inputs["Emission Color"])
        l.new(b.outputs["Normal"], p.inputs["Normal"])
    obj.data.materials.clear()
    obj.data.materials.append(m)


def _dist(x, y, line):
    best = 9e9
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        dx, dy = bx - ax, by - ay
        u = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - u * dx, y - ay - u * dy))
    return best


def make(k, color="skin", crease="#D98C6C", cuff="yellow"):
    root = k.empty(name="hand")
    tmp = k.empty(name="tmp")
    def ball(x, y, z, r, sz=None):
        k.add("sphere", color, loc=(x, y, z), size=(r, r, sz or r), parent=tmp, finish=False)
    tips = []
    for bx, by, tx, ty, r0, r1, h in FINGERS:
        pts, rs = [], []
        for i in range(9):
            u = i / 8
            z = -1.0 + h * u * u
            knuckle = 0.05 * math.cos(u * 3 * 2 * math.pi)
            pts.append((bx + (tx - bx) * u, by + (ty - by) * u, z))
            rs.append(r0 + (r1 - r0) * u + knuckle)
        k.tube(pts, rs, color, parent=tmp, sides=20, smooth=2)
        ball(*pts[-1], rs[-1])
        ball(bx, by - 0.3, -1.0, r0 * 1.05)
        tips.append((pts[-1][0], pts[-1][1] - 0.3, pts[-1][2] + rs[-1]))
    k.tube([(-2.6, -2.6, -0.9), (-4.3, -0.4, -0.5), (-5.9, 2.0, -0.1), (-6.7, 4.2, 0.4)], [1.5, 1.25, 1.0, 0.8], color, parent=tmp, sides=20, smooth=3)
    ball(-6.7, 4.2, 0.4, 0.82)
    tips.insert(0, (-6.7, 4.0, 1.2))
    for x, y, r, z, sz in ((-2.5, -2.0, 2.2, -1.0, 1.25), (2.05, -1.9, 1.95, -1.2, 1.1), (-1.7, 2.6, 2.2, -1.1, 1.0), (1.8, 2.3, 2.3, -1.1, 1.0),
                           (0, 0.4, 3.2, -1.25, 1.05), (0, -3.4, 2.5, -1.45, 1.2)):
        ball(x, y, z, r, sz)
    k.tube([(0, -3, -1.9), (0, -6, -2.0), (0, -9, -2.0)], [2.15, 2.1, 2.2], color, parent=tmp, sides=24)
    o = k.join(tmp)
    m = o.modifiers.new("rm", "REMESH")
    m.mode, m.voxel_size = "VOXEL", 0.15
    s = o.modifiers.new("sm", "SMOOTH")
    s.factor, s.iterations = 0.5, 14
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    vs = [tuple(v.co) for v in me.vertices]
    fs = [tuple(p.vertices) for p in me.polygons]
    bpy.data.objects.remove(o, do_unlink=True)
    out = []
    for x, y, z in vs:
        if z > -0.9 and y < 5:
            d = min(_dist(x, y, c) for c in CREASES)
            z -= 0.2 * math.exp(-(d / 0.17) ** 2)
        for bx, by, tx, ty, *_ in FINGERS:                       # finger joints
            for u in (0.04, 0.38, 0.7):
                jx, jy = bx + (tx - bx) * u, by + (ty - by) * u
                if abs(x - jx) < 0.9 and z > -1.0:
                    z -= 0.1 * math.exp(-((y - jy) / 0.13) ** 2)
        out.append((x, y, z))
    skin = k.mesh(out, fs, color, name="palm", parent=root, finish=False)
    for p in skin.data.polygons:
        p.use_smooth = True
    ridged(k, skin, color, crease)
    k.tube([(0, -6.6, -2.0), (0, -7.2, -2.0), (0, -13, -2.1)], [2.45, 2.8, 3.3], cuff, parent=root, sides=40)
    k.add("torus", cuff, loc=(0, -6.7, -2.0), rot=(90, 0, 0), size=1, parent=root, finish=False, major_radius=2.4, minor_radius=0.35)
    for i in range(32):
        a = 2 * math.pi * i / 32
        k.tube([(2.65 * math.cos(a), -7.0, -2.0 + 2.65 * math.sin(a)), (2.9 * math.cos(a), -8.4, -2.0 + 2.9 * math.sin(a))], 0.09, "#E0A800", parent=root, sides=6)
    root["tips"] = [c for t in tips for c in t]
    return root
