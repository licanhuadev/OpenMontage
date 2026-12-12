"""asset_manifest.json -> premixed audio, Remotion props, artifacts/edit_decisions.json (the edit stage).

    python .claude/skills/kids-story/scripts/build_edit.py <project-id>

Writes remotion-composer/public/<id>/ (pictures, 1920x1080 clips, mix.m4a) and
remotion-composer/public/demo-props/<id>.json. Audio follows the series mix: voices on the
timeline, lullaby looped with 3 s crossfades and ducked 0.14 under speech / 0.36 in gaps,
a two-note chime on each pause, 3 s fade in, 5 s fade out, loudnorm I=-16 TP=-1.5.
"""
import os
import re
import shutil
import subprocess

import numpy as np

from _story import PARTICLES, ROOT, dump, load, load_story, paths, project_id

pid = project_id()
s = load_story(pid)
P = paths(pid)
PUB = P["pub"]
PUB.mkdir(parents=True, exist_ok=True)
man = load(P["art"] / "asset_manifest.json")
tl = man["metadata"]["timeline"]
script = load(P["art"] / "script.json")
sec_lines = {x["id"]: x["text"].split("\n") for x in script["sections"]}
lm = {e["id"]: e for e in load(P["lines"] / "lines_manifest.json")}
TOTAL = tl[-1]["end"]
SR, XF = 48000, 0.5
BG = "#2A2030"


def dec(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


# ---------------- audio
n = int((TOTAL - 0.05) * SR)
voice, active, chime = np.zeros(n, np.float32), np.zeros(n, bool), np.zeros(n, np.float32)
segments, pauses = [], []
tt = np.arange(int(1.6 * SR)) / SR
bell = sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((1318.5, .5), (1568, .35), (2637, .12))) * np.exp(-tt * 3.2)
bell2 = np.zeros_like(bell)
dly = int(.18 * SR)
bell2[dly:] = (sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((1568, .5), (2093, .3))) * np.exp(-tt * 3.2))[:-dly]
for sc in tl:
    for x in sc["lines"]:
        if "pause_at" in x:
            pauses.append((sc, x))
            t0 = int(x["pause_at"] * SR)
            seg = 0.10 * (bell + bell2)
            chime[t0:t0 + len(seg)] += seg[:max(0, n - t0)]
            continue
        e = lm[x["id"]]
        a = dec(ROOT / e["file"])
        t0 = int(x["at"] * SR)
        a = a[:max(0, n - t0)]
        voice[t0:t0 + len(a)] += a
        active[t0:t0 + len(a)] = True
        segments.append({"asset_id": "vo_" + x["id"], "start_seconds": x["at"], "end_seconds": round(x["at"] + e["seconds"], 3)})
mus = dec(P["music"] / "lullaby.mp3")
L, xf = len(mus), int(3 * SR)
music, pos = np.zeros(n + L, np.float32), 0
while pos < n:
    seg = mus.copy()
    if pos > 0:
        seg[:xf] *= np.linspace(0, 1, xf)
    seg[-xf:] *= np.linspace(1, 0, xf)
    music[pos:pos + L] += seg
    pos += L - xf
music = music[:n]
target = np.where(active, 0.14, 0.36).astype(np.float32)
step = SR // 100
tgt = target[::step]
env, g = np.empty_like(tgt), tgt[0]
for i, v in enumerate(tgt):
    g += (v - g) * (1 - np.exp(-0.01 / (0.15 if v < g else 0.6)))
    env[i] = g
env = np.repeat(env, step)[:n]
env = np.pad(env, (0, n - len(env)), mode="edge")
fade = np.ones(n, np.float32)
fade[:3 * SR] = np.linspace(0, 1, 3 * SR)
fade[-5 * SR:] = np.linspace(1, 0, 5 * SR)
mix = voice + music * env * fade + chime
mix = np.clip(mix / max(1.0, np.abs(mix).max() / 0.95), -1, 1)
wav = PUB / "mix_raw.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ac", "2", str(wav)],
               input=mix.astype(np.float32).tobytes(), check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000",
                "-c:a", "aac", "-b:a", "192k", str(PUB / "mix.m4a")], check=True)
os.remove(wav)
(P["p"] / "assets/audio").mkdir(parents=True, exist_ok=True)
shutil.copy(PUB / "mix.m4a", P["p"] / "assets/audio/mix.m4a")

# ---------------- clips: 5 s at 0.85x, scaled to fill 1920x1080, then hold on the source still
CLIP = {}
for c in s.ALL_CLIPS:
    if (P["vid"] / f"{c}.mp4").exists():
        trim = getattr(s, "CLIP_TRIM", {}).get(c, (0, 5.0, 0.85))   # (start, seconds, speed) for clips that morph late
        CLIP[c] = trim
        ss, dur, sp = trim
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(dur), "-i", str(P["vid"] / f"{c}.mp4"), "-an",
                        "-vf", f"setpts=PTS/{sp},fps=30,scale=1964:1080:flags=lanczos,crop=1920:1080",
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(PUB / f"{c}.mp4")], check=True)

# ---------------- cuts
cuts, ed_cuts = [], []


def add(cid, src, a, b, cam, part, bed, kind):
    a = max(0, a)
    if kind == "video":
        c = {"id": cid, "source": f"{pid}/{src}", "in_seconds": round(a, 3), "out_seconds": round(b, 3),
             "transition_in": "fade", "transition_out": "fade", "transition_duration": 0.5, "backgroundColor": BG}
    else:
        c = {"id": cid, "source": "", "type": "anime_scene", "in_seconds": round(a, 3), "out_seconds": round(b, 3),
             "images": [f"{pid}/{src}"], "animation": cam, "vignette": True, "backgroundColor": BG}
        if part and part != "none":
            c.update({"particles": part, "particleColor": PARTICLES[part], "particleCount": 18, "particleIntensity": 0.45})
        if bed:
            c.update({"lightingFrom": "rgba(255,190,120,0.10)", "lightingTo": "transparent"})
    cuts.append(c)
    ed_cuts.append({"id": cid, "source": src, "in_seconds": round(a, 3), "out_seconds": round(b, 3), "layer": "primary",
                    "transform": {"animation": cam if kind != "video" else "clip"}, "transition_in": "crossfade" if a > 0 else "fade",
                    "transition_out": "crossfade", "transition_duration": XF, "backgroundColor": BG,
                    "reason": "i2v motion clip" if kind == "video" else f"still with {cam} camera, {part} particles"})


for i, sc in enumerate(tl):
    a, b = sc["start"] - (XF if i else 0), sc["end"]
    name = os.path.basename(sc["asset"])
    stem = name.rsplit(".", 1)[0]
    png = f"{stem}.png"
    shutil.copy(P["img"] / png, PUB / png)
    bed = stem.startswith("bed_")
    if name.endswith(".mp4"):
        ss, dur, sp = CLIP[stem]
        vlen = dur / sp
        add(sc["scene_id"] + "_clip", f"{stem}.mp4", a, min(b, sc["start"] + vlen), None, None, bed, "video")
        if sc["start"] + vlen - XF < b:
            add(sc["scene_id"] + "_hold", png, sc["start"] + vlen - XF, b, "zoom-in", "sparkles", bed, "still")
    else:
        add(sc["scene_id"], png, a, b, sc["camera"], sc["particles"], bed, "still")

# ---------------- overlays
ov, ed_ov = [], []


def overlay(o, asset_id, x=0.5, y=0.5):
    ov.append(o)
    ed_ov.append({"asset_id": asset_id, "start_seconds": o["in_seconds"], "end_seconds": o["out_seconds"],
                  "position": {"x": x, "y": y}, "animation": o["type"]})


overlay({"type": "story_title", "in_seconds": 1.0, "out_seconds": 7.0, "text": s.TITLE, "subtitle": "Story Time with Mom"}, "overlay:title")
badges = getattr(s, "COUNT_BADGES", {})
for sc, x in pauses:
    sec, k = x["id"].rsplit("_", 1)
    q = re.search(r'on screen: "(.*)"', sec_lines[sec][int(k)]).group(1)
    overlay({"type": "countdown", "in_seconds": round(x["pause_at"], 3), "out_seconds": round(x["pause_at"] + x["seconds"], 3),
             "text": q, "accentColor": "#F08FA8"}, "overlay:countdown", 0.5, 0.1)
    if sc.get("count"):
        pic = os.path.basename(sc["asset"]).rsplit(".", 1)[0]
        bd = badges[pic]
        # end before the 0.5 s crossfade into the next picture, so the badges never float over it
        overlay({"type": "count_badges", "in_seconds": round(x["pause_at"], 3), "out_seconds": round(sc["end"] - 0.5, 3),
                 "xs": bd["xs"], "y": bd["y"], "startDelaySeconds": 0.8,
                 "intervalSeconds": round((x["seconds"] - 1.6) / len(bd["xs"]), 2)}, "overlay:count_badges", 0.5, bd["y"])
for sc in tl:
    if sc["overlay"] == "The End":
        overlay({"type": "story_title", "in_seconds": sc["start"] + 2.5, "out_seconds": sc["end"] - 0.3,
                 "text": "The End", "subtitle": "Sweet dreams! 🌙"}, "overlay:the_end")
    elif sc["overlay"] and isinstance(sc["overlay"], dict) and sc["overlay"].get("names"):
        overlay({"type": "name_row", "in_seconds": sc["start"] + 0.3, "out_seconds": sc["end"] - 0.3,
                 "names": sc["overlay"]["names"], "intervalSeconds": 0.45}, "overlay:name_row", 0.5, 0.92)

props = {"cuts": cuts, "overlays": ov, "audio": {"narration": {"src": f"{pid}/mix.m4a", "volume": 1}}}
dump(props, P["props"])
ed = {"version": "1.0", "render_runtime": "remotion", "cuts": ed_cuts, "overlays": ed_ov,
      "audio": {"narration": {"segments": segments},
                "music": {"asset_id": "music_lullaby", "volume": 0.36, "fade_in_seconds": 3, "fade_out_seconds": 5,
                          "ducking": {"enabled": True, "reduction_db": -8.2, "attack_ms": 150, "release_ms": 600}}},
      "metadata": {"premixed_audio": "assets/audio/mix.m4a (voices + looped lullaby ducked + pause chimes, loudnorm -16 LUFS)",
                   "hold_windows": "every pause gets its full 5-8 s with countdown ring; chime marks the start",
                   "transition_map": "0.5 s crossfade overlap between scenes; clips then hold on their source picture",
                   "scene_timing_notes": "clips 5 s at 0.85x unless CLIP_TRIM in story.py says otherwise",
                   "composition_props": f"remotion-composer/public/demo-props/{pid}.json", "total_duration_seconds": TOTAL}}
dump(ed, P["art"] / "edit_decisions.json")
print("cuts", len(cuts), "overlays", len(ov), "pauses", len(pauses), "voice lines", len(segments), "total", TOTAL)
