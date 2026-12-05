# arabic-reels-scheduler

Fully automated Arabic reels for a UAE page. Free to run.

1. **Claude (scheduled task, daily)** writes `reels/<date>-<slug>/reel.json`: topic, scenes, voiceover, caption, hashtags. See `CLAUDE.md`.
2. **GitHub Actions** (`.github/workflows/build-reels.yml`) runs on that push: Gemini TTS voiceover → HTML/CSS animation rendered with Chrome + ffmpeg (1080×1920 MP4, synced subtitles) → thumbnail.
3. **studio.youknowwhy.co** gets the MP4 + cover + caption via `POST /api/v1/posts` and posts to `instagram:@hal.taaalam` at `publish_at` (`ref` = reel folder, so retries never double-post).

## Setup
Repo → Settings → Secrets and variables → Actions:

| Name | Type | Value |
| --- | --- | --- |
| `GEMINI_API_KEY` | secret | Google AI Studio API key |
| `YKW_API_TOKEN` | secret | Token from studio.youknowwhy.co (API page) |
| `GEMINI_TTS_MODEL` | variable (optional) | Override the TTS model in `config.json` |

Until `YKW_API_TOKEN` is set, reels are rendered only; download them from the run's **Artifacts**.
Brand name, handle, colors, voice and post time live in `config.json`.

## Local test
```
pip install -r requirements.txt && python -m playwright install chromium
python scripts/process_reels.py --dry reels/<dir>   # silent audio, no API calls
```
Re-run a reel: delete its `status.json` and push, or run the workflow manually.
