"""Towering puffy storm cloud, one mesh (cloneable). Origin at base center, height h; billows get smaller toward the top.
make(k, color='#E9B27A', h=10, r=3, n=110, flat=False, seed=1): flat=True = wide cloud bank instead of a tower"""
import math
import random

import bpy
from mathutils import Vector


def make(k, color="#E9B27A", h=10.0, r=3.0, n=110, flat=False, seed=1):
    import bmesh
    rnd, bm = random.Random(seed), bmesh.new()
    for i in range(n):
        u = (i + 0.5) / n
        a = i * 2.39996 + rnd.uniform(-0.3, 0.3)
        w = (1 - 0.45 * u) * (0.8 + 0.28 * math.sin(7 * u + seed))
        q = r * w * rnd.uniform(0.45, 0.95) * (2.0 if flat else 1)
        s = r * (rnd.uniform(0.5, 0.68) if i % 3 == 0 else rnd.uniform(0.2, 0.36)) * (1 - 0.35 * u)
        if i % 3:
            q = r * w * rnd.uniform(0.85, 1.15) * (2.0 if flat else 1)
        else:
            q *= 0.6
        c = Vector((q * math.cos(a), q * math.sin(a) * (0.6 if flat else 1), h * u))
        b = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=s)
        for v in b["verts"]:
            v.co = c + Vector((v.co.x, v.co.y, v.co.z * 0.88))
    me = bpy.data.meshes.new("stormcloud")
    bm.to_mesh(me)
    bm.free()
    o = k.mesh([(0, 0, 0)], [], color, name="stormcloud", finish=False)
    mat = o.data.materials[0]
    o.data = me
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return o
