"""Vertical (1080x1920) Shorts thumbnail in the series look: cream pill title with pink outline + pink badge.

  python .claude/skills/ink-songs/scripts/thumb_shorts.py <final.mp4> <time_s> "LINE 1|LINE 2" <out.png> [--badge "SING ALONG!"]

The frame is cropped slightly (x 60..1020, y 60..1767) and scaled back to 1080x1920 so the cast reads larger;
the title sits in the empty lower band (no lyric on screen at the chosen time).
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

F = "C:/Windows/Fonts/seguibl.ttf"
FB = "C:/Windows/Fonts/segoeuib.ttf"
INK, PINK, CREAM = (74, 59, 82), (236, 120, 160), (255, 250, 240)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("time", type=float); ap.add_argument("title"); ap.add_argument("out")
    ap.add_argument("--badge", default="SING ALONG!")
    ap.add_argument("--top", type=int, default=1430, help="y of the title card (default 1430, below the cast)")
    a = ap.parse_args()
    frame = Path(tempfile.gettempdir()) / "ink_thumb_frame_v.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.time), "-i", a.video, "-frames:v", "1", str(frame)], check=True)
    im = Image.open(frame).convert("RGB").crop((60, 60, 1020, 1767)).resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(im, "RGBA")

    lines = a.title.split("|")
    size = 130
    f1 = ImageFont.truetype(F, size)
    while max(d.textlength(l, font=f1) for l in lines) > 900 and size > 60:
        size -= 4; f1 = ImageFont.truetype(F, size)
    lh = int(size * 1.12)
    w = max(d.textlength(l, font=f1) for l in lines)
    top, pad = a.top, 44
    d.rounded_rectangle([540 - w / 2 - pad, top - 26, 540 + w / 2 + pad, top + lh * len(lines) + 34], radius=60, fill=CREAM + (245,), outline=PINK, width=10)
    for i, l in enumerate(lines):
        lw = d.textlength(l, font=f1)
        d.text((540 - lw / 2, top + i * lh), l, font=f1, fill=INK)

    f2 = ImageFont.truetype(FB, 62)
    bw = d.textlength(a.badge, font=f2) + 76
    bx, by = 540 - bw / 2, top + lh * len(lines) + 56
    d.rounded_rectangle([bx, by, bx + bw, by + 104], radius=52, fill=PINK)
    d.text((bx + 38, by + 12), a.badge, font=f2, fill=(255, 255, 255))
    im.save(a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
