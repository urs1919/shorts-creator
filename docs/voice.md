# Voice (German TTS, free and local)

| engine | quality | speed (M1) | use |
|---|---|---|---|
| `piper` (de_DE-thorsten-high) | clear, slightly robotic | ~instant | **default**, the channel voice, speed 1.05 |
| `chatterbox` (Resemble AI Multilingual, MIT, clones the CC0 Thorsten voice) | more natural and expressive | ~15× real time at best (a 30 s Short takes ~8 min), 5 GB RAM; on the 8 GB Mac it has taken over an hour per sentence | optional, only if the user asks, speed 1.2 |

Compare them: `tts/samples/piper_thorsten.wav` vs `tts/samples/chatterbox_thorsten.wav`.

Switch engines channel-wide in `channel/channel.yaml` (`voice.engine`), or per video in script.yaml:
```yaml
voice: {engine: chatterbox, speed: 1.12, exaggeration: 0.5, cfg: 0.5, seed: 0}   # chatterbox talks ~30% slower than piper
```
Changing the engine re-synthesizes all segments (cached by hash afterwards). With Chatterbox, close other heavy apps and don't render in parallel.
Chatterbox details and caveats: `tts/chatterbox/README.md`. It speaks sentence by sentence because of an early-stop bug; check for truncation by listening, or by looking at the segment durations in `build/timings.json`.

## Fixing pronunciation
- One video: `{Anzeige|gesprochen}` in `say`, e.g. `{10^6|zehn hoch sechs}`.
- Always: add the word to `channel/pronunciation.yaml`.
- Write numbers with more than 4 digits, years, and symbols as words in the spoken part.

## Speed / pacing
Piper: `length_scale` (0.92 = slightly fast; lower is faster). Any engine: `speed` (post tempo, 1.05–1.1 is fine).
Word timings come from faster-whisper (`small`, CPU) aligned onto the known script text, so captions are always spelled correctly.

## Other voices
More Piper German voices: `.venv/bin/python -m piper_tts.download_voices --download-dir tts/models de_DE-<name>`
(e.g. `de_DE-thorsten_emotional-medium`, `de_DE-kerstin-low`, `de_DE-ramona-low`), then set `piper_model`.
Chatterbox can clone any clean 6–15 s clip via `ref:`. Use only voices you have rights to (CC0 or your own).
