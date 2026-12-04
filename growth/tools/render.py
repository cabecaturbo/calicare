"""Renders a post spec into every format we post, all from the same kit.

Usage: python3 growth/tools/render.py growth/posts/<id>/post.json
Writes next to post.json:
  slide-1.png ...   1080x1350, Instagram carousel
  pin.png           1000x1500, Pinterest (the first slide)
  og.png            1200x630, link preview for a web page (the first slide)
  video.mp4         1080x1920, TikTok and Reels (every slide, gentle fades)
  caption.txt       caption + hashtags, ready to paste or post
Needs: python playwright (chromium) and ffmpeg.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
from check import check  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "growth" / "kit" / "kit.html"
SHOTS = ROOT / "web" / "shots"
FPS = 30
HOLD = 3.6      # seconds per slide in the video
FADE = 0.6      # DESIGN.md §8 "gentle"
DRAW = 0.6      # ink drawings draw in, once, like the app
BG = {"day": "0xF6EEE2", "night": "0x201712"}


def slide_data(post, s, i, size):
    d = dict(s)
    d.update(size=size, theme=s.get("theme", post.get("theme", "day")), no=post["no"],
             page=i + 1, total=len(post["slides"]))
    if size in ("pin", "og"):
        d["total"] = 1
        d["footer"] = "calicare.vercel.app · Not medical advice"
    if size == "og":
        d["no"] = None
    return d


def shoot(page, data, out, transparent=False, draw=None):
    page.evaluate("d => render(d)", data)
    if draw is not None and draw < 1:
        page.evaluate("""p => document.querySelectorAll('.art path').forEach(e => {
            e.setAttribute('pathLength', 1); e.style.strokeDasharray = 1; e.style.strokeDashoffset = 1 - p; })""", draw)
    page.evaluate("() => document.fonts.ready")
    page.wait_for_function("() => [...document.images].every(i => i.complete)")
    page.locator(".page").screenshot(path=str(out), omit_background=transparent)
    box = page.locator(".phone").bounding_box() if page.locator(".phone").count() else None
    return box


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def ease(t):
    # cubic-bezier(0.3, 0, 0.2, 1) is close to this ease-in-out.
    return t * t * (3 - 2 * t)


def build_video(post, page, outdir, tmp):
    segments = []
    for i, s in enumerate(post["slides"]):
        data = slide_data(post, s, i, "story")
        theme = data["theme"]
        seg = tmp / f"seg{i}.mp4"
        if s["t"] == "screen" and s.get("clip"):
            data["hole"] = True
            frame = tmp / f"hole{i}.png"
            box = shoot(page, data, frame, transparent=True)
            b = 14  # bezel
            x, y = round(box["x"] + b), round(box["y"] + b)
            w, h = round(box["width"] - 2 * b), round(box["height"] - 2 * b)
            ff("-f", "lavfi", "-i", f"color=c={BG[theme]}:s=1080x1920:r={FPS}:d={HOLD + 1}",
               "-stream_loop", "-1", "-i", str(SHOTS / s["clip"]),
               "-loop", "1", "-i", str(frame),
               "-filter_complex", f"[1:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,fps={FPS}[c];"
               f"[0:v][c]overlay={x}:{y}:shortest=1[b];[b][2:v]overlay=0:0,format=yuv420p",
               "-t", str(HOLD + 1), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(seg))
            dur = HOLD + 1
        else:
            fdir = tmp / f"f{i}"
            fdir.mkdir()
            n = round(HOLD * FPS)
            if s.get("art"):
                k = round(DRAW * FPS)
                for f in range(k):
                    shoot(page, data, fdir / f"{f:04d}.png", draw=ease((f + 1) / k))
                last = fdir / f"{k - 1:04d}.png"
                for f in range(k, n):
                    os.link(last, fdir / f"{f:04d}.png")
            else:
                shoot(page, data, fdir / "0000.png")
                for f in range(1, n):
                    os.link(fdir / "0000.png", fdir / f"{f:04d}.png")
            ff("-framerate", str(FPS), "-i", str(fdir / "%04d.png"), "-pix_fmt", "yuv420p",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(seg))
            dur = HOLD
        segments.append((seg, dur))

    if len(segments) == 1:
        shutil.copy(segments[0][0], outdir / "video.mp4")
        return
    inputs, chain, offset, prev = [], [], 0.0, "0:v"
    for idx, (seg, dur) in enumerate(segments):
        inputs += ["-i", str(seg)]
    for idx in range(1, len(segments)):
        offset += segments[idx - 1][1] - FADE
        out = f"v{idx}"
        chain.append(f"[{prev}][{idx}:v]xfade=transition=fade:duration={FADE}:offset={offset:.2f}[{out}]")
        prev = out
    ff(*inputs, "-filter_complex", ";".join(chain), "-map", f"[{prev}]", "-pix_fmt", "yuv420p",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-movflags", "+faststart", str(outdir / "video.mp4"))


def main(spec_path):
    spec_path = Path(spec_path).resolve()
    post = json.load(open(spec_path))
    problems = check(post)
    if problems:
        print("Not rendered. Fix these first:\n" + "\n".join(f"- {p}" for p in problems))
        sys.exit(1)
    outdir = spec_path.parent
    with sync_playwright() as p, tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.goto(KIT.as_uri())
        for i, s in enumerate(post["slides"]):
            shoot(page, slide_data(post, s, i, "post"), outdir / f"slide-{i + 1}.png")
        shoot(page, slide_data(post, post["slides"][0], 0, "pin"), outdir / "pin.png")
        shoot(page, slide_data(post, post["slides"][0], 0, "og"), outdir / "og.png")
        build_video(post, page, outdir, tmp)
        browser.close()
    tags = " ".join("#" + t for t in post.get("hashtags", []))
    (outdir / "caption.txt").write_text(post["caption"].strip() + ("\n\n" + tags if tags else "") + "\n")
    print(f"rendered {len(post['slides'])} slides, pin, video -> {outdir.relative_to(ROOT)}")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        main(arg)
