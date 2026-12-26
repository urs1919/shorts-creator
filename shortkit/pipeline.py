"""Build steps: check -> voice -> blender (preview stills | draft | final frames) -> captions -> assemble."""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import style as S
from .config import BLENDER_BIN, BLENDER_DIR, DRAFT_FPS, DRAFT_H, DRAFT_W, FONTS, FPS, H, MUSIC, ROOT, SFX, W
from .timeline import load_script, load_timeline, parse_say

READY = ROOT / "ready"


def _run(cmd, quiet=True, **kw):
    r = subprocess.run(cmd, capture_output=quiet, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode != 0:
        tail = "\n".join(((r.stdout or "") + (r.stderr or "")).splitlines()[-25:]) if quiet else ""
        raise SystemExit(f"command failed ({r.returncode}): {' '.join(map(str, cmd[:5]))} ...\n{tail}")
    return r


def look_of(sc: dict) -> str:
    return sc.get("look") or S.DEFAULT_LOOK


# ---------------------------------------------------------------- check
def check(video_dir: Path, after_voice=False) -> list[str]:
    """Problems: '!' = blocking, '~' = warning."""
    sc = load_script(video_dir)
    p = []
    segs = sc.get("segments") or []
    if not segs or segs[0]["id"] != "hook":
        p.append("! first segment must have id 'hook'")
    else:
        n = sum(len(u.spoken_words) for u in parse_say(segs[0]["say"]))
        if n > 14:
            p.append(f"! hook has {n} words (max 14). Cut it.")
        if not segs[0].get("visual"):
            p.append("! hook needs a 'visual' note (what moves on screen at frame 0)")
    for k in ("topic", "format", "hook_type"):
        if not sc.get(k):
            p.append(f"~ set '{k}' for analytics")
    meta = sc.get("meta") or {}
    if not meta.get("title"):
        p.append("! meta.title missing")
    elif len(meta["title"]) > 70:
        p.append(f"~ title is {len(meta['title'])} chars (aim <= 60)")
    if not meta.get("hashtags"):
        p.append("! meta.hashtags missing (they go in the title and the description)")
    elif meta.get("title"):
        left = [t for t in meta["hashtags"] if "#" + str(t).lstrip("#").lower() not in upload_title(meta).lower().split()]
        if left:
            p.append(f"~ no room in the title (max {TITLE_MAX} chars) for: {', '.join(map(str, left))}. Shorten the title or hashtags")
    if not any(s["id"] == "loop" for s in segs):
        p.append("~ no 'loop' segment: end should flow back into the hook")
    for i, why in (("surprise", "first real surprise by second 8"), ("cta", "subscribe line in the middle")):
        if not any(s["id"] == i for s in segs):
            p.append(f"~ no '{i}' segment: {why} (docs/hooks.md)")
    if after_voice:
        tl = load_timeline(video_dir)
        if tl.segment(segs[0]["id"]).speech_end > 3.5:
            p.append(f"! hook takes {tl.segment(segs[0]['id']).speech_end:.1f}s to say (max 3.5s)")
        ids = {s["id"] for s in segs}
        if "surprise" in ids and tl.segment("surprise").start > 8:
            p.append(f"~ surprise starts at {tl.segment('surprise').start:.1f}s (by 8s)")
        if "cta" in ids and not 0.35 <= tl.segment("cta").start / tl.duration <= 0.65:
            p.append(f"~ subscribe line at {tl.segment('cta').start / tl.duration:.0%} of the video (aim 40-60%)")
        if tl.duration > 40:
            p.append(f"~ total {tl.duration:.1f}s (aim 20-35s)")
    return p


# ---------------------------------------------------------------- blender
def _blender(video_dir: Path, out: Path, mode: str, stills=None, look=None):
    sc = load_script(video_dir)
    tl = load_timeline(video_dir)
    fps = DRAFT_FPS if mode == "draft" else FPS
    w, h = (DRAFT_W, DRAFT_H) if mode in ("draft", "preview") else (W, H)
    frames = max(1, math.ceil(tl.duration * fps))
    b = video_dir / "build"
    b.mkdir(exist_ok=True)
    cmd = [BLENDER_BIN, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(BLENDER_DIR / "render.py"),
           "--", "--scene", str(video_dir / "scene.py"), "--out", str(out), "--frames", str(frames),
           "--fps", str(fps), "--res", f"{w}x{h}", "--look", look or look_of(sc),
           "--quality", "final" if mode == "final" else "draft",
           "--timings", str(b / "timings.json"), "--report", str(b / "scene_out.json")]
    if stills:
        cmd += ["--stills", ",".join(f"{t:.2f}" for t in stills)]
    r = _run(cmd, quiet=not os.environ.get("SK_VERBOSE"))
    for line in (r.stdout or "").splitlines():
        if line.startswith("SKWARN "):
            print(f"  ~ {line[7:]}")
    return fps


def sheet_times(dur, n_extra=5):
    """10 frames, dense in the opening (where most viewers are lost)."""
    return [0.05, 1.0, 2.5, 4.0, 6.5] + [6.5 + (dur - 7.0) * (i + 1) / n_extra for i in range(n_extra)]


def preview(video_dir: Path, look=None, times=None) -> Path:
    """Render only the 10 contact-sheet frames (fast, half res) -> build/sheet.jpg."""
    tl = load_timeline(video_dir)
    out = video_dir / "build" / "stills"
    if out.exists():
        shutil.rmtree(out)
    _blender(video_dir, out, "preview", stills=times or sheet_times(tl.duration), look=look)
    imgs = sorted(out.glob("still_*.jpg"))
    return _tile(video_dir, [(float(p.stem[6:]), Image.open(p)) for p in imgs])


def render(video_dir: Path, draft=False):
    out = video_dir / "build" / ("frames_draft" if draft else "frames")
    if out.exists():
        shutil.rmtree(out)
    fps = _blender(video_dir, out, "draft" if draft else "final")
    (out / "meta.json").write_text(json.dumps({"fps": fps}))


# ---------------------------------------------------------------- captions
def captions(video_dir: Path):
    from .captions import render_captions
    render_captions(load_timeline(video_dir), video_dir / "build" / "captions.mov")


# ---------------------------------------------------------------- assemble
def _pick_music(sc: dict):
    m = sc.get("music", "auto")
    if not m or m == "none":
        return None
    tracks = sorted(p for p in MUSIC.glob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg", ".flac"))
    if m == "auto":
        return tracks[sum(map(ord, sc.get("id", ""))) % len(tracks)] if tracks else None
    p = MUSIC / m
    return p if p.exists() else None


def assemble(video_dir: Path, draft=False):
    b = video_dir / "build"
    sc = load_script(video_dir)
    dur = load_timeline(video_dir).duration
    frames = b / ("frames_draft" if draft else "frames")
    fps_in = json.loads((frames / "meta.json").read_text())["fps"]
    so = b / "scene_out.json"
    cues = json.loads(so.read_text()).get("sfx", []) if so.exists() else []
    inputs = ["-framerate", str(fps_in), "-i", str(frames / "%04d.jpg")]
    vf = [f"[0:v]scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1[v0]"]
    last, idx = "v0", 1
    if (b / "captions.mov").exists() and sc.get("captions", True):
        inputs += ["-i", str(b / "captions.mov")]
        vf.append(f"[{last}][{idx}:v]overlay=0:{S.CAP_BAND_Y}:eof_action=pass[vc]")
        last, idx = "vc", idx + 1
    post = []
    if S.GRAIN:
        post.append(f"noise=alls={S.GRAIN}")
    if S.VIGNETTE:
        post.append("vignette=PI/7")
    post.append("format=yuv420p")
    vf.append(f"[{last}]{','.join(post)}[vout]")

    inputs += ["-i", str(b / "voice.wav")]
    vi, idx = idx, idx + 1
    af = [f"[{vi}:a]highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,"
          f"equalizer=f=3500:t=q:w=1.2:g=2,aformat=channel_layouts=stereo,asplit=2[vo][key]"]
    mix = ["[vo]"]
    for k, c in enumerate(cues):
        f = SFX / f"{c['name']}.wav"
        if not f.exists():
            continue
        inputs += ["-i", str(f)]
        ms = max(0, int(c["t"] * 1000))
        af.append(f"[{idx}:a]aformat=channel_layouts=stereo,adelay={ms}|{ms},volume={S.SFX_DB + c.get('db', 0)}dB[s{k}]")
        mix.append(f"[s{k}]")
        idx += 1
    music = _pick_music(sc)
    if music:
        inputs += ["-stream_loop", "-1", "-i", str(music)]
        af.append(f"[{idx}:a]aformat=channel_layouts=stereo,aresample=48000,volume={S.MUSIC_DB + sc.get('music_db', 0)}dB,"
                  f"afade=t=out:st={max(0, dur - 1.0)}:d=1[mraw];"
                  f"[mraw][key]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[mus]")
        mix.append("[mus]")
        idx += 1
    else:
        af.append("[key]anullsink")
    af.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=longest,"
              f"loudnorm=I={S.LUFS}:TP=-1.5:LRA=11,aresample=48000[aout]")
    out = video_dir / ("draft.mp4" if draft else "final.mp4")
    _run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(vf + af),
          "-map", "[vout]", "-map", "[aout]", "-t", f"{dur:.3f}", "-r", str(FPS),
          "-c:v", "libx264", "-preset", "veryfast" if draft else "slow", "-crf", "23" if draft else "18",
          "-maxrate", "16M", "-bufsize", "32M", "-profile:v", "high",
          "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])
    print(f"  -> {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out} ({dur:.1f}s)")
    if not draft:
        write_upload(video_dir)
    return out


TITLE_MAX = 100     # YouTube's hard limit


def upload_title(meta: dict) -> str:
    """Title + hashtags (channel rule: hashtags go in the title AND the description).
    Adds them in order, skipping any that would exceed YouTube's 100 characters."""
    title = (meta.get("title") or "").strip()
    for t in meta.get("hashtags") or []:
        tag = "#" + str(t).lstrip("#")
        if tag.lower() not in title.lower().split() and len(title) + 1 + len(tag) <= TITLE_MAX:
            title += " " + tag
    return title


# Channel rule + Supertonic license: every description says that the voice is machine-generated.
VOICE_NOTICE = "Hinweis: Die Stimme in diesem Video ist computergeneriert (KI)."


def upload_description(meta: dict) -> str:
    """meta.description + optional channel footer + the mandatory voice notice (added once)."""
    foot = ROOT / "channel" / "upload_footer.txt"
    parts = [(meta.get("description") or "").strip(), foot.read_text().strip() if foot.exists() else ""]
    if not any(VOICE_NOTICE in p for p in parts):
        parts.append(VOICE_NOTICE)
    return "\n\n".join(p for p in parts if p)


def write_upload(video_dir: Path):
    sc = load_script(video_dir)
    m = sc.get("meta") or {}
    tags = m.get("hashtags", [])
    desc = upload_description(m)
    txt = (f"TITLE:\n{upload_title(m)}\n\nDESCRIPTION:\n{desc}\n\n"
           f"{' '.join('#' + t.lstrip('#') for t in tags)}\n\nTAGS:\n{', '.join(m.get('tags', []))}\n\n"
           f"AI DISCLOSURE (Studio > Details > 'Altered or synthetic content'): YES (synthetic voice)\n")
    (video_dir / "upload.txt").write_text(txt)
    READY.mkdir(exist_ok=True)
    shutil.copy(video_dir / "final.mp4", READY / f"{video_dir.name}.mp4")
    (READY / f"{video_dir.name}.txt").write_text(txt)


# ---------------------------------------------------------------- contact sheet
def _tile(video_dir: Path, frames: list, name="sheet.jpg") -> Path:
    tw, th = 270, 480
    img = Image.new("RGB", (tw * 5, th * 2), "white")
    font = ImageFont.truetype(str(FONTS / "SKMono.ttf"), 22)
    for i, (t, im) in enumerate(frames[:10]):
        im = im.convert("RGB").resize((tw, th))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 80, 28], fill="black")
        d.text((5, 2), f"{t:.1f}s", fill="white", font=font)
        img.paste(im, ((i % 5) * tw, (i // 5) * th))
    out = video_dir / "build" / name
    img.save(out, quality=80)
    return out


def sheet(video_dir: Path, src: Path | None = None) -> Path:
    """Contact sheet from the finished video (with captions)."""
    src = src or (video_dir / "final.mp4" if (video_dir / "final.mp4").exists() else video_dir / "draft.mp4")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(src)], capture_output=True, text=True).stdout.strip())
    tmp = video_dir / "build" / "_f.png"
    frames = []
    for t in sheet_times(dur):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1",
                        str(tmp)], check=True)
        frames.append((t, Image.open(tmp).copy()))
    tmp.unlink(missing_ok=True)
    return _tile(video_dir, frames)
