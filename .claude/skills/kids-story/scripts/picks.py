"""Choosing pictures: contact sheets of the chosen set, and copying picks out of comfy-gateway.

    python .claude/skills/kids-story/scripts/picks.py <project-id> copy    # picks.txt -> assets/images/<key>.png
    python .claude/skills/kids-story/scripts/picks.py <project-id> sheet   # review/picks_N.jpg (16 per sheet)

assets/images/picks.txt has one line per picture: `<key> <job_id> image_<n>`; a later line for the
same key wins, so append a redo's pick instead of editing. Gateway files only exist on disk after
get_job has been called for that job. A picture fixed by hand (e.g. clock hands repainted) is picked
with `<key> local <path relative to the project>`, so re-running copy keeps the fix. Edit results (flux2-klein-9b-edit, ~1360x768) are scaled to 1536x864.
"""
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

from _story import GATEWAY_OUTPUTS, load_story, paths, project_id

SIZE = (1536, 864)  # every story picture; flux2-klein-txt2img makes this size directly

pid = project_id()
cmd = sys.argv[2] if len(sys.argv) > 2 else "copy"
s = load_story(pid)
P = paths(pid)

if cmd == "copy":
    picks = {}
    for ln in open(P["img"] / "picks.txt", encoding="utf-8"):
        if ln.strip() and not ln.startswith("#"):
            k, job, img = ln.split()[:3]
            picks[k] = (job, img)
    missing = []
    for k, (job, img) in picks.items():
        if job == "local":  # a hand-fixed picture: `<key> local <path relative to the project>`
            src = P["img"].parent.parent / img
        else:
            src = GATEWAY_OUTPUTS / f"{job[:4]}-{job[4:6]}-{job[6:8]}" / job / f"{img}.png"
        if not src.exists():
            missing.append(f"{k}: {src} (call get_job on {job} first)")
            continue
        im = Image.open(src)
        if im.size == SIZE:
            shutil.copy(src, P["img"] / f"{k}.png")
        else:  # flux2-klein-9b-edit returns ~1 MP (1360x768); scale it to the episode's picture size
            im.convert("RGB").resize(SIZE, Image.LANCZOS).save(P["img"] / f"{k}.png")
    todo = [k for k in s.PICTURES if not (P["img"] / f"{k}.png").exists()]
    print(f"copied {len(picks) - len(missing)}; still missing: {todo or 'none'}")
    for m in missing:
        print("  not on disk:", m)
elif cmd == "sheet":
    font = ImageFont.truetype("arialbd.ttf", 30)
    keys = [k for k in s.PICTURES if (P["img"] / f"{k}.png").exists()]
    W, H, C = 480, 270, 4
    P["review"].mkdir(parents=True, exist_ok=True)
    for g in range(0, len(keys), 16):
        ks = keys[g:g + 16]
        rows = (len(ks) + C - 1) // C
        sheet = Image.new("RGB", (C * (W + 6), rows * (H + 6)), "white")
        for n, k in enumerate(ks):
            im = Image.open(P["img"] / f"{k}.png").convert("RGB").resize((W, H))
            ImageDraw.Draw(im).text((8, 6), k, fill="red", font=font, stroke_width=3, stroke_fill="white")
            sheet.paste(im, ((n % C) * (W + 6), (n // C) * (H + 6)))
        out = P["review"] / f"picks_{g // 16 + 1}.jpg"
        sheet.save(out, quality=85)
        print(out)
else:
    sys.exit("command is copy or sheet")
