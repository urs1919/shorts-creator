# Voice (German TTS, free and local)

The channel voice is **Supertonic 3, preset M1**: lively, reads German reliably, about real time on an M1 (a 30 s Short takes ~30 s, plus word
alignment). Settings: `channel/channel.yaml`, or per video in script.yaml, e.g. `voice: {supertonic_speed: 1.15}`.
Options: `supertonic_voice` (M1-M5, F1-F5), `supertonic_speed` (1.1; higher is faster), `supertonic_steps` (10), `speed` (post tempo, 1.0), `seed` (0).
Changing a setting re-synthesizes all segments (cached by hash afterwards).

Don't change `voice:` in `channel.yaml` without need: finished videos would be re-voiced.
Videos 009-012 were made with an older engine (Piper), which has been removed. Their full settings are frozen in `script.yaml`, so they rebuild from
saved audio (`build/voice/`, keep it). To change their text, delete the `voice:` line: the whole video is then re-voiced with Supertonic.

## License rules (mandatory)
The model license is OpenRAIL-M (`tts/models/supertonic-3/LICENSE`). Monetized videos are allowed, no fee, no credit needed. In return:
- **Every video description says that the voice is machine-generated.** The build adds the German line automatically to `upload.txt` and
  `ready/*.txt` (`VOICE_NOTICE` in `shortkit/pipeline.py`). Never remove it.
- **No medical advice**, no imitation of real people, no harmful false information, nothing defamatory or discriminating (full list: Attachment A).
- Don't put the model into the repo. Anyone who passes it on must include the license.

The Supertonic project is archived (no more updates), so keep `tts/models/supertonic-3/`.

## Fixing pronunciation
- One video: `{Anzeige|gesprochen}` in `say`, e.g. `{10^6|zehn hoch sechs}`.
- Always: add the word to `channel/pronunciation.yaml`.
- Write numbers with more than 4 digits, years, and symbols as words in the spoken part.

## Speed / pacing
Prefer `supertonic_speed` over `speed` (which only time-stretches the finished audio).
Word timings come from faster-whisper (`small`, CPU) aligned onto the known script text, so captions are always spelled correctly.
