"""Render reels/<dir> -> reel.mp4 + thumbnail.png using the HTML template.

Needs voice.wav + timings.json from tts.py. Usage: python scripts/render.py reels/<dir>
"""
import json, os, shutil, subprocess, sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FPS = int(os.environ.get("REEL_FPS", "30"))


def launch(p):
    try:
        return p.chromium.launch()
    except Exception:
        exe = os.environ.get("CHROME_PATH") or shutil.which("google-chrome") or shutil.which("chromium")
        return p.chromium.launch(executable_path=exe)


def main():
    reel_dir = Path(sys.argv[1]).resolve()
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    reel = json.loads((reel_dir / "reel.json").read_text(encoding="utf-8"))
    tim = json.loads((reel_dir / "timings.json").read_text())
    data = {"reel": reel, "timings": tim["scenes"], "total": tim["total"], "brand": cfg["brand"]}
    total = tim["total"]; frames = int(total * FPS)

    with sync_playwright() as p:
        browser = launch(p)
        page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        page.add_init_script("window.REEL = " + json.dumps(data, ensure_ascii=False) + ";")
        page.goto((ROOT / "template" / "reel.html").as_uri())
        page.evaluate("document.fonts.ready")

        # thumbnail
        page.evaluate("renderThumb()")
        page.screenshot(path=str(reel_dir / "thumbnail.png"))
        page.reload(); page.evaluate("document.fonts.ready")

        out = reel_dir / "reel.mp4"
        ff = subprocess.Popen([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
            "-i", str(reel_dir / "voice.wav"),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)],
            stdin=subprocess.PIPE)
        for i in range(frames):
            page.evaluate(f"renderAt({i / FPS:.4f})")
            ff.stdin.write(page.screenshot(type="jpeg", quality=92))
            if i % (FPS * 5) == 0:
                print(f"frame {i}/{frames}", flush=True)
        ff.stdin.close(); ff.wait()
        browser.close()
    if ff.returncode:
        sys.exit("ffmpeg failed")
    print("wrote", out)


if __name__ == "__main__":
    main()
