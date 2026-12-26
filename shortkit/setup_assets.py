"""One-time asset generation: fonts, procedural SFX, TTS models.
Idempotent: skips what already exists (use --force to rebuild)."""
from __future__ import annotations

import subprocess
import sys
import urllib.request

import numpy as np
import soundfile as sf

from . import style as S
from .config import FONTS, SFX, TTS_MODELS, VENV_PY

GF = "https://github.com/google/fonts/raw/main/ofl"
FONT_SOURCES = {
    "BricolageGrotesque-VF.ttf": f"{GF}/bricolagegrotesque/BricolageGrotesque%5Bopsz,wdth,wght%5D.ttf",
    "IBMPlexMono-SemiBold.ttf": f"{GF}/ibmplexmono/IBMPlexMono-SemiBold.ttf",
}


# ---------------------------------------------------------------- fonts
def _rename(font, family):
    name = font["name"]
    for rec in list(name.names):
        if rec.nameID in (1, 4, 16, 17, 6):
            name.removeNames(nameID=rec.nameID)
    ps = family.replace(" ", "")
    for nid, val in ((1, family), (2, "Regular"), (4, family), (6, ps)):
        name.setName(val, nid, 3, 1, 0x409)
        name.setName(val, nid, 1, 0, 0)


def fonts(force=False):
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    FONTS.mkdir(parents=True, exist_ok=True)
    src = FONTS / "src"
    src.mkdir(exist_ok=True)
    for fn, url in FONT_SOURCES.items():
        if not (src / fn).exists():
            print(f"  download {fn}")
            urllib.request.urlretrieve(url, src / fn)
    targets = {
        S.FONT_DISPLAY: ("BricolageGrotesque-VF.ttf", {"wght": 800, "wdth": 88, "opsz": 96}),
        S.FONT_TEXT: ("BricolageGrotesque-VF.ttf", {"wght": 600, "wdth": 100, "opsz": 24}),
        S.FONT_MONO: ("IBMPlexMono-SemiBold.ttf", None),
    }
    for family, (fn, axes) in targets.items():
        out = FONTS / S.FONT_FILES[family]
        if out.exists() and not force:
            continue
        f = TTFont(src / fn)
        if axes:
            avail = {a.axisTag for a in f["fvar"].axes}
            f = instantiateVariableFont(f, {k: v for k, v in axes.items() if k in avail})
        _rename(f, family)
        f.save(out)
        print(f"  font {family} -> {out.name}")


# ---------------------------------------------------------------- sfx
SR = 48000


def _t(d):
    return np.arange(int(d * SR)) / SR


def _env(n, a, r):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)


def _lowpass(x, cut):
    """one-pole lowpass; cut may be array (Hz)."""
    cut = np.broadcast_to(np.asarray(cut, dtype=np.float64), x.shape)
    a = 1 - np.exp(-2 * np.pi * cut / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def _norm(x, peak_db=-1.0):
    x = x - np.mean(x)
    fade = min(len(x), 240)
    x[-fade:] *= np.linspace(1, 0, fade)
    return (x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)).astype(np.float32)


def sfx(force=False):
    SFX.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(3)
    noise = lambda d: rng.normal(0, 1, int(d * SR))
    lib = {}
    t = _t(0.09)
    f = np.linspace(950, 380, len(t))
    lib["pop"] = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.002, 0.025)
    t = _t(0.04)
    lib["tick"] = (np.sin(2 * np.pi * 2400 * t) * 0.6 + _lowpass(noise(0.04), 6000) * 0.4) * _env(len(t), 0.0005, 0.006)
    n = noise(0.45)
    sweep = np.concatenate([np.linspace(300, 3500, len(n) // 2), np.linspace(3500, 500, len(n) - len(n) // 2)])
    lib["whoosh"] = _lowpass(n, sweep) * np.sin(np.linspace(0, np.pi, len(n))) ** 2
    n = noise(0.2)
    lib["swish"] = _lowpass(n, np.linspace(5000, 900, len(n))) * np.sin(np.linspace(0, np.pi, len(n))) ** 1.5
    t = _t(0.25)
    f = np.linspace(110, 42, len(t))
    lib["thud"] = (np.sin(2 * np.pi * np.cumsum(f) / SR) + _lowpass(noise(0.25), 400) * 0.5) * _env(len(t), 0.002, 0.07)
    t = _t(1.1)
    lib["ding"] = sum(a * np.sin(2 * np.pi * 1318 * p * t) * np.exp(-t / (0.5 / p))
                      for p, a in ((1, 1), (2.76, 0.4), (5.4, 0.15))) * _env(len(t), 0.001, 10)
    t = _t(0.5)
    tone = lambda fr, d: np.sin(2 * np.pi * fr * _t(d)) * _env(int(d * SR), 0.003, d / 3)
    lib["correct"] = np.concatenate([tone(880, 0.12), tone(1318, 0.38)])
    lib["wrong"] = np.concatenate([tone(220, 0.15) + tone(233, 0.15), tone(165, 0.35) + tone(175, 0.35)])
    # pen scribble on paper: bandpassed noise with jittery amplitude
    n = noise(0.35)
    bp = _lowpass(n, 5500) - _lowpass(n, 1800)
    am = np.abs(_lowpass(rng.normal(0, 1, len(n)), 25))
    lib["scribble"] = bp * am / (am.max() + 1e-9)
    n = noise(0.3)
    lib["paper"] = (_lowpass(n, 7000) - _lowpass(n, 600)) * np.sin(np.linspace(0, np.pi, len(n))) * \
        (0.6 + 0.4 * np.abs(np.sin(np.linspace(0, 40, len(n)))))
    t = _t(1.4)
    lib["riser"] = (_lowpass(noise(1.4), np.linspace(200, 6000, len(t))) * 0.7
                    + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 900, len(t))) / SR) * 0.3) * (t / t[-1]) ** 2
    t = _t(0.03)
    lib["click"] = _lowpass(noise(0.03), 4000) * _env(len(t), 0.0003, 0.004)
    # thunder: sharp crack, then a long rolling rumble; zap: crackling electric arc
    n = noise(1.8)
    t = _t(1.8)
    roll = 0.55 + 0.45 * np.abs(_lowpass(rng.normal(0, 1, len(n)), 5)) / (np.abs(_lowpass(rng.normal(0, 1, len(n)), 5)).max() + 1e-9)
    lib["thunder"] = _norm(_lowpass(n, 5200)) * np.exp(-t / 0.045) * 0.8 + _norm(_lowpass(n, np.linspace(900, 130, len(n)))) * roll * np.exp(-t / 0.55)
    n = noise(0.45)
    t = _t(0.45)
    gate = (np.abs(_lowpass(rng.normal(0, 1, len(n)), 90)) > 0.35 * np.std(_lowpass(rng.normal(0, 1, len(n)), 90))).astype(float)
    lib["zap"] = ((_lowpass(n, 8000) - _lowpass(n, 1500)) * 0.7 + np.sign(np.sin(2 * np.pi * 100 * t)) * 0.25) * (0.25 + 0.75 * gate) * _env(len(t), 0.001, 0.16)
    for name, x in lib.items():
        p = SFX / f"{name}.wav"
        if force or not p.exists():
            sf.write(str(p), _norm(np.asarray(x, dtype=np.float64)), SR)
    print(f"  sfx: {', '.join(lib)}")


# ---------------------------------------------------------------- models
def models(force=False):
    TTS_MODELS.mkdir(parents=True, exist_ok=True)
    if not (TTS_MODELS / "de_DE-thorsten-high.onnx").exists():
        print("  download piper voice de_DE-thorsten-high")
        subprocess.run([str(VENV_PY), "-m", "piper_tts.download_voices", "--download-dir", str(TTS_MODELS),
                        "de_DE-thorsten-high"], check=True)
    if not (TTS_MODELS / "whisper").exists():
        print("  download whisper 'small' for alignment")
        from faster_whisper import WhisperModel
        WhisperModel("small", device="cpu", compute_type="int8", download_root=str(TTS_MODELS / "whisper"))


def main(force=False):
    fonts(force)
    sfx(force)
    models(force)
    print("setup done")


if __name__ == "__main__":
    main("--force" in sys.argv)
