"""Entry point run by Blender (called by ./sk):
blender -b --factory-startup -P blender/render.py -- --scene videos/N/scene.py --out DIR
  --frames N --fps 30 --res 1080x1920 --look toon --quality final|draft
  --timings build/timings.json [--stills 0.1,0.8,2.0]  [--report build/scene_out.json]"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import Kit  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser()
ap.add_argument("--scene", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--frames", type=int, default=60)
ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--res", default="1080x1920")
ap.add_argument("--look", default="toon")
ap.add_argument("--quality", default="final")
ap.add_argument("--timings", default="")
ap.add_argument("--stills", default="")
ap.add_argument("--report", default="")
a = ap.parse_args(argv)

timings = json.loads(Path(a.timings).read_text(encoding="utf-8")) if a.timings and Path(a.timings).exists() else None
w, h = map(int, a.res.split("x"))
k = Kit(a.fps, a.frames, (w, h), a.look, timings, a.quality)
spec = importlib.util.spec_from_file_location("scene3d", a.scene)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
mod.build(k)
k.finalize()
if a.report:
    k.report(a.report)
for wmsg in k.warnings:
    print(f"SKWARN {wmsg}")
stills = [float(x) for x in a.stills.split(",") if x] if a.stills else None
k.render(a.out, stills)
