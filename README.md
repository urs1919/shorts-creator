# Shorts Studio

A local production pipeline for a faceless German YouTube Shorts channel with fully 3D-animated explainers.
You write a short script. Blender animates it, a local AI voice reads it, and the toolkit adds captions and
assembles a ready-to-upload 1080×1920 video.

![3D model library](models3d/showcase.jpg)

## How it works

```
script.yaml ──► voice (Supertonic TTS + whisper alignment)
                  │
scene.py ─────► Blender (EEVEE, stylized looks) ──► frames
                  │
                  └─► captions (Pillow) ──► ffmpeg ──► final.mp4 + upload.txt
```

- **`script.yaml`**: one German sentence per segment, plus the hook, sources and labels
- **`scene.py`**: a `build(k)` function that uses the 3D kit (`docs/kit-api.md`) to place models, move the camera and show titles
- **Models** are procedural generators in `models3d/generators/`. They take colors from the palette, so they restyle with each look (studio, toon, clay, lowpoly, neon).
- **Voice** runs fully offline. It uses Supertonic 3 (preset M1), at about real time on an M1.

## Quick start with Claude Code

This project is built to be driven by [Claude Code](https://claude.com/claude-code). `CLAUDE.md` teaches Claude the
whole workflow: writing scripts, building 3D scenes, rendering and checking the result.

1. Install the requirements below (Blender, Python, ffmpeg).
2. Clone the repo and open the folder in Claude Code.
3. Say **"Set up this project"**. Claude follows the first-time setup checklist in `CLAUDE.md`: it creates the
   Python environments, runs `./sk setup`, creates your private channel files and renders a test video.
4. Then say **"Make a video"**.

You can also set everything up by hand, as described below.

## Requirements

Works on macOS (developed on an M1 with 8 GB RAM) and on Windows/Linux PCs. An NVIDIA RTX card is used automatically.

- [Blender](https://www.blender.org/) 5.x. It's found in its standard install location. Otherwise set `BLENDER_BIN` to the executable.
- Python 3.12
- `ffmpeg` and `ffprobe` on the PATH (macOS: `brew install ffmpeg`; Windows: `winget install Gyan.FFmpeg`)

## Setup on macOS / Linux

```bash
git clone <this-repo> && cd <repo>
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt

./sk setup       # fonts, sound effects, Supertonic voice, whisper model (a few minutes)
```

If `python3.12` isn't found, install it first (e.g. `brew install python@3.12`, or `pyenv install 3.12`).
The voice license requires telling viewers that the voice is machine-generated, so the build adds that line to every video description.

## Setup on Windows with an NVIDIA RTX card

Run these in PowerShell, from the repo folder:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\pip install -r requirements.txt

.\sk.cmd setup
.\sk.cmd help   # use .\sk.cmd wherever the docs say ./sk
```

On a laptop with two GPUs, set `blender.exe` to "High performance" under
Windows Settings → System → Display → Graphics, so EEVEE renders on the RTX card.

### What uses the GPU

| Step | macOS (M1) | PC with an RTX card |
|---|---|---|
| Blender render (EEVEE) | Apple GPU | RTX GPU, automatically |
| Whisper alignment | CPU | CUDA when the cuBLAS/cuDNN libraries are present, otherwise CPU (it's fast either way) |

You can override the Whisper device with an environment variable: `SK_WHISPER_DEVICE=cpu|cuda`.

## Make it yours (after setup)

Your channel data is git-ignored, so it never ends up in a public fork. Create your own copies from the templates:

```bash
cp channel/ideas.example.md       channel/ideas.md          # your idea backlog
cp channel/learnings.example.md   channel/learnings.md      # conclusions from your analytics
cp channel/description.example.md channel/description.md    # your YouTube channel description
```

(Windows: `copy` instead of `cp`.) `channel/published.csv` is created by `./sk publish`.
Then adapt `channel/channel.md` (audience, goals, content rules) and `channel/channel.yaml` (voice) to your channel.

Check that everything works with a test video:

```bash
./sk new test        # creates videos/001-test from the template
./sk preview 1       # Blender renders 10 stills -> videos/001-test/build/sheet.jpg
```

Fill in the `say:` lines in `videos/001-test/script.yaml` first, or the preview has no narration.
Delete `videos/001-test` afterwards.

Not included in the repo (git-ignored):
- virtual environments and downloaded models (`tts/models/`), both recreated by the setup
- your videos (`videos/`), renders (`ready/`) and channel files (`ideas.md`, `learnings.md`, `description.md`, `published.csv`)
- `secrets/` and analytics data
- music

Put royalty-free tracks in `assets/music/` (see its README). For YouTube analytics, see `docs/analytics-setup.md`.

## Usage

```bash
./sk new honey-never-spoils  # creates videos/NNN-honey-never-spoils from the template
./sk voice 3              # synthesize narration (cached per sentence)
./sk preview 3            # 10 stills -> videos/003-*/build/sheet.jpg (~1 min)
./sk build 3 --draft      # quick low-res video to check motion
./sk build 3              # final render -> ready/003-*.mp4 + .txt
./sk publish 3 <url>      # log the upload
./sk help                 # all commands
```

## Repository layout

| Path | Contents |
|---|---|
| `channel/` | channel identity, voice config, pronunciation fixes. Your idea backlog, learnings and publish log stay private (git-ignored): start from the `*.example.*` templates |
| `docs/` | 3D kit API, hook rules, style guide, voice, analytics setup |
| `videos/NNN-slug/` | each video's `script.yaml`, `scene.py` and `upload.txt` |
| `blender/` | 3D toolkit (`kit.py`), render entry point and looks |
| `models3d/` | procedural model generators, the showcase and reusable sets |
| `shortkit/` | CLI, TTS and alignment, captions, the render/assemble pipeline, analytics |
| `assets/` | fonts, procedural sound effects, music (your own) |
| `tts/` | voice and Whisper models (downloaded by setup, git-ignored) |
| `templates/video/` | template for new videos |

## Credits and licenses

- Code in this repository: [MIT](LICENSE). The third-party assets below keep their own licenses.
- Voice: [Supertonic 3](https://github.com/supertone-oss-archive/supertonic) by Supertone Inc. (code: MIT, model: [OpenRAIL-M](https://huggingface.co/Supertone/supertonic-3/blob/main/LICENSE)). The model isn't part of this repository; `./sk setup` downloads it. If you use it, its use restrictions apply to you: say that the voice is machine-generated, don't impersonate anyone, don't give medical advice (full list: Attachment A of the license).
- Fonts: Bricolage Grotesque and IBM Plex Mono (SIL Open Font License 1.1). See `assets/fonts/README.md`.
