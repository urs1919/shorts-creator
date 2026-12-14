#!/usr/bin/env python3
"""Chatterbox Multilingual TTS CLI (German by default).

Single:  synth.py --text "Hallo Welt." --out out.wav [--ref ref.wav] [--lang de]
                  [--exaggeration 0.5] [--cfg 0.5] [--temperature 0.8] [--seed 0]
                  [--device auto|cuda|cpu|mps] [--pause 0.25] [--no-split] [--retries 2]
Batch:   synth.py --batch job.json [same options as defaults]
         job.json = [{"text": "...", "out": "a.wav"}, ...]
         Per-item optional keys: ref, lang, exaggeration, cfg, temperature, seed.
The model is loaded once per process. Output: mono 16-bit wav at the model's native 24 kHz.
"""
import argparse
import json
import os
import random
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_REF = HERE / "ref" / "thorsten_ref.wav"

# Let unsupported MPS ops fall back to CPU instead of crashing.
os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")

import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
import torch  # noqa: E402


def seed_all(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    if torch.backends.mps.is_available():
        torch.mps.manual_seed(seed)


SENT_SPLIT = re.compile(r'(?<=[.!?…])\s+(?=[A-ZÄÖÜ0-9"„»(])')
MAX_CPS = 22.0  # chars/second above which a chunk is assumed truncated (Thorsten speaks ~15-18)


def split_sentences(text: str):
    return [s.strip() for s in SENT_SPLIT.split(text.strip()) if s.strip()]


def pick_device(name: str) -> str:
    """auto = CUDA (NVIDIA) if available, else CPU. MPS only when asked for explicitly:
    on the 8 GB M1 it was ~3x slower than CPU (swapping)."""
    if name == "cuda" and not torch.cuda.is_available():
        print("[synth] cuda requested but not available (CPU-only torch build?); using cpu", file=sys.stderr)
        return "cpu"
    if name != "auto":
        return name
    return "cuda" if torch.cuda.is_available() else "cpu"


def load_model(device: str):
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS

    try:
        return ChatterboxMultilingualTTS.from_pretrained(device=device), device
    except Exception as e:  # MPS/CUDA problems -> CPU
        if device != "cpu":
            print(f"[synth] load on {device} failed ({e}); falling back to cpu", file=sys.stderr)
            return ChatterboxMultilingualTTS.from_pretrained(device="cpu"), "cpu"
        raise


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--text")
    g.add_argument("--batch", help="JSON list of {text, out}")
    ap.add_argument("--out", help="output wav (single mode)")
    ap.add_argument("--ref", default=str(DEFAULT_REF) if DEFAULT_REF.exists() else None,
                    help="reference voice wav (default: ref/thorsten_ref.wav; 'none' = built-in voice)")
    ap.add_argument("--lang", default="de")
    ap.add_argument("--exaggeration", type=float, default=0.5)
    ap.add_argument("--cfg", type=float, default=0.5)
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--device", default="auto", choices=["auto", "cuda", "mps", "cpu"],
                    help="auto = cuda if available, else cpu (mps only explicitly: ~3x slower on an 8 GB M1)")
    ap.add_argument("--pause", type=float, default=0.25, help="silence between sentences (s)")
    ap.add_argument("--no-split", action="store_true", help="generate whole text in one pass")
    ap.add_argument("--retries", type=int, default=2, help="re-generate a sentence that looks truncated")
    a = ap.parse_args()

    if a.text is not None:
        if not a.out:
            ap.error("--out is required with --text")
        jobs = [{"text": a.text, "out": a.out}]
    else:
        jobs = json.loads(Path(a.batch).read_text(encoding="utf-8"))
        if not isinstance(jobs, list):
            ap.error("batch file must contain a JSON list")

    t0 = time.time()
    model, device = load_model(pick_device(a.device))
    print(f"[synth] model loaded on {device} in {time.time() - t0:.1f}s", file=sys.stderr)

    cond_key = None  # (ref, exaggeration) of currently prepared conditionals
    total_audio = total_gen = 0.0
    for i, job in enumerate(jobs):
        ref = job.get("ref", a.ref)
        if ref in (None, "", "none"):
            ref = None
        exag = float(job.get("exaggeration", a.exaggeration))
        out = Path(job["out"])
        out.parent.mkdir(parents=True, exist_ok=True)

        # Prepare the voice once per distinct (ref, exaggeration); otherwise reuse.
        if ref and cond_key != (ref, exag):
            model.prepare_conditionals(ref, exaggeration=exag)
            cond_key = (ref, exag)
        elif not ref and cond_key is not None:
            # Switching back to the built-in voice: reload model's default conds.
            from chatterbox.mtl_tts import Conditionals
            from huggingface_hub import hf_hub_download
            model.conds = Conditionals.load(hf_hub_download("ResembleAI/chatterbox", "conds.pt"),
                                            map_location="cpu").to(model.device)
            cond_key = None

        seed = int(job.get("seed", a.seed))
        chunks = [job["text"].strip()] if a.no_split else split_sentences(job["text"])
        gap = np.zeros(int(a.pause * model.sr), dtype=np.float32)
        pieces = []
        t1 = time.time()
        for ci, chunk in enumerate(chunks):
            for attempt in range(a.retries + 1):
                seed_all(seed + ci + 1000 * attempt)
                wav = model.generate(
                    chunk,
                    language_id=job.get("lang", a.lang),
                    exaggeration=exag,
                    cfg_weight=float(job.get("cfg", a.cfg)),
                    temperature=float(job.get("temperature", a.temperature)),
                )
                piece = wav.squeeze().detach().cpu().numpy().astype(np.float32)
                cps = len(chunk) / max(len(piece) / model.sr, 1e-6)
                if cps <= MAX_CPS:
                    break
                print(f"[synth]   chunk {ci + 1} looks truncated ({cps:.0f} chars/s), retry {attempt + 1}",
                      file=sys.stderr)
            pieces.append(piece)
            if ci < len(chunks) - 1:
                pieces.append(gap)
        dt = time.time() - t1
        audio = np.concatenate(pieces)
        sf.write(str(out), audio, model.sr, subtype="PCM_16")
        dur = len(audio) / model.sr
        total_audio += dur
        total_gen += dt
        print(f"[synth] {i + 1}/{len(jobs)} {out} audio={dur:.2f}s gen={dt:.1f}s rtf={dt / max(dur, 1e-6):.2f}",
              file=sys.stderr)

    print(f"[synth] done: {len(jobs)} file(s), audio={total_audio:.2f}s, gen={total_gen:.1f}s, "
          f"rtf={total_gen / max(total_audio, 1e-6):.2f}, total wall={time.time() - t0:.1f}s", file=sys.stderr)


if __name__ == "__main__":
    main()
