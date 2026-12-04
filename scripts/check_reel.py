"""Validate a reel.json before pushing. Usage: python scripts/check_reel.py reels/<dir>"""
import json, re, sys
from datetime import datetime
from pathlib import Path

KINDS = {"hook", "fact", "number", "list", "outro"}


def check(d):
    errs = []
    try:
        r = json.loads((Path(d) / "reel.json").read_text(encoding="utf-8"))
    except Exception as e:
        return [f"reel.json unreadable: {e}"]
    for k in ("title", "publish_at", "scenes", "caption", "hashtags", "thumbnail"):
        if k not in r: errs.append(f"missing '{k}'")
    try:
        if datetime.fromisoformat(r.get("publish_at", "")).utcoffset() is None:
            errs.append("publish_at needs a timezone offset")
    except ValueError:
        errs.append("publish_at is not ISO 8601")
    sc = r.get("scenes", [])
    if not 4 <= len(sc) <= 8: errs.append(f"{len(sc)} scenes (want 5-7)")
    if sc and sc[0].get("kind") != "hook": errs.append("first scene must be 'hook'")
    if sc and sc[-1].get("kind") != "outro": errs.append("last scene must be 'outro'")
    words = 0
    for i, s in enumerate(sc):
        if s.get("kind", "fact") not in KINDS: errs.append(f"scene {i}: bad kind {s.get('kind')}")
        if not s.get("voiceover", "").strip(): errs.append(f"scene {i}: empty voiceover")
        if re.search(r"\d", s.get("voiceover", "")): errs.append(f"scene {i}: write numbers as words in voiceover")
        if s.get("kind") == "number" and not isinstance(s.get("value"), (int, float)):
            errs.append(f"scene {i}: number scene needs numeric 'value'")
        if s.get("kind") == "list" and not 2 <= len(s.get("items", [])) <= 4:
            errs.append(f"scene {i}: list needs 2-4 items")
        words += len(s.get("voiceover", "").split())
    if not 40 <= words <= 110: errs.append(f"voiceover is {words} words (want ~60-90)")
    if not 3 <= len(r.get("hashtags", [])) <= 10: errs.append("use 5-8 hashtags")
    return errs


if __name__ == "__main__":
    e = check(sys.argv[1])
    print("\n".join(e) if e else "OK")
    sys.exit(1 if e else 0)
