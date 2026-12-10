"""Crayon-cast thumbnail: a film frame, cropped to drop the lyric band, with a two-line handwritten title.

    python .claude/skills/animate-song/scripts/thumb.py <final.mp4> <time_s> "Line one," "Line two" <out.png>
        [--tag "Bedtime Sing-Along"] [--x 1440] [--y 380]

House style (Twinkle): Patrick Hand, cream line 1 + yellow line 2 + white tag, navy outline, placed on an empty
patch of sky/wall (default: right of centre, upper half). Pick a frame where the whole cast faces the viewer and
no lyric line is near the top. Check the result: long titles can run off the edge (lower --x or the size).
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT = Path(__file__).resolve().parents[4] / "ink-theater" / "assets" / "patrickhand.ttf"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("t", type=float)
    ap.add_argument("line1")
    ap.add_argument("line2")
    ap.add_argument("out")
    ap.add_argument("--tag", default="Bedtime Sing-Along")
    ap.add_argument("--x", type=int, default=1440)
    ap.add_argument("--y", type=int, default=380)
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "f.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.t), "-i", a.video, "-frames:v", "1", str(f)], check=True)
        im = Image.open(f).convert("RGB")
    w, h = im.size
    cw = int(h * 0.889 * 16 / 9)  # crop the bottom ~11% (lyric band), keep 16:9
    x0 = (w - cw) // 2
    im = im.crop((x0, 0, x0 + cw, int(h * 0.889))).resize((1920, 1080), Image.LANCZOS)
    d = ImageDraw.Draw(im)

    def txt(y, s, size, fill):
        d.text((a.x, y), s, font=ImageFont.truetype(str(FONT), size), fill=fill,
               stroke_width=max(4, size // 14), stroke_fill="#1a2260", anchor="mm")
    txt(a.y, a.line1, 128, "#fff6c2")
    txt(a.y + 140, a.line2, 165, "#ffe14d")
    if a.tag:
        txt(a.y + 265, a.tag, 68, "#ffffff")
    im.save(a.out)
    print("thumbnail ->", a.out)


if __name__ == "__main__":
    main()
