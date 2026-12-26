"""Underwater toolkit: `from water import Water` (see docs/kit-api.md). Cheap depth haze (no volumetrics), light rays, surface, bubbles, snow.
    w = Water(k)                                  # once, at the start
    w.mood(t, up, mid, down, near, far, sun, sun_color, rim, world, ease="constant")   # per set, at each cut
    w.finish()                                    # LAST line of build(): puts the haze on every material"""
import math
import random

import bpy
from mathutils import Vector

from looks._nodes import hex_rgb, new_mat, output


class Water:
    def __init__(self, k):
        self.k, self.rnd = k, random.Random(12)
        g = self.g = bpy.data.node_groups.new("haze", "ShaderNodeTree")
        g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
        g.interface.new_socket("Amount", in_out="INPUT", socket_type="NodeSocketFloat")
        g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
        n, l = g.nodes, g.links
        gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
        self.cols = {c: n.new("ShaderNodeRGB") for c in ("up", "mid", "down")}
        self.near, self.far = n.new("ShaderNodeValue"), n.new("ShaderNodeValue")
        geo, sep = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeSeparateXYZ")
        l.new(geo.outputs["Incoming"], sep.inputs[0])

        def rng(a, b, src):
            m = n.new("ShaderNodeMapRange")
            m.interpolation_type = "SMOOTHSTEP"
            m.inputs["From Min"].default_value, m.inputs["From Max"].default_value = a, b
            l.new(src, m.inputs["Value"])
            return m
        up, dn = rng(0.0, -0.75, sep.outputs["Z"]), rng(0.0, 0.75, sep.outputs["Z"])    # Incoming points to the camera
        prev = self.cols["mid"].outputs[0]
        for c, m in (("up", up), ("down", dn)):
            x = n.new("ShaderNodeMix")
            x.data_type = "RGBA"
            l.new(m.outputs["Result"], x.inputs[0])
            l.new(prev, x.inputs[6])
            l.new(self.cols[c].outputs[0], x.inputs[7])
            prev = x.outputs[2]
        em = n.new("ShaderNodeEmission")
        l.new(prev, em.inputs[0])
        cam, mr = n.new("ShaderNodeCameraData"), n.new("ShaderNodeMapRange")
        l.new(cam.outputs["View Distance"], mr.inputs["Value"])
        l.new(self.near.outputs[0], mr.inputs["From Min"])
        l.new(self.far.outputs[0], mr.inputs["From Max"])
        pw, mul = n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
        pw.operation, mul.operation = "POWER", "MULTIPLY"
        pw.inputs[1].default_value = 0.65
        l.new(mr.outputs["Result"], pw.inputs[0])
        l.new(pw.outputs[0], mul.inputs[0])
        l.new(gi.outputs["Amount"], mul.inputs[1])
        mix = n.new("ShaderNodeMixShader")
        l.new(mul.outputs[0], mix.inputs[0])
        l.new(gi.outputs["Shader"], mix.inputs[1])
        l.new(em.outputs[0], mix.inputs[2])
        l.new(mix.outputs[0], go.inputs[0])
        # backdrop: pure haze color, travels with the camera
        m, nt = new_mat("haze_dome")
        e = nt.nodes.new("ShaderNodeEmission")
        output(nt, e.outputs[0])
        d = k.add("sphere", "white", size=1500, finish=False, segments=48, ring_count=24)
        d.data.materials.clear()
        d.data.materials.append(m)
        d.visible_shadow = False
        for at in ("visible_diffuse", "visible_glossy"):
            setattr(d, at, False)
        c = d.constraints.new("COPY_LOCATION")
        c.target = k.cam
        self.rim = bpy.data.lights["rim"]
        self.bg = next(x for x in bpy.context.scene.world.node_tree.nodes if x.type == "BACKGROUND")

    def _k(self, idb, holder, path, val, t, ease):
        k, fr = self.k, self.k.f(t)
        setattr(holder, path, val)
        holder.keyframe_insert(path, frame=fr)
        ip = {"constant": "CONSTANT", "linear": "LINEAR"}[ease]
        for fc in k._fcurves(idb):
            for kp in fc.keyframe_points:
                if int(round(kp.co[0])) == fr:
                    kp.interpolation = ip

    def mood(self, t, up, mid, down, near, far, sun=2.0, sun_color="#D8F4FF", rim=1.0, world=0.4, ease="constant"):
        """Haze colors by view direction (up / level / down), haze from near to far (units), light mood. ease = motion until the next mood."""
        for c, h in zip(("up", "mid", "down"), (up, mid, down)):
            self._k(self.g, self.cols[c].outputs[0], "default_value", (*hex_rgb(h), 1), t, ease)
        self._k(self.g, self.near.outputs[0], "default_value", near, t, ease)
        self._k(self.g, self.far.outputs[0], "default_value", far, t, ease)
        s, wt = self.k.sun.data, bpy.context.scene.world.node_tree
        self._k(s, s, "energy", sun, t, ease)
        self._k(s, s, "color", hex_rgb(sun_color), t, ease)
        self._k(self.rim, self.rim, "energy", rim, t, ease)
        self._k(wt, self.bg.inputs[1], "default_value", world, t, ease)

    def additive(self, name, color, strength, fade="z", noise=0.0):
        """See-through light material. fade: 'z' = strong at the top (generated z), 'cone' = strong at the lamp end."""
        m, nt = new_mat(name)
        n, l = nt.nodes, nt.links
        tc, sep = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
        l.new(tc.outputs["Generated"], sep.inputs[0])
        pw = n.new("ShaderNodeMath")
        pw.operation, pw.inputs[1].default_value = "POWER", 1.8
        l.new(sep.outputs["Z"], pw.inputs[0])
        lw, inv = n.new("ShaderNodeLayerWeight"), n.new("ShaderNodeMath")
        lw.inputs[0].default_value = 0.35
        inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1.0
        l.new(lw.outputs["Facing"], inv.inputs[1])
        a = n.new("ShaderNodeMath")
        a.operation = "MULTIPLY"
        l.new(pw.outputs[0], a.inputs[0])
        l.new(inv.outputs[0], a.inputs[1])
        b = n.new("ShaderNodeMath")
        b.operation, b.inputs[1].default_value = "MULTIPLY", strength
        l.new(a.outputs[0], b.inputs[0])
        e, tr, add = n.new("ShaderNodeEmission"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeAddShader")
        e.inputs[0].default_value = (*hex_rgb(self.k.col(color)), 1)
        l.new(b.outputs[0], e.inputs[1])
        l.new(e.outputs[0], add.inputs[0])
        l.new(tr.outputs[0], add.inputs[1])
        output(nt, add.outputs[0])
        m.surface_render_method = "BLENDED"
        m["nohaze"] = 1
        return m

    def rays(self, o, n=9, length=26, spread=9, y=(3, 12), color="#C8F6FF", strength=0.35, t0=0, t1=1, parent=None):
        """Slanted sun shafts hanging down from o, gently swaying."""
        m, out = self.additive("rays", color, strength), []
        for i in range(n):
            r = self.rnd.uniform(0.35, 1.3)
            c = self.k.mesh([(q * math.cos(a), q * math.sin(a), z) for q, z in ((r, 0), (r * 2.6, -length)) for a in (2 * math.pi * j / 20 for j in range(20))],
                            [(j, (j + 1) % 20, 20 + (j + 1) % 20, 20 + j) for j in range(20)], m, finish=False, parent=parent)
            for p in c.data.polygons:
                p.use_smooth = True
            c.visible_shadow = False
            x, yy, ph = (i / max(1, n - 1) - 0.5) * 2 * spread, self.rnd.uniform(*y), self.rnd.uniform(0, 6)
            self.k.bake(c, t0, t1, lambda t, x=x, yy=yy, ph=ph: ((o[0] + x, o[1] + yy, o[2]), (0, 14 + 3 * math.sin(0.9 * t + ph), 0), None), step=3)
            out.append(c)
        return out

    def surface(self, o, half=60, n=90, amp=0.22, color="#4FC4EA", bright="#F2FFFF"):
        """The water surface seen from below: waves with a net of light."""
        from mathutils import noise
        k = self.k
        vs = [(x, y, amp * noise.noise(Vector((x * 0.55, y * 0.55, 3))) + 0.4 * amp * noise.noise(Vector((x * 1.9, y * 1.9, 7))))
              for j in range(n + 1) for i in range(n + 1) for x, y in ((half * (2 * i / n - 1) * abs(2 * i / n - 1) ** 0.6, half * (2 * j / n - 1) * abs(2 * j / n - 1) ** 0.6),)]
        fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
        m, nt = new_mat("surface")
        N, l = nt.nodes, nt.links
        tc, vo, ra, e = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeTexVoronoi"), N.new("ShaderNodeValToRGB"), N.new("ShaderNodeEmission")
        ns, ad = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeVectorMath")
        ns.inputs["Scale"].default_value = 0.8
        vo.feature = "DISTANCE_TO_EDGE"
        vo.inputs["Scale"].default_value = 0.75
        l.new(tc.outputs["Object"], ns.inputs["Vector"])
        l.new(tc.outputs["Object"], ad.inputs[0])
        l.new(ns.outputs["Color"], ad.inputs[1])
        l.new(ad.outputs[0], vo.inputs["Vector"])
        a, b = ra.color_ramp.elements
        a.position, a.color, b.position, b.color = 0.02, (*hex_rgb(bright), 1), 0.16, (*hex_rgb(color), 1)
        l.new(vo.outputs["Distance"], ra.inputs[0])
        l.new(ra.outputs[0], e.inputs[0])
        output(nt, e.outputs[0])
        s = k.mesh(vs, fs, m, loc=o, finish=False)
        for p in s.data.polygons:
            p.use_smooth = True
        s.visible_shadow = False
        return s

    def specks(self, o, n, box, t0, t1, color="#CFEFFF", size=0.02, strength=1.2, vel=(0, 0, 0.8), parent=None):
        """Marine snow: one glowing mesh drifting with vel (relative to o)."""
        vs, fs, r = [], [], self.rnd
        for _ in range(n):
            q, s, b = Vector([r.uniform(*c) for c in box]), r.uniform(0.4, 1.4) * size, len(vs)
            vs += [q + Vector(e) * s for e in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
            fs += [(b + a, b + c, b + d) for a, c, d in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
        m = self.k.mesh(vs, fs, self.k.glow(color, strength), loc=o, finish=False, parent=parent)
        m.visible_shadow = False
        self.k.bake(m, t0, t1, lambda t: (tuple(Vector(o) + Vector(vel) * (t - t0)), None, None), step=3, hide_before=True, hide_after=True)
        return m

    def bubbles(self, fn, t0, t1, n=26, rise=1.7, spread=0.5, size=0.09, life=1.6, warm=0.8):
        """Bubble trail: fn(t) -> emitter position. Bubbles wobble upwards and grow. warm = trail that exists already at t0."""
        k, r = self.k, self.rnd
        if not hasattr(self, "_bub"):
            b = k.group(k.add("sphere", k.glass("#DFF8FF", 0.32), loc=(0, 0, -900), size=1, finish=False, segments=16, ring_count=10),
                        k.add("sphere", k.glow("white", 1.6), loc=(-0.35, -0.72, -899.55), size=0.2, finish=False, segments=8, ring_count=6), loc=(0, 0, -900))
            self._bub = k.join(b)
        for i in range(n):
            b0 = t0 - warm + (t1 - t0 + warm) * i / n
            p = Vector(fn(max(t0, b0)))
            off = Vector((r.uniform(-1, 1), r.uniform(-0.6, 0.6), r.uniform(-0.5, 0.5))) * spread
            s, ph = size * r.uniform(0.35, 1.5), r.uniform(0, 6)
            o = k.clone(self._bub, size=s)
            o.visible_shadow = False

            def path(t, p=p, off=off, s=s, ph=ph, b0=b0):
                u = t - b0
                return tuple(p + off * (1 + 0.5 * u) + Vector((0.09 * math.sin(6 * t + ph), 0, rise * u))), None, max(1e-4, s * min(1, 5 * u) * (u < life))
            k.bake(o, max(t0, b0), min(t1, b0 + life), path, step=2, hide_before=True, hide_after=True)

    def light(self, kind, color, keys, loc=(0, 0, 0), parent=None, size=0.1, angle=50, rot=(0, 0, 0), shadow=True):
        """Lamp with energy keys [(t, watt, ease)]. kind: POINT | SPOT."""
        d = bpy.data.lights.new("lamp", kind)
        d.color, d.shadow_soft_size, d.use_shadow = hex_rgb(self.k.col(color)), size, shadow
        if kind == "SPOT":
            d.spot_size, d.spot_blend = math.radians(angle), 0.6
        o = bpy.data.objects.new("lamp", d)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler = loc, [math.radians(a) for a in rot]
        if parent:
            o.parent = parent
        for t, e, ease in keys:
            self._k(d, d, "energy", e, t, ease)
        return o

    def finish(self):
        """Insert the haze before the output of every material except titles, glass and light shafts."""
        hud = getattr(self.k, "_hud_root", None)
        skip = {s.material for o in (hud.children_recursive if hud else []) for s in o.material_slots}
        for m in bpy.data.materials:
            if not m.use_nodes or m in skip or m.get("nohaze") or m.name.startswith(("glass", "Dots")):
                continue
            nt = m.node_tree
            out = next((x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"), None)
            if not out or not out.inputs[0].links:
                continue
            src = out.inputs[0].links[0].from_socket
            g = nt.nodes.new("ShaderNodeGroup")
            g.node_tree = self.g
            g.inputs["Amount"].default_value = 0.6 if m.name.startswith("glow") else 1.0
            nt.links.new(src, g.inputs["Shader"])
            nt.links.new(g.outputs[0], out.inputs[0])
