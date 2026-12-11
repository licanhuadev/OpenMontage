"""Shared helpers for the kids-story scripts: series constants, project paths, story loading and checks.

Every script takes the project id as its first argument and runs from the OpenMontage repo root.
"""
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path.cwd()
SKILL = Path(__file__).resolve().parent.parent

# Series constants: identical in every episode (SERIES_BIBLE.md).
SERIES_VOICES = {
    "MOM": ("en-US-AvaNeural", "-8%", "+0Hz"),
    "LILY": ("en-US-AnaNeural", "+0%", "+0Hz"),
    "MAX": ("en-GB-MaisieNeural", "-5%", "-30Hz"),
}
SERIES_WPS = {"MOM": 2.1, "LILY": 2.4, "MAX": 2.4}
GAP = 0.45          # silence between spoken lines (s)
TURN = 1.0          # extra hold at the end of each chapter (s)
CAMERAS = {"zoom-in", "zoom-out", "pan-left", "pan-right", "ken-burns", "drift-up", "drift-down", "parallax", "static"}
PARTICLES = {"fireflies": "#FFE082", "sparkles": "#FFF6D5", "petals": "#F8C8DC", "mist": "#FFFFFF",
             "light-rays": "#FFF3C4", "none": None}
BEDROOM = {
    "bed_wide": "Cozy lamp-lit bedroom; Mom sits on a big bed reading a picture book, Lily and Max snuggled under a quilt on each side",
    "bed_mom_camera": "Mom in the bedroom, book open on her lap, smiling warmly straight at the viewer, kids softly blurred beside her",
    "bed_kids_excited": "Lily and Max sitting up in bed, hands raised, eyes bright, calling out an answer",
    "bed_kids_worried": "Lily and Max with the quilt pulled up to their chins, a little worried, Mom reassuring them",
    "bed_kids_laugh": "Lily and Max giggling in bed, Mom laughing with them",
    "bed_kids_huff": "Lily and Max puffing their cheeks and blowing, pretending to huff and puff",
    "bed_sleepy": "Bedside lamp dimmed, Lily and Max asleep under the quilt, Mom closing the book and smiling, moonlight through the window",
}
BEDROOM_CLIPS = {"bed_wide": ("lamp glow, gentle breathing", None)}   # bed_wide.mp4 ships with the skill
GATEWAY_OUTPUTS = Path(os.environ.get("COMFY_GATEWAY_OUTPUTS", "D:/repo/comfygateway-run/data/outputs"))


def project_id():
    if len(sys.argv) < 2:
        sys.exit(f"usage: python {sys.argv[0]} <project-id> ...")
    return sys.argv[1]


def paths(pid):
    p = ROOT / "projects" / pid
    return {"p": p, "art": p / "artifacts", "img": p / "assets/images", "vid": p / "assets/video",
            "lines": p / "assets/audio/lines", "music": p / "assets/music", "review": p / "review",
            "renders": p / "renders", "pub": ROOT / "remotion-composer/public" / pid,
            "props": ROOT / "remotion-composer/public/demo-props" / f"{pid}.json"}


def load_story(pid, check=True):
    f = ROOT / "projects" / pid / "story.py"
    if not f.exists():
        sys.exit(f"{f} not found: run new_episode.py {pid} first")
    spec = importlib.util.spec_from_file_location("story", f)
    s = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(s)
    s.VOICES = {**SERIES_VOICES, **getattr(s, "EXTRA_VOICES", {})}
    s.WPS = {**SERIES_WPS, **getattr(s, "EXTRA_WPS", {})}
    s.ALL_PICTURES = {**BEDROOM, **{k: v[0] for k, v in s.PICTURES.items()}}
    s.ALL_CLIPS = {**{k: v[0] for k, v in BEDROOM_CLIPS.items()}, **{k: v[0] for k, v in s.CLIPS.items()}}
    if check:
        problems = check_story(s)
        if problems:
            sys.exit("story.py problems:\n  - " + "\n  - ".join(problems))
    return s


def check_story(s):
    """Catch the mistakes that otherwise surface hours later in the render."""
    out = []
    ids = [c[0] for c in s.CHAPTERS]
    if ids[0] != "intro" or ids[-1] != "outro":
        out.append("CHAPTERS must start with 'intro' and end with 'outro' (bedroom framing)")
    for cid, label, lines in s.CHAPTERS:
        for i, ln in enumerate(lines):
            if ln[0] == "PAUSE":
                if len(ln) != 3 or not isinstance(ln[1], int) or not 5 <= ln[1] <= 8:
                    out.append(f"{cid} line {i}: a pause is ('PAUSE', 5-8 seconds, 'question')")
            elif ln[0] not in s.VOICES:
                out.append(f"{cid} line {i}: speaker {ln[0]!r} has no voice (add it to EXTRA_VOICES)")
            elif len(ln) != 2 or not ln[1].strip():
                out.append(f"{cid} line {i}: a line is (SPEAKER, 'text')")
        plan = s.PLAN.get(cid)
        if plan is None:
            out.append(f"PLAN has no entry for chapter {cid}")
            continue
        covered = [i for a, b, *_ in plan for i in range(a, b + 1)]
        if covered != list(range(len(lines))):
            out.append(f"PLAN[{cid}] covers lines {covered}, but the chapter has lines 0-{len(lines) - 1} (each once, in order)")
        for a, b, pic, cam, part, extra in plan:
            if pic not in s.ALL_PICTURES:
                out.append(f"PLAN[{cid}] uses picture {pic!r}, which is not in PICTURES or the bedroom set")
            if cam not in CAMERAS:
                out.append(f"PLAN[{cid}] camera {cam!r} is not one of {sorted(CAMERAS)}")
            if part not in PARTICLES:
                out.append(f"PLAN[{cid}] particles {part!r} is not one of {sorted(PARTICLES)}")
            if extra.get("pause") and lines[a][0] != "PAUSE":
                out.append(f"PLAN[{cid}] row ({a},{b}) has pause=1 but line {a} is not a PAUSE (a pause row must start on the PAUSE line)")
            if extra.get("clip") and pic not in s.ALL_CLIPS:
                out.append(f"PLAN[{cid}] row ({a},{b}) asks for a clip of {pic!r}, which is not in CLIPS")
            if extra.get("count") and pic not in getattr(s, "COUNT_BADGES", {}):
                out.append(f"PLAN[{cid}] counts on {pic!r} but COUNT_BADGES has no entry for it")
        pauses_in_ch = [i for i, ln in enumerate(lines) if ln[0] == "PAUSE"]
        rows_with_pause = [a for a, b, *_, extra in plan if extra.get("pause")]
        if pauses_in_ch != rows_with_pause:
            out.append(f"PLAN[{cid}]: every PAUSE line needs its own row with pause=1 (pauses at {pauses_in_ch}, rows at {rows_with_pause})")
    unused = set(s.PICTURES) - {r[2] for plan in s.PLAN.values() for r in plan}
    if unused:
        out.append(f"PICTURES never used in PLAN: {sorted(unused)}")
    return out


def pause_question(line_text):
    return re.search(r'on screen: "(.*)"', line_text).group(1)


def dump(obj, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    json.dump(obj, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def load(path):
    return json.load(open(path, encoding="utf-8"))
