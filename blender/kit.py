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
        fn(location=loc, rotation=[math.radians(a) for a in rot], **kw)
        o = bpy.context.active_object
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

    # ================================================================ stages
    def stage(self, origin=(0, 0, 0), kind="cyc", color="blue", size=1.0):
        """Backdrop set at origin. kind: cyc (studio floor + curved wall behind, takes shadows),
        sky (flat colored dome), space (dark dome + stars). Build distant sets for different
        scales and cut between them with shots. Returns handle; handle.color(t, c) snaps color."""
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
        dims = o.dimensions
        lines = body.count("\n") + 1
        s = height * self._hud_h / 0.72
        if dims.x * s > max_width * self._hud_w:
            s = max_width * self._hud_w / dims.x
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
            self.vanish(o, t1, dur=0.15)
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
