"""Rig plan (auto stage) + scene plan (gated), timed to the generated song.

Song: part1_s4242.flac (0-150 s) + part2_s2611.flac (150-300 s), ACE-Step, bpm 84.
Vocal anchors (faster-whisper word timings, p1_words_4242.json / p2_words_2611.json):
  part 1: v1 2.4-38 | v2 38-73.6 ('Lily wonders' 66.1) | v3 73.6-111 (Max 79.8, Bunny 84.6, Max 102.6)
          | v4 111-143 (Mommy 115.5, 'take my hand' 122.1, Mommy 138.0) | outro 143-150
  part 2: intro 0-11 | v5 11-45 (family 18.2, spinning 22.3, reaching 27.9) | instr 45-55
          | v6 55-89 (blazing 58.5, twinkles 73.8/80.1) | v7 89-124 (goodnight 94.9, snuggle 102.3, sleeping 121.2) | tail 124-150

    python write_scene_plan.py              # awaiting_human
    python write_scene_plan.py --approved   # only after the user approves
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lib.checkpoint import write_checkpoint  # noqa: E402

PD = Path(__file__).resolve().parents[2]
PID = "twinkle-twinkle-little-star"
P2 = 150.0
CAST_DIR = ".claude/skills/animate-song/assets/cast"
CAST = ["mom", "lily", "max", "bunny"]
MOVES = ["walk", "march", "twist", "dance_spin", "dance_glide", "jump", "run", "shuffle", "wave"]


def joints(cid):
    import yaml
    cfg = yaml.safe_load(open(Path(__file__).resolve().parents[3] / CAST_DIR / cid / "char_cfg.yaml", encoding="utf-8"))
    return {j["name"]: {"pivot": [int(j["loc"][0]), int(j["loc"][1])]} for j in cfg["skeleton"]}


def rig():
    chars = [{
        "character_id": cid, "rig_type": "hybrid",
        "parts": [{"id": "texture", "kind": "raster_mesh_arap", "layer": 1}],
        "joints": joints(cid),
        "layers": ["texture"], "views": ["front"],
        "required_poses": ["idle (wave clip @2.45 s)"], "required_actions": MOVES,
        "risks": ["mocap plays in place: travel is a composition slide",
                  "ARAP warp can squash limbs on fast spins",
                  "separate clips: characters cannot touch"],
    } for cid in CAST]
    poses = [{"character_id": cid, "poses": {"idle": {"description": "wave clip frame at 2.45 s, arms down"}},
              "action_cycles": {m: {"source": f".tmp/ad_bvh CMU clip, retarget cmu_una.yaml"} for m in MOVES}}
             for cid in CAST]
    return {"version": "1.0", "characters": chars}, {"version": "1.0", "characters": poses}


def ca(cid, emotion, seq, notes=None):
    d = {"character_id": cid, "emotion": emotion, "action_sequence": seq}
    if notes:
        d["notes"] = notes
    return d


# (id, start, end, script section, role, shot, background, description, actions)
SCENES = [
    ("s01_title", 0, 4, "p1_intro", "establish_context", "wide", "bedroom",
     "Crayon bedroom at night. The window star starts to glow and sparkle; the title writes on.", []),
    ("s02_classic", 4, 38, "p1_v1", "introduce_subject", "wide", "bedroom",
     "Verse 1. Lily colours herself in (feet up) near the window and waves at the star; Max colours in beside her at ~12 s with a jump. Lyrics along the floor, line by line.",
     [ca("lily", "wonder", ["reveal", "wave", "idle", "wave"]), ca("max", "excited", ["reveal", "jump", "idle"])]),
    ("s03_lily", 38, 73.6, "p1_v2", "introduce_subject", "medium_wide", "bedroom",
     "Verse 2. Camera pushes in toward the window. Lily tiptoes up to it, a crayon cloud drifts across the glass on 'clouds go past', she waves; on 'Lily wonders' (66 s) she does a happy twist.",
     [ca("lily", "curious", ["shuffle", "wave", "twist"]), ca("max", "watching", ["idle", "wave"])]),
    ("s04_max_bunny", 73.6, 111, "p1_v3", "emotional_beat", "wide", "bedroom",
     "Verse 3. Max waves big on 'Max is waving' (79.8 s). Bunny colours itself in on the bed at 84 s and hops 'one, two, three' (three jumps, each with a little star sparkle). Max marches, then waves again at 102.6 s.",
     [ca("max", "proud", ["wave", "march", "wave"]), ca("bunny", "playful", ["reveal", "jump", "jump", "jump", "twist"]), ca("lily", "giggly", ["idle", "twist"])]),
    ("s05_mommy", 111, 143, "p1_v4", "emotional_beat", "wide", "bedroom",
     "Verse 4. Mom colours in at the door and walks in on 'Mommy knows' (115.5 s), smiling. Gliding dance on 'starlight dancing'. From ~136 s everyone tiptoes to the right, sliding out of frame toward the garden.",
     [ca("mom", "warm", ["reveal", "walk", "dance_glide", "shuffle"]), ca("lily", "happy", ["idle", "shuffle"]), ca("max", "happy", ["idle", "shuffle"]), ca("bunny", "happy", ["idle", "shuffle"])]),
    ("s06_to_garden", 143, P2 + 11, "p1_outro", "transition", "wide", "bedroom -> garden",
     "Part 1 ends, part 2 begins (150 s). Crayon wipe from the bedroom into the night garden; the big star twinkles; fireflies blink. The family walks out of the glowing door onto the lawn (Max runs).",
     [ca("mom", "calm", ["walk"]), ca("lily", "excited", ["walk"]), ca("max", "excited", ["run"]), ca("bunny", "excited", ["jump"])]),
    ("s07_family", P2 + 11, P2 + 45, "p2_v5", "deliver_payload", "wide", "garden",
     "Verse 5, HERO. 'All the family, here we are' (168 s): all four in a row on the lawn. 'Spinning round' (172 s): Lily and Mom spin, Max twists, Bunny hops. 'Reaching up' (178 s): everyone waves up to the star, which flares bright.",
     [ca("mom", "joyful", ["wave", "dance_spin", "wave"]), ca("lily", "joyful", ["wave", "dance_spin", "wave"]), ca("max", "joyful", ["jump", "twist", "wave"]), ca("bunny", "joyful", ["jump", "twist", "jump"])]),
    ("s08_parade", P2 + 45, P2 + 55, "p2_dance", "emotional_beat", "wide", "garden",
     "Instrumental. A shooting star streaks across the sky; the family marches in a little parade across the lawn, Bunny at the back.",
     [ca(c, "playful", ["march"]) for c in CAST]),
    ("s09_stanza", P2 + 55, P2 + 89, "p2_v6", "emotional_beat", "medium_wide", "garden",
     "Verse 6 (Jane Taylor's stanza), quieter. Slow push toward the star. The family stands together; Mom glides, the kids sway (gentle twist). The star brightens on each 'twinkle' (224 s, 230 s).",
     [ca("mom", "tender", ["idle", "dance_glide"]), ca("lily", "dreamy", ["twist", "idle"]), ca("max", "dreamy", ["idle", "wave"]), ca("bunny", "dreamy", ["idle"])]),
    ("s10_goodnight", P2 + 89, P2 + 113, "p2_v7", "resolution", "wide", "garden",
     "Verse 7. Everyone waves goodnight to the star (245 s), then walks back toward the glowing door and out of frame left.",
     [ca(c, "sleepy", ["wave", "walk"]) for c in CAST]),
    ("s11_asleep", P2 + 113, P2 + 128, "p2_v7", "resolution", "wide", "bedtime",
     "Crayon dissolve to the sleeping picture: Lily, Max and Bunny under the patchwork quilt, Mom tucking them in; slow push-in; the star in the window twinkles on 'watch us sleeping' (271 s).",
     []),
    ("s12_end", P2 + 128, 300, "p2_end", "call_to_action", "wide", "bedtime",
     "Lamp glow dims, the star keeps twinkling. 'The End' writes on; 'Kids' Bedtime Picture Book Stories' fades in. Fade to dark blue.",
     []),
]


def scene_plan():
    scenes = []
    for sid, a, b, sec, role, size, bg, desc, acts in SCENES:
        scenes.append({
            "id": sid, "type": "character_scene" if acts else "generated", "description": f"[{bg}] {desc}",
            "start_seconds": round(a, 1), "end_seconds": round(b, 1), "script_section_id": sec,
            "narrative_role": role, "hero_moment": sid == "s07_family",
            "shot_language": {"shot_size": size},
            "character_actions": acts,
            "texture_keywords": ["crayon on paper", "naive kid art", "waxy scribble"],
            "required_assets": [{"type": "audio", "description": "song part 1" if b <= P2 else "song part 2", "source": "generate"}],
        })
    return {
        "version": "1.0", "scenes": scenes,
        "metadata": {
            "song": {"part1": "assets/music/part1_s4242.flac (ACE-Step seed 4242)", "part2": "assets/music/part2_s2611.flac (ACE-Step seed 2611)",
                     "join": "butt-joined at 150 s; total 300 s"},
            "backgrounds": {"bedroom": "assets/images/bg_bedroom.png (seed 4101 #2)", "garden": "assets/images/bg_garden.png (seed 4201 #2)",
                            "bedtime": "assets/images/bg_sleeping.png (seed 4301 #2)"},
            "rendering": "One HyperFrames composition; each character = one AnimatedDrawings performance WebM (VP9 alpha) per scene block, slid/scaled in GSAP",
            "lyrics_on_screen": "Patrick Hand lyric lines along the floor, timed from word timings",
            "known_limits": ["Lily's first 'Lily wonders' line is sung softly; her name lands clearly at 66 s",
                             "sleeping picture is painted, not rigged (no motion except camera push and star twinkle)"],
        },
    }


if __name__ == "__main__":
    rp, pl = rig()
    write_checkpoint(PD, PID, "rig_plan", "completed", {"rig_plan": rp, "pose_library": pl}, pipeline_type="character-animation")
    approved = "--approved" in sys.argv
    sp = scene_plan()
    write_checkpoint(PD, PID, "scene_plan", "completed" if approved else "awaiting_human", {"scene_plan": sp},
                     pipeline_type="character-animation", human_approval_required=True, human_approved=approved)
    print("ok", len(sp["scenes"]), "scenes", "approved" if approved else "awaiting_human")
