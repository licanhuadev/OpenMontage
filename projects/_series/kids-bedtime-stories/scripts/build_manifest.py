import json, sys, subprocess, os
R = "D:/videos/OpenMontage/projects/snow-white-storytime"
src = open("build_scenes.py", encoding="utf-8").read().split("scenes=[]")[0]
sys.argv = ["x", R+"/artifacts"]; ns = {}; exec(src, ns); P = ns["P"]
GAP, TURN = 0.45, 1.0
lm = json.load(open(R+"/assets/audio/lines/lines_manifest.json", encoding="utf-8"))
by = {(e["section"], e["line"]): e for e in lm}
sp = json.load(open(R+"/artifacts/scene_plan.json", encoding="utf-8"))
jobs = dict(l.split() for l in open(R+"/assets/images/map.txt") if l.strip())
clips_have = {c for c in ("s16","s30","s39","s41") if os.path.exists(f"{R}/assets/video/{c}.mp4")}
assets, t, i, timeline = [], 0.0, 0, []
for sec in ns["script"]["sections"]:
    plan = P[sec["id"]]
    for a, b, asset, cam, part, extra in plan:
        sc = sp["scenes"][i]; i += 1
        d = 0.0; lines = []
        for k in range(a, b+1):
            e = by[(sec["id"], k)]
            d += e["seconds"] + (0 if e["speaker"] == "PAUSE" else GAP)
            if e["speaker"] != "PAUSE": lines.append({"id": e["id"], "at": round(t + d - e["seconds"] - GAP, 3), "seconds": e["seconds"]})
            else: lines.append({"id": e["id"], "pause_at": round(t + d - e["seconds"], 3), "seconds": e["seconds"]})
        if (a, b) == plan[-1][:2]: d += TURN
        sc["start_seconds"], sc["end_seconds"] = round(t, 2), round(t + d, 2)
        use_clip = extra.get("clip") and asset in clips_have
        rel = f"assets/video/{asset}.mp4" if use_clip else f"assets/images/{asset}.png"
        timeline.append({"scene_id": sc["id"], "asset": rel, "start": round(t,2), "end": round(t+d,2), "camera": cam,
                         "particles": part, "pause": bool(extra.get("pause")), "count": extra.get("count"),
                         "overlay": extra.get("overlay"), "lines": lines})
        t += d
# images
seen = set()
for tl in timeline:
    a = tl["asset"]
    if a in seen: continue
    seen.add(a); name = os.path.basename(a).rsplit(".",1)[0]
    if a.endswith(".mp4"):
        assets.append({"id": f"clip_{name}", "type": "video", "path": a, "source_tool": "comfy-gateway:wan-i2v", "scene_id": tl["scene_id"],
                       "model": "wan2.2_ti2v_5B", "cost_usd": 0, "resolution": "1280x704", "format": "mp4", "duration_seconds": 5,
                       "provider": "comfy-gateway (local)", "license": "Apache-2.0", "subtype": "motion_clip",
                       "generation_summary": f"Image-to-video from {name}.png first frame"})
    else:
        assets.append({"id": f"img_{name}", "type": "image", "path": a, "source_tool": "comfy-gateway:flux2-klein-txt2img", "scene_id": tl["scene_id"],
                       "model": "FLUX.2 klein 4B (+ qwen-image-edit fixes where noted)", "cost_usd": 0, "resolution": "1536x864", "format": "png",
                       "provider": "comfy-gateway (local)", "license": "Apache-2.0", "subtype": "generated",
                       "generation_summary": f"gateway job {jobs.get(name,'?')}"})
# narration
for e in lm:
    if e["speaker"] == "PAUSE": continue
    scene = next(tl["scene_id"] for tl in timeline if any(l.get("id")==e["id"] for l in tl["lines"]))
    assets.append({"id": f"vo_{e['id']}", "type": "narration", "path": e["file"].replace("projects/snow-white-storytime/",""),
                   "source_tool": "edge_tts", "scene_id": scene, "model": e["voice"], "cost_usd": 0, "duration_seconds": e["seconds"],
                   "format": "mp3", "provider": "edge", "subtype": e["speaker"].lower(),
                   "voice_performance": {"source_section_id": e["section"], "delivery_cues_applied": True, "provider_text_used": True,
                        "provider_settings": {"voice": e["voice"], "rate": e["rate"], "pitch": e["pitch"]},
                        "sample_approved": True, "sample_path": "assets/audio/sample_ch2_mirror.mp3"}})
assets.append({"id": "music_lullaby", "type": "music", "path": "assets/music/lullaby_a.mp3", "source_tool": "comfy-gateway:ace-step-music",
               "scene_id": "global", "seed": 7001, "cost_usd": 0, "duration_seconds": 240, "format": "mp3", "provider": "comfy-gateway (local)",
               "license": "Apache-2.0 model output", "generation_summary": "Music-box + felt piano lullaby, 72 bpm; loop and duck -18 dB under voices"})
man = {"version": "1.0", "assets": assets, "total_cost_usd": 0,
       "metadata": {"total_duration_seconds": round(t, 2), "timeline": timeline,
                    "s14_count_overlay": json.load(open(R+"/assets/images/s14_beds.json")),
                    "missing_clips_fallback_to_image": sorted({"s16","s30","s39","s41"} - clips_have),
                    "layer3_skills_read": ["remotion", "flux-best-practices", "acestep"]}}
json.dump(man, open(R+"/artifacts/asset_manifest.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump(sp, open(R+"/artifacts/scene_plan.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("total", round(t,1), "s =", round(t/60,2), "min; assets", len(assets), "clips", sorted(clips_have))
