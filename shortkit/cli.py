"""./sk <command>  —  see `./sk help`."""
from __future__ import annotations

import os
import csv
import datetime as dt
import re
import shutil
import sys
import time
from pathlib import Path

import yaml

from .config import CHANNEL, TEMPLATES, VIDEOS

HELP = """usage: ./sk <command> [args]
  new <slug>              create videos/NNN-slug from template
  list                    all videos + status
  check <vid>             validate script (hook rules etc.)
  voice <vid> [--force]   TTS + word alignment -> build/voice.wav, timings.json
  preview <vid>           voice + render ONLY the 10 contact-sheet frames -> build/sheet.jpg (~1 min)
  looks <vid> [t]         same frame (t s, default 1.0) in every look -> build/looks.jpg
  models [look]           contact sheet of every model in models3d/generators -> models3d/showcase.jpg
  render <vid> [--draft]  blender frames (draft: 540x960 @15fps)
  captions <vid>          caption overlay
  assemble <vid> [--draft]
  build <vid> [--draft]   voice -> render -> captions -> assemble -> sheet  <- normal use
  sheet <vid>             10-frame contact sheet of the finished video
  publish <vid> <yt-url|id>   record upload (youtube_id + channel/published.csv)
  stats pull | import <csv> | report
  setup [--force]         fonts, sfx, voice models
<vid> = number (7, 007) or folder name."""


def find(v: str) -> Path:
    if (VIDEOS / v).is_dir():
        return VIDEOS / v
    if v.isdigit():
        hits = sorted(VIDEOS.glob(f"{int(v):03d}-*"))
        if hits:
            return hits[0]
    raise SystemExit(f"video '{v}' not found")


def cmd_new(slug):
    slug = re.sub(r"[^a-z0-9-]", "-", slug.lower()).strip("-")
    nums = [int(p.name[:3]) for p in VIDEOS.glob("[0-9][0-9][0-9]-*")]
    vid = f"{(max(nums) + 1) if nums else 1:03d}-{slug}"
    d = VIDEOS / vid
    shutil.copytree(TEMPLATES / "video", d)
    s = (d / "script.yaml").read_text().replace("__ID__", vid)
    (d / "script.yaml").write_text(s)
    print(d.relative_to(VIDEOS.parent))


def _status(d: Path):
    b = d / "build"
    if (d / "script.yaml").exists():
        sc = yaml.safe_load((d / "script.yaml").read_text()) or {}
        if sc.get("youtube_id"):
            return "published"
    if (d / "final.mp4").exists():
        return "final"
    if (d / "draft.mp4").exists():
        return "draft"
    if (b / "voice.wav").exists():
        return "voiced"
    return "script"


def cmd_list():
    for d in sorted(VIDEOS.glob("[0-9][0-9][0-9]-*")):
        print(f"{d.name:40s} {_status(d)}")


def cmd_check(d, after_voice=None):
    from .pipeline import check
    after_voice = (d / "build" / "timings.json").exists() if after_voice is None else after_voice
    probs = check(d, after_voice)
    for p in probs:
        print(" ", p)
    if not probs:
        print("  check ok")
    return not any(p.startswith("!") for p in probs)


def cmd_build(d, draft):
    from . import pipeline as P
    from .voice import build_voice
    t0 = time.time()
    print(f"[{d.name}] {'draft' if draft else 'final'} build")
    if not cmd_check(d, after_voice=False):
        raise SystemExit("fix blocking script problems first")
    build_voice(d)
    if not cmd_check(d, after_voice=True):
        raise SystemExit("fix blocking problems (after voice) first")
    print("  render (blender)")
    P.render(d, draft)
    print("  captions")
    P.captions(d)
    P.assemble(d, draft)
    sheet = P.sheet(d)
    print(f"  sheet: {sheet.relative_to(VIDEOS.parent)}   ({time.time() - t0:.0f}s)")


def cmd_looks(d, t):
    """Render one frame in every look side by side -> build/looks.jpg"""
    from PIL import Image, ImageDraw, ImageFont
    from . import pipeline as P
    from .config import BLENDER_DIR, FONTS
    from .voice import build_voice
    build_voice(d)
    looks = sorted(p.stem for p in (BLENDER_DIR / "looks").glob("[a-z]*.py"))
    tiles = []
    for lk in looks:
        P.preview(d, look=lk, times=[t])
        im = Image.open(next((d / "build" / "stills").glob("still_*.jpg"))).convert("RGB").resize((360, 640))
        ImageDraw.Draw(im).text((10, 8), lk, fill="white", stroke_width=4, stroke_fill="black",
                                font=ImageFont.truetype(str(FONTS / "SKDisplay.ttf"), 40))
        tiles.append(im)
    board = Image.new("RGB", (360 * len(tiles), 640))
    for i, im in enumerate(tiles):
        board.paste(im, (360 * i, 0))
    out = d / "build" / "looks.jpg"
    board.save(out, quality=85)
    print(out.relative_to(VIDEOS.parent))


def cmd_models(look=None):
    """Render every generator (own camera each) and tile them into models3d/showcase.jpg."""
    import shutil
    import subprocess
    from PIL import Image
    from . import style as S
    from .config import BLENDER_BIN, BLENDER_DIR, MODELS3D
    names = sorted(p.stem for p in (MODELS3D / "generators").glob("*.py") if not p.stem.startswith("_"))
    only = [n for n in os.environ.get("SK_MODELS", "").split(",") if n]   # quick check of a few models
    names = [n for n in names if n in only] if only else names
    out = MODELS3D / ".showcase"
    shutil.rmtree(out, ignore_errors=True)
    n = len(names)
    stills = ",".join(f"{i + 0.5:.2f}" for i in range(n))
    r = subprocess.run([BLENDER_BIN, "-b", "--factory-startup", "--python-exit-code", "1", "-P",
                        str(BLENDER_DIR / "render.py"), "--", "--scene", str(MODELS3D / "showcase.py"), "--out", str(out),
                        "--frames", str(n * 30 + 30), "--fps", "30", "--res", "540x960", "--look", look or S.DEFAULT_LOOK,
                        "--quality", "draft", "--stills", stills], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("\n".join((r.stdout + r.stderr).splitlines()[-20:]))
    imgs = sorted(out.glob("still_*.jpg"))
    cols = 6
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 216, rows * 384), "white")
    for i, p in enumerate(imgs):
        sheet.paste(Image.open(p).convert("RGB").resize((216, 384)), ((i % cols) * 216, (i // cols) * 384))
    dst = MODELS3D / ("showcase_part.jpg" if only else "showcase.jpg")
    sheet.save(dst, quality=85)
    shutil.rmtree(out, ignore_errors=True)
    print(dst.relative_to(VIDEOS.parent))


def cmd_publish(d, ref):
    m = re.search(r"(?:shorts/|v=|youtu\.be/)([\w-]{11})", ref)
    yid = m.group(1) if m else ref
    p = d / "script.yaml"
    s = p.read_text()
    s = re.sub(r"^youtube_id:.*$", f"youtube_id: {yid}", s, flags=re.M) if re.search(r"^youtube_id:", s, re.M) \
        else s + f"\nyoutube_id: {yid}\n"
    p.write_text(s)
    sc = yaml.safe_load(s)
    log = CHANNEL / "published.csv"
    new = not log.exists()
    with open(log, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["folder", "youtube_id", "date", "title", "topic", "format", "hook_type"])
        w.writerow([d.name, yid, dt.date.today().isoformat(), (sc.get("meta") or {}).get("title", ""),
                    sc.get("topic", ""), sc.get("format", ""), sc.get("hook_type", "")])
    print(f"recorded {d.name} -> {yid}")


def main(argv=None):
    a = list(argv if argv is not None else sys.argv[1:])
    if not a or a[0] in ("help", "-h", "--help"):
        print(HELP)
        return
    c, rest = a[0], a[1:]
    flags = {x for x in rest if x.startswith("--")}
    args = [x for x in rest if not x.startswith("--")]
    draft = "--draft" in flags
    if c == "setup":
        from .setup_assets import main as m
        m("--force" in flags)
    elif c == "new":
        cmd_new(args[0])
    elif c == "list":
        cmd_list()
    elif c == "models":
        cmd_models(args[0] if args else None)
    elif c == "stats":
        from . import analytics as A
        if args[0] == "pull":
            A.pull()
        elif args[0] == "import":
            A.import_csv(args[1])
        else:
            A.report()
    else:
        d = find(args[0])
        from . import pipeline as P
        if c == "check":
            cmd_check(d)
        elif c == "voice":
            from .voice import build_voice
            build_voice(d, force="--force" in flags)
            cmd_check(d, True)
        elif c == "preview":
            from .voice import build_voice
            build_voice(d)
            print(P.preview(d).relative_to(VIDEOS.parent))
        elif c == "looks":
            cmd_looks(d, float(args[1]) if len(args) > 1 else 1.0)
        elif c == "render":
            P.render(d, draft)
        elif c == "captions":
            P.captions(d)
        elif c == "assemble":
            P.assemble(d, draft)
        elif c == "build":
            cmd_build(d, draft)
        elif c == "sheet":
            print(P.sheet(d))
        elif c == "publish":
            cmd_publish(d, args[1])
        else:
            print(HELP)


if __name__ == "__main__":
    main()
