"""Blender 3D toolkit (runs INSIDE Blender). Every video is a full 3D scene.
Scenes define `build(k)`; API reference: docs/kit-api.md (read that, not this file).

Design: semantic colors -> the active LOOK (blender/looks/*.py) decides shading, so models and
scenes stay reusable and consistent while the style can be swapped in one line.
"""
from __future__ import annotations

import importlib
import importlib.util
import json
import math
import random
import re
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shortkit import style as S  # noqa: E402

from looks._nodes import hex_rgb, new_mat, output  # noqa: E402

LIB = ROOT / "models3d" / "library"
GEN = ROOT / "models3d" / "generators"
FONT = ROOT / "assets" / "fonts" / "SKDisplay.ttf"
HIDDEN = 1e-4


def _norm(w):
    return re.sub(r"[^0-9a-zäöüß]", "", w.lower())


def german(x, decimals=0):
    s = f"{x:,.{decimals}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def _vec(v):
    return Vector(v) if not isinstance(v, Vector) else v


EASES = {
    "out": ("CUBIC", "EASE_OUT"), "in": ("CUBIC", "EASE_IN"), "inout": ("CUBIC", "EASE_IN_OUT"),
    "pop": ("BACK", "EASE_OUT"), "bounce": ("BOUNCE", "EASE_OUT"), "elastic": ("ELASTIC", "EASE_OUT"),
    "expo": ("EXPO", "EASE_OUT"), "linear": ("LINEAR", "AUTO"), "constant": ("CONSTANT", "AUTO"),
    "sine": ("SINE", "EASE_IN_OUT"),
}


class Kit:
    def __init__(self, fps, frames, res, look="toon", timings=None, quality="final"):
        self.fps, self.frames, self.quality = fps, frames, quality
        self.duration = frames / fps
        self.timings = timings or {"segments": []}
        self.cues, self.events, self.warnings = [], [], []
        self.shots, self.shakes = [], []
        self._mats, self._counters = {}, []
        sc = bpy.context.scene
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        sc.frame_start, sc.frame_end = 1, frames
        sc.render.fps = fps
        sc.render.resolution_x, sc.render.resolution_y = res
        sc.render.resolution_percentage = 100
        sc.render.film_transparent = False
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 93
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
        sc.render.engine = "BLENDER_EEVEE"
        sc.render.use_motion_blur = True
        sc.render.motion_blur_shutter = 0.25
        sc.render.motion_blur_position = "START"   # no smear across hard cuts
        sd = bpy.data.lights.new("sun", "SUN")
        self.sun = bpy.data.objects.new("sun", sd)
        self.sun.rotation_euler = [math.radians(a) for a in (48, 12, 28)]
        sc.collection.objects.link(self.sun)
        cd = bpy.data.cameras.new("cam")
        cd.clip_start, cd.clip_end = 0.05, 4000
        self.cam = bpy.data.objects.new("cam", cd)
        sc.collection.objects.link(self.cam)
        sc.camera = self.cam
        self.aim = bpy.data.objects.new("aim", None)
        sc.collection.objects.link(self.aim)
        c = self.cam.constraints.new("TRACK_TO")
        c.target, c.track_axis, c.up_axis = self.aim, "TRACK_NEGATIVE_Z", "UP_Y"
        self.cam.location = (0, -10, 2)
        self.look_name = look
        self.look = importlib.import_module(f"looks.{look}")
        self.look.setup(self)
        bpy.app.handlers.frame_change_pre.clear()
        bpy.app.handlers.frame_change_pre.append(self._update_counters)

    # ================================================================ time
    def f(self, t):
        return 1 + int(round(t * self.fps))

    def seg(self, sid):
        """(start, end) seconds of a script segment."""
        for s in self.timings["segments"]:
            if s["id"] == sid:
                return s["start"], s["end"]
        raise KeyError(f"segment {sid}")

    def t(self, word, nth=1, seg=None, offset=0.0):
        """Time (s) when `word` is spoken. seg restricts the search to one segment."""
        target, n = _norm(word), 0
        for s in self.timings["segments"]:
            if seg and s["id"] != seg:
                continue
            for u in s["units"]:
                if _norm(u["display"]) == target or _norm(u["spoken"]) == target or \
                        _norm(u["display"]).startswith(target):
                    n += 1
                    if n == nth:
                        return max(0.0, u["start"] + offset)
        raise KeyError(f"word '{word}' #{nth} not found" + (f" in {seg}" if seg else ""))

    def _event(self, t, what):
        self.events.append((t, what))

    def sfx(self, name, t, db=0.0):
        if name:
            self.cues.append({"t": round(max(0, t), 3), "name": name, "db": db})

    # ================================================================ materials
    def col(self, c):
        return S.PALETTE.get(c, c)

    def mat(self, color):
        """Look-shaded material for a palette name or hex."""
        h = self.col(color)
        if h not in self._mats:
            m, nt = new_mat(f"mat_{h}")
            m.diffuse_color = (*hex_rgb(h), 1)
            rgb = nt.nodes.new("ShaderNodeRGB")
            rgb.outputs[0].default_value = (*hex_rgb(h), 1)
            output(nt, self.look.shade(self, nt, rgb.outputs[0], "obj"))
            self._mats[h] = m
        return self._mats[h]

    def pattern(self, c1, c2, kind="noise", scale=3.0, amount=0.5, detail=3.0, seed=0, stripes_axis="Z"):
        """Two-color look-shaded material: kind noise (continents, camo, spots), stripes, checker.
        amount = share of c2 (0..1). Use: obj.data.materials.clear(); obj.data.materials.append(k.pattern(...))
        or k.add(..., color=k.pattern(...))."""
        key = ("pat", self.col(c1), self.col(c2), kind, scale, amount, detail, seed, stripes_axis)
        if key in self._mats:
            return self._mats[key]
        m, nt = new_mat(f"pat_{kind}")
        m.diffuse_color = (*hex_rgb(self.col(c1)), 1)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        e0, e1 = ramp.color_ramp.elements
        e0.color, e1.color = (*hex_rgb(self.col(c1)), 1), (*hex_rgb(self.col(c2)), 1)
        if kind == "noise":
            tex = nt.nodes.new("ShaderNodeTexNoise")
            tex.inputs["Scale"].default_value = scale
            tex.inputs["Detail"].default_value = detail
            if "W" in tex.inputs:
                tex.noise_dimensions = "4D"
                tex.inputs["W"].default_value = seed * 1.37
            nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
            fac = tex.outputs["Fac"]
            e1.position = 0.5 + (0.5 - amount) * 0.25
        elif kind == "stripes":
            tex = nt.nodes.new("ShaderNodeTexWave")
            tex.inputs["Scale"].default_value = scale
            tex.bands_direction = stripes_axis
            nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
            fac = tex.outputs["Fac"]
            e1.position = 1 - amount
        else:
            tex = nt.nodes.new("ShaderNodeTexChecker")
            tex.inputs["Scale"].default_value = scale
            nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
            fac = tex.outputs["Fac"]
            e1.position = 0.5
        nt.links.new(fac, ramp.inputs[0])
        output(nt, self.look.shade(self, nt, ramp.outputs[0], "obj"))
        self._mats[key] = m
        return m

    def glow(self, color, strength=4.0):
        """Emissive material (lamps, stars, lasers, highlights) in any look."""
        key = ("glow", self.col(color), strength)
        if key not in self._mats:
            m, nt = new_mat(f"glow_{color}")
            e = nt.nodes.new("ShaderNodeEmission")
            e.inputs[0].default_value = (*hex_rgb(self.col(color)), 1)
            e.inputs[1].default_value = strength
            output(nt, e.outputs[0])
            self._mats[key] = m
        return self._mats[key]

    def sign(self, color):
        """Bright readable material for text/signs: full color facing the camera, darker sides."""
        key = ("sign", self.col(color))
        if key not in self._mats:
            m, nt = new_mat(f"sign_{color}")
            base = hex_rgb(self.col(color))
            lw = nt.nodes.new("ShaderNodeLayerWeight")
            lw.inputs[0].default_value = 0.5
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs[6].default_value = (*base, 1)
            mix.inputs[7].default_value = (*[c * 0.45 for c in base], 1)
            nt.links.new(lw.outputs["Facing"], mix.inputs[0])
            e = nt.nodes.new("ShaderNodeEmission")
            nt.links.new(mix.outputs[2], e.inputs[0])
            output(nt, e.outputs[0])
            self._mats[key] = m
        return self._mats[key]

    def flat(self, color):
        """Unlit flat color (backgrounds, decals)."""
        return self.glow(color, 1.0)

    def glass(self, color="sky", alpha=0.3):
        """See-through look-shaded material (cockpit canopies, windows, jars). alpha = opacity 0..1.
        Use with finish=False on k.add (no ink outline on the glass)."""
        key = ("glass", self.col(color), alpha)
        if key not in self._mats:
            m, nt = new_mat(f"glass_{color}")
            m.diffuse_color = (*hex_rgb(self.col(color)), alpha)
            rgb = nt.nodes.new("ShaderNodeRGB")
            rgb.outputs[0].default_value = (*hex_rgb(self.col(color)), 1)
            shaded = self.look.shade(self, nt, rgb.outputs[0], "obj")
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mix = nt.nodes.new("ShaderNodeMixShader")
            mix.inputs[0].default_value = alpha
            nt.links.new(tr.outputs[0], mix.inputs[1])
            nt.links.new(shaded, mix.inputs[2])
            output(nt, mix.outputs[0])
            for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND"),
                              ("use_backface_culling", False), ("show_transparent_back", True)):
                if hasattr(m, attr):
                    try:
                        setattr(m, attr, val)
                    except Exception:
                        pass
            self._mats[key] = m
        return self._mats[key]

    def outline(self, obj, thickness):
        """Inverted-hull ink outline (used by toon look; available to all)."""
        if obj.type not in ("MESH", "CURVE", "FONT") or thickness <= 0:
            return
        if "ink" not in self._mats:
            m, nt = new_mat("ink")
            emi = nt.nodes.new("ShaderNodeEmission")
            emi.inputs[0].default_value = (*hex_rgb(S.PALETTE["ink"]), 1)
            lp = nt.nodes.new("ShaderNodeLightPath")
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mix = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs[0])
            nt.links.new(emi.outputs[0], mix.inputs[1])
            nt.links.new(tr.outputs[0], mix.inputs[2])
            output(nt, mix.outputs[0])
            m.use_backface_culling = True
            self._mats["ink"] = m
        obj.data.materials.append(self._mats["ink"])
        mod = obj.modifiers.new("ink", "SOLIDIFY")
        mod.thickness = -thickness
        mod.use_flip_normals = True
        mod.material_offset = len(obj.data.materials) - 1
        mod.use_rim = False

    def paint(self, obj, color, kind="mesh", size=1.0, finish=True):
        """Give obj (+children) the look's material for `color`."""
        for o in [obj] + list(obj.children_recursive):
            if o.type not in ("MESH", "CURVE", "FONT"):
                continue
            o.data.materials.clear()
            o.data.materials.append(color if isinstance(color, bpy.types.Material) else self.mat(color))
            if finish:
                self.look.finish(self, o, kind, size)
        return obj

    # ================================================================ objects
    def add(self, kind="cube", color="blue", loc=(0, 0, 0), size=1.0, rot=(0, 0, 0), parent=None,
            name=None, finish=True, **kw):
        """kind: cube sphere ico cylinder cone torus plane. size: scalar or (x,y,z) half-extents."""
        ops = bpy.ops.mesh
        d = self.look.DETAIL
        if kind == "sphere":
            kw.setdefault("segments", d["sphere"][0])
            kw.setdefault("ring_count", d["sphere"][1])
        if kind in ("cylinder", "cone"):
            kw.setdefault("vertices", d["cyl"])
        fn = {"cube": ops.primitive_cube_add, "sphere": ops.primitive_uv_sphere_add,
              "ico": ops.primitive_ico_sphere_add, "cylinder": ops.primitive_cylinder_add,
              "cone": ops.primitive_cone_add, "torus": ops.primitive_torus_add,
              "plane": ops.primitive_plane_add}[kind]
        # the operator is slow in big scenes (~50 ms): run it once per shape, then copy the mesh data
        key = (kind, tuple(sorted(kw.items())))
        cache = self.__dict__.setdefault("_prims", {})
        if key not in cache:
            fn(**kw)
            tmp = bpy.context.active_object
            cache[key] = tmp.data.copy()
            cache[key].use_fake_user = True
            bpy.data.objects.remove(tmp, do_unlink=True)
        o = bpy.data.objects.new(kind.capitalize(), cache[key].copy())
        bpy.context.scene.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = [math.radians(a) for a in rot]
        if name:
            o.name = name
        o.scale = (size,) * 3 if isinstance(size, (int, float)) else size
        if d["smooth"] and kind in ("sphere", "cylinder", "cone", "torus"):
            for p in o.data.polygons:
                p.use_smooth = True
        if parent:
            o.parent = parent
        s = size if isinstance(size, (int, float)) else max(size)
        return self.paint(o, color, kind, s, finish)

    def mesh(self, verts, faces, color="blue", loc=(0, 0, 0), name="mesh", parent=None, finish=True):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
        me.update()
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        o.location = loc
        if parent:
            o.parent = parent
        return self.paint(o, color, "mesh", 1.0, finish)

    def text(self, body, color="white", loc=(0, 0, 0), size=1.0, extrude=0.12, rot=(90, 0, 0),
             align="CENTER", outline=True, parent=None, face=True):
        """3D text ('\\n' = new line). face=True: always turns toward the camera (billboard).
        Outline = ink hull (readable on any background)."""
        bpy.ops.object.text_add(location=loc, rotation=[math.radians(a) for a in rot])
        o = bpy.context.active_object
        o.data.body = body
        if FONT.exists():
            o.data.font = bpy.data.fonts.load(str(FONT), check_existing=True)
        o.data.size = size
        o.data.extrude = extrude * size
        o.data.bevel_depth = 0.012 * size
        o.data.align_x, o.data.align_y = align, "CENTER"
        if parent:
            o.parent = parent
        o.data.materials.append(self.sign(color))
        if outline:
            self.outline(o, 0.035 * size)
        if face:
            c = o.constraints.new("TRACK_TO")
            c.target, c.track_axis, c.up_axis = self.cam, "TRACK_Z", "UP_Y"
        return o

    def orient(self, obj, direction, up_roll=0.0):
        """Rotate obj so its local +Z points along `direction` (e.g. a surface normal)."""
        q = Vector((0, 0, 1)).rotation_difference(_vec(direction).normalized())
        obj.rotation_mode = "QUATERNION"
        obj.rotation_quaternion = q
        return obj

    def group(self, *objs, loc=(0, 0, 0), name="group"):
        e = bpy.data.objects.new(name, None)
        e.location = loc
        bpy.context.scene.collection.objects.link(e)
        for o in objs:
            o.parent = e
            o.location = Vector(o.location) - Vector(loc)
        return e

    def empty(self, loc=(0, 0, 0), name="pivot", parent=None):
        e = bpy.data.objects.new(name, None)
        e.location = loc
        bpy.context.scene.collection.objects.link(e)
        if parent:
            e.parent = parent
        return e

    def model(self, name, color=None, loc=(0, 0, 0), size=1.0, rot=(0, 0, 0), **params):
        """models3d/generators/<name>.py (make(k, **params)) or library/<name>.glb|obj|fbx|blend.
        Returns a root object placed at loc, scaled by size."""
        gen = GEN / f"{name}.py"
        if gen.exists():
            spec = importlib.util.spec_from_file_location(f"gen_{name}", gen)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            if color is not None:
                params["color"] = color
            root = mod.make(self, **params)
        else:
            for ext in ("glb", "gltf", "obj", "fbx", "blend"):
                p = LIB / f"{name}.{ext}"
                if p.exists():
                    break
            else:
                raise FileNotFoundError(f"no generator or library model '{name}'")
            before = set(bpy.data.objects)
            if ext in ("glb", "gltf"):
                bpy.ops.import_scene.gltf(filepath=str(p))
            elif ext == "obj":
                bpy.ops.wm.obj_import(filepath=str(p))
            elif ext == "fbx":
                bpy.ops.import_scene.fbx(filepath=str(p))
            else:
                with bpy.data.libraries.load(str(p)) as (src, dst):
                    dst.objects = src.objects
                for o in dst.objects:
                    bpy.context.scene.collection.objects.link(o)
            new = [o for o in bpy.data.objects if o not in before]
            root = self.empty(name=name)
            for o in new:
                if o.parent is None:
                    o.parent = root
                if o.type == "MESH":
                    self._restyle(o, color)
        root.location = loc
        root.scale = (size,) * 3 if isinstance(size, (int, float)) else size
        root.rotation_euler = [math.radians(a) for a in rot]
        return root

    def _restyle(self, o, color):
        """Imported mesh -> look materials (keeps each slot's base color, snapped to palette unless color given)."""
        cols = []
        for slot in o.material_slots:
            m = slot.material
            c = m.diffuse_color[:3] if m else (0.5, 0.5, 0.5)
            if m and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED":
                        c = n.inputs["Base Color"].default_value[:3]
            cols.append(c)
        o.data.materials.clear()
        for c in cols or [(0.5, 0.5, 0.5)]:
            if color:
                o.data.materials.append(self.mat(color))
            else:
                h = min(S.PALETTE.values(), key=lambda q: sum((a - b) ** 2 for a, b in zip(hex_rgb(q), c)))
                o.data.materials.append(self.mat(h))
        self.look.finish(self, o, "mesh", 1.0)

    # ================================================================ crowds, paths, effects
    def tube(self, pts, r=0.05, color="ink", parent=None, sides=8, finish=False, smooth=0):
        """Smooth tube through points. r = radius or one radius per point (handles, smiles, cracks, wires).
        smooth = extra points per span (rounded curve through the points)."""
        pts = [_vec(p) for p in pts]
        if smooth:
            q = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
            out = []
            for i in range(1, len(q) - 2):
                a, b, c, d = q[i - 1:i + 3]
                for j in range(smooth + 1):
                    u = j / (smooth + 1)
                    out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
            if not isinstance(r, (int, float)):
                r = [r[i] + (r[i + 1] - r[i]) * j / (smooth + 1) for i in range(len(r) - 1) for j in range(smooth + 1)] + [r[-1]]
            pts = out + [pts[-1]]
        n = len(pts)
        rs = [r] * n if isinstance(r, (int, float)) else list(r)
        verts, faces = [], []
        up = None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            if up is None:
                up = d.orthogonal().normalized()
            up = (up - d * up.dot(d)).normalized()
            sd = d.cross(up)
            for j in range(sides):
                a = 2 * math.pi * j / sides
                verts.append(p + (up * math.cos(a) + sd * math.sin(a)) * rs[i])
        for i in range(n - 1):
            for j in range(sides):
                a, b = i * sides + j, i * sides + (j + 1) % sides
                faces.append((a, b, b + sides, a + sides))
        faces += [tuple(range(sides - 1, -1, -1)), tuple(range((n - 1) * sides, n * sides))]
        o = self.mesh(verts, faces, color, name="tube", parent=parent, finish=finish)
        for poly in o.data.polygons:
            poly.use_smooth = len(poly.vertices) == 4
        return o

    def join(self, root):
        """Merge a static model into ONE mesh object (keeps materials, drops pivots): fast to render and clone."""
        import bmesh
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        inv = root.matrix_world.inverted()
        bm, mats = bmesh.new(), []
        objs = [root] + list(root.children_recursive)
        for o in objs:
            if o.type not in ("MESH", "FONT", "CURVE"):
                continue
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
            me.transform(inv @ o.matrix_world)
            slots = [s.material for s in o.material_slots] or [None]
            idx = []
            for m in slots:
                if m not in mats:
                    mats.append(m)
                idx.append(mats.index(m))
            for poly in me.polygons:
                poly.material_index = idx[min(poly.material_index, len(idx) - 1)]
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        me = bpy.data.meshes.new(root.name + "_joined")
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        out = bpy.data.objects.new(root.name + "_joined", me)
        out.matrix_world = root.matrix_world.copy()
        bpy.context.scene.collection.objects.link(out)
        for o in reversed(objs):
            bpy.data.objects.remove(o, do_unlink=True)
        return out

    def clone(self, obj, loc=(0, 0, 0), size=1.0, rot=(0, 0, 0), parent=None):
        """Linked copy of a single mesh object (see join): hundreds of clones cost almost no memory."""
        o = bpy.data.objects.new(obj.name, obj.data)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.scale = loc, (size,) * 3 if isinstance(size, (int, float)) else size
        o.rotation_euler = [math.radians(a) for a in rot]
        if parent:
            o.parent = parent
        return o

    def bake(self, obj, t0, t1, fn, step=1, hide_before=False, hide_after=False):
        """Free-form motion: fn(t) -> (loc, rot_deg, scale), sampled every `step` frames from t0 to t1 and held after.
        Any item may be None (not animated). For orbits, vortices, springs, physics."""
        obj.rotation_mode = "XYZ"
        f0, f1 = self.f(t0), max(self.f(t0) + 1, self.f(t1))
        frs = list(range(f0, f1, step)) + [f1]
        rows = [fn((fr - 1) / self.fps) for fr in frs]
        chans = []
        for ci, path in enumerate(("location", "rotation_euler", "scale")):
            if rows[0][ci] is None:
                continue
            vals = []
            for r in rows:
                v = r[ci]
                if isinstance(v, (int, float)):
                    v = (v,) * 3
                vals.append([math.radians(x) for x in v] if ci == 1 else [x if ci != 2 else max(x, HIDDEN) for x in v])
            chans.append((path, vals))
        if (hide_before or hide_after) and not any(p == "scale" for p, _ in chans):
            chans.append(("scale", [self._scale(obj)] * len(rows)))
        for path, vals in chans:
            fx, vv = list(frs), [list(v) for v in vals]
            ip = [1] * (len(fx) - 1) + [0]
            if path == "scale" and hide_before and f0 > 1:
                fx, vv, ip = [min(1, f0 - 1), f0 - 1] + fx, [[HIDDEN] * 3] * 2 + vv, [0, 0] + ip
                if fx[0] == fx[1]:
                    fx, vv, ip = fx[1:], vv[1:], ip[1:]
            if path == "scale" and hide_after:
                fx, vv, ip = fx + [f1 + 1], vv + [[HIDDEN] * 3], ip + [0]
            old = {i: self._fcurve(obj, path, i) for i in range(3)}
            if any(old.values()):                       # append to existing animation
                for fr, v, i_ in zip(fx, vv, ip):
                    setattr(obj, path, v)
                    obj.keyframe_insert(path, frame=fr)
                    self._ease_at(obj, fr, "linear" if i_ else "constant")
                continue
            setattr(obj, path, vv[0])
            obj.keyframe_insert(path, frame=fx[0])
            for i in range(3):
                fc = self._fcurve(obj, path, i)
                kps = fc.keyframe_points
                kps.add(len(fx) - len(kps))
                co = [0.0] * (2 * len(fx))
                co[0::2], co[1::2] = [float(x) for x in fx], [v[i] for v in vv]
                kps.foreach_set("co", co)
                for kp, i_ in zip(kps, ip):
                    kp.interpolation = "LINEAR" if i_ else "CONSTANT"
                fc.update()
        return obj

    def fly(self, obj, t0, t1, vel, spin=(0, 0, 0), gravity=9.8, floor=None, bounce=0.35, loc=None, rest=0.0,
            hide_before=False, hide_after=False, step=1):
        """Ballistic physics: starts at loc with vel (units/s) and spin (deg/s); bounces and settles on z = floor + rest."""
        p, v = Vector(loc if loc is not None else obj.location), _vec(vel).copy()
        r = [math.degrees(a) for a in obj.rotation_euler]
        sp, dt, path = list(spin), 1 / (self.fps * 4), []
        t = t0
        while t <= t1 + 2 / self.fps:
            path.append((tuple(p), tuple(r)))
            for _ in range(4):
                v.z -= gravity * dt
                p += v * dt
                r = [a + b * dt for a, b in zip(r, sp)]
                if floor is not None and p.z < floor + rest and v.z < 0:
                    p.z = floor + rest
                    v = Vector((v.x * 0.55, v.y * 0.55, -v.z * bounce if v.z < -0.8 else 0))
                    sp = [a * 0.4 for a in sp]
            t += 1 / self.fps

        def fn(tt):
            a = path[min(len(path) - 1, max(0, int(round((tt - t0) * self.fps))))]
            return a[0], a[1], None
        return self.bake(obj, t0, t1, fn, step=step, hide_before=hide_before, hide_after=hide_after)

    def dissolve(self, root, t0, t1, z0, z1, keep="below", edge="sky", edge_width=0.05, strength=6.0):
        """Scan-line reveal: a horizontal cut travels from world z0 to z1; only the part below/above it is visible.
        Run it with keep="below" on one object and keep="above" on another to transform one into the other."""
        done = {}
        for o in [root] + list(root.children_recursive):
            if o.type != "MESH":
                continue
            for slot in o.material_slots:
                src = slot.material
                if src is None:
                    continue
                if src.name not in done:
                    m = src.copy()
                    nt = m.node_tree
                    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
                    shader = out.inputs[0].links[0].from_socket
                    geo, sep = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ")
                    nt.links.new(geo.outputs["Position"], sep.inputs[0])
                    val = nt.nodes.new("ShaderNodeValue")
                    for t, z in ((t0, z0), (t1, z1)):
                        val.outputs[0].default_value = z
                        val.outputs[0].keyframe_insert("default_value", frame=self.f(t))

                    def math_node(op, a, b):
                        n = nt.nodes.new("ShaderNodeMath")
                        n.operation = op
                        for i, x in enumerate((a, b)):
                            if isinstance(x, (int, float)):
                                n.inputs[i].default_value = x
                            else:
                                nt.links.new(x, n.inputs[i])
                        return n.outputs[0]
                    d = math_node("SUBTRACT", val.outputs[0], sep.outputs["Z"])     # > 0 below the cut
                    if keep == "above":
                        d = math_node("MULTIPLY", d, -1.0)
                    hot, vis = math_node("LESS_THAN", d, edge_width), math_node("GREATER_THAN", d, 0.0)
                    em = nt.nodes.new("ShaderNodeEmission")
                    em.inputs[0].default_value = (*hex_rgb(self.col(edge)), 1)
                    em.inputs[1].default_value = strength
                    m1, m2 = nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeMixShader")
                    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
                    nt.links.new(hot, m1.inputs[0])
                    nt.links.new(shader, m1.inputs[1])
                    nt.links.new(em.outputs[0], m1.inputs[2])
                    nt.links.new(vis, m2.inputs[0])
                    nt.links.new(tr.outputs[0], m2.inputs[1])
                    nt.links.new(m1.outputs[0], m2.inputs[2])
                    nt.links.new(m2.outputs[0], out.inputs[0])
                    done[src.name] = m
                slot.link = "OBJECT"
                slot.material = done[src.name]
        self._event(t0, "dissolve")
        return root

    def points(self, mesh_obj, n=1200, size=0.02, color="sky", strength=5.0, seed=1):
        """Point-cloud ghost of a mesh object (from join): n tiny glowing crystals on its surface, as one object."""
        rnd = random.Random(seed)
        me = mesh_obj.data
        polys = list(me.polygons)
        pick = rnd.choices(polys, weights=[p.area for p in polys], k=n)
        verts, faces = [], []
        for p in pick:
            vs = [me.vertices[i].co for i in p.vertices]
            if len(vs) == 4:
                u, w = rnd.random(), rnd.random()
                c = vs[0].lerp(vs[1], u).lerp(vs[3].lerp(vs[2], u), w)
            else:
                j, u = rnd.randrange(1, len(vs) - 1), math.sqrt(rnd.random())
                c = vs[0].lerp(vs[j].lerp(vs[j + 1], rnd.random()), u)
            s, b = size * rnd.uniform(0.6, 1.3), len(verts)
            verts += [c + Vector(d) * s for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
            faces += [(b + a, b + c_, b + d) for a, c_, d in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4),
                                                             (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
        o = self.mesh(verts, faces, self.glow(color, strength), name="points", finish=False)
        o.matrix_world = mesh_obj.matrix_world.copy()
        o.visible_shadow = False
        return o

    # ================================================================ stages
    def stage(self, origin=(0, 0, 0), kind="cyc", color="blue", size=1.0, horizon=None):
        """Backdrop set at origin. kind: cyc (studio floor + curved wall behind, takes shadows),
        sky (flat colored dome), space (dark dome + stars). Build distant sets for different
        scales and cut between them with shots. Returns handle; handle.color(t, c) snaps color.
        horizon (sky only): second color at the horizon, blending up into `color`."""
        o = Vector(origin)
        st = _Stage(self, o)
        rad = (130 if kind == "cyc" else 200) * size
        for po, pr in getattr(self, "_stage_domes", []):
            if (po - o).length < pr + rad:
                self.warnings.append(f"stage at {tuple(o)} overlaps stage at {tuple(po)}: needs >= {pr + rad:.0f} "
                                     "units distance (domes would show in each other's shots)")
        self._stage_domes = getattr(self, "_stage_domes", []) + [(o.copy(), rad)]
        if kind == "cyc":
            m, bnt = new_mat("backdrop")
            rgb = bnt.nodes.new("ShaderNodeRGB")
            rgb.outputs[0].default_value = (*hex_rgb(self.col(color)), 1)
            output(bnt, self.look.shade(self, bnt, rgb.outputs[0], "backdrop"))
            r = 8 * size
            prof = [(-60 * size, 0.0)]
            for i in range(13):
                a = math.radians(90 * i / 12)
                prof.append((r * math.sin(a), r - r * math.cos(a)))
            prof.append((r, 80 * size))
            w = 90 * size
            verts, faces = [], []
            for y, z in prof:
                verts += [(-w, y + 6 * size, z), (w, y + 6 * size, z)]
            for i in range(len(prof) - 1):
                a = 2 * i
                faces.append((a, a + 1, a + 3, a + 2))
            obj = self.mesh(verts, faces, "white", loc=o, name="cyc", finish=False)
            for p in obj.data.polygons:
                p.use_smooth = True
            obj.data.materials.clear()
            obj.data.materials.append(m)
            st.rgbs.append((rgb, 1.0))
            # matching unlit dome so the camera never sees past the backdrop
            bpy.ops.mesh.primitive_uv_sphere_add(radius=130 * size, location=o, segments=24, ring_count=12)
            dome = bpy.context.active_object
            dm, dnt = new_mat("cyc_dome")
            de = dnt.nodes.new("ShaderNodeEmission")
            drgb = dnt.nodes.new("ShaderNodeRGB")
            dim = getattr(self.look, "DOME_DIM", 1.0)
            drgb.outputs[0].default_value = (*[c * dim for c in hex_rgb(self.col(color))], 1)
            dnt.links.new(drgb.outputs[0], de.inputs[0])
            output(dnt, de.outputs[0])
            dome.data.materials.append(dm)
            dome.visible_shadow = False
            st.rgbs.append((drgb, dim))
        else:
            dome_col = self.col(color if kind == "sky" else "space")
            bpy.ops.mesh.primitive_uv_sphere_add(radius=200 * size, location=o, segments=32, ring_count=16)
            dome = bpy.context.active_object
            m, nt = new_mat("dome")
            e = nt.nodes.new("ShaderNodeEmission")
            rgb = nt.nodes.new("ShaderNodeRGB")
            rgb.outputs[0].default_value = (*hex_rgb(dome_col), 1)
            nt.links.new(rgb.outputs[0], e.inputs[0])
            if horizon:
                tc, sep = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
                mr, mx = nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMix")
                mr.interpolation_type = "SMOOTHSTEP"
                mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.49, 0.70
                mx.data_type = "RGBA"
                mx.inputs[6].default_value = (*hex_rgb(self.col(horizon)), 1)
                nt.links.new(tc.outputs["Generated"], sep.inputs[0])
                nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
                nt.links.new(mr.outputs["Result"], mx.inputs[0])
                nt.links.new(rgb.outputs[0], mx.inputs[7])
                nt.links.new(mx.outputs[2], e.inputs[0])
            output(nt, e.outputs[0])
            dome.data.materials.append(m)
            dome.visible_shadow = False
            st.rgbs.append((rgb, 1.0))
            if kind == "space":
                rnd = random.Random(7)
                verts, faces = [], []
                for _ in range(500):
                    v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * 380 * size
                    s = rnd.uniform(0.4, 1.4) * size
                    b = len(verts)
                    verts += [v + Vector(d) * s for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
                    faces += [(b + a, b + c, b + d) for a, c, d in
                              ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
                stars = self.mesh(verts, faces, "white", loc=o, name="stars", finish=False)
                stars.data.materials.clear()
                stars.data.materials.append(self.glow("white", 3.0))
                stars.visible_shadow = False
        return st

    # ================================================================ camera
    def shot(self, t, pos, look_at=(0, 0, 0), lens=35, drift=(0, 0, 0), aim_drift=(0, 0, 0),
             lens_end=None, ease="sine", cut="cut", sfx="auto", flash=False):
        """Camera shot starting at t (s); holds until the next shot. The camera always moves:
        drift / aim_drift = total offset over the shot, lens_end = zoom (default slow push-in).
        cut: 'cut' (hard cut) | 'whip' (fast whip-pan into this shot). Shots last SHOT_MIN-SHOT_MAX (1.8-4.5 s).
        flash=True: deliberate short insert (e.g. hook flash-forward), exempt from the minimum length.
        sfx: hard cuts are silent by default, whips get a whoosh."""
        self.shots.append(dict(t=t, pos=_vec(pos), aim=_vec(look_at), lens=lens, drift=_vec(drift),
                               aim_drift=_vec(aim_drift), lens_end=lens_end or lens * 1.04, ease=ease, cut=cut,
                               flash=flash))
        if sfx == "auto":
            sfx = "whoosh" if cut == "whip" else None
        self.sfx(sfx, t - (0.12 if cut == "whip" else 0.03), -4)
        self._event(t, "shot")

    def shake(self, t, strength=0.25, dur=0.4):
        """Impact camera shake."""
        self.shakes.append((t, strength, dur))

    def _build_camera(self):
        if not self.shots:
            self.warnings.append("no shots defined: static camera")
            return
        shots = sorted(self.shots, key=lambda s: s["t"])
        for i, s in enumerate(shots):
            t0 = s["t"]
            t1 = shots[i + 1]["t"] if i + 1 < len(shots) else self.duration + 0.5
            f0, f1 = self.f(t0), max(self.f(t0) + 1, self.f(t1) - 1)
            if t1 - t0 > S.SHOT_MAX and i + 1 < len(shots):
                self.warnings.append(f"shot at {t0:.1f}s lasts {t1 - t0:.1f}s (>{S.SHOT_MAX}s, add a cut)")
            if t1 - t0 < S.SHOT_MIN - 0.05 and i + 1 < len(shots) and not shots[i]["flash"]:
                self.warnings.append(f"shot at {t0:.1f}s lasts only {t1 - t0:.1f}s (<{S.SHOT_MIN}s, too hectic)")
            nxt = shots[i + 1] if i + 1 < len(shots) else None
            whip = nxt is not None and nxt["cut"] == "whip"
            fe = f1 - (4 if whip else 0)
            end_pos, end_aim = s["pos"] + s["drift"], s["aim"] + s["aim_drift"]
            for obj, a, b in ((self.cam, s["pos"], end_pos), (self.aim, s["aim"], end_aim)):
                obj.location = a
                obj.keyframe_insert("location", frame=f0)
                obj.location = b
                obj.keyframe_insert("location", frame=fe)
            self.cam.data.lens = s["lens"]
            self.cam.data.keyframe_insert("lens", frame=f0)
            self.cam.data.lens = s["lens_end"]
            self.cam.data.keyframe_insert("lens", frame=f1)
            if whip:
                side = (end_aim - end_pos).cross(Vector((0, 0, 1))).normalized()
                self.aim.location = end_aim + side * (end_aim - end_pos).length * 0.9
                self.aim.keyframe_insert("location", frame=f1)
                self.cam.location = end_pos
                self.cam.keyframe_insert("location", frame=f1)
            for obj in (self.cam, self.aim, self.cam.data):
                self._ease_at(obj, f0, s["ease"])
                self._ease_at(obj, fe, "in" if whip else "constant")
                self._ease_at(obj, f1, "constant")
        for t, strength, dur in self.shakes:
            for idx in range(3):
                fc = self._fcurve(self.aim, "location", idx)
                if fc is None:
                    continue
                m = fc.modifiers.new("NOISE")
                m.scale, m.strength = 1.6, strength * 2
                m.phase = random.random() * 100
                m.use_restricted_range = True
                m.frame_start, m.frame_end = self.f(t), self.f(t + dur)
                m.blend_in, m.blend_out = 0, max(1, int(dur * self.fps * 0.8))

    # ================================================================ animation core
    def _fcurves(self, idb):
        ad = idb.animation_data
        if not ad or not ad.action:
            return []
        try:
            from bpy_extras import anim_utils
            cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
            return list(cb.fcurves) if cb else []
        except Exception:
            return list(getattr(ad.action, "fcurves", []))

    def _fcurve(self, idb, path, idx):
        for fc in self._fcurves(idb):
            if fc.data_path == path and fc.array_index == idx:
                return fc
        return None

    def _ease_at(self, idb, frame, ease):
        ip, ez = EASES.get(ease, EASES["out"])
        for fc in self._fcurves(idb):
            for kp in fc.keyframe_points:
                if int(round(kp.co[0])) == frame:
                    kp.interpolation = ip
                    if ez != "AUTO":
                        kp.easing = ez

    def key(self, obj, t, loc=None, rot=None, scale=None, ease="out"):
        """Keyframe at time t (s). rot in degrees. `ease` shapes the motion AFTER this key."""
        fr = self.f(t)
        if loc is not None:
            obj.location = loc
            obj.keyframe_insert("location", frame=fr)
        if rot is not None:
            obj.rotation_euler = [math.radians(a) for a in rot]
            obj.keyframe_insert("rotation_euler", frame=fr)
        if scale is not None:
            if "sk_scale" not in obj and max(abs(x) for x in obj.scale) > 1e-3:
                obj["sk_scale"] = list(obj.scale)   # first scale key: remember the rest scale it had
            obj.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
            obj.keyframe_insert("scale", frame=fr)
            if max(abs(x) for x in obj.scale) > 1e-3:
                obj["sk_scale"] = list(obj.scale)   # rest scale for later verbs (see _scale)
        self._ease_at(obj, fr, ease)

    def _scale(self, obj):
        """Rest scale. Once an object has scale keys, obj.scale is unreliable: every bpy.ops call re-evaluates
        the animation at the current frame, so a hidden-at-0 object reads back as ~0. So: last visible keyed
        scale (or the scale it had before its first key); unanimated objects use obj.scale (direct sets work)."""
        if "sk_scale" in obj:
            return tuple(obj["sk_scale"])
        return tuple(obj.scale)

    # ================================================================ motion verbs
    def pop(self, obj, t, dur=0.35, sfx="pop"):
        """Appear at t with overshoot (hidden before)."""
        s = self._scale(obj)
        self.key(obj, 0, scale=HIDDEN, ease="constant")
        self.key(obj, max(0, t - 1 / self.fps), scale=HIDDEN, ease="pop")
        self.key(obj, t + dur, scale=s)
        self.sfx(sfx, t)
        self._event(t, "pop")
        return obj

    def slam(self, obj, t, dur=0.22, sfx="thud", shake=0.15):
        """Huge -> normal in a blink, plus camera shake. For hook words and big reveals."""
        s = self._scale(obj)
        self.key(obj, 0, scale=HIDDEN, ease="constant")
        self.key(obj, max(0, t - 1 / self.fps), scale=tuple(x * 3 for x in s), ease="expo")
        self.key(obj, t + dur, scale=s)
        self.sfx(sfx, t + dur * 0.6)
        if shake:
            self.shake(t + dur * 0.6, shake, 0.35)
        self._event(t, "slam")
        return obj

    def drop(self, obj, t, height=4.0, dur=0.55, sfx="thud"):
        """Falls in from above and bounces (hidden before)."""
        loc = Vector(obj.location)
        s = self._scale(obj)
        self.key(obj, 0, scale=HIDDEN, ease="constant")
        self.key(obj, max(0, t - 1 / self.fps), scale=s, loc=loc + Vector((0, 0, height)), ease="bounce")
        self.key(obj, t + dur, loc=loc)
        self.sfx(sfx, t + dur * 0.45)
        self._event(t, "drop")
        return obj

    def move(self, obj, t0, t1, to=None, by=None, ease="inout", sfx=None):
        start = Vector(obj.location)
        end = _vec(to) if to is not None else start + _vec(by)
        self.key(obj, t0, loc=start, ease=ease)
        self.key(obj, t1, loc=end)
        self.sfx(sfx, t0)
        self._event(t0, "move")
        return obj

    def turn(self, obj, t0, t1, to=None, by=(0, 0, 0), ease="inout"):
        r0 = [math.degrees(a) for a in obj.rotation_euler]
        r1 = list(to) if to is not None else [a + b for a, b in zip(r0, by)]
        self.key(obj, t0, rot=r0, ease=ease)
        self.key(obj, t1, rot=r1)
        self._event(t0, "turn")
        return obj

    def spin(self, obj, t0, t1, axis="z", turns=1.0, ease="linear"):
        by = [0, 0, 0]
        by["xyz".index(axis)] = 360 * turns
        return self.turn(obj, t0, t1, by=by, ease=ease)

    def grow(self, obj, t0, t1, to, ease="out", sfx="riser"):
        """Scale from current to `to` (scalar or xyz). Put the origin at the base to grow upward."""
        s0 = self._scale(obj)
        self.key(obj, t0, scale=s0, ease=ease)
        self.key(obj, t1, scale=to)
        self.sfx(sfx, t0, -6)
        self._event(t0, "grow")
        return obj

    def squash(self, obj, t, amount=0.25, dur=0.3):
        s = Vector(self._scale(obj))
        self.key(obj, t, scale=tuple(s), ease="out")
        self.key(obj, t + dur * 0.3, scale=(s.x * (1 + amount), s.y * (1 + amount), s.z * (1 - amount)), ease="elastic")
        self.key(obj, t + dur, scale=tuple(s))
        self._event(t, "squash")
        return obj

    def vanish(self, obj, t, dur=0.18, sfx=None):
        s = self._scale(obj)
        self.key(obj, t, scale=s, ease="in")
        self.key(obj, t + dur, scale=HIDDEN, ease="constant")
        self.sfx(sfx, t)
        return obj

    def bob(self, obj, t0, t1, amp=0.12, period=1.2):
        """Idle floating (keeps things alive on screen)."""
        base = Vector(obj.location)
        n = max(1, int((t1 - t0) / (period / 2)))
        for i in range(n + 1):
            self.key(obj, t0 + i * period / 2, loc=base + Vector((0, 0, amp if i % 2 else 0)), ease="sine")
        return obj

    def part(self, root, name):
        """Named pivot/part of a model (e.g. 'arm_l', 'leg_fl'), ignoring Blender's .001 suffixes."""
        for o in [root] + list(root.children_recursive):
            if o.name == name or o.name.split(".")[0] == name:
                return o
        raise KeyError(f"{root.name} has no part '{name}'")

    def ripple(self, t, loc, radius=6.0, color="yellow", dur=1.6, width=0.08, strength=3.0, sfx=None):
        """Glowing ring that expands flat on the ground from loc (sound/seismic waves, impacts),
        then sinks into the ground and disappears. width = tube radius at full size."""
        loc = _vec(loc)
        bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=1.0, minor_radius=width / radius,
                                         major_segments=72, minor_segments=8)
        o = bpy.context.active_object
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.append(self.glow(color, strength))
        o.visible_shadow = False
        r0 = radius * 0.04
        if t > 0:
            self.key(o, 0, scale=HIDDEN, ease="constant")
            self.key(o, t - 1 / self.fps, scale=HIDDEN, ease="constant")
        self.key(o, t, scale=r0, loc=loc, ease="out")
        self.key(o, t + dur * 0.6, loc=loc, ease="in")
        self.key(o, t + dur, scale=radius, loc=loc - Vector((0, 0, width * 2.5)), ease="constant")
        self.key(o, t + dur + 1 / self.fps, scale=HIDDEN, ease="constant")
        self.sfx(sfx, t, -8)
        self._event(t, "ripple")
        return o

    def burst(self, t, loc, n=16, colors=("yellow", "red", "blue", "green"), size=0.09, radius=2.0, sfx="pop"):
        """Confetti burst at loc."""
        rnd = random.Random(int(t * 1000))
        loc = Vector(loc)
        for i in range(n):
            c = self.add("cube", colors[i % len(colors)], loc=loc, size=size, finish=False)
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-0.4, 0.4), rnd.uniform(-0.2, 1))).normalized() * radius
            self.key(c, 0, scale=HIDDEN, ease="constant")
            self.key(c, max(0, t - 1 / self.fps), scale=size, loc=loc, rot=(0, 0, 0), ease="expo")
            self.key(c, t + 0.5, loc=loc + d, rot=(rnd.uniform(-400, 400), rnd.uniform(-400, 400), 0), ease="in")
            self.key(c, t + 0.75, scale=HIDDEN, loc=loc + d * 1.2 + Vector((0, 0, -0.6)), ease="constant")
        self.sfx(sfx, t)
        self._event(t, "burst")

    def firework(self, t, loc, radius=5.0, color="yellow", n=70, dur=1.7, strength=5.0, rocket=0.0, sfx=True, seed=None):
        """Firework shell exploding at time t: n glowing streaks in ONE mesh (shape keys), cheap enough for dozens.
        rocket = height of the rising spark before it (0 = none). t may be negative (already open at frame 0)."""
        rnd = random.Random(int(abs(t) * 1000) + int(radius * 10) if seed is None else seed)
        verts, faces, ends = [], [], []
        for i in range(n):
            z = 1 - 2 * (i + 0.5) / n
            a = i * 2.39996
            d = Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
            rr = radius * rnd.uniform(0.82, 1.05)
            side = d.orthogonal().normalized()
            up = d.cross(side)
            w = radius * 0.02
            b = len(verts)
            tip = d * rr
            verts += [d * rr * 0.45] + [d * rr * 0.93 + (side * math.cos(q) + up * math.sin(q)) * w for q in (0, 2.094, 4.189)] + [tip]
            faces += [(b, b + 1, b + 2), (b, b + 2, b + 3), (b, b + 3, b + 1), (b + 4, b + 2, b + 1), (b + 4, b + 3, b + 2), (b + 4, b + 1, b + 3)]
            ends += [tip * 1.08 + Vector((0, 0, -0.22 * radius))] * 5
        o = self.mesh(verts, faces, self.glow(color, strength), loc=loc, name="firework", finish=False)
        o.visible_shadow = False
        o.shape_key_add(name="open", from_mix=False)
        shut, gone = o.shape_key_add(name="shut", from_mix=False), o.shape_key_add(name="gone", from_mix=False)
        for i, v in enumerate(verts):
            shut.data[i].co = Vector(v) * 0.02
            gone.data[i].co = ends[i]
        fps = self.fps
        for kb, keys in ((shut, ((0, 1.0), (0.12, 0.42), (0.3, 0.14), (0.6, 0.0))), (gone, ((0.35, 0.0), (dur, 1.0)))):
            for dt, val in keys:
                kb.value = val
                kb.keyframe_insert("value", frame=1 + (t + dt) * fps)
        if t > 0:
            self.key(o, 0, scale=HIDDEN, ease="constant")
        self.key(o, t, scale=1, ease="constant")
        self.key(o, t + dur, scale=HIDDEN, ease="constant")
        if rocket and t > 0.5:
            s = self.add("sphere", self.glow(color, strength), loc=loc, size=1, finish=False, segments=8, ring_count=6)
            s.visible_shadow = False
            x, y, z = loc
            self.bake(s, t - 0.5, t, lambda q: ((x, y, z - rocket * max(0.0, (t - q) / 0.5) ** 1.6), None, (radius * 0.014, radius * 0.014, radius * 0.07)),
                      hide_before=True, hide_after=True)
        if sfx and t >= 0:
            self.sfx("thud", t, -4)
        if t >= 0:
            self._event(t, "firework")
        return o

    def bolt(self, p0, p1, t0, t1, r=0.06, color="#A9C8FF", branches=5, jag=0.09, variants=3, grow=0.07, energy=3000,
             seed=0, sfx=True, flick=3):
        """Lightning from p0 to p1, visible t0..t1: jagged white core + colored halo + branches. Swaps between `variants` shapes every
        `flick` frames, shoots down within `grow` s, lights the set with a flash (energy = watts, 0 = no lamp)."""
        a, b = _vec(p0), _vec(p1)
        rnd = random.Random(seed * 7919 + 13)
        ln = (b - a).length
        halo = self._mats.get(("halo", color))
        if halo is None:
            halo, nt = new_mat("bolt_halo")
            e, tr, mx = (nt.nodes.new(n) for n in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
            e.inputs[0].default_value, e.inputs[1].default_value = (*hex_rgb(self.col(color)), 1), 2.5
            mx.inputs[0].default_value = 0.22
            nt.links.new(tr.outputs[0], mx.inputs[1])
            nt.links.new(e.outputs[0], mx.inputs[2])
            output(nt, mx.outputs[0])
            halo.surface_render_method = "BLENDED"
            self._mats[("halo", color)] = halo
        core = self.glow("#F4F8FF", 9.0)

        def path(p, q, depth, amp):
            pts = [p, q]
            for _ in range(depth):
                out = [pts[0]]
                for u, w in zip(pts, pts[1:]):
                    d = w - u
                    side = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
                    side -= d * (side.dot(d) / max(d.length_squared, 1e-9))
                    out += [(u + w) / 2 + side.normalized() * d.length * amp * 2 * rnd.uniform(0.4, 1.2), w]
                pts = out
            return pts
        depth = 5 if ln > 12 else 4 if ln > 2.5 else 3
        objs = []
        for i in range(variants):
            g = self.empty(loc=a, name="bolt")
            main = path(Vector(), b - a, depth, jag)
            lines = [(main, r)]
            for _ in range(branches):
                j = rnd.randrange(len(main) // 8, max(len(main) // 8 + 1, len(main) * 3 // 4))
                d = (b - a).normalized() * rnd.uniform(0.5, 1) + Vector((rnd.uniform(-1, 1), rnd.uniform(-0.5, 0.5), rnd.uniform(-0.2, 0.3)))
                lines.append((path(main[j], main[j] + d.normalized() * ln * rnd.uniform(0.12, 0.3), depth - 1, jag), r * 0.45))
            for pts, rr in lines:
                n, tap = len(pts), rr < r
                rs = [rr * (1 - 0.9 * j / (n - 1)) if tap else rr for j in range(n)]
                self.tube(pts, rs, core, parent=g, sides=6)
                self.tube(pts, [x * 2.8 for x in rs], halo, parent=g, sides=8)
            o = self.join(g)
            o.visible_shadow = False
            objs.append(o)
        f0, f1 = self.f(t0), max(self.f(t0) + 2, self.f(t1))
        order = [(f, (n % variants)) for n, f in enumerate(range(f0, f1, flick))]
        for i, o in enumerate(objs):
            if f0 > 1:
                o.scale = (HIDDEN,) * 3
                o.keyframe_insert("scale", frame=1)
            on = False
            for f, w in order + [(f1, -1)]:
                if (w == i) != on or f == f0:
                    on = w == i
                    o.scale = (1,) * 3 if on else (HIDDEN,) * 3
                    o.keyframe_insert("scale", frame=f)
            for ax in range(3):
                for kp in self._fcurve(o, "scale", ax).keyframe_points:
                    kp.interpolation = "CONSTANT"
        if grow and f0 > 1:                                         # leader: first variant shoots from p0 to p1
            o, ng = objs[0], max(1, round(grow * self.fps))
            for j in range(ng):
                o.scale = ((j + 1) / (ng + 1),) * 3
                o.keyframe_insert("scale", frame=f0 + j)
            o.scale = (1,) * 3
            o.keyframe_insert("scale", frame=f0 + ng)
            for ax in range(3):
                for kp in self._fcurve(o, "scale", ax).keyframe_points:
                    kp.interpolation = "CONSTANT"
        if energy:
            d = bpy.data.lights.new("bolt", "POINT")
            d.color, d.shadow_soft_size, d.use_shadow = hex_rgb("#CFE0FF"), 0.5, False
            lo = bpy.data.objects.new("bolt", d)
            lo.location = b + (a - b).normalized() * min(3.0, ln * 0.3)
            bpy.context.scene.collection.objects.link(lo)
            keys = [(f0 - 1, 0)] if f0 > 1 else []
            keys += [(f, energy * (1.0 if n == 0 else rnd.uniform(0.35, 0.8))) for n, f in enumerate(range(f0, f1, 2))] + [(f1, energy * 0.15), (f1 + 5, 0)]
            for f, e in keys:
                d.energy = e
                d.keyframe_insert("energy", frame=f)
        if sfx:
            self.sfx("thunder" if ln > 6 else "zap", t0, 3 if ln > 6 else -4)
        self._event(t0, "bolt")
        return objs

    def counter(self, t0, t1, v0, v1, decimals=0, unit="", prefix="", ease="out", screen=None, **text_kw):
        """3D number counting v0 -> v1 between t0 and t1 (German format). Returns the text object.
        screen=dict(y=0.3, height=0.08, t1=None, color=...) -> screen-space title (always in frame, pops at t0);
        otherwise world text (pass loc=, size=, color=; pop/hide it yourself)."""
        if screen is not None:
            o = self.title(prefix + german(v1, decimals) + unit, t0, anim="pop", **screen)
            o.data.body = prefix + german(v0, decimals) + unit
        else:
            o = self.text(prefix + german(v0, decimals) + unit, **text_kw)
        self._counters.append((o, self.f(t0), self.f(t1), v0, v1, decimals, unit, prefix, ease))
        for k in range(int((t1 - t0) * 8)):
            self.sfx("tick", t0 + k / 8, -10)
        self._event(t0, "counter")
        return o

    def _update_counters(self, scene, *_):
        fr = scene.frame_current
        for o, f0, f1, v0, v1, dec, unit, prefix, ease in self._counters:
            p = min(1.0, max(0.0, (fr - f0) / max(1, f1 - f0)))
            if ease == "out":
                p = 1 - (1 - p) ** 3
            o.data.body = prefix + german(v0 + (v1 - v0) * p, dec) + unit

    # ================================================================ titles (screen space)
    HUD_D = 2.0                 # distance of the title plane in front of the camera
    HUD_REF_LENS = 35.0

    def _hud(self):
        if getattr(self, "_hud_root", None) is None:
            e = bpy.data.objects.new("hud", None)
            bpy.context.scene.collection.objects.link(e)
            e.parent = self.cam
            e.location = (0, 0, -self.HUD_D)
            d = e.driver_add("scale")
            for fc in d:
                drv = fc.driver
                drv.type = "SCRIPTED"
                var = drv.variables.new()
                var.name = "lens"
                var.targets[0].id_type = "CAMERA"
                var.targets[0].id = self.cam.data
                var.targets[0].data_path = "lens"
                drv.expression = f"{self.HUD_REF_LENS}/lens"
            self._hud_root = e
            sc = bpy.context.scene
            self._hud_h = self.HUD_D * 36.0 / self.HUD_REF_LENS     # sensor fit AUTO: 36 mm on the long side
            self._hud_w = self._hud_h * sc.render.resolution_x / sc.render.resolution_y
        return self._hud_root

    def title(self, body, t0, t1=None, y=0.30, x=-0.03, height=0.075, color="white", anim="slam", sfx="auto",
              max_width=0.80):
        """Screen-space 3D title (glued to the camera, ALWAYS fully in frame, never blurred by camera moves).
        y/x: center in frame fractions (0 = center, +0.5 = top edge). height: cap height as fraction of frame height.
        Shrinks automatically to fit max_width (fraction of frame width). anim: slam | pop | none. Hidden after t1.
        Caption band is y -0.12 .. -0.31: keep titles above y=0."""
        root = self._hud()
        o = self.text(body, color, loc=(0, 0, 0), size=1.0, rot=(0, 0, 0), face=False, extrude=0.08)
        o.parent = root
        o.visible_shadow = False
        bpy.context.view_layer.update()
        # measure the real glyph mesh: o.dimensions can be stale here (~30% too small)
        ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        xs = [vt.co.x for vt in ev.to_mesh().vertices]
        ev.to_mesh_clear()
        width = max(xs) - min(xs)
        lines = body.count("\n") + 1
        s = height * self._hud_h / 0.72
        if width * s > max_width * self._hud_w:
            s = max_width * self._hud_w / width
        o.scale = (s, s, s)
        o.location = (x * self._hud_w, y * self._hud_h, 0)
        if anim == "none":
            s_ = tuple(o.scale)
            self.key(o, 0, scale=HIDDEN, ease="constant")
            self.key(o, t0, scale=s_, ease="constant")
        elif anim == "slam":
            self._title_slam(o, t0, sfx)
        elif anim == "pop":
            self.pop(o, t0, sfx="pop" if sfx == "auto" else sfx)
        if t1 is not None:
            self.vanish(o, max(t0 + 0.4, t1 - 0.15), dur=0.13)   # gone by t1: never bleeds into the next shot
        self._event(t0, "title")
        return o

    def _title_slam(self, o, t, sfx):
        s = tuple(o.scale)
        self.key(o, 0, scale=HIDDEN, ease="constant")
        self.key(o, max(0, t - 1 / self.fps), scale=tuple(x * 1.6 for x in s), ease="expo")
        self.key(o, t + 0.2, scale=s)
        self.sfx("thud" if sfx == "auto" else sfx, t + 0.12, -4)

    def _check_text_framing(self):
        """Warn when world-space text (k.text / k.counter) is visible but cut off by the frame."""
        from bpy_extras.object_utils import world_to_camera_view
        sc = bpy.context.scene
        texts = [o for o in bpy.data.objects if o.type == "FONT" and o.parent is not getattr(self, "_hud_root", None)]
        if not texts:
            return
        flagged = set()
        for fr in range(1, self.frames + 1, max(1, self.fps // 3)):
            sc.frame_set(fr)
            for o in texts:
                if o.name in flagged or min(o.matrix_world.to_scale()) < 0.05:
                    continue
                pts = [world_to_camera_view(sc, self.cam, o.matrix_world @ Vector(c)) for c in o.bound_box]
                if any(p.z <= 0 for p in pts):
                    continue
                xs, ys = [p.x for p in pts], [p.y for p in pts]
                inside = sum(1 for p in pts if 0 <= p.x <= 1 and 0 <= p.y <= 1)
                if 0 < inside < 8 or (inside == 0 and min(xs) < 1 and max(xs) > 0 and min(ys) < 1 and max(ys) > 0):
                    flagged.add(o.name)
                    self.warnings.append(f"text '{o.data.body[:20]}' cut off by frame at {(fr - 1) / self.fps:.1f}s"
                                         " (use k.title for on-screen words)")

    # ================================================================ output
    def finalize(self):
        self._build_camera()
        ev = sorted(t for t, _ in self.events if t < self.duration)
        last = 0.0
        for t in ev + [self.duration - 0.3]:
            if t - last > S.EVENT_GAP_MAX:
                self.warnings.append(f"pacing: nothing new {last:.1f}-{t:.1f}s (max {S.EVENT_GAP_MAX}s)")
            last = max(last, t)
        self._check_text_framing()

    def render(self, out_dir, stills=None):
        sc = bpy.context.scene
        out = Path(out_dir)
        out.mkdir(parents=True, exist_ok=True)
        if stills:
            for t in stills:
                sc.frame_set(self.f(t))
                sc.render.filepath = str(out / f"still_{t:06.2f}.jpg")
                bpy.ops.render.render(write_still=True)
        else:
            sc.render.filepath = str(out) + "/"
            bpy.ops.render.render(animation=True)

    def report(self, path):
        Path(path).write_text(json.dumps({"sfx": self.cues, "warnings": self.warnings,
                                          "events": len(self.events), "shots": len(self.shots),
                                          "look": self.look_name}, indent=1))


class _Stage:
    def __init__(self, k, origin):
        self.k, self.origin, self.rgbs = k, origin, []

    def color(self, t, c, sfx="swish"):
        """Snap backdrop color at t (pattern interrupt)."""
        fr = self.k.f(t)
        for rgb, dim in self.rgbs:
            sock = rgb.outputs[0]
            sock.keyframe_insert("default_value", frame=fr - 1)
            sock.default_value = (*[x * dim for x in hex_rgb(self.k.col(c))], 1)
            sock.keyframe_insert("default_value", frame=fr)
            for fc in self.k._fcurves(rgb.id_data):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
        self.k.sfx(sfx, t, -6)
        self.k._event(t, "bg")
