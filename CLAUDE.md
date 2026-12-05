# هل تعلم؟ (@hal.taaalam): how to make the daily reel

This repo runs the Arabic Instagram page @hal.taaalam for a UAE audience.
Claude writes one reel a day as `reels/<YYYY-MM-DD>-<slug>/reel.json` and pushes it to `main`.
GitHub Actions then makes the Gemini voiceover, renders the cartoon video from `template/reel.html`
and schedules it on Aslam's studio API (studio.youknowwhy.co, account `instagram:@hal.taaalam`, posting only). Never call any paid AI API from this repo.

## Daily steps
1. `git pull`. Read `topics.md`, `learnings.md` and the last 10 reels in `reels/` (never repeat a topic or hook).
2. **Research the topic choice** (web search, 3–6 searches):
   - What's trending or in the news in the UAE/Gulf this week (events, seasons, national days,
     launches, weather, school holidays, Ramadan/Eid timing, viral questions).
   - What Arabic curiosity/"هل تعلم" reels are getting high views right now.
   - `learnings.md`: what has worked on this page (update it when Aslam shares results or stats).
   - Pick the topic with the strongest curiosity gap that is timely AND safe. A timely topic beats
     the next item in `topics.md`; otherwise take the first unchecked topic (rotate pillars).
3. **Fact-check every claim** before writing (see rules below). Drop any claim you can't confirm.
4. Write `reels/<publish date>-<slug>/reel.json` (format below). Publish date = tomorrow at
   `post_time` + `timezone_offset` in `config.json`.
5. Run `python3 scripts/check_reel.py reels/<dir>` until it prints OK.
   Then test-render: `python3 scripts/process_reels.py --dry reels/<dir>`, look at frames
   (`ffmpeg -ss <t> -i reels/<dir>/reel.mp4 -frames:v 1 /tmp/f.png`) to check the art, then delete the outputs.
6. Tick or add the topic in `topics.md`, commit `Add reel: <title>`, push to `main`.

## Fact-check rules (no exceptions)
- Every fact, number, date and name must be confirmed by **at least 2 independent reliable sources**
  (official/government sites, the organisation itself, WAM, Gulf News, Khaleej Times, The National,
  encyclopedias, universities, NASA/NOAA, peer-reviewed). Not blogs, forums or AI sites.
- If sources disagree, use the safe common value with "حوالي" or leave the claim out.
- Science "why" answers must match the mainstream scientific explanation; say "يعتقد العلماء" when
  it's a theory (e.g. yawning).
- Record each claim and its sources in `fact_check`; list every URL in `sources`.

## Legal and policy rules (UAE + Instagram/Meta + YouTube)
Never make a reel that:
- Mentions rulers, royal families, government officials, politics, elections, wars, conflicts,
  security or military matters, or other countries' governments.
- Touches religion beyond neutral history (no rulings, fatwas, comparisons between faiths or sects).
- Could be a rumour or "unverified news" (UAE law on false news/rumours): no breaking news,
  no crime, accidents, disasters, prices or official decisions unless taken directly from an official source.
- Criticises or mocks the UAE, any country, nationality, tribe, group or company.
- Gives medical, legal or investment advice (general money tips like budgeting are fine).
- Uses brands, logos, real people's photos or likenesses, copyrighted characters or music.
- Shows alcohol, gambling, dating, indecency, violence, dangerous stunts or anything unsafe to copy.
- Misuses the UAE flag, emblem or national symbols.
If a topic is near any of these lines, choose another topic. Record the review in `compliance`.

## Make it engaging (every reel)
- **Hook in 2 seconds**: a surprising question or claim ("سؤال: ...؟", "لن تصدق ..."). No greetings.
- Tell it as a **mini story**: hook → surprise → explanation → twist or "wow" number → question to the viewer.
- Voiceover: short, punchy, emotional sentences; speak to the viewer ("تخيّل", "هل تعلم", "والمفاجأة؟").
  Modern Standard Arabic, simple. 25–40 s total (about 60–90 words). Numbers written as words.
- Set `voice_style` to fit the story (excited, mysterious, amazed, warm).
- **Every scene gets a cartoon `art` SVG** drawn for that topic (see below). Emoji only as fallback.
- Caption: 2–3 lines, ends with a question to drive comments. 5–8 hashtags (mix big + niche).

## Cartoon art (`art` field)
A full inline `<svg viewBox="0 0 800 700" xmlns="http://www.w3.org/2000/svg">…</svg>` per scene.
Flat cartoon style: rounded shapes, thick outlines (`stroke="#0b1d3a" stroke-width="6"`), bright
fills (palette: #f2b632 gold, #2ec4b6 teal, #ff6b6b coral, #8ecae6 sky, #ffffff, #9b6845 brown,
#3a86ff blue, #6bd16b green). Cute faces on objects (eyes + smile) make it feel alive.
Animate parts by putting them in `<g class="...">` (the template animates these classes):
`pop` (pops in, staggered in order), `slide-r` `slide-l` `slide-u` (slide in), `float` (bobs),
`spin`, `pulse`, `wobble`, `shake` (shakes at start), `grow` (grows upward, for bars/buildings),
`blink` (flashes), `draw` (on a `<path>` with stroke: draws itself).
Rules: put the position on an inner element or an outer `<g transform>`, never a `transform`
attribute on the animated `<g>` itself. No text, `<image>`, `<script>`, links, fonts or brands inside the SVG.
Keep each SVG under ~3 KB. Combine 2–4 animation classes per scene.

## reel.json format
```json
{
  "title": "short title (YouTube)",
  "pillar": "uae-facts",
  "series": "UAE FACTS",
  "publish_at": "2026-12-07T18:00:00+04:00",
  "voice_style": "excited, amazed storyteller ...",
  "explain_en": "Plain-English summary of the reel for Aslam: what it says, scene by scene, and why this topic today.",
  "why_this_topic": "trend/data reason in English",
  "scenes": [
    {"kind": "hook",   "art": "<svg ...>", "headline": "text with **highlight**", "voiceover": "..."},
    {"kind": "number", "art": "<svg ...>", "value": 828, "unit": "مترًا من **الزجاج**", "voiceover": "..."},
    {"kind": "fact",   "art": "<svg ...>", "headline": "...", "voiceover": "..."},
    {"kind": "list",   "headline": "...", "items": ["...", "..."], "voiceover": "..."},
    {"kind": "outro",  "art": "<svg ...>", "headline": "تابعنا لمعلومات أكثر عن **الإمارات**", "voiceover": "..."}
  ],
  "thumbnail": {"text": "max 5 words with **highlight**", "pill": "هل تعلم؟"},
  "caption": "...",
  "hashtags": ["#هل_تعلم", "..."],
  "fact_check": [{"claim": "English claim", "sources": ["url1", "url2"]}],
  "sources": ["url1", "url2", "..."],
  "compliance": {"checked": true, "notes": "why this is safe under the rules above"}
}
```
- `headline` max ~8 words; `**word**` turns gold. `list` max 4 items, each max 4 words.
- The thumbnail reuses the hook scene's art unless `thumbnail.art` is set.
- Optional `first_comment`: posted as the first comment (e.g. a follow-up question).
