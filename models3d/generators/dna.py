"""B-DNA double helix as ball model, true proportions: 2 nm wide, 3.4 nm and 10.5 base pairs per turn, right-handed, major and
minor groove, A-T (2 bonds) and G-C (3 bonds) pairs. Units = nm, axis = Z, centered. One mesh per color; `k.join` it.
make(k, turns=6, backbone='#5AC8FF', sugar='#BFEAFF', seq_seed=3)"""
import math
import random

from mathutils import Vector

COL = {"A": "green", "T": "red", "G": "yellow", "C": "purple"}
PAIR = {"A": "T", "T": "A", "G": "C", "C": "G"}


def beads(k, items, color, parent, sub=2):
    """Many spheres [(pos, r)] as one mesh."""
    t = k.add("ico", "white", finish=False, subdivisions=sub)
    tv, tf = [v.co.copy() for v in t.data.vertices], [tuple(p.vertices) for p in t.data.polygons]
    import bpy
    bpy.data.objects.remove(t, do_unlink=True)
    vs, fs = [], []
    for p, r in items:
        b = len(vs)
        vs += [p + v * r for v in tv]
        fs += [tuple(b + i for i in f) for f in tf]
    o = k.mesh(vs, fs, color, parent=parent, finish=False)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def make(k, turns=6, backbone="#5AC8FF", sugar="#BFEAFF", seq_seed=3):
    root = k.empty(name="dna")
    rnd = random.Random(seq_seed)
    n = int(turns * 10.5)
    tw, rise = 2 * math.pi / 10.5, 0.34
    out = {c: [] for c in ("P", "S", "H", "A", "T", "G", "C")}
    GROOVE = math.radians(140)                                      # strand offset -> minor / major groove
    def pol(r, a, z):
        return Vector((r * math.cos(a), r * math.sin(a), z))
    for i in range(n):
        z, a = (i - n / 2) * rise, i * tw
        for sg, a0 in ((1, a), (-1, a + GROOVE)):
            st = tw * 0.5 * sg
            out["P"] += [(pol(0.90, a0 + st, z + sg * 0.17), 0.155)]
            for dr, da, dz in ((0.98, 0.42, 0.24), (0.98, 0.62, 0.1)):     # phosphate oxygens
                out["P"].append((pol(dr, a0 + st * da / 0.5, z + sg * dz), 0.095))
            out["S"] += [(pol(0.79, a0, z), 0.13), (pol(0.80, a0 + st * 0.55, z + sg * 0.07), 0.11), (pol(0.70, a0 - st * 0.3, z - 0.03), 0.11)]
        b1 = rnd.choice("ATGC")
        p1, p2 = pol(0.66, a, z), pol(0.66, a + GROOVE, z)
        ax = (p2 - p1)
        ln = ax.length
        ax.normalize()
        sd = Vector((-ax.y, ax.x, 0))
        for base, o, d in ((b1, p1, ax), (PAIR[b1], p2, -ax)):
            pur = base in "AG"
            reach = ln * (0.56 if pur else 0.36)
            cs = [(reach * 0.72, 0.135)] + ([(reach * 0.27, 0.115)] if pur else [(reach * 0.12, 0.0)])
            for c, r in cs:
                if r:
                    for q in range(6 if r > 0.12 else 5):
                        an = 2 * math.pi * q / (6 if r > 0.12 else 5)
                        out[base].append((o + d * (c + r * math.cos(an)) + sd * r * math.sin(an), 0.088))
            out[base].append((o + d * 0.02, 0.085))
        nb = 2 if b1 in "AT" else 3
        mid = p1 + ax * ln * (0.6 if b1 in "AG" else 0.4)
        for q in range(nb):
            out["H"].append((mid + sd * 0.11 * (q - (nb - 1) / 2), 0.032))
    beads(k, out["P"], backbone, root)
    beads(k, out["S"], sugar, root)
    beads(k, out["H"], k.glow("white", 3), root, sub=1)
    for b, c in COL.items():
        if out[b]:
            beads(k, out[b], c, root)
    return root
