"""Library showcase: every generator on its own pedestal shot (used by `./sk models`)."""
import os
from pathlib import Path

import bpy
from mathutils import Vector

GEN = Path(__file__).parent / "generators"


def _bbox(root):
    pts = [o.matrix_world @ Vector(c) for o in [root] + list(root.children_recursive)
           if o.type in ("MESH", "FONT") for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def build(k):
    names = sorted(p.stem for p in GEN.glob("*.py") if not p.stem.startswith("_"))
    only = [n for n in os.environ.get("SK_MODELS", "").split(",") if n]   # SK_MODELS=a,b: only these
    names = [n for n in names if n in only] if only else names
    k.stage((0, 0, 0), "cyc", "teal", size=8)
    for i, n in enumerate(names):
        x = (i - len(names) / 2) * 40
        root = k.model(n, loc=(x, 0, 0))
        bpy.context.view_layer.update()
        lo, hi = _bbox(root)
        root.location.z -= lo.z
        bpy.context.view_layer.update()
        lo, hi = _bbox(root)
        c = (lo + hi) / 2
        size = max(hi.z - lo.z, (hi.x - lo.x) * 16 / 9 * 0.8, 0.5)
        d = size * 1.9
        k.shot(i, pos=c + Vector((d * 0.35, -d, d * 0.3)), look_at=c, lens=35, sfx=None)
        k.title(n, i, i + 0.98, y=0.42, height=0.045, anim="none")
    (Path(__file__).parent / ".showcase_names").write_text("\n".join(names))
