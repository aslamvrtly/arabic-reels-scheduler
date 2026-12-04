# arabic-reels-scheduler

Fully automated Arabic reels for a UAE page. Free to run.

1. **Claude (scheduled task, daily)** writes `reels/<date>-<slug>/reel.json`: topic, scenes, voiceover, caption, hashtags. See `CLAUDE.md`.
2. **GitHub Actions** (`.github/workflows/build-reels.yml`) runs on that push: Gemini TTS voiceover → HTML/CSS animation rendered with Chrome + ffmpeg (1080×1920 MP4, synced subtitles) → thumbnail.
3. **Your scheduler tool** receives the MP4 + thumbnail + caption and posts to Instagram, Facebook and YouTube at `publish_at`.

## Setup
Repo → Settings → Secrets and variables → Actions:

| Name | Type | Value |
| --- | --- | --- |
| `GEMINI_API_KEY` | secret | Google AI Studio API key |
| `POSTER_API_URL` | secret | Your scheduler endpoint, e.g. `https://yourtool.com/api/posts` |
| `POSTER_API_TOKEN` | secret | Bearer token for that endpoint |
| `GEMINI_TTS_MODEL` | variable (optional) | Override the TTS model in `config.json` |

Until `POSTER_API_URL` is set, reels are rendered only; download them from the run's **Artifacts**.
Brand name, handle, colors, voice and post time live in `config.json`.

## Scheduler API your tool must accept
`POST <POSTER_API_URL>` with header `Authorization: Bearer <POSTER_API_TOKEN>`, `multipart/form-data`:

| Field | Example |
| --- | --- |
| `video` | file, `reel.mp4` (H.264/AAC, 1080×1920, 25–45 s) |
| `thumbnail` | file, `thumbnail.png` (1080×1920) |
| `title` | `كيف يُنظَّف برج خليفة؟` |
| `caption` | caption text + hashtags |
| `platforms` | `instagram,facebook,youtube` |
| `publish_at` | `2026-12-06T18:00:00+04:00` |

Reply with any 2xx JSON, e.g. `{"id":"abc","status":"scheduled"}`. It is saved to the reel's `status.json`.

## Local test
```
pip install -r requirements.txt && python -m playwright install chromium
python scripts/process_reels.py --dry reels/<dir>   # silent audio, no API calls
```
Re-run a reel: delete its `status.json` and push, or run the workflow manually.
