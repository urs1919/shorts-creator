"""Paths and global render settings. Single source of truth."""
import glob
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = ASSETS / "fonts"
SFX = ASSETS / "sfx"
MUSIC = ASSETS / "music"
VIDEOS = ROOT / "videos"
TEMPLATES = ROOT / "templates"
MODELS3D = ROOT / "models3d"
BLENDER_DIR = ROOT / "blender"
CHANNEL = ROOT / "channel"
ANALYTICS = ROOT / "analytics"
SECRETS = ROOT / "secrets"
TTS_MODELS = ROOT / "tts" / "models"
CHATTERBOX_DIR = ROOT / "tts" / "chatterbox"
IS_WIN = sys.platform == "win32"


def venv_python(venv: Path) -> Path:
    """Python inside a venv: bin/python on macOS/Linux, Scripts/python.exe on Windows."""
    return venv / "Scripts" / "python.exe" if IS_WIN else venv / "bin" / "python"


VENV_PY = venv_python(ROOT / ".venv")


def _find_blender() -> str:
    """$BLENDER_BIN, else the standard install location per OS, else `blender` on PATH."""
    if os.environ.get("BLENDER_BIN"):
        return os.environ["BLENDER_BIN"]
    mac = "/Applications/Blender.app/Contents/MacOS/Blender"
    if sys.platform == "darwin":
        return mac
    if IS_WIN:
        roots = [os.environ.get(v, "") for v in ("ProgramFiles", "ProgramW6432", "LOCALAPPDATA")]
        hits = [h for r in roots if r for h in glob.glob(os.path.join(r, "Blender Foundation", "Blender*", "blender.exe"))]
        hits += glob.glob(os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Steam", "steamapps", "common",
                                       "Blender", "blender.exe"))
        if hits:   # newest version wins ("Blender 5.3" > "Blender 4.2")
            return max(hits, key=lambda h: [int(x) if x.isdigit() else 0
                                            for x in Path(h).parent.name.split()[-1].split(".")])
    return shutil.which("blender") or "blender"


BLENDER_BIN = _find_blender()

W, H, FPS = 1080, 1920, 30
DRAFT_W, DRAFT_H, DRAFT_FPS = 540, 960, 15

