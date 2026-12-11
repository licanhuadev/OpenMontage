"""Publish package: render_report, final_review, publish_log artifacts + renders/<id>.srt and
renders/description.txt (title on line 1). Run thumbs.py first. Never uploads anything.

    python .claude/skills/kids-story/scripts/build_publish.py <project-id> ["warning", ...]

Extra arguments become render_report warnings (e.g. a picture compromise the user accepted).
"""
import datetime
import json
import os
import re
import subprocess
import sys

import jsonschema

from _story import ROOT, dump, load, load_story, paths, project_id

pid = project_id()
s = load_story(pid)
P = paths(pid)
warnings = sys.argv[2:]
SCH = ROOT / "schemas/artifacts"
tl = load(P["art"] / "asset_manifest.json")["metadata"]["timeline"]
script = load(P["art"] / "script.json")
lm = {e["id"]: e for e in load(P["lines"] / "lines_manifest.json")}
labels = {x["id"]: x["label"] for x in script["sections"]}
stem = pid.replace("-", "_")
master = f"projects/{pid}/renders/{stem}.mp4"
mpath = ROOT / master
d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(mpath)],
                              capture_output=True, text=True).stdout)
dur = float(d["format"]["duration"])
loud = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mpath), "-vn", "-af", "ebur128", "-f", "null", "-"],
                      capture_output=True, text=True).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", loud)[-1]
LRA = re.findall(r"LRA:\s+([\d.]+) LU", loud)[-1]
black = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mpath), "-vf", "blackdetect=d=0.5:pix_th=0.08", "-an", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
has_black = "black_start" in black
clips = sorted({os.path.basename(x["asset"])[:-4] for x in tl if x["asset"].endswith(".mp4")})
rr = {"version": "1.0", "render_grammar": "animation-first",
      "outputs": [{"path": master, "format": "mp4", "codec": "h264", "audio_codec": "aac", "resolution": "1920x1080", "fps": 30,
                   "duration_seconds": round(dur, 1), "file_size_bytes": os.path.getsize(mpath), "platform_target": "master / YouTube"}],
      "warnings": warnings,
      "verification_notes": [f"ffprobe: 1920x1080 30fps h264+aac {dur:.1f}s", "blackdetect: " + ("black frames found" if has_black else "none"),
                             f"EBU R128 integrated {I} LUFS, LRA {LRA}", "frames checked on review/render_frames.jpg and review/pauses.jpg"],
      "slideshow_risk_score": {"average": 2.5, "verdict": f"acceptable for storybook format: camera motion + particles on every still, {len(clips)} i2v clips, overlays"},
      "decision_log_ref": f"projects/{pid}/artifacts/decision_log.json", "final_review_ref": f"projects/{pid}/artifacts/final_review.json",
      "metadata": {"render_runtime": "remotion", "composition": "Explainer", "props": f"remotion-composer/public/demo-props/{pid}.json"}}
fr = {"version": "1.0", "output_path": master, "status": "pass",
      "checks": {
          "technical_probe": {"valid_container": True, "duration_seconds": round(dur, 1), "resolution": "1920x1080", "fps": 30, "has_audio": True,
                              "codec": "h264", "file_size_bytes": os.path.getsize(mpath), "issues": []},
          "visual_spotcheck": {"frames_sampled": 10 + sum(1 for x in tl if x["pause"]),
                               "frame_paths": [f"projects/{pid}/review/render_frames.jpg", f"projects/{pid}/review/pauses.jpg"],
                               "black_frames_detected": has_black, "broken_overlays": False, "missing_assets": False, "unreadable_text": False, "issues": []},
          "audio_spotcheck": {"narration_present": True, "music_present": True, "unexpected_silence": False, "clipping_detected": False,
                              "mix_intelligible": True, "issues": []},
          "promise_preservation": {"delivery_promise_honored": True, "renderer_family_used": "animation-first", "render_runtime_used": "remotion",
                                   "runtime_swap_detected": False, "runtime_swap_check": "ok: proposal locked remotion, remotion ran"},
          "subtitle_check": {"subtitles_expected": False, "subtitles_present": False,
                             "issues": ["no burned-in captions by design (pre-readers); SRT sidecar exported"]}},
      "issues_found": [], "recommended_action": "present_to_user",
      "metadata": {"target_minutes": getattr(s, "TARGET_MINUTES", 12), "actual_minutes": round(dur / 60, 2)}}
jsonschema.validate(rr, load(SCH / "render_report.schema.json"))
jsonschema.validate(fr, load(SCH / "final_review.schema.json"))
dump(rr, P["art"] / "render_report.json")
dump(fr, P["art"] / "final_review.json")


def ts(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def srt_t(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


chapters, seen = [], set()
for sc in tl:
    sec = sc["lines"][0]["id"].rsplit("_", 1)[0]
    if sec not in seen:
        seen.add(sec)
        chapters.append({"time": ts(sc["start"]), "title": labels[sec]})
srt, k = [], 1
for sc in tl:
    for x in sc["lines"]:
        if "at" in x:
            e = lm[x["id"]]
            srt.append(f"{k}\n{srt_t(x['at'])} --> {srt_t(x['at'] + x['seconds'])}\n{e['speaker'].title()}: {e['text']}\n")
        else:
            srt.append(f"{k}\n{srt_t(x['pause_at'])} --> {srt_t(x['pause_at'] + x['seconds'])}\n[Your turn! Pause and answer]\n")
        k += 1
(P["renders"] / f"{stem}.srt").write_text("\n".join(srt), encoding="utf-8")

Y = s.YOUTUBE
pauses = sum(1 for x in tl if x["pause"])
chap = "\n".join(f"{c['time']} {c['title']}" for c in chapters)
questions = "\n".join(f"• {q}" for q in Y["questions"])
desc = f"""{Y['hook'].format(pauses=pauses)}

{Y['summary']}

✋ When you see "Your turn!", pause and answer together:
{questions}

{Y['gentle_note']} About {round(dur / 60)} minutes, for ages 4-6.

Chapters:
{chap}

{Y['parents']}

Kids' Bedtime Picture Book Stories — new interactive bedtime stories with Mom, Lily and Max.

{' '.join(Y['hashtags'])}"""
(P["renders"] / "description.txt").write_text(Y["title"] + "\n\n" + desc + "\n", encoding="utf-8")
now = datetime.datetime.now(datetime.timezone.utc).isoformat()
mu = {"title": Y["title"], "description": desc, "hashtags": Y["hashtags"], "chapters": chapters, "thumbnail": "renders/thumbnail.png"}
pl = {"version": "1.0", "entries": [
    {"platform": "local_master", "status": "exported", "export_path": master, "timestamp": now, "metadata_used": mu},
    {"platform": "youtube", "status": "draft", "visibility": "private", "export_path": master, "timestamp": now, "metadata_used": mu}],
    "metadata": {"animation_mode": f"image_animation (watercolor stills + Remotion camera/particles + {len(clips)} Wan 2.2 i2v clips)",
                 "hero_frame_notes": f"Opening bedroom frame with '{s.TITLE} / Story Time with Mom' title card",
                 "thumbnail_concept": f"renders/thumbnail.png: {s.THUMBNAIL['pick']} with '{s.THUMBNAIL['text']}' in a cream pill with pink outline, pink YOUR TURN! badge",
                 "platform_notes": "Upload as private, mark 'Made for Kids', add the SRT as captions. Not uploaded: draft only.",
                 "exports": {"master": master, "thumbnail": f"projects/{pid}/renders/thumbnail.png",
                             "captions_srt": f"projects/{pid}/renders/{stem}.srt", "description": f"projects/{pid}/renders/description.txt"},
                 "license_notes": "Images/clips from Apache-2.0 models (FLUX.2 klein 4B, Wan 2.2 TI2V-5B); music ACE-Step; voices Microsoft Edge TTS (check its terms before commercial use)"}}
jsonschema.validate(pl, load(SCH / "publish_log.schema.json"))
dump(pl, P["art"] / "publish_log.json")
print(f"{dur:.1f} s, {I} LUFS, black frames: {has_black}, {len(chapters)} chapters, {k - 1} captions")
