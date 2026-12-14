# Analytics setup (one-time, ~10 min, free)

Two ways to give Claude the numbers. Option B needs no setup at all.

## A) Automatic: YouTube API (recommended after the first ~5 videos)
1. Go to https://console.cloud.google.com/ and create a project (e.g. "shorts-analytics").
2. **APIs & Services → Library**: enable **YouTube Data API v3** and **YouTube Analytics API**.
3. **APIs & Services → OAuth consent screen**: choose External, fill in the app name and your email, and add yourself under **Test users**.
4. **Credentials → Create credentials → OAuth client ID → Desktop app**. Download the JSON.
5. Save it as `secrets/client_secret.json` (the `secrets/` folder is git-ignored).
6. Run `./sk stats pull`. A browser window opens once: log in with the channel's Google account. The token is stored in `secrets/token.json`.
Afterwards Claude can run `./sk stats pull` any time. Access is read-only.

## B) Manual: YouTube Studio export
YouTube Studio → Analytics → **Advanced mode** → choose a time range (e.g. "Lifetime"), dimension **Content** → **Export → CSV**.
Unzip it and run `./sk stats import ~/Downloads/<folder>/Table\ data.csv`, or drop the CSV into `analytics/exports/` and tell Claude.

## What Claude gets
`analytics/report.md`: a compact table per video plus medians grouped by topic, format and hook_type.
Insights are written to `channel/learnings.md` and feed into the next idea and script choices.

Useful extras you can paste from Studio by hand (not in the API): **"Viewed vs. swiped away"** % per Short. That is the best measure of hook strength.
Note them in `channel/learnings.md` or just tell Claude.

## Uploading
Upload manually in YouTube Studio or the app. Everything you need is in `ready/<video>.mp4` and `ready/<video>.txt`.
(API uploads from unverified Google projects are forced to private, so manual upload is simpler.)
Afterwards run `./sk publish <nr> <youtube-url>` so analytics can match the video to its script.
