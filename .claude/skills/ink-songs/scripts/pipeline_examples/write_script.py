"""Script stage: song lyrics (two ACE-Step parts) + performable beat sheet.

Timings are estimates at 100 BPM (one sung line ~ 2 bars ~ 4.8 s); they are
re-timed to the real vocals after the song is generated in the assets stage.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lib.checkpoint import write_checkpoint  # noqa: E402

PD = Path(__file__).resolve().parents[2]
PID = "rain-rain-go-away"

RR = "Rain, rain, go away\nCome again another day\n{who} wants to play\nRain, rain, go away"

# (id, label, song part, lyrics, duration_s, visuals, actions)
BEATS = [
    # ---------------- Part 1: stuck inside (~150 s) ----------------
    ("p1_intro", "Intro (instrumental)", 1, "[Instrumental]", 14,
     "White page. The window draws itself, grey clouds roll in, rain starts. Title 'Rain, Rain, Go Away' writes on.",
     {}),
    ("p1_v1", "Verse 1: Little Lily", 1, RR.format(who="Little Lily"), 19,
     "Lily draws herself in at the window seat (a drawn cushion). She sits and watches the rain, a little sad. Lyrics appear line by line in handwriting.",
     {"lily": ["sit", "wave"]}),
    ("p1_v2", "Verse 2: Little Max", 1, RR.format(who="Little Max"), 19,
     "Max draws himself in holding his (bigger) bunny. He marches up to the window and waves at the rain to go away.",
     {"max": ["march", "wave"]}),
    ("p1_v3", "Verse 3: Mommy", 1, RR.format(who="Mommy"), 19,
     "Mom draws herself in. She wants to go out too, then cheers the kids up with a gliding dance; heavy rain on the window.",
     {"mom": ["walk", "dance_glide"]}),
    ("p1_play", "Instrumental: indoor play", 1, "[Instrumental]", 21,
     "Indoor games while it pours: Lily twists, Max creeps on tiptoe (hide-and-seek), Mom pretends to look for him.",
     {"lily": ["twist"], "max": ["shuffle"], "mom": ["walk"]}),
    ("p1_v4", "Verse 4: Bunny", 1, RR.format(who="Bunny"), 19,
     "Max holds Bunny up to the window. Bunny's ears droop. Max jumps to cheer Bunny up.",
     {"max": ["wave", "jump"]}),
    ("p1_v5", "Verse 5: All the family", 1, RR.format(who="All the family"), 19,
     "All three march in a line past the window, singing together. Thunder-cloud scribble, then the rain gets lighter.",
     {"mom": ["march"], "lily": ["march"], "max": ["march"]}),
    ("p1_outro", "Outro: rain slows", 1, "[Instrumental]", 10,
     "Raindrops slow and thin out. Lily presses close to the window; a little sunbeam line peeks through a cloud.",
     {"lily": ["walk"]}),
    # ---------------- Part 2: sunshine (~150 s) ----------------
    ("p2_intro", "Intro (instrumental)", 2, "[Instrumental]", 12,
     "Same window, lighter rain, a soft glow behind the clouds.",
     {}),
    ("p2_v6", "Verse 6: dance inside", 2, "Rain, rain, go away\nCome again another day\nWe will dance inside today\nRain, rain, go away", 19,
     "The family decides to have fun anyway: Mom and Lily spin, Max twists, all inside.",
     {"mom": ["dance_spin"], "lily": ["dance_spin"], "max": ["twist"]}),
    ("p2_bridge", "Bridge: the rain stops", 2, "Pitter, patter, drip and drop\nListen, now the raindrops stop\nPeek outside, the clouds go by\nLook! A rainbow in the sky!", 19,
     "Rain thins to a few drops, then stops. The clouds drift off-page, the sun draws itself, and a rainbow sweeps across the window in colour (the one full-colour moment).",
     {"lily": ["walk", "wave"], "max": ["jump"], "mom": ["wave"]}),
    ("p2_c1", "Chorus: went away", 2, "Rain, rain, went away\nSunshine came out to play\nNow we all can jump and play\nHooray, hooray, hooray!", 19,
     "Camera pans right, out of the door into the garden: sun, rainbow, puddles drawn on the ground. The family walks/runs out.",
     {"mom": ["walk"], "lily": ["run"], "max": ["run"]}),
    ("p2_splash", "Instrumental: puddle jumping", 2, "[Instrumental]", 24,
     "Puddle jumping: each jump lands in a puddle with a drawn splash. Max kicks a puddle, Lily jumps, Mom joins in.",
     {"max": ["jump", "kick"], "lily": ["jump", "run"], "mom": ["jump"]}),
    ("p2_c2", "Chorus (again, bigger)", 2, "RAIN, RAIN, WENT AWAY\nSunshine came out to play\nNow we all can jump and play\nHooray, hooray, hooray!", 19,
     "Everyone dances in the sun among the puddles; the rainbow glows; birds (simple ink ticks) fly by.",
     {"mom": ["dance_glide"], "lily": ["dance_spin"], "max": ["twist"]}),
    ("p2_outro", "Outro: come again", 2, "Rain, rain, come again\nWater all the flowers then\nBut today we laugh and play\nThank you, sun, hooray!", 24,
     "Little flowers draw themselves next to the puddles. The family waves goodbye to the last cloud, then to the viewer.",
     {"mom": ["wave"], "lily": ["wave"], "max": ["wave"]}),
    ("p2_end", "End card (instrumental tail)", 2, "[Instrumental]", 24,
     "Family stands together under the rainbow. 'The End' writes on; channel name 'Kids' Bedtime Picture Book Stories' fades in.",
     {}),
]


def build():
    sections, t = [], 0.0
    for bid, label, part, lyr, dur, vis, acts in BEATS:
        sections.append({
            "id": bid,
            "label": label,
            "text": lyr,
            "start_seconds": round(t, 1),
            "end_seconds": round(t + dur, 1),
            "speaker_directions": f"Song part {part}. Visuals: {vis}",
            "enhancement_cues": [{"type": "animation", "description": vis}],
        })
        t += dur
    beats = [{"id": b[0], "song_part": b[2], "actions": b[6]} for b in BEATS]
    used = sorted({c for b in BEATS for cl in b[6].values() for c in cl})
    return {
        "version": "1.0",
        "title": "Rain, Rain, Go Away - A Rainy Day Sing-Along with Mom, Lily and Max",
        "total_duration_seconds": round(t, 1),
        "voice_performance": {
            "performance_intent": "Sung children's song, gentle and cheerful; part 1 a little wistful, part 2 bright and bouncy.",
            "pacing_profile": "custom",
            "energy_curve": "soft intro -> playful verses -> calm rain-slowing -> hopeful bridge -> big sunny chorus -> warm goodbye",
            "sample_section_id": "p1_v1",
            "provider_notes": {
                "tool": "comfy-gateway:ace-step-music",
                "bpm": "100",
                "style_prompt": "children's nursery rhyme song, gentle acoustic sing-along, sweet clear female vocal, ukulele, glockenspiel, soft hand percussion, light piano, warm, cheerful, playful, simple melody, studio-polished",
                "part_2_style_addition": "brighter, bouncier, hand claps",
                "parts": "Two generations of ~150 s each (ACE-Step max is 240 s), same style and seed family, joined with a short crossfade.",
            },
        },
        "sections": sections,
        "metadata": {
            "audio_architecture": "music-only (sung song; no narrator, no SFX, no separate bed)",
            "character_beats": beats,
            "required_emotions": ["wistful at the rainy window", "playful indoors", "hopeful", "joyful in the sun"],
            "required_actions": used,
            "lyrics_provenance": "Verses 1-6 adapt the traditional public-domain rhyme (named-child verse pattern). Bridge, 'went away' chorus and outro are original lyrics written for this episode.",
            "timing_note": "Estimates at 100 BPM; re-timed to the generated vocals in the assets stage.",
        },
    }


if __name__ == "__main__":
    s = build()
    write_checkpoint(PD, PID, "script", "completed", {"script": s},
                     pipeline_type="character-animation", human_approval_required=True, human_approved=True)  # user: "Approve script" 2026-12-09
    print("ok", s["total_duration_seconds"])
