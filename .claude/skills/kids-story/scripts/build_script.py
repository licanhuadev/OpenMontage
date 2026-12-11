"""story.py CHAPTERS -> artifacts/script.json + script.md (the script gate).

    python .claude/skills/kids-story/scripts/build_script.py <project-id>

Durations here are word-count estimates; the real timing comes from the voices at the asset stage.
"""
from _story import GAP, TURN, dump, load_story, paths, project_id

pid = project_id()
s = load_story(pid)
P = paths(pid)
extra = ", ".join(f"{k.title()}: {v[0]} {v[1]} {v[2]}" for k, v in getattr(s, "EXTRA_VOICES", {}).items())
md = [f"# {s.TITLE} at Story Time - script draft\n",
      "Mom: Ava · Lily: Ana · Max: Maisie-low" + (f" · {extra}" if extra else "") + "\n"]
sections, t, words, pauses = [], 0.0, 0, 0
for cid, label, lines in s.CHAPTERS:
    start, txt = t, []
    md.append(f"\n## {label}\n")
    for ln in lines:
        if ln[0] == "PAUSE":
            _, sec, q = ln
            pauses += 1
            txt.append(f'[PAUSE {sec}s - on screen: "{q}"]')
            md.append(f"> ⏸️ **Your turn!** on screen: *{q}* ({sec}s countdown)\n")
            t += sec + 0.5
        else:
            sp, line = ln
            n = len(line.split())
            words += n
            t += n / s.WPS[sp] + GAP
            txt.append(f"{sp}: {line}")
            md.append(f"**{sp.title()}:** {line}  ")
    sections.append({"id": cid, "label": label, "text": "\n".join(txt), "start_seconds": round(start, 1), "end_seconds": round(t, 1),
                     "speaker_directions": s.SPEAKER_DIRECTIONS,
                     "delivery_cues": {"pace": "measured", "energy": "warm, cozy", "pause_after_seconds": 0.8}})
    t += TURN

voices = "; ".join(f"{k} {v[0]} {v[1]} {v[2]}" for k, v in s.VOICES.items())
script = {"version": "1.0", "title": getattr(s, "SCRIPT_TITLE", s.TITLE), "total_duration_seconds": round(t, 1),
          "voice_performance": {"performance_intent": "A loving mom reading a bedtime story; kids answer eagerly",
                                "pacing_profile": "conversational", "energy_curve": getattr(s, "ENERGY_CURVE", "cozy open, gentle middle, soft sleepy close"),
                                "pause_policy": "5-8s viewer countdown before kids answer; 1s page-turn between chapters",
                                "sample_section_id": s.CHAPTERS[1][0], "provider_notes": {"edge_tts": voices}},
          "sections": sections,
          "metadata": {"characters": {"MOM": "narrator and mother", "LILY": "daughter, ~6", "MAX": "son, ~4",
                                      **{k: "character voiced by Mom" for k in getattr(s, "EXTRA_VOICES", {})}},
                       "interactive_pauses": pauses, "spoken_words": words,
                       "names": getattr(s, "NAMES", {}), "source": getattr(s, "SOURCE", "")}}
dump(script, P["art"] / "script.json")
md.insert(2, f"\n*{words} spoken words · {pauses} interactive pauses · estimated {t / 60:.1f} min*\n")
(P["art"] / "script.md").write_text("\n".join(md), encoding="utf-8")
target = getattr(s, "TARGET_MINUTES", 12)
print(f"{words} words, {pauses} pauses, estimated {t / 60:.1f} min (target {target}; voices usually land ~0.9x this estimate)")
