"""script.json -> one Edge TTS mp3 per line + assets/audio/lines/lines_manifest.json.

    python .claude/skills/kids-story/scripts/gen_voices.py <project-id>

Takes ~10 min for a 12-min story; run it in the background. Re-running skips lines that
already exist, so after editing a line delete just its mp3 and run again. Prints FAIL for any
line that failed three times; the log's last line is "DONE <minutes>".
"""
import json
import re
import subprocess
import sys

from _story import ROOT, dump, load, load_story, paths, project_id

pid = project_id()
s = load_story(pid)
P = paths(pid)
sys.path.insert(0, str(ROOT))
from tools.tool_registry import registry  # noqa: E402

registry.discover()
sel = registry._tools["tts_selector"]
P["lines"].mkdir(parents=True, exist_ok=True)
script = load(P["art"] / "script.json")
manifest = []
for sec in script["sections"]:
    for i, ln in enumerate(sec["text"].split("\n")):
        lid = f"{sec['id']}_{i:02d}"
        m = re.match(r"\[PAUSE (\d+)s", ln)
        if m:
            manifest.append({"id": lid, "section": sec["id"], "line": i, "speaker": "PAUSE", "seconds": int(m.group(1)) + 0.5})
            continue
        sp, txt = ln.split(": ", 1)
        v, r, p = s.VOICES[sp]
        f = P["lines"] / f"{lid}_{sp.lower()}.mp3"
        if not f.exists() or f.stat().st_size == 0:
            for _ in range(3):
                res = sel.execute({"text": txt, "preferred_provider": "edge", "voice": v, "rate": r, "pitch": p,
                                   "output_path": str(f), "word_timings_path": str(f.with_suffix(".json"))})
                if res.success:
                    break
            if not res.success:
                print("FAIL", lid, res.error, flush=True)
                continue
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                 capture_output=True, text=True).stdout)
        rel = f.relative_to(ROOT).as_posix()
        manifest.append({"id": lid, "section": sec["id"], "line": i, "speaker": sp, "text": txt, "file": rel,
                         "seconds": round(d, 3), "voice": v, "rate": r, "pitch": p})
        print(lid, sp, round(d, 2), flush=True)
dump(manifest, P["lines"] / "lines_manifest.json")
print("DONE", round(sum(x["seconds"] for x in manifest) / 60, 2), "min")
