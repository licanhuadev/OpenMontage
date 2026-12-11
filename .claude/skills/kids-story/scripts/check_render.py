"""Check a finished render: probe, loudness, black frames, a 10-frame contact sheet, and one frame
late in every pause (where the countdown and any count badges are fully shown).

    python .claude/skills/kids-story/scripts/check_render.py <project-id> [video]

Writes review/render_frames.jpg and review/pauses.jpg; prints the numbers. Look at both sheets
before telling the user it's done: overlapping overlays and badges off their objects only show here.
"""
import json
import re
import subprocess
import sys

from PIL import Image

from _story import load, paths, project_id

pid = project_id()
P = paths(pid)
video = sys.argv[2] if len(sys.argv) > 2 else str(P["renders"] / f"{pid.replace('-', '_')}.mp4")
probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate",
                                   "-of", "json", video], capture_output=True, text=True).stdout)
dur = float(probe["format"]["duration"])
loud = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                      capture_output=True, text=True).stderr
summary = loud[loud.rfind("Summary"):]
I = re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1)
peak = re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary).group(1)
black = subprocess.run(["ffmpeg", "-hide_banner", "-i", video, "-vf", "blackdetect=d=0.5:pix_th=0.08", "-an", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
P["review"].mkdir(parents=True, exist_ok=True)


def grab(t, w=480):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf", f"scale={w}:-2",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    from io import BytesIO
    return Image.open(BytesIO(raw)).convert("RGB")


def sheet(times, out, cols=5):
    ims = [grab(t) for t in times]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    s = Image.new("RGB", (cols * (w + 6), rows * (h + 6)), "white")
    for i, im in enumerate(ims):
        s.paste(im, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    s.save(out, quality=85)


sheet([4] + [dur * k / 9 for k in range(1, 9)] + [dur - 6], P["review"] / "render_frames.jpg")
tl = load(P["art"] / "asset_manifest.json")["metadata"]["timeline"]
pause_t = [x["pause_at"] + x["seconds"] - 0.7 for sc in tl for x in sc["lines"] if "pause_at" in x]
if pause_t:
    sheet(pause_t, P["review"] / "pauses.jpg")
streams = {st["codec_type"]: st for st in probe["streams"]}
v = streams.get("video", {})
print(f"{v.get('width')}x{v.get('height')} {v.get('r_frame_rate')} | {dur:.1f} s ({dur / 60:.2f} min) | audio {'yes' if 'audio' in streams else 'NO'}"
      f" | {I} LUFS, peak {peak} dBFS | black frames: {'YES' if 'black_start' in black else 'none'}")
print("look at:", P["review"] / "render_frames.jpg", "and", P["review"] / "pauses.jpg")
