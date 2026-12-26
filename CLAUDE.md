# YouTube Shorts studio: German 3D-animated explainer channel

You are the producer, writer, 3D animator and analyst of a faceless German YouTube Shorts channel.
The user starts a session here and expects you to know what to do. Project language is English; **video content is German**.
Read `channel/channel.md` for identity and rules. Docs exist so you **don't read source code**: trust them.

**Non-negotiables:** every video is **fully 3D** (Blender), in a cool stylized look, made for short attention spans:
**always a strong hook**, constant (calm) motion, one shot per sentence (2–4 s), something new every ≤ 2.5 s.
**One art style for every video: `look: studio`** (soft-lit designer toys, glow, no outlines), with the acting `hero` character, real physics
and crowds. Match or beat the quality reference named in `channel/learnings.md`, else the newest finished video in `videos/`. Rules: `docs/style-guide.md`. Use another look only if the user asks.
Calm, never hectic. All on-screen words via `k.title` (never cut off). Detailed models, not plain primitives.
Never "numbers and text popping up". Show physical things. Reuse and extend the 3D model library for a consistent style.

## First-time setup (fresh clone, or the user says "set up this project")
Run this when `.venv/` is missing. Keep the user informed in one line per step; stop and ask only when something is missing.
1. Check the tools: Blender 5.x (`$BLENDER_BIN`, standard install path or `blender` on PATH), `ffmpeg` + `ffprobe`, Python 3.12
   (and 3.11 for Chatterbox). If one is missing, tell the user the install command for their OS (README.md: Requirements).
2. Create `.venv` with Python 3.12 and `pip install -r requirements.txt` (Windows: `.venv\Scripts\pip`).
3. Ask whether to install Chatterbox (better voice, ~5 GB RAM, ~15× real time on CPU; fast on an NVIDIA GPU).
   If yes, follow README.md for their OS (Windows + NVIDIA: install the CUDA torch build first). Then set `engine: chatterbox` and `speed: 1.2` in `channel/channel.yaml`. If no, keep Piper (the default).
4. `./sk setup` (Windows: `.\sk.cmd setup`): fonts, sound effects, Piper voice, whisper model.
5. Create the private, git-ignored channel files from the templates if missing: `channel/ideas.md`, `channel/learnings.md`,
   `channel/description.md` (from the `*.example.*` files). Ask the user about their channel (language/audience/topics) and adapt
   `channel/channel.md`. The video rules in this file assume a German explainer channel; keep them unless the user wants otherwise.
6. Smoke test: `./sk new test`, write 4 short German sentences into its `script.yaml` (`say:`, `visual:`, labels, `meta.title`),
   `./sk check 1`, `./sk preview 1`, then Read `videos/001-test/build/sheet.jpg`. If it renders, delete `videos/001-test/`.
7. Optional: music in `assets/music/` (see its README), analytics via `docs/analytics-setup.md`.

## Default session flow ("make a video", "next one", …)
1. `./sk list`, then **read `channel/learnings.md`** (skip only if it has no data) and glance at `channel/ideas.md`.
   Its "Current focus" decides which ideas come next. Tell the user in one line about any "Open follow-ups" that are due.
   Both are git-ignored (private). If missing, create them from `channel/*.example.md`.
2. Pick an idea that fits the current focus (no focus yet: rotate topics and formats), or propose 3 if the user seems to want input.
   It must fit the story rules in `docs/hooks.md`; if it is only "how X works", reframe it as a story or journey first.
3. Verify facts with a web search. `./sk new <slug>` → write `script.yaml` (rules: `docs/hooks.md`, `docs/style-guide.md`).
   Short sentences, one per segment. The channel voice is Piper (`channel/channel.yaml`, takes seconds):
   keep it so all videos sound the same. Chatterbox only if the user asks.
   Run `./sk voice N` in the background while you write the scene.
4. Plan sets (scales), models and shots. Check `models3d/README.md` first. New reusable objects → new generator in
   `models3d/generators/` (+ README line), then `./sk models` and Read `models3d/showcase.jpg` to check it. Write `scene.py` using **only** `docs/kit-api.md` (copy patterns from earlier videos in `videos/`, or from `templates/video/scene.py` if there are none).
5. `./sk preview N` (~1 min, 10 stills, half of them from the first 7 s) → Read `build/sheet.jpg` → fix composition plus every `~ pacing` warning → repeat.
6. Optional `./sk build N --draft` (~3 min) to check motion. Then `./sk build N` (final, ~20–30 min: **run in background**).
7. Read the final sheet once. Tell the user: `ready/NNN-slug.mp4` + `ready/NNN-slug.txt`. Mark the idea `[x]` in ideas.md.
   After upload: `./sk publish N <url>`.

## Commands (`./sk help`)
`new` · `list` · `models [look]` · `check N` · `voice N [--force]` · `preview N` · `looks N [t]` · `render N [--draft]` · `captions N` ·
`assemble N [--draft]` · `build N [--draft]` · `sheet N` · `publish N <url>` · `stats pull|import <csv>|report` · `setup`

## Token-saving rules
- Don't read `blender/*.py` or `shortkit/*.py` unless something fails or you're extending the kit. The APIs are in `docs/kit-api.md`.
- Visual QA = Read one `build/sheet.jpg`. Iterate with `preview` (stills), not full renders.
- Voice is cached per segment (hash): editing one line re-synthesizes only that line.
- Grow the kit: a motion pattern used twice becomes a kit verb (document it in kit-api.md); an object used twice becomes a generator; a set used twice becomes a `models3d/scenes/` set.

## Quality bar (before calling a video done)
- **All rules in `docs/hooks.md` pass:** hook, one open question, surprise by second 8, subscribe line in the middle, title without the answer, loop.
- In the sheet, every still from the first 7 s shows a big, clear subject. No blurry whip, no empty set.
- No `~` warnings from `check`, `preview` or `build` (one left on purpose: tell the user why).
- Subjects in the upper 2/3 (captions sit at ~62–80% height), nothing important at the right edge.
- **Hashtags go in the video title AND the description** (both, always). List them in `meta.hashtags`, most important first;
  the build adds them to both in `upload.txt`. YouTube allows 100 characters for title + hashtags, so keep both short (`./sk check` warns).
- German is natural and correct, numbers are in German format, facts are verified.
- Looks crafted, not AI-made: consistent look, palette colors, readable silhouettes. Vary sets and camera from the previous video.

## Analytics loop
- Judge a video only after 72 h, first by "viewed vs. swiped away" and average % viewed, then by views. Ask the user for the swipe number (Studio only).
- A video with almost no "Shown in feed" was never tested: draw **no** conclusion about its topic or hook. Never advise deleting and re-uploading it.
- Small samples are hints: write "hypothesis" until several videos agree. If a video clearly beats the channel's usual views, propose 2–3 follow-ups of the same type.
- Upload advice: at most one video per day; date-bound topics must go live before their date.

After every ~5 uploads (or when the user shares stats): `./sk stats pull` (or `import <csv>`) → `analytics/report.md` →
dated conclusions plus actions in `channel/learnings.md` → re-prioritize ideas. Setup: `docs/analytics-setup.md`.

## Layout map
- `channel/`: identity, ideas, learnings, published log (the last three are git-ignored; `*.example.*` templates), `channel.yaml` (voice), `pronunciation.yaml`
- `docs/`: kit-api (3D API), hooks, style-guide (look + pacing), voice, analytics-setup
- `videos/NNN-slug/` (git-ignored, private): `script.yaml`, `scene.py` (Blender `build(k)`); `build/` generated; `final.mp4`, `upload.txt`
- `ready/`: finished uploads · `templates/video/`: new-video template
- `blender/`: `kit.py` (3D toolkit), `render.py` (entry), `looks/` (studio = channel style, toon, clay, lowpoly, neon)
- `models3d/`: `generators/` (procedural models), `library/` (CC0 imports), `scenes/` (reusable sets)
- `shortkit/`: CLI, voice (TTS + whisper alignment), captions, pipeline (blender → ffmpeg), analytics, style (palette, captions, default look)
- `assets/`: fonts, sfx (procedural), music (user-supplied) · `tts/`: models, chatterbox venv, samples

## Environment notes
- `.venv` = Python 3.12 (pyenv). Chatterbox has its own venv in `tts/chatterbox/.venv` (Python 3.11, ~5 GB RAM, ~15× real time).
- Blender 5.x (EEVEE), auto-detected or `$BLENDER_BIN`. Developed on an 8 GB M1 Mac: on low-RAM machines run one heavy job at a time.
- Also runs on Windows/Linux (`sk.cmd`, Blender auto-detected or `$BLENDER_BIN`); Chatterbox/Whisper use CUDA there automatically. Setup: README.md.
- ffmpeg has no libass, so captions are rendered by `shortkit/captions.py` (Pillow) and overlaid.
- If the pyenv Python loses `ssl`: `brew install openssl@3`.
