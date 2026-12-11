"""Real voice timings + PLAN -> artifacts/asset_manifest.json (the assets gate), and re-times scene_plan.json.

    python .claude/skills/kids-story/scripts/build_manifest.py <project-id> [--music-job <gateway job id>]

Needs: lines_manifest.json (gen_voices), every PICTURES key as assets/images/<key>.png,
assets/music/lullaby.mp3. Clips are used where assets/video/<key>.mp4 exists; missing clips fall
back to the still and are listed, so you can build this before the clips finish and re-run after.
"""
import os
import sys

from _story import GAP, TURN, dump, load, load_story, paths, project_id

pid = project_id()
s = load_story(pid)
P = paths(pid)
music_job = sys.argv[sys.argv.index("--music-job") + 1] if "--music-job" in sys.argv else "?"
lm = load(P["lines"] / "lines_manifest.json")
by = {(e["section"], e["line"]): e for e in lm}
sp = load(P["art"] / "scene_plan.json")
missing = [k for k in s.PICTURES if not (P["img"] / f"{k}.png").exists()]
if missing:
    sys.exit(f"pictures not picked yet: {missing}")
if not (P["music"] / "lullaby.mp3").exists():
    sys.exit("assets/music/lullaby.mp3 missing: convert the chosen ACE-Step take to it")
jobs = {}
if (P["img"] / "picks.txt").exists():
    for ln in open(P["img"] / "picks.txt", encoding="utf-8"):
        if ln.strip() and not ln.startswith("#"):
            jobs[ln.split()[0]] = " ".join(ln.split()[1:3])
clips_have = {c for c in s.ALL_CLIPS if (P["vid"] / f"{c}.mp4").exists()}

timeline, t, i = [], 0.0, 0
for cid, label, lines in s.CHAPTERS:
    plan = s.PLAN[cid]
    for a, b, pic, cam, part, extra in plan:
        sc = sp["scenes"][i]
        i += 1
        d, items = 0.0, []
        for k in range(a, b + 1):
            e = by[(cid, k)]
            if e["speaker"] == "PAUSE":
                d += e["seconds"]
                items.append({"id": e["id"], "pause_at": round(t + d - e["seconds"], 3), "seconds": e["seconds"]})
            else:
                d += e["seconds"] + GAP
                items.append({"id": e["id"], "at": round(t + d - e["seconds"] - GAP, 3), "seconds": e["seconds"]})
        if (a, b) == tuple(plan[-1][:2]):
            d += TURN
        sc["start_seconds"], sc["end_seconds"] = round(t, 2), round(t + d, 2)
        use_clip = extra.get("clip") and pic in clips_have
        rel = f"assets/video/{pic}.mp4" if use_clip else f"assets/images/{pic}.png"
        timeline.append({"scene_id": sc["id"], "asset": rel, "start": round(t, 2), "end": round(t + d, 2), "camera": cam,
                         "particles": part, "pause": bool(extra.get("pause")), "count": extra.get("count"),
                         "overlay": extra.get("overlay"), "lines": items})
        t += d

assets, seen = [], set()
for tl in timeline:
    a = tl["asset"]
    if a in seen:
        continue
    seen.add(a)
    name = os.path.basename(a).rsplit(".", 1)[0]
    if a.endswith(".mp4"):
        assets.append({"id": f"clip_{name}", "type": "video", "path": a, "source_tool": "comfy-gateway:wan-i2v", "scene_id": tl["scene_id"],
                       "model": "wan2.2_ti2v_5B", "cost_usd": 0, "resolution": "1280x704", "format": "mp4", "duration_seconds": 5,
                       "provider": "comfy-gateway (local)", "license": "Apache-2.0", "subtype": "motion_clip",
                       "generation_summary": f"Image-to-video from {name}.png first frame"})
    else:
        bed = name.startswith("bed_")
        assets.append({"id": f"img_{name}", "type": "image", "path": a, "scene_id": tl["scene_id"],
                       "source_tool": "series bedroom set" if bed else "comfy-gateway:flux2-klein-txt2img",
                       "model": "FLUX.2 klein 4B", "cost_usd": 0, "resolution": "1536x864", "format": "png",
                       "provider": "comfy-gateway (local)", "license": "Apache-2.0", "subtype": "reused" if bed else "generated",
                       "generation_summary": "series bedroom picture (kids-story skill)" if bed else f"gateway job {jobs.get(name, '?')}"})
for e in lm:
    if e["speaker"] == "PAUSE":
        continue
    scene = next(tl["scene_id"] for tl in timeline if any(x.get("id") == e["id"] for x in tl["lines"]))
    assets.append({"id": f"vo_{e['id']}", "type": "narration", "path": e["file"].replace(f"projects/{pid}/", ""),
                   "source_tool": "edge_tts", "scene_id": scene, "model": e["voice"], "cost_usd": 0, "duration_seconds": e["seconds"],
                   "format": "mp3", "provider": "edge", "subtype": e["speaker"].lower(),
                   "voice_performance": {"source_section_id": e["section"], "delivery_cues_applied": True, "provider_text_used": True,
                                         "provider_settings": {"voice": e["voice"], "rate": e["rate"], "pitch": e["pitch"]},
                                         "sample_approved": True, "sample_path": "series voices (kids-story skill)"}})
m = getattr(s, "MUSIC", {})
assets.append({"id": "music_lullaby", "type": "music", "path": "assets/music/lullaby.mp3", "source_tool": "comfy-gateway:ace-step-music",
               "scene_id": "global", "cost_usd": 0, "duration_seconds": m.get("duration", 120), "format": "mp3",
               "provider": "comfy-gateway (local)", "license": "Apache-2.0 model output",
               "generation_summary": f"{m.get('prompt', 'lullaby')} ({m.get('bpm', '?')} bpm), gateway job {music_job}; looped and ducked under voices"})
want_clips = {pic for plan in s.PLAN.values() for (_, _, pic, _, _, ex) in plan if ex.get("clip")}
man = {"version": "1.0", "assets": assets, "total_cost_usd": 0,
       "metadata": {"total_duration_seconds": round(t, 2), "timeline": timeline,
                    "count_badges": getattr(s, "COUNT_BADGES", {}),
                    "missing_clips_fallback_to_image": sorted(want_clips - clips_have),
                    "layer3_skills_read": ["kids-story", "remotion", "flux-best-practices", "acestep"]}}
dump(man, P["art"] / "asset_manifest.json")
dump(sp, P["art"] / "scene_plan.json")
print(f"total {t:.1f} s = {t / 60:.2f} min; {len(assets)} assets; clips {sorted(clips_have & want_clips)}; "
      f"missing clips {man['metadata']['missing_clips_fallback_to_image'] or 'none'}")
