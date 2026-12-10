"""Rig plan (auto stage) + scene plan (gated), timed to the generated song.

Song: part1_s31337.flac (0-150 s) + part2_s4242.flac (150-300 s).
Vocal anchors from assets/music/words.json (faster-whisper medium.en, windowed):
  part 1 names: Lily 28.6, Max 52.8, Mommy 76.2, Bunny 109.0, All the family 134.5
  part 2: verse 21-40, bridge 40-60 ('rainbow' 58.2), chorus 60-76, hooray 76-98,
          chorus 98-117.5, outro 117.5-136, tail 136-150
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lib.checkpoint import write_checkpoint  # noqa: E402

PD = Path(__file__).resolve().parents[2]
PID = "rain-rain-go-away"
P2 = 150.0

STAND = {"hips": [0, 0], "chest": [0, -88], "neck": [0, -150], "head": [0, -182]}
CAST = {"mom": (1.0, 44), "lily": (0.74, 48), "max": (0.6, 52)}
ACTIONS = {
    "mom": ["walk", "dance_glide", "dance_spin", "march", "jump", "run", "wave"],
    "lily": ["sit", "wave", "twist", "march", "walk", "dance_spin", "run", "jump"],
    "max": ["march", "wave", "shuffle", "jump", "twist", "run", "kick"],
}


def rig():
    chars = []
    for cid, (scale, head_r) in CAST.items():
        parts = [{"id": p, "kind": "ink_stroke", "layer": 1} for p in ("spine", "armL", "armR", "legL", "legR")]
        parts += [{"id": "head", "kind": "ink_circle", "layer": 2}, {"id": "face", "kind": "accessory", "layer": 3, "parent": "head"}]
        extra = {"mom": [("hair", "head")], "lily": [("puffs", "head")], "max": [("tufts", "head"), ("bunny", "armL")]}[cid]
        parts += [{"id": e, "kind": "accessory", "layer": 3, "parent": p} for e, p in extra]
        chars.append({
            "character_id": cid, "rig_type": "svg_rig", "parts": parts,
            "joints": {k: {"pivot": v, "scale": [scale, scale]} for k, v in STAND.items()},
            "layers": ["limbs", "head", "accessories"], "views": ["front"],
            "required_poses": ["stand", "draw_in"], "required_actions": ACTIONS[cid],
            "risks": ["mocap clips play in place: walking/running across the page needs a root translate tween",
                      "'sit' reads as a crouch without a seat: draw a cushion under Lily"],
        })
    poses = [{"character_id": cid, "poses": {"stand": {"description": "InkPuppet.STAND neutral pose"},
                                            "draw_in": {"description": "pencil reveal limb by limb (InkPuppet.drawIn)"}},
              "action_cycles": {a: {"source": "ink-theater/mocap/catalog.json (CMU mocap)"} for a in ACTIONS[cid]}}
             for cid in CAST]
    return {"version": "1.0", "characters": chars}, {"version": "1.0", "characters": poses}


def ca(cid, emotion, seq, notes=None):
    d = {"character_id": cid, "emotion": emotion, "action_sequence": seq}
    if notes:
        d["notes"] = notes
    return d


SCENES = [
    ("s01_window", 0, 20, "p1_intro", "establish_context", "wide",
     "White page. Floor line and a big window draw themselves; grey clouds roll in and rain starts. Title 'Rain, Rain, Go Away' writes on. Near the end Lily draws herself in on a window-seat cushion.",
     [ca("lily", "curious", ["draw_in"], "draws in at ~15 s on the cushion")]),
    ("s02_lily", 20, 44, "p1_v1", "introduce_subject", "medium_wide",
     "Verse 1. Lily sits on the cushion watching the rain, stands and waves at it on 'Little Lily wants to play' (28.6 s), then sits again. Lyrics write on line by line.",
     [ca("lily", "wistful", ["sit", "wave", "sit"])]),
    ("s03_max", 44, 68, "p1_v2", "introduce_subject", "medium_wide",
     "Verse 2. Max draws himself in with Bunny, marches up to the window, waves at the rain on 'Little Max wants to play' (52.8 s), marches, then a little jump.",
     [ca("max", "determined", ["draw_in", "march", "wave", "march", "jump"]), ca("lily", "wistful", ["sit"])]),
    ("s04_mom", 68, 86, "p1_v3", "emotional_beat", "wide",
     "Verse 3. Mom draws herself in, walks over, and on 'Mommy wants to play' (76.2 s) does a gliding dance to cheer the kids up. Rain heavier.",
     [ca("mom", "warm", ["draw_in", "walk", "dance_glide"]), ca("lily", "cheering up", ["wave"]), ca("max", "giggly", ["twist"])]),
    ("s05_play", 86, 100, "p1_play", "emotional_beat", "wide",
     "Instrumental. Indoor games while it pours: Lily twists, Max tiptoes away to hide behind the cushion, Mom walks around looking for him.",
     [ca("lily", "playful", ["twist"]), ca("max", "sneaky", ["shuffle"]), ca("mom", "playful", ["walk"])]),
    ("s06_bunny", 100, 124, "p1_v4", "emotional_beat", "medium",
     "Verse 4. Camera pushes in on Max at the window. He holds Bunny up; Bunny's ears droop on 'Bunny wants to play' (109.0 s). Max jumps twice to cheer Bunny up.",
     [ca("max", "caring", ["wave", "jump", "jump"])]),
    ("s07_family", 124, 147, "p1_v5", "deliver_payload", "wide",
     "Verse 5. Camera pulls back. All three march together in a line on 'All the family wants to play' (134.5 s). A thunder-cloud scribble, then the rain starts thinning.",
     [ca("mom", "joyful", ["march"]), ca("lily", "joyful", ["march"]), ca("max", "joyful", ["march"])]),
    ("s08_slowing", 147, P2 + 21, "p1_outro", "transition", "wide",
     "Song part 1 ends, part 2 begins (150 s). Raindrops slow and thin; a soft glow behind the clouds and a sunbeam peeks through. Lily walks to the window and points.",
     [ca("lily", "hopeful", ["walk", "wave"]), ca("mom", "calm", ["stand"]), ca("max", "calm", ["stand"])]),
    ("s09_dance", P2 + 21, P2 + 40, "p2_v6", "emotional_beat", "wide",
     "Verse 6: 'We will dance inside today'. Mom and Lily spin, Max twists. Light rain only.",
     [ca("mom", "joyful", ["dance_spin"]), ca("lily", "joyful", ["dance_spin"]), ca("max", "silly", ["twist"])]),
    ("s10_rainbow", P2 + 40, P2 + 60, "p2_bridge", "deliver_payload", "medium_wide",
     "Bridge. Rain drips to a stop ('now the raindrops stop', 198 s); clouds drift off; the sun draws itself; on 'Look! A rainbow in the sky!' (205-208 s) a rainbow sweeps across the window in full colour. HERO MOMENT.",
     [ca("lily", "amazed", ["walk", "wave"]), ca("max", "excited", ["jump"]), ca("mom", "delighted", ["wave"])]),
    ("s11_outside", P2 + 60, P2 + 76, "p2_c1", "resolution", "wide",
     "Chorus 1: 'Rain, rain, went away'. Camera pans right through the door into the garden: sun, rainbow, puddles on the ground. The family runs out across the page.",
     [ca("mom", "joyful", ["walk"]), ca("lily", "joyful", ["run"]), ca("max", "joyful", ["run"])]),
    ("s12_puddles", P2 + 76, P2 + 98, "p2_splash", "emotional_beat", "wide",
     "'Hooray' section. Puddle jumping: each landing throws a drawn splash. Max kicks a puddle, Lily jumps, Mom joins in.",
     [ca("max", "gleeful", ["jump", "kick", "jump"]), ca("lily", "gleeful", ["jump", "run", "jump"]), ca("mom", "gleeful", ["jump"])]),
    ("s13_sun_dance", P2 + 98, P2 + 117.5, "p2_c2", "emotional_beat", "wide",
     "Chorus 2. Everyone dances in the sun among the puddles; the rainbow glows; simple ink birds fly by.",
     [ca("mom", "joyful", ["dance_glide"]), ca("lily", "joyful", ["dance_spin"]), ca("max", "joyful", ["twist"])]),
    ("s14_goodbye", P2 + 117.5, P2 + 137, "p2_outro", "resolution", "medium_wide",
     "Outro: 'Rain, rain, come again / Water all the flowers then'. Little flowers draw themselves by the puddles. The family waves goodbye to the last cloud, then to the viewer.",
     [ca("mom", "warm", ["wave"]), ca("lily", "warm", ["wave"]), ca("max", "warm", ["wave"])]),
    ("s15_end", P2 + 137, 300, "p2_end", "call_to_action", "wide",
     "End card. Family stands together under the rainbow. 'The End' writes on; 'Kids' Bedtime Picture Book Stories' fades in. Fade to white.",
     [ca("mom", "content", ["stand"]), ca("lily", "content", ["stand"]), ca("max", "content", ["stand"])]),
]


def scene_plan():
    scenes = []
    for sid, a, b, sec, role, size, desc, acts in SCENES:
        scenes.append({
            "id": sid, "type": "character_scene", "description": desc,
            "start_seconds": round(a, 1), "end_seconds": round(b, 1), "script_section_id": sec,
            "narrative_role": role, "hero_moment": sid == "s10_rainbow",
            "shot_language": {"shot_size": size},
            "character_actions": acts,
            "texture_keywords": ["ink on paper", "line boil", "hand-drawn"],
            "required_assets": [{"type": "audio", "description": "song part 1" if b <= P2 else "song part 2", "source": "generate"}],
        })
    return {
        "version": "1.0", "style_playbook": None, "scenes": scenes,
        "metadata": {
            "song": {"part1": "assets/music/part1_s31337.flac (ACE-Step seed 31337)", "part2": "assets/music/part2_s4242.flac (ACE-Step seed 4242)",
                     "join": "butt-joined at 150 s; total 300 s"},
            "rendering": "One HyperFrames composition, one paused GSAP timeline, Ink Puppet mocap only",
            "lyrics_on_screen": "Handwritten lyric lines write on as they are sung (timed from word timings)",
        },
    }


if __name__ == "__main__":
    rp, pl = rig()
    write_checkpoint(PD, PID, "rig_plan", "completed", {"rig_plan": rp, "pose_library": pl}, pipeline_type="character-animation")
    approved = "--approved" in sys.argv
    sp = scene_plan()
    if sp["style_playbook"] is None:
        del sp["style_playbook"]
    write_checkpoint(PD, PID, "scene_plan", "completed" if approved else "awaiting_human", {"scene_plan": sp},
                     pipeline_type="character-animation", human_approval_required=True, human_approved=approved)
    print("ok", len(sp["scenes"]), "scenes", "approved" if approved else "awaiting_human")
