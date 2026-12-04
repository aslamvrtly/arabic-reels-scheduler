"""Voiceover: Gemini TTS -> voice.wav + timings.json (start/end of each scene).

Usage: python scripts/tts.py reels/<dir> [--dry]
--dry makes a silent track sized to the text (for local tests, no API call).
"""
import base64, json, os, re, subprocess, sys, time, wave
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
LEAD, TAIL = 0.5, 1.5          # seconds of silence before the voice / after it
RATE = 24000                   # Gemini TTS returns 24 kHz, 16-bit mono PCM


def load_config():
    return json.loads((ROOT / "config.json").read_text(encoding="utf-8"))


def gemini_tts(text, style, voice, model, key):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    prompt = (f"Read the following Arabic text aloud. Voice style: {style}. "
              "Pause briefly at the end of each line.\n\n" + text)
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
        },
    }
    for attempt in range(6):
        r = requests.post(url, params={"key": key}, json=body, timeout=180)
        if r.status_code in (429, 500, 503):
            wait = 20 * (attempt + 1)
            print(f"Gemini TTS {r.status_code}, retrying in {wait}s"); time.sleep(wait); continue
        r.raise_for_status()
        part = r.json()["candidates"][0]["content"]["parts"][0]
        return base64.b64decode(part["inlineData"]["data"])
    raise RuntimeError("Gemini TTS failed after retries")


def silence_boundaries(wav_path):
    """Return list of (silence_start, silence_end) found by ffmpeg."""
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav_path), "-af",
                          "silencedetect=noise=-35dB:d=0.22", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    return list(zip(starts, ends))


def main():
    reel_dir = Path(sys.argv[1]); dry = "--dry" in sys.argv
    cfg = load_config(); reel = json.loads((reel_dir / "reel.json").read_text(encoding="utf-8"))
    lines = [s["voiceover"].strip() for s in reel["scenes"]]
    chars = [max(1, len(l)) for l in lines]

    if dry:
        voice_len = sum(chars) * 0.075
        pcm = b"\x00\x00" * int(voice_len * RATE)
    else:
        v = cfg["voice"]
        pcm = gemini_tts("\n".join(lines), reel.get("voice_style") or v["style"],
                         v["name"], os.environ.get("GEMINI_TTS_MODEL") or v["model"],
                         os.environ["GEMINI_API_KEY"])
    pad = lambda s: b"\x00\x00" * int(s * RATE)
    raw_path = reel_dir / "voice_raw.wav"
    with wave.open(str(raw_path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(pcm)
    voice_len = len(pcm) / 2 / RATE

    # Scene boundaries: the N-1 longest pauses inside the voice, else split by text length.
    n = len(lines); cuts = None
    if not dry and n > 1:
        sil = [(a, b) for a, b in silence_boundaries(raw_path) if 0.3 < a < voice_len - 0.3]
        if len(sil) >= n - 1:
            longest = sorted(sorted(sil, key=lambda x: x[1] - x[0], reverse=True)[:n - 1])
            cuts = [(a + b) / 2 for a, b in longest]
    if cuts is None:
        total = sum(chars); acc = 0; cuts = []
        for c in chars[:-1]:
            acc += c; cuts.append(voice_len * acc / total)
    edges = [0.0] + cuts + [voice_len]
    timings = [{"start": round(LEAD + edges[i], 3), "end": round(LEAD + edges[i + 1], 3)} for i in range(n)]
    timings[0]["start"] = 0.0
    total = round(LEAD + voice_len + TAIL, 3)
    timings[-1]["end"] = total

    with wave.open(str(reel_dir / "voice.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(pad(LEAD) + pcm + pad(TAIL))
    raw_path.unlink()
    (reel_dir / "timings.json").write_text(json.dumps({"total": total, "scenes": timings}, indent=1))
    print(f"voice {voice_len:.1f}s, total {total:.1f}s, {n} scenes")


if __name__ == "__main__":
    main()
