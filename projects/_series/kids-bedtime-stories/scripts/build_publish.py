import json, datetime, os, sys
sys.path.insert(0, "D:/videos/OpenMontage")
from pathlib import Path
import jsonschema
from lib.checkpoint import write_checkpoint
os.chdir("D:/videos/OpenMontage/projects/snow-white-storytime")
P = "D:/videos/OpenMontage/schemas/artifacts/"
man = json.load(open("artifacts/asset_manifest.json", encoding="utf-8")); tl = man["metadata"]["timeline"]
script = json.load(open("artifacts/script.json", encoding="utf-8"))
lm = {e["id"]: e for e in json.load(open("assets/audio/lines/lines_manifest.json", encoding="utf-8"))}
labels = {s["id"]: s["label"] for s in script["sections"]}
master = "renders/snow_white_storytime.mp4"; small = "renders/snow_white_storytime_720p.mp4"
rr = {"version": "1.0", "render_grammar": "animation-first",
  "outputs": [
    {"path": master, "format": "mp4", "codec": "h264", "audio_codec": "aac", "resolution": "1920x1080", "fps": 30, "duration_seconds": 706.3, "file_size_bytes": os.path.getsize(master), "platform_target": "master / TV"},
    {"path": small, "format": "mp4", "codec": "h264", "audio_codec": "aac", "resolution": "1280x720", "fps": 30, "duration_seconds": 706.3, "file_size_bytes": os.path.getsize(small), "platform_target": "tablet / sharing / YouTube"}],
  "warnings": ["Count badges on s14 are approximately (not pixel-exactly) centered over beds", "Dwarf names shown as a row, not under each dwarf; 7th dwarf partly cropped in s17"],
  "verification_notes": ["composition_validator passed", "tsc typecheck passed", "ffprobe: 1920x1080 30fps h264+aac 707.5s", "blackdetect: none", "EBU R128 integrated -16.1 LUFS, LRA 5.3"],
  "slideshow_risk_score": {"average": 2.5, "verdict": "acceptable for storybook format: camera motion + particles on every still, 4 i2v clips, overlays"},
  "decision_log_ref": "projects/snow-white-storytime/decision_log.json", "final_review_ref": "projects/snow-white-storytime/artifacts/final_review.json",
  "metadata": {"render_runtime": "remotion", "composition": "Explainer", "props": "remotion-composer/public/demo-props/snow-white-storytime.json"}}
fr = {"version": "1.0", "output_path": master, "status": "pass",
  "checks": {
    "technical_probe": {"valid_container": True, "duration_seconds": 706.3, "resolution": "1920x1080", "fps": 30, "has_audio": True, "codec": "h264", "file_size_bytes": os.path.getsize(master), "issues": []},
    "visual_spotcheck": {"frames_sampled": 23, "frame_paths": ["review/frames_sheet.jpg", "review/stills_sheet.jpg"], "black_frames_detected": False, "broken_overlays": False, "missing_assets": False, "unreadable_text": False, "issues": ["count badges approx. aligned", "name row not per-dwarf"]},
    "audio_spotcheck": {"narration_present": True, "music_present": True, "unexpected_silence": False, "clipping_detected": False, "mix_intelligible": True, "issues": []},
    "promise_preservation": {"delivery_promise_honored": True, "renderer_family_used": "animation-first", "render_runtime_used": "remotion", "runtime_swap_detected": False, "runtime_swap_check": "ok — proposal locked remotion, remotion ran"},
    "subtitle_check": {"subtitles_expected": False, "subtitles_present": False, "issues": ["no burned-in captions by design (pre-readers); SRT sidecar exported at publish"]}},
  "issues_found": [], "recommended_action": "present_to_user", "metadata": {"target_minutes": 12, "actual_minutes": 11.77}}
jsonschema.validate(rr, json.load(open(P+"render_report.schema.json"))); jsonschema.validate(fr, json.load(open(P+"final_review.schema.json")))
json.dump(rr, open("artifacts/render_report.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False); json.dump(fr, open("artifacts/final_review.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
write_checkpoint(Path("D:/videos/OpenMontage/projects"), "snow-white-storytime", "compose", "completed", {"render_report": rr, "final_review": fr}, pipeline_type="animation")
def ts(t): return f"{int(t//60)}:{int(t%60):02d}"
chapters, seen = [], set()
for sc in tl:
    sec = sc["lines"][0]["id"].rsplit("_",1)[0]
    if sec not in seen: seen.add(sec); chapters.append({"time": ts(sc["start"]), "title": labels[sec]})
def srt_t(t): ms = int(round(t*1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
srt, k = [], 1
for sc in tl:
    for l in sc["lines"]:
        if "at" in l:
            e = lm[l["id"]]; srt.append(f"{k}\n{srt_t(l['at'])} --> {srt_t(l['at']+l['seconds'])}\n{e['speaker'].title()}: {e['text']}\n")
        else:
            srt.append(f"{k}\n{srt_t(l['pause_at'])} --> {srt_t(l['pause_at']+l['seconds'])}\n[Your turn! Pause and answer]\n")
        k += 1
open("renders/snow_white_storytime.srt", "w", encoding="utf-8").write("\n".join(srt))
title = "Snow White at Story Time: Mom Asks, You Answer | Interactive Bedtime Story for Kids"
desc = ("Snuggle up for story time! Mom reads a gentle, kindergarten-friendly Snow White to Lily and Max, "
        "and stops 11 times so YOUR little one can answer too: colors, counting the seven little beds, "
        "and what to do when a stranger knocks.\n\nSoft watercolor pictures, a quiet music-box lullaby, "
        "and a sleepy goodnight ending. Made for ages 4-6 (about 12 minutes).\n\nChapters:\n" +
        "\n".join(f"{c['time']} {c['title']}" for c in chapters))
tags = ["#BedtimeStory", "#SnowWhite", "#KidsStories", "#Kindergarten", "#InteractiveStory", "#StoryTime"]
open("renders/description.txt", "w", encoding="utf-8").write(title + "\n\n" + desc + "\n\n" + " ".join(tags) + "\n")
now = datetime.datetime.now(datetime.timezone.utc).isoformat()
mu = {"title": title, "description": desc, "hashtags": tags, "chapters": chapters}
pl = {"version": "1.0", "entries": [
   {"platform": "local_master", "status": "exported", "export_path": master, "timestamp": now, "metadata_used": mu},
   {"platform": "local_720p_share", "status": "exported", "export_path": small, "timestamp": now, "metadata_used": mu},
   {"platform": "youtube", "status": "draft", "visibility": "private", "export_path": small, "timestamp": now, "metadata_used": mu}],
  "metadata": {"animation_mode": "image_animation (watercolor stills + Remotion camera/particles + 4 Wan 2.2 i2v clips)",
     "hero_frame_notes": "Opening bedroom frame with 'Snow White / Story Time with Mom' title card",
     "thumbnail_concept": "renders/thumbnail.png — candlelit bedroom, Mom reading to Lily & Max, cream storybook title card with pink border (matches in-video overlays)",
     "platform_notes": "If uploading to YouTube, mark 'Made for Kids'; SRT sidecar for parents/accessibility. Not uploaded — draft only.",
     "exports": {"master": master, "share_720p": small, "thumbnail": "renders/thumbnail.png", "captions_srt": "renders/snow_white_storytime.srt", "description": "renders/description.txt"},
     "license_notes": "Images/clips from Apache-2.0 models (FLUX.2 klein 4B, Qwen-Image-Edit, Wan 2.2 TI2V-5B); music ACE-Step; voices Microsoft Edge TTS (check its terms before commercial use)"}}
jsonschema.validate(pl, json.load(open(P+"publish_log.schema.json")))
json.dump(pl, open("artifacts/publish_log.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
write_checkpoint(Path("D:/videos/OpenMontage/projects"), "snow-white-storytime", "publish", "awaiting_human", {"publish_log": pl}, pipeline_type="animation")
print("ok chapters", len(chapters), "srt cues", k-1)
