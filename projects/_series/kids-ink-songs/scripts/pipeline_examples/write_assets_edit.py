"""Assets (gate approved by the user's 'Approve, build video' reply to 'Approve the scene plan and song?')
and edit stage (auto) checkpoints. Run with --compose after the render to write the compose checkpoint."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lib.checkpoint import write_checkpoint  # noqa: E402

PD = Path(__file__).resolve().parents[2]
PID = "rain-rain-go-away"
PIPE = "character-animation"
ROOT = PD / PID
REL = f"projects/{PID}"


def scenes():
    cp = json.load(open(ROOT / "checkpoint_scene_plan.json", encoding="utf-8"))
    return cp["artifacts"]["scene_plan"]["scenes"]


def assets():
    a = [
        {"id": "song_part1", "type": "music", "path": f"{REL}/assets/music/part1_s31337.flac", "source_tool": "comfy-gateway:ace-step-music", "scene_id": "s01_window",
         "seed": 31337, "model": "ACE-Step", "cost_usd": 0},
        {"id": "song_part2", "type": "music", "path": f"{REL}/assets/music/part2_s4242.flac", "source_tool": "comfy-gateway:ace-step-music", "scene_id": "s08_slowing",
         "seed": 4242, "model": "ACE-Step", "cost_usd": 0},
        {"id": "song_full", "type": "music", "path": f"{REL}/build/assets/song.mp3", "source_tool": "ffmpeg concat", "scene_id": "s01_window"},
        {"id": "word_timings", "type": "subtitle", "path": f"{REL}/assets/music/words.json", "source_tool": "faster-whisper medium.en", "scene_id": "s01_window"},
        {"id": "font_patrickhand", "type": "font", "path": f"{REL}/build/assets/patrickhand.ttf", "source_tool": "ink-theater bundle (OFL)", "scene_id": "s01_window"},
        {"id": "film_composition", "type": "animation", "path": f"{REL}/build/film.js", "source_tool": "Ink Theater + Ink Puppet (CMU mocap)", "scene_id": "s01_window"},
    ]
    allowed = {"id", "type", "path", "source_tool", "scene_id"}
    schema = json.load(open(Path(__file__).resolve().parents[3] / "schemas/artifacts/asset_manifest.schema.json", encoding="utf-8"))
    props = set(schema["properties"]["assets"]["items"].get("properties", {}))
    for x in a:
        for k in list(x):
            if k not in allowed and k not in props:
                x.setdefault("_extra", {})[k] = x.pop(k)
        x.pop("_extra", None)
    return {"version": "1.0", "assets": a}


def edit():
    sc = scenes()
    cuts = [{"id": s["id"], "source": f"{REL}/build/index.html", "in_seconds": s["start_seconds"], "out_seconds": s["end_seconds"]} for s in sc]
    tl = {"version": "1.0", "scenes": [
        {"scene_id": s["id"], "start_seconds": s["start_seconds"], "end_seconds": s["end_seconds"],
         "actions": [{"at_seconds": s["start_seconds"], "character_id": ca["character_id"], "action": a}
                     for ca in s.get("character_actions", []) for a in ca["action_sequence"]]}
        for s in sc]}
    return {"version": "1.0", "cuts": cuts, "render_runtime": "hyperframes"}, tl


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height", "-of", "json", path], capture_output=True, text=True).stdout
    j = json.loads(out)
    st = [s for s in j["streams"] if s.get("width")][0]
    return float(j["format"]["duration"]), f'{st["width"]}x{st["height"]}'


if __name__ == "__main__":
    if "--compose" in sys.argv:
        dur, res = probe(str(ROOT / "renders" / "final.mp4"))
        rr = {"version": "1.0", "outputs": [{"path": f"{REL}/renders/final.mp4", "format": "mp4", "resolution": res, "duration_seconds": round(dur, 2)}]}
        write_checkpoint(PD, PID, "compose", "completed", {"render_report": rr}, pipeline_type=PIPE)
        print("compose ok", dur, res)
    else:
        write_checkpoint(PD, PID, "assets", "completed", {"asset_manifest": assets()}, pipeline_type=PIPE,
                         human_approval_required=True, human_approved=True)
        ed, at = edit()
        write_checkpoint(PD, PID, "edit", "completed", {"edit_decisions": ed, "action_timeline": at}, pipeline_type=PIPE)
        print("assets + edit ok")
