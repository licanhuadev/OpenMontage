"""Series thumbnail: cream pill title with pink outline + pink badge (same look as the bedtime-story channel).

  python projects/_series/kids-ink-songs/scripts/thumb.py <final.mp4> <time_s> "TITLE IN CAPS" <out.png> [--badge "SING ALONG!"] [--size 92]

Pick a time with NO lyric line on screen and a readable action (a jump, a wave).
The frame is cropped 1600x900 from (160, 40) to drop the lyric band, then scaled to 1280x720.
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
    ap.add_argument("--badge", default="SING ALONG!"); ap.add_argument("--size", type=int, default=92)
    a = ap.parse_args()
    frame = Path(tempfile.gettempdir()) / "ink_thumb_frame.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.time), "-i", a.video, "-frames:v", "1", str(frame)], check=True)
    im = Image.open(frame).convert("RGB").crop((160, 40, 1760, 940)).resize((1280, 720), Image.LANCZOS)
    d = ImageDraw.Draw(im, "RGBA")
    size = a.size
    f1 = ImageFont.truetype(F, size)
    while d.textlength(a.title, font=f1) > 1160 and size > 50:
        size -= 4; f1 = ImageFont.truetype(F, size)
    w = d.textlength(a.title, font=f1)
    x, ty, pad, h = (1280 - w) / 2, 20, 30, int(size * 1.32)
    d.rounded_rectangle([x - pad, ty - 6, x + w + pad, ty + h], radius=40, fill=CREAM + (245,), outline=PINK, width=8)
    d.text((x, ty + size * 0.03), a.title, font=f1, fill=INK)
    f2 = ImageFont.truetype(FB, 46)
    bw = d.textlength(a.badge, font=f2) + 56
    bx, by = 1280 - bw - 30, 610
    d.rounded_rectangle([bx, by, bx + bw, by + 78], radius=39, fill=PINK)
    d.text((bx + 28, by + 8), a.badge, font=f2, fill=(255, 255, 255))
    im.save(a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
