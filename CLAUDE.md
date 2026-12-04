# Arabic reels: how to make the daily reel

This repo runs an Arabic Instagram/Facebook/YouTube page for a UAE audience.
Claude writes one reel a day as `reels/<YYYY-MM-DD>-<slug>/reel.json` and pushes it to `main`.
GitHub Actions then makes the Gemini voiceover, renders the video from `template/reel.html`
and sends it to the scheduler tool (posting only). Never call any paid AI API from this repo.

## Daily steps
1. `git pull`. Read `topics.md`; take the first unchecked topic (or a fresh one in the same
   pillars if all are used). Skip anything already in `reels/`.
2. Write `reels/<publish date>-<slug>/reel.json` (format below). Publish date = tomorrow, at
   `post_time` + `timezone_offset` from `config.json` (e.g. `2026-12-07T18:00:00+04:00`).
3. Validate: `python3 scripts/check_reel.py reels/<dir>`. Optional local test render:
   `python3 scripts/process_reels.py --dry reels/<dir>` (silent audio; delete outputs after).
4. Tick the topic in `topics.md` (`- [x]`), commit `Add reel: <title>`, push to `main`.

## Content rules
- Modern Standard Arabic, simple and friendly; UAE audience. 25–40 s total (about 60–90 words).
- 5–7 scenes: `hook` first, `outro` last. Each scene's `voiceover` is ONE short sentence or two.
- Hook = a question or surprising claim the viewer can't scroll past.
- Facts must be well known and safe; round numbers ("حوالي"). If unsure of a fact, leave it out.
- Never: politics, rulers or royal family, religious rulings, criticism of the UAE or any
  country, health or financial advice beyond general tips, real people's photos or names
  (historical scholars are fine).
- Write numbers in words inside `voiceover` (so the voice reads them right); use digits in `value`.
- Pillars: uae-facts, ai-tech, money-life, science-why, arab-history (rotate; avoid two in a row).

## reel.json format
```json
{
  "title": "short title (YouTube)",
  "pillar": "uae-facts",
  "series": "UAE FACTS",            // small latin tag top-left: UAE FACTS | AI & TECH | MONEY | WHY? | HISTORY
  "publish_at": "2026-12-07T18:00:00+04:00",
  "scenes": [
    {"kind": "hook",   "emoji": "🏙️", "headline": "text with **highlight**", "voiceover": "..."},
    {"kind": "number", "value": 828, "unit": "مترًا من **الزجاج**", "voiceover": "..."},
    {"kind": "fact",   "emoji": "🏗️", "headline": "...", "voiceover": "..."},
    {"kind": "list",   "headline": "...", "items": ["...", "...", "..."], "voiceover": "..."},
    {"kind": "outro",  "headline": "تابعنا لمعلومات أكثر عن **الإمارات**", "voiceover": "..."}
  ],
  "thumbnail": {"emoji": "🏙️", "text": "max 5 words with **highlight**", "pill": "هل تعلم؟"},
  "caption": "2–3 lines in Arabic, ends with a question to drive comments",
  "hashtags": ["#الإمارات", "#دبي", "#هل_تعلم", "... 5–8 total"]
}
```
- `headline` max ~8 words; `**word**` turns gold. Optional `prefix`/`suffix` on `number`.
- `list` max 4 items, each max 4 words.
- Optional `voice_style` overrides the default voice style for one reel.
