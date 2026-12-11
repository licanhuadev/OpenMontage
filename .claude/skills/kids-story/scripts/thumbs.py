"""Series thumbnails: review/thumb/opt<N>_<key>.png for each THUMBNAIL option, a side-by-side
review/thumb/options.jpg, and renders/thumbnail.png from THUMBNAIL["pick"].

    python .claude/skills/kids-story/scripts/thumbs.py <project-id>

Style: 1280x720, the story picture, a big title in a cream pill with a pink outline (Segoe UI
Black), and a pink "YOUR TURN!" badge in a bottom corner (moved left when the right is busy).
"""
import shutil

from PIL import Image, ImageDraw, ImageFont

from _story import load_story, paths, project_id

pid = project_id()
s = load_story(pid)
P = paths(pid)
T = s.THUMBNAIL
F, FB = "C:/Windows/Fonts/seguibl.ttf", "C:/Windows/Fonts/segoeuib.ttf"
INK, PINK, CREAM = (74, 59, 82), (236, 120, 160), (255, 250, 240)
out_dir = P["review"] / "thumb"
out_dir.mkdir(parents=True, exist_ok=True)


def make(key, out, badge="right"):
    im = Image.open(P["img"] / f"{key}.png").convert("RGB").resize((1280, 720), Image.LANCZOS)
    d = ImageDraw.Draw(im, "RGBA")
    size = T.get("size", 104)
    f1 = ImageFont.truetype(F, size)
    while d.textlength(T["text"], font=f1) > 1160:
        size -= 4
        f1 = ImageFont.truetype(F, size)
    w = d.textlength(T["text"], font=f1)
    x, ty, pad, h = (1280 - w) / 2, 24, 30, int(size * 1.32)
    d.rounded_rectangle([x - pad, ty - 6, x + w + pad, ty + h], radius=40, fill=CREAM + (240,), outline=PINK, width=8)
    d.text((x, ty + size * 0.03), T["text"], font=f1, fill=INK)
    f2 = ImageFont.truetype(FB, 46)
    t2 = "YOUR TURN!"
    bw, by = d.textlength(t2, font=f2) + 56, 610
    bx = 1280 - bw - 30 if badge == "right" else 30
    d.rounded_rectangle([bx, by, bx + bw, by + 78], radius=39, fill=PINK)
    d.text((bx + 28, by + 8), t2, font=f2, fill=(255, 255, 255))
    im.save(out)
    return out


files = []
for i, opt in enumerate(T["options"], 1):
    key, badge = (opt, "right") if isinstance(opt, str) else opt
    files.append(make(key, out_dir / f"opt{i}_{key}.png", badge))
ims = [Image.open(f).resize((640, 360)) for f in files]
sheet = Image.new("RGB", (646 * len(ims) - 6, 360), "white")
for i, im in enumerate(ims):
    sheet.paste(im, (i * 646, 0))
sheet.save(out_dir / "options.jpg", quality=88)
pick = T["pick"]
pick_key, pick_badge = (pick, "right") if isinstance(pick, str) else pick
P["renders"].mkdir(parents=True, exist_ok=True)
make(pick_key, P["renders"] / "thumbnail.png", pick_badge)
print("options:", out_dir / "options.jpg", "| thumbnail:", P["renders"] / "thumbnail.png")
