"""TTS per segment -> processed, concatenated voice.wav -> word-level timings.json.

Engines (set in channel/channel.yaml `voice:` or per video `voice:`):
  supertonic  local, fast, CPU. The channel voice (preset M1).
Segments are cached by hash: changing one line only re-synthesizes that line.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml

from .config import CHANNEL, TTS_MODELS
from .timeline import (DEFAULT_PAUSE, TAIL, Segment, Timeline, load_script, norm,
                       parse_say, tts_text)

SR = 48000


def voice_settings(script: dict) -> dict:
    base = {}
    cy = CHANNEL / "channel.yaml"
    if cy.exists():
        base = (yaml.safe_load(cy.read_text()) or {}).get("voice", {})
    return {**base, **(script.get("voice") or {})}


# ---------------------------------------------------------------- engines
def _supertonic(jobs: list[tuple[str, Path]], cfg: dict):
    # Defaults live here, not in channel.yaml: every channel.yaml key is part of the cache hash of ALL videos.
    from supertonic import TTS
    model = TTS_MODELS / "supertonic-3"
    if not (model / "onnx").exists():
        raise SystemExit(f"Supertonic model missing: {model}. Run `./sk setup`.")
    tts = TTS(model_dir=model, auto_download=False)
    style = tts.get_voice_style(voice_name=cfg.get("supertonic_voice", "M1"))
    for text, out in jobs:
        np.random.seed(int(cfg.get("seed", 0)))   # the model starts from numpy noise: same text, same take
        wav, _ = tts.synthesize(text, voice_style=style, lang="de", total_steps=int(cfg.get("supertonic_steps", 10)),
                                speed=float(cfg.get("supertonic_speed", 1.1)))
        sf.write(str(out), np.asarray(wav, dtype=np.float32).squeeze(), tts.sample_rate)


ENGINES = {"supertonic": _supertonic}


def _process(raw: Path, out: Path, speed: float):
    """trim silence both ends, tempo, 48k mono."""
    af = ("silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.02,"
          "areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.05,areverse")
    if abs(speed - 1.0) > 1e-3:
        af += f",atempo={speed}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", af,
                    "-ar", str(SR), "-ac", "1", str(out)], check=True)


# ---------------------------------------------------------------- alignment
_whisper = None


def _whisper_model(size="small"):
    global _whisper
    if _whisper is None:
        from faster_whisper import WhisperModel
        root = str(TTS_MODELS / "whisper")
        want = os.environ.get("SK_WHISPER_DEVICE", "auto")
        if want in ("auto", "cuda") and _cuda_count() > 0:
            try:   # smoke test: a CUDA build without cuBLAS/cuDNN only fails at transcribe time
                m = WhisperModel(size, device="cuda", compute_type="float16", download_root=root)
                list(m.transcribe(np.zeros(16000, np.float32), language="de")[0])
                _whisper = m
                print("  whisper on cuda")
            except Exception as e:
                print(f"  whisper: cuda failed ({str(e).splitlines()[0][:120]}), using cpu")
        if _whisper is None:
            _whisper = WhisperModel(size, device="cpu", compute_type="int8", download_root=root)
    return _whisper


def _cuda_count() -> int:
    try:
        import ctranslate2
        return ctranslate2.get_cuda_device_count()
    except Exception:
        return 0


def _align_units(units, wav: Path, prompt: str):
    """Set unit.start/end (relative to wav start) using whisper word timestamps
    matched onto the known script words."""
    script_words = []  # (unit_idx, norm_word)
    for i, u in enumerate(units):
        for w in u.spoken_words or [u.spoken]:
            script_words.append((i, norm(w)))
    dur = sf.info(str(wav)).duration
    try:
        audio, sr = sf.read(str(wav), dtype="float32")
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        n16 = int(len(audio) * 16000 / sr)
        audio16 = np.interp(np.linspace(0, len(audio) - 1, n16), np.arange(len(audio)), audio).astype(np.float32)
        def run(p):
            segs, _ = _whisper_model().transcribe(audio16, language="de", word_timestamps=True,
                                                  initial_prompt=p, beam_size=5,
                                                  condition_on_previous_text=False)
            out = [(norm(w.word), w.start, w.end) for s in segs for w in (s.words or []) if norm(w.word)]
            # usable words = matched to the script AND with a real duration (the prompt sometimes makes
            # whisper collapse words to zero length at the segment start)
            sm_ = SequenceMatcher(a=[w for _, w in script_words], b=[w for w, _, _ in out], autojunk=False)
            good = sum(1 for a_, b_, n in sm_.get_matching_blocks() for q in range(n) if out[b_ + q][2] > out[b_ + q][1])
            return out, good
        ww, good = run(prompt)
        if good < 0.8 * len(script_words):        # retry without the prompt, keep the better result
            ww2, good2 = run(None)
            if good2 > good:
                ww = ww2
    except Exception as e:  # alignment must never block a build
        print(f"  ! whisper failed ({e}); using proportional timing")
        ww = []
    ok = bool(ww)
    times = [None] * len(script_words)
    sm = SequenceMatcher(a=[w for _, w in script_words], b=[w for w, _, _ in ww], autojunk=False)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            times[a + k] = (ww[b + k][1], ww[b + k][2])
    # interpolate gaps proportionally to word length
    lengths = [max(2, len(w)) for _, w in script_words]
    i = 0
    while i < len(times):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(times) and times[j] is None:
            j += 1
        t0 = times[i - 1][1] if i > 0 else 0.0
        t1 = times[j][0] if j < len(times) else dur
        tot = sum(lengths[i:j])
        t = t0
        for k in range(i, j):
            d = (t1 - t0) * lengths[k] / tot
            times[k] = (t, t + d)
            t += d
        i = j
    for u in units:
        u.start, u.end = 1e9, 0.0
    for (ui, _), (s, e) in zip(script_words, times):
        units[ui].start = min(units[ui].start, s)
        units[ui].end = max(units[ui].end, e)
    # make units contiguous & monotonic
    for k in range(1, len(units)):
        units[k].start = max(units[k].start, units[k - 1].start + 0.01)
    return ok


# ---------------------------------------------------------------- main
def build_voice(video_dir: Path, force=False) -> Timeline:
    video_dir = Path(video_dir)
    script = load_script(video_dir)
    cfg = voice_settings(script)
    engine = cfg.get("engine", "supertonic")
    speed = float(cfg.get("speed", 1.0))
    vdir = video_dir / "build" / "voice"
    vdir.mkdir(parents=True, exist_ok=True)

    plan = []  # (seg dict, units, text, raw path, proc path)
    for i, seg in enumerate(script["segments"]):
        units = parse_say(seg["say"])
        for u in units:
            u.seg = seg["id"]
        text = tts_text(units)
        key = json.dumps([engine, cfg, text], sort_keys=True, ensure_ascii=False)
        h = hashlib.sha1(key.encode()).hexdigest()[:10]
        raw = vdir / f"{i:02d}_{seg['id']}_{h}.raw.wav"
        proc = vdir / f"{i:02d}_{seg['id']}_{h}.wav"
        plan.append((seg, units, text, raw, proc))

    todo = [(t, r) for _, _, t, r, p in plan if force or not p.exists()]
    if todo and engine not in ENGINES:
        raise SystemExit(f"Voice engine '{engine}' is no longer installed and {len(todo)} segment(s) have no saved audio. "
                         "Delete the `voice:` line in this video's script.yaml to re-voice it with the channel voice.")
    if todo:
        print(f"  TTS ({engine}): {len(todo)} segment(s)")
        ENGINES[engine](todo, cfg)
    for _, _, _, raw, proc in plan:
        if force or not proc.exists():
            _process(raw, proc, speed)

    # alignment cache keyed on processed file names
    akey = hashlib.sha1("".join(p.name for *_, p in plan).encode()).hexdigest()[:10]
    acache = vdir / f"align_{akey}.json"
    cached = json.loads(acache.read_text()) if acache.exists() and not force else None

    t = 0.0
    all_ok = True
    segs, chunks = [], []
    for k, (seg, units, text, raw, proc) in enumerate(plan):
        audio, sr = sf.read(str(proc), dtype="float32")
        if cached:
            for u, (s, e) in zip(units, cached[k]):
                u.start, u.end = s, e
        else:
            print(f"  align {seg['id']}")
            if not _align_units(units, proc, text):
                all_ok = False
        speech = len(audio) / SR
        pause = seg.get("pause", DEFAULT_PAUSE) + seg.get("hold", 0.0)
        for u in units:
            u.start += t
            u.end += t
        segs.append(Segment(seg["id"], t, t + speech + pause, t + speech, seg.get("captions", True), units))
        chunks += [audio, np.zeros(int(pause * SR), dtype="float32")]
        t += speech + pause
    if not cached and all_ok:
        acache.write_text(json.dumps([[(u.start - s.start, u.end - s.start) for u in s.units] for s in segs]))
    chunks.append(np.zeros(int(TAIL * SR), dtype="float32"))
    sf.write(str(video_dir / "build" / "voice.wav"), np.concatenate(chunks), SR)
    tl = Timeline(segs, t + TAIL, estimated=False)
    (video_dir / "build" / "timings.json").write_text(json.dumps(tl.to_json(), ensure_ascii=False, indent=1))
    print(f"  voice: {tl.duration:.1f}s, hook {segs[0].speech_end:.2f}s")
    return tl
