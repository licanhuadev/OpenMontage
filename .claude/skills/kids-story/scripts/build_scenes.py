"""story.py PLAN -> artifacts/scene_plan.json + scene_plan.md (the scene-plan gate).

    python .claude/skills/kids-story/scripts/build_scenes.py <project-id>
"""
import re

from _story import GAP, TURN, dump, load, load_story, paths, project_id

pid = project_id()
s = load_story(pid)
P = paths(pid)
script = load(P["art"] / "script.json")
WIDE = {"bed_wide"} | {k for k, v in s.ALL_PICTURES.items() if "wide" in v.lower()}

scenes, t, n, used, md = [], 0.0, 0, set(), [f"# {s.TITLE} - scene plan\n"]
for sec in script["sections"]:
    lines = sec["text"].split("\n")
    durs = []
    for ln in lines:
        m = re.match(r"\[PAUSE (\d+)s", ln)
        if m:
            durs.append(int(m.group(1)) + 0.5)
            continue
        sp, txt = ln.split(": ", 1)
        durs.append(len(txt.split()) / s.WPS[sp] + GAP)
    plan = s.PLAN[sec["id"]]
    md.append(f"\n## {sec['label']}\n\n| # | lines | picture | camera / motion | overlay |\n|---|---|---|---|---|")
    for a, b, pic, cam, part, extra in plan:
        n += 1
        d = sum(durs[a:b + 1]) + (TURN if (a, b) == tuple(plan[-1][:2]) else 0)
        bed = pic.startswith("bed_")
        used.add(pic)
        overlays = []
        if extra.get("pause"):
            q = re.search(r'on screen: "(.*)"', lines[a]).group(1)
            overlays.append(f"countdown: '{q}' with ring timer and 'Your turn!' badge")
        if extra.get("overlay"):
            overlays.append(extra["overlay"])
        if extra.get("count"):
            overlays.append(f"rainbow count badges 1-{extra['count']} pop above each object")
        clip = bool(extra.get("clip"))
        movement = ("Wan i2v clip: " + s.ALL_CLIPS[pic]) if clip else f"Remotion anime_scene camera: {cam}; particles: {part}"
        sc = {"id": f"sc{n:02d}", "type": "generated", "description": s.ALL_PICTURES[pic] + (" [viewer pause]" if extra.get("pause") else ""),
              "start_seconds": round(t, 1), "end_seconds": round(t + d, 1), "script_section_id": sec["id"],
              "framing": "wide establishing" if pic in WIDE else "medium", "movement": movement,
              "transition_in": "page-turn fade" if bed else "crossfade", "transition_out": "crossfade",
              "overlay_notes": "; ".join(overlays) or "none",
              "narrative_role": "call_to_action" if extra.get("pause") else ("emotional_beat" if bed else "deliver_payload"),
              "hero_moment": bool(clip or extra.get("pause")),
              "required_assets": [{"type": "video" if clip else "image", "description": s.ALL_PICTURES[pic],
                                   "source": "provided" if bed else "generate", "path_hint": pic + (".mp4" if clip else ".png")}],
              "texture_keywords": ["soft watercolor", "pencil linework", "picture book", "warm" if bed else "pastel"],
              "shot_intent": " / ".join(lines[a:b + 1])[:300]}
        t = sc["end_seconds"]
        scenes.append(sc)
        md.append(f"| {n} | {a}-{b} | **{pic}** {s.ALL_PICTURES[pic][:90]} | {movement} | {sc['overlay_notes']} |")

story_pics = sorted(u for u in used if not u.startswith("bed_"))
clips = sorted({sc["required_assets"][0]["path_hint"][:-4] for sc in scenes if sc["required_assets"][0]["type"] == "video"})
plan = {"version": "1.0", "scenes": scenes, "metadata": {
    "animation_mode": "image_animation", "render_runtime": "remotion", "composition_mode": "templated",
    "transition_rules": "Crossfade inside the story; soft page-turn fade when cutting to or from the bedroom.",
    "hold_rules": "Viewer pauses hold the story picture with a countdown; 1 s hold at chapter ends.",
    "reusable_motifs": ["bedroom frame (series pictures, reused)", "countdown 'Your turn!' overlay"],
    "unique_images": len(used), "story_pictures": len(story_pics), "motion_clips": clips,
    "image_catalog": s.ALL_PICTURES,
    "style_anchor": "soft watercolor children's picture book, gentle pencil linework, warm amber lamp light in the bedroom, pastel story world, rounded friendly faces, nothing scary",
    "timing_note": "Durations are word-count estimates; re-timed to the real voice lengths at the asset stage."}}
dump(plan, P["art"] / "scene_plan.json")
md.insert(1, f"\n*{len(scenes)} scenes · {len(story_pics)} new pictures + bedroom set · clips: {', '.join(clips)} · "
             f"{sum(1 for x in scenes if x['narrative_role'] == 'call_to_action')} pauses · ~{t / 60:.1f} min*\n")
(P["art"] / "scene_plan.md").write_text("\n".join(md), encoding="utf-8")
print(len(scenes), "scenes,", len(story_pics), "new pictures,", len(clips), "clips", clips, f"~{t / 60:.1f} min")
