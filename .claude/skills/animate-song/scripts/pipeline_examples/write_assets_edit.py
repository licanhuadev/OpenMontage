"""Assets (gate approved by the user's 'Approve film' reply after reviewing the full render, 2026-12-10)
and edit stage (auto) checkpoints. Run with --compose after the render to write the compose checkpoint."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lib.checkpoint import write_checkpoint  # noqa: E402

PD = Path(__file__).resolve().parents[2]
PID = "twinkle-twinkle-little-star"
PIPE = "character-animation"
ROOT = PD / PID
REL = f"projects/{PID}"


def scenes():
    cp = json.load(open(ROOT / "checkpoint_scene_plan.json", encoding="utf-8"))
    return cp["artifacts"]["scene_plan"]["scenes"]


def assets():
    R = REL
    a = [
        {"id": "song_part1", "type": "music", "path": f"{R}/assets/music/part1_s4242.flac", "source_tool": "comfy-gateway:ace-step-music", "scene_id": "s01_title"},
        {"id": "song_part2", "type": "music", "path": f"{R}/assets/music/part2_s2611.flac", "source_tool": "comfy-gateway:ace-step-music", "scene_id": "s06_to_garden"},
        {"id": "song_full", "type": "music", "path": f"{R}/film/assets/song.mp3", "source_tool": "ffmpeg concat", "scene_id": "s01_title"},
        {"id": "word_timings_p1", "type": "subtitle", "path": f"{R}/assets/music/p1_words_4242.json", "source_tool": "faster-whisper", "scene_id": "s01_title"},
        {"id": "word_timings_p2", "type": "subtitle", "path": f"{R}/assets/music/p2_words_2611.json", "source_tool": "faster-whisper", "scene_id": "s06_to_garden"},
        {"id": "bg_bedroom", "type": "image", "path": f"{R}/assets/images/bg_bedroom.png", "source_tool": "comfy-gateway:flux2-klein-txt2img", "scene_id": "s01_title"},
        {"id": "bg_garden", "type": "image", "path": f"{R}/assets/images/bg_garden.png", "source_tool": "comfy-gateway:flux2-klein-txt2img", "scene_id": "s06_to_garden"},
        {"id": "bg_sleeping", "type": "image", "path": f"{R}/assets/images/bg_sleeping.png", "source_tool": "comfy-gateway:flux2-klein-txt2img", "scene_id": "s11_asleep"},
        {"id": "font_patrickhand", "type": "font", "path": f"{R}/film/assets/patrickhand.ttf", "source_tool": "ink-theater bundle (OFL)", "scene_id": "s01_title"},
    ]
    for vid, sc in [("bed_mom", "s05_mommy"), ("bed_lily", "s02_classic"), ("bed_max", "s02_classic"), ("bed_bunny", "s04_max_bunny"),
                    ("garden_mom", "s06_to_garden"), ("garden_lily", "s06_to_garden"), ("garden_max", "s06_to_garden"), ("garden_bunny", "s06_to_garden")]:
        a.append({"id": f"perf_{vid}", "type": "animation", "path": f"{R}/assets/perf/{vid}.webm",
                  "source_tool": "Meta AnimatedDrawings + CMU mocap (ad_tools.py perform)", "scene_id": sc})
    return {"version": "1.0", "assets": a}


def edit():
    sc = scenes()
    cuts = [{"id": s["id"], "source": f"{REL}/film/index.html", "in_seconds": s["start_seconds"], "out_seconds": s["end_seconds"]} for s in sc]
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
