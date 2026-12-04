"""Send a rendered reel to Aslam's scheduler tool (posting only, no AI there).

Env: POSTER_API_URL, POSTER_API_TOKEN. Usage: python scripts/post.py reels/<dir>
Request (multipart/form-data):
  video        reel.mp4
  thumbnail    thumbnail.png
  title        short title (YouTube)
  caption      caption + hashtags
  platforms    comma list, e.g. instagram,facebook,youtube
  publish_at   ISO 8601 time with offset, e.g. 2026-12-06T18:00:00+04:00
Expects a 2xx JSON reply, e.g. {"id": "...", "status": "scheduled"}.
"""
import json, os, sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent


def build_caption(reel):
    tags = " ".join(reel.get("hashtags", []))
    return f"{reel['caption'].strip()}\n\n{tags}".strip()


def post(reel_dir):
    url = os.environ.get("POSTER_API_URL")
    if not url:
        print("POSTER_API_URL not set: skipping posting"); return {"status": "rendered_only"}
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    reel = json.loads((reel_dir / "reel.json").read_text(encoding="utf-8"))
    data = {
        "title": reel.get("title") or reel["scenes"][0].get("headline", "").replace("**", ""),
        "caption": build_caption(reel),
        "platforms": ",".join(reel.get("platforms") or cfg["platforms"]),
        "publish_at": reel["publish_at"],
    }
    with open(reel_dir / "reel.mp4", "rb") as v, open(reel_dir / "thumbnail.png", "rb") as t:
        r = requests.post(url, headers={"Authorization": f"Bearer {os.environ.get('POSTER_API_TOKEN', '')}"},
                          data=data, files={"video": ("reel.mp4", v, "video/mp4"),
                                            "thumbnail": ("thumbnail.png", t, "image/png")}, timeout=600)
    print("poster replied", r.status_code, r.text[:300])
    r.raise_for_status()
    try:
        return {"status": "sent_to_scheduler", "response": r.json()}
    except ValueError:
        return {"status": "sent_to_scheduler", "response": r.text[:300]}


if __name__ == "__main__":
    print(post(Path(sys.argv[1])))
