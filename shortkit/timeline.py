"""Script parsing + timeline (segment/word timings).

`say` syntax in script.yaml:
  plain words                -> spoken and shown in captions as written
  *Wort*                     -> emphasized in captions (accent color)
  {Anzeige|gesprochen}       -> captions show "Anzeige", TTS says "gesprochen"
                                e.g. {10^6|zehn hoch sechs}, {NASA|Nasa}
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .config import CHANNEL

TOKEN_RE = re.compile(r"\*?\{[^}]*\}\*?[.,!?:;…]*|\S+")
EST_WPS = 2.7          # words/second estimate before TTS exists
DEFAULT_PAUSE = 0.22   # silence after each segment (s)
TAIL = 0.35            # silence after last segment (s), keep short for loops


def norm(w: str) -> str:
    return re.sub(r"[^0-9a-zäöüß]", "", w.lower())


@dataclass
class Unit:
    display: str
    spoken: str
    emph: bool = False
    seg: str = ""
    start: float = 0.0
    end: float = 0.0

    @property
    def spoken_words(self):
        return [w for w in self.spoken.split() if norm(w)]


def parse_say(text: str) -> list[Unit]:
    units = []
    for tok in TOKEN_RE.findall(text.strip()):
        emph = False
        t = tok
        if t.startswith("*") and "*" in t[1:]:
            emph = True
            t = t[1:]
            t = t.replace("*", "", 1)
        if t.startswith("{"):
            close = t.index("}")
            inner, trail = t[1:close], t[close + 1:]
            if "|" in inner:
                disp, spk = inner.split("|", 1)
            else:
                disp = spk = inner
            units.append(Unit(disp.strip() + trail, spk.strip() + trail, emph))
        else:
            units.append(Unit(t, t, emph))
    return units


def load_pronunciation() -> dict:
    p = CHANNEL / "pronunciation.yaml"
    if p.exists():
        return yaml.safe_load(p.read_text()) or {}
    return {}


def tts_text(units: list[Unit], pron: dict | None = None) -> str:
    pron = pron if pron is not None else load_pronunciation()
    words = []
    for u in units:
        for w in u.spoken.split():
            core = re.sub(r"[.,!?:;…]+$", "", w)
            trail = w[len(core):]
            words.append(pron.get(core, core) + trail)
    return " ".join(words)


def load_script(video_dir: Path) -> dict:
    return yaml.safe_load((Path(video_dir) / "script.yaml").read_text())


@dataclass
class Segment:
    id: str
    start: float
    end: float
    speech_end: float
    captions: bool = True
    units: list = field(default_factory=list)

    @property
    def dur(self):
        return self.end - self.start


class Timeline:
    def __init__(self, segments: list[Segment], duration: float, estimated: bool):
        self.segments = segments
        self.duration = duration
        self.estimated = estimated
        self.units = [u for s in segments for u in s.units]

    def segment(self, sid: str) -> Segment:
        for s in self.segments:
            if s.id == sid:
                return s
        raise KeyError(f"segment '{sid}' not in script; have {[s.id for s in self.segments]}")

    def find(self, word: str, nth: int = 1, seg: str | None = None) -> Unit:
        target = norm(word)
        pool = self.segment(seg).units if seg else self.units
        hits = [u for u in pool if norm(u.display) == target or norm(u.spoken) == target
                or target in [norm(w) for w in u.spoken.split()]]
        if len(hits) < nth:
            # fallback: prefix match (German inflections)
            hits = [u for u in pool if norm(u.display).startswith(target)]
        if len(hits) < nth:
            raise KeyError(f"word '{word}' (#{nth}) not found in {'segment ' + seg if seg else 'script'}")
        return hits[nth - 1]

    def to_json(self):
        return {
            "duration": self.duration,
            "estimated": self.estimated,
            "segments": [
                {"id": s.id, "start": s.start, "end": s.end, "speech_end": s.speech_end,
                 "captions": s.captions,
                 "units": [{"display": u.display, "spoken": u.spoken, "emph": u.emph,
                            "start": u.start, "end": u.end} for u in s.units]}
                for s in self.segments
            ],
        }

    @classmethod
    def from_json(cls, d):
        segs = []
        for s in d["segments"]:
            units = [Unit(u["display"], u["spoken"], u["emph"], s["id"], u["start"], u["end"])
                     for u in s["units"]]
            segs.append(Segment(s["id"], s["start"], s["end"], s["speech_end"],
                                s.get("captions", True), units))
        return cls(segs, d["duration"], d.get("estimated", False))


def estimate(script: dict) -> Timeline:
    """Rough timeline from word counts, so scenes can be previewed before TTS."""
    t = 0.0
    segs = []
    for seg in script["segments"]:
        units = parse_say(seg["say"])
        for u in units:
            u.seg = seg["id"]
        n_words = sum(max(1, len(u.spoken_words)) for u in units)
        speech = n_words / EST_WPS
        start = t
        per = speech / max(1, len(units))
        for i, u in enumerate(units):
            u.start = start + i * per
            u.end = u.start + per
        end = start + speech + seg.get("pause", DEFAULT_PAUSE) + seg.get("hold", 0.0)
        segs.append(Segment(seg["id"], start, end, start + speech, seg.get("captions", True), units))
        t = end
    return Timeline(segs, t + TAIL, estimated=True)


def load_timeline(video_dir: Path) -> Timeline:
    video_dir = Path(video_dir)
    tj = video_dir / "build" / "timings.json"
    script = load_script(video_dir)
    if tj.exists():
        tl = Timeline.from_json(json.loads(tj.read_text()))
        if [s.id for s in tl.segments] == [s["id"] for s in script["segments"]]:
            return tl
    return estimate(script)
