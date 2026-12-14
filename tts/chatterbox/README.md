# Chatterbox Multilingual (German) — optional local TTS

Resemble AI Chatterbox Multilingual (`chatterbox-tts` 0.1.7, MIT), isolated venv (Python 3.11.14, torch 2.6.0).
Default voice: `ref/thorsten_ref.wav` (Thorsten Müller, CC0, see `ref/SOURCE.txt`).

## Usage

```bash
cd tts/chatterbox
.venv/bin/python synth.py --text "Hallo, das ist ein Test." --out out.wav
#   [--ref path.wav | --ref none] [--lang de] [--exaggeration 0.5] [--cfg 0.5]
#   [--temperature 0.8] [--seed 0] [--device cpu|mps|auto] [--pause 0.25] [--no-split] [--retries 2]

# Many segments, model loaded once (strongly preferred):
.venv/bin/python synth.py --batch job.json
# job.json: [{"text": "...", "out": "seg01.wav"}, {"text": "...", "out": "seg02.wav", "seed": 3}]
# optional per-item keys: ref, lang, exaggeration, cfg, temperature, seed
```

Output: mono 16-bit WAV, 24 kHz (native). Progress/timings go to stderr.

## Measured (M1 Mac, 8 GB RAM)

Test text: 3 sentences, 129 characters, 11.1 s of audio.

| device | model load (cached) | generation | RTF | peak memory footprint |
|---|---|---|---|---|
| cpu (default) | ~25 s | 147 s for 11.1 s audio | ~13–19x | ~5.0 GB |
| mps | ~460 s (incl. download) | 543 s for 9.3 s audio | ~58x | ~12.4 GB (swapping) |

Short single sentences run at RTF ~18–19x (fixed overhead per sentence). Model load is paid once per process,
so batch mode matters. Numbers: "2002" and "zweitausendzwei" gave similar sentence lengths (~5 s vs 5.8 s),
so the digits are probably spoken, but this is not verified by ear.

## Caveats

- **Slow.** Real-time factor is ~18x on CPU: a 60 s Short takes ~20 min. Use it for final renders/batches, not iteration.
- **Use CPU (default).** `--device mps` worked but was ~3x slower and needed a 12 GB peak footprint (swapping on 8 GB).
- **Early-stop bug.** The model's repetition guard forces end-of-speech whenever two identical speech
  tokens follow each other, which truncated multi-sentence text (one sentence of three survived).
  `synth.py` therefore generates sentence by sentence, joins them with `--pause` seconds of silence, and
  regenerates (new seed) any sentence that is implausibly short (> 22 chars/s). Check outputs anyway.
- **Numbers:** write them out as words ("zweitausendzwei") to be safe; see measurements above.
- **Watermark:** every output carries Resemble's inaudible Perth watermark (built into the library).
- Same seed + text + settings gives the same result on the same device.
- Model weights (~3.2 GB) are cached in `~/.cache/huggingface/hub/models--ResembleAI--chatterbox` (first run downloads them).
