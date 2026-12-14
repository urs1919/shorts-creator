"""Burned-in captions as a transparent overlay band (Pillow -> qtrle .mov).
Style: words appear faint, turn solid ink when spoken; active word sits on an ochre
marker swipe; *emphasized* words turn red. Paper-colored outline for legibility.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import style as S
from .config import FONTS, FPS, W
from .timeline import Timeline

PUNCT_BREAK = (".", "!", "?", ":", ";", ",", "…")


def hex_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def chunk_units(tl: Timeline):
    chunks = []
    for seg in tl.segments:
        if not seg.captions:
            continue
        cur = []
        for u in seg.units:
            cur.append(u)
            text = " ".join(x.display for x in cur)
            if (len(cur) >= S.CAP_MAX_WORDS or len(text) >= S.CAP_MAX_CHARS
                    or u.display.endswith(PUNCT_BREAK)):
                chunks.append(cur)
                cur = []
        if cur:
            chunks.append(cur)
    out = []
    for i, c in enumerate(chunks):
        start = c[0].start
        nxt = chunks[i + 1][0].start if i + 1 < len(chunks) else 1e9
        end = min(nxt, c[-1].end + 0.35)
        out.append((start, end, c))
    return out


class _Fonts:
    def __init__(self):
        self.cache = {}

    def get(self, size):
        if size not in self.cache:
            self.cache[size] = ImageFont.truetype(str(FONTS / S.FONT_FILES[S.FONT_DISPLAY]), size)
        return self.cache[size]


def _layout(words, font, max_w):
    space = font.getlength(" ")
    lines, line, lw = [], [], 0
    for w in words:
        ww = font.getlength(w)
        if line and lw + space + ww > max_w:
            lines.append(line)
            line, lw = [], 0
        line.append(w)
        lw += (space if lw else 0) + ww
    if line:
        lines.append(line)
    return lines, space


def render_frame(chunk, t, fonts: _Fonts, band_h=S.CAP_BAND_H):
    start, end, units = chunk
    age = t - start
    pop = min(1.0, age / 0.12)
    scale = 0.86 + 0.14 * (1 - (1 - pop) ** 3)
    size = int(S.CAP_FONT_SIZE * scale)
    font = fonts.get(size)
    img = Image.new("RGBA", (W, band_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    words = [u.display for u in units]
    lines, space = _layout(words, font, W - 160)
    asc, desc = font.getmetrics()
    lh = int((asc + desc) * 1.05)
    y = (band_h - lh * len(lines)) // 2
    active = max([i for i, u in enumerate(units) if u.start <= t] or [-1])
    k = 0
    for line in lines:
        lw = sum(font.getlength(w) for w in line) + space * (len(line) - 1)
        x = (W - lw) / 2
        for w in line:
            u = units[k]
            ww = font.getlength(w)
            spoken = u.start <= t
            if k == active:
                pad = 12
                d.rounded_rectangle([x - pad, y + lh * 0.08, x + ww + pad, y + lh * 0.98], radius=14,
                                    fill=hex_rgba(S.CAP_ACTIVE_BG), outline=hex_rgba(S.CAP_STROKE_COLOR), width=6)
                d.text((x, y), w, font=font, fill=hex_rgba(S.CAP_ACTIVE_TEXT))
            elif spoken or S.CAP_UPCOMING_ALPHA > 0:
                a = 255 if spoken else int(255 * S.CAP_UPCOMING_ALPHA)
                col = hex_rgba(S.CAP_EMPH if u.emph else S.CAP_TEXT, a)
                d.text((x, y), w, font=font, fill=col, stroke_width=S.CAP_STROKE,
                       stroke_fill=hex_rgba(S.CAP_STROKE_COLOR, a))
            x += ww + space
            k += 1
        y += lh
    return img


def render_captions(tl: Timeline, out: Path, fps=FPS):
    chunks = chunk_units(tl)
    fonts = _Fonts()
    n = int(round(tl.duration * fps))
    empty = Image.new("RGBA", (W, S.CAP_BAND_H), (0, 0, 0, 0)).tobytes()
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
         "-s", f"{W}x{S.CAP_BAND_H}", "-r", str(fps), "-i", "-", "-c:v", "qtrle", str(out)],
        stdin=subprocess.PIPE)
    cache = {}
    ci = 0
    for f in range(n):
        t = f / fps
        while ci < len(chunks) and chunks[ci][1] <= t:
            ci += 1
        if ci < len(chunks) and chunks[ci][0] <= t < chunks[ci][1]:
            ch = chunks[ci]
            active = sum(1 for u in ch[2] if u.start <= t)
            pop_f = min(int((t - ch[0]) * fps), 5)
            key = (ci, active, pop_f)
            if key not in cache:
                cache[key] = render_frame(ch, t, fonts).tobytes()
            proc.stdin.write(cache[key])
        else:
            proc.stdin.write(empty)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("caption encode failed")
