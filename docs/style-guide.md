# Style & pacing guide: 3D, made for short attention spans

## The look
Full 3D, stylized (never photoreal, never "AI-glossy"). The look is a preset (`look:` in script.yaml, see kit-api.md):
the same models restyle consistently. The channel style is `studio` (DEFAULT_LOOK in
`shortkit/style.py`) for **every** new video. Don't mix looks. What makes the style:
- **Soft light, rounded toy shapes, matte colors, glow only on things that shine** (cores, sparks, light). No ink outlines.
- **The same main character:** `hero` with default colors (yellow hoodie, brown hair). It acts: blinks, looks at the subject, gasps, points.
  The older `person` is only for background figures.
- **Real sets, not empty backdrops:** foreground, subject and background (kitchen with window and shelf, sea with mountains and clouds).
- **Things move with physics:** `k.fly` for debris and splashes, `k.bake` for springs and swirls, `k.clone` crowds, plus shake and dust on impacts.
- **One funny side character or detail** when it fits (the baffled sheep).

- Saturated palette (shortkit/style.py PALETTE), bold backdrop colors, readable silhouettes.
- Chunky, recognizable, toy-like models **with detail**: 2–3 colors each, secondary shapes (windows, rims, buttons, faces),
  patterns via `k.pattern` instead of flat single colors. Check new/changed models with `./sk models` → `models3d/showcase.jpg`.
- On-screen words: `k.title` only (always fully in frame). Few words, big, white/yellow/red. World text only for labels on objects.
- Composition: subject in the upper 2/3 of the frame (captions sit at ~62–80% height). Keep the right ~12% free of key content (YouTube buttons).

## Pacing rules (enforced by the pacing checker)
Cuts every 1.5 s felt **too fast and hectic**. Keep the energy, but give each image time to land.
1. **Frame 0 moves.** The hook visual is already in motion on the very first frame. No fade-ins, no logos.
2. **One shot per sentence, 2–4 s each** (checker: 1.8–4.5 s). Alternate wide ↔ close-up and low ↔ high angle.
3. **Something new every ≤ 2.5 s** inside the shot: pop, drop, grow, burst, color snap. Not everything at once.
4. **The camera is never static, but calm:** slow drift/push-in. Whip-pans max 2 per video, only for set changes.
5. **Show, don't print.** Numbers become physical comparisons (a tower next to a phone, a skyscraper, Earth). Text is only a punctuation mark.
6. **Escalate.** Each beat is bigger than the last (scale, color, speed). The payoff is the biggest visual of the video (impact, burst, shake, ding).
7. **Pattern interrupt every 6–10 s:** set change, backdrop color snap or a shake. The first one comes with the `surprise`, another with the re-hook.
8. **Loop:** the last shot recreates the first shot's framing so the restart is seamless.
9. SFX are accents under the voice (−20 dB; louder distracts from the voice). Hard cuts are silent. Music −22 dB.

## Script (German)
- Du-Form, spoken German, ≤ 10 words per sentence (hook ≤ 14), 1 sentence per segment ideally (more segments = more cuts).
- Story, length and subscribe line: docs/hooks.md. Every claim is verified, with sources in `sources:`.
- Numbers that the TTS might misread go in `{10^6|zehn hoch sechs}` form.

## Reuse = consistency + speed
- Build every new object as a **generator** in `models3d/generators/` (parametric, color names only), never inline in a scene if it could appear again.
- Sets you'll reuse (desk, city, space, lab, …) become scenes in `models3d/scenes/` with a `build_set(k, origin)` function.
- Keep models3d/README.md current (one line per model).
