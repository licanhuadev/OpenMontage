"""Script stage: song lyrics (two ACE-Step parts) + beat sheet (verse -> crayon-cast mocap -> scene).

Timings are estimates at 84 BPM (a 6-line verse ~ 33 s, measured on the sample take);
they are re-timed to the real vocals after the song is generated.

    python write_script.py                 # awaiting_human
    python write_script.py --approved "<user's words>"
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lib.checkpoint import write_checkpoint  # noqa: E402

PD = Path(__file__).resolve().parents[2]
PID = "twinkle-twinkle-little-star"


def tw(who_line, mid1, mid2, last=None):
    return f"Twinkle, twinkle, little star\n{who_line}\n{mid1}\n{mid2}\nTwinkle, twinkle, little star\n{last or who_line}"


# (id, label, song part, lyrics, est. duration_s, scene, visuals, actions per character)
BEATS = [
    # ---------------- Part 1: bedtime, can't sleep (~150 s) ----------------
    ("p1_intro", "Intro (music box)", 1, "[Intro]", 6, "bedroom",
     "Crayon bedroom at night. The star in the window starts to twinkle; the title writes on.", {}),
    ("p1_v1", "Verse 1: classic", 1, tw("How I wonder what you are", "Up above the world so high", "Like a diamond in the sky"), 33, "bedroom",
     "Lily colours herself in by the window and gazes up; Max pops in beside her. Sparkles drift from the star.",
     {"lily": ["wave"], "max": ["jump"]}),
    ("p1_v2", "Verse 2: Lily", 1, tw("Lily wonders what you are", "Peeking through the window glass", "Waving as the clouds go past"), 33, "bedroom",
     "Lily tiptoes to the window and waves at the star; a little crayon cloud drifts past the glass.",
     {"lily": ["shuffle", "wave", "twist"], "max": ["wave"]}),
    ("p1_v3", "Verse 3: Max and Bunny", 1, tw("Max is waving from afar", "Bunny hopping, one, two, three", "Shine a little light for me"), 33, "bedroom",
     "Max waves big. Bunny colours itself in on the bed and hops: one, two, three (three jumps on the count).",
     {"max": ["wave", "march"], "bunny": ["jump", "jump", "jump"]}),
    ("p1_v4", "Verse 4: Mommy", 1, tw("Mommy knows just where you are", "Take my hand, we'll tiptoe out", "Starlight dancing all about"), 33, "bedroom",
     "Mom walks in (she should be cross they're awake, but smiles). She glides a little dance; everyone tiptoes off to the right toward the garden door.",
     {"mom": ["walk", "dance_glide", "shuffle"], "lily": ["shuffle"], "max": ["shuffle"], "bunny": ["shuffle"]}),
    ("p1_outro", "Outro (music box)", 1, "[Outro]", 12, "bedroom -> garden",
     "Camera follows them out: soft crossfade to the night garden, a huge starry sky, the moon and the big twinkling star.", {}),
    # ---------------- Part 2: the starry garden, then back to bed (~150 s) ----------------
    ("p2_intro", "Intro", 2, "[Intro]", 8, "garden",
     "The family steps into the garden under the stars; fireflies blink.", {"mom": ["walk"], "lily": ["walk"], "max": ["run"]}),
    ("p2_v5", "Verse 5: All the family", 2, tw("All the family, here we are", "Spinning round beneath the sky", "Reaching up so very high"), 33, "garden",
     "Everyone dances under the star: Lily and Mom spin, Max twists, Bunny hops. On 'reaching up' they all wave up high.",
     {"mom": ["dance_spin", "wave"], "lily": ["dance_spin", "wave"], "max": ["twist", "wave"], "bunny": ["twist", "jump"]}),
    ("p2_dance", "Instrumental: star dance", 2, "[Instrumental]", 20, "garden",
     "A shooting star streaks across; the kids march in a little parade, Bunny at the back.",
     {"mom": ["march"], "lily": ["march"], "max": ["march"], "bunny": ["march"]}),
    ("p2_v6", "Verse 6: Jane Taylor's second stanza", 2,
     "When the blazing sun is gone\nWhen there's nothing he shines on\nThen you show your little light\nTwinkle, twinkle, all the night\nTwinkle, twinkle, little star\nHow I wonder what you are", 33, "garden",
     "Quieter: the family stands together looking up; the star brightens with each 'twinkle'. Gentle glide dance from Mom, kids sway.",
     {"mom": ["dance_glide"], "lily": ["twist"], "max": ["wave"]}),
    ("p2_v7", "Verse 7: goodnight", 2,
     "Now it's time to say goodnight\nThank you for your little light\nSnuggle down and close your eyes\nDream beneath the starry skies\nTwinkle, twinkle, little star\nWatch us sleeping where you are", 33, "garden -> bedtime",
     "Big yawns; everyone waves goodnight to the star and walks back inside. Crossfade to a crayon picture of Lily, Max and Bunny asleep under the patchwork quilt, Mom tucking them in, the star peeping through the curtains.",
     {"mom": ["wave", "walk"], "lily": ["wave", "walk"], "max": ["wave", "walk"], "bunny": ["wave"]}),
    ("p2_end", "End card", 2, "[Outro]", 23, "bedtime",
     "Lamp dims; the star keeps twinkling. 'The End' and the channel name 'Kids' Bedtime Picture Book Stories' fade in.", {}),
]


def build():
    sections, t = [], 0.0
    for bid, label, part, lyr, dur, scene, vis, acts in BEATS:
        sections.append({
            "id": bid,
            "label": label,
            "text": lyr,
            "start_seconds": round(t, 1),
            "end_seconds": round(t + dur, 1),
            "speaker_directions": f"Song part {part}. Scene: {scene}. Visuals: {vis}",
            "enhancement_cues": [{"type": "animation", "description": vis}],
        })
        t += dur
    beats = [{"id": b[0], "song_part": b[2], "scene": b[5], "actions": b[7]} for b in BEATS]
    used = sorted({c for b in BEATS for cl in b[7].values() for c in cl})
    return {
        "version": "1.0",
        "title": "Twinkle, Twinkle, Little Star - A Starry Bedtime Sing-Along with Mom, Lily, Max and Bunny",
        "total_duration_seconds": round(t, 1),
        "voice_performance": {
            "performance_intent": "Sung lullaby, sweet and calm; part 2 slightly brighter for the garden dance, then winding down to sleep.",
            "pacing_profile": "custom",
            "energy_curve": "hushed intro -> curious verses -> playful tiptoe -> joyful garden dance -> quiet stanza -> sleepy goodnight",
            "sample_section_id": "p1_v1",
            "provider_notes": {
                "tool": "comfy-gateway:ace-step-music",
                "bpm": "84",
                "style_prompt": "children's lullaby, gentle bedtime sing-along, sweet clear soft female vocal, music box, celesta, glockenspiel, soft acoustic guitar, warm pad, slow, dreamy, calm, simple melody, studio-polished",
                "part_2_style_addition": "light hand percussion, a little brighter in the middle, very soft and sleepy at the end",
                "parts": "Two generations of ~150 s each (ACE-Step max is 240 s), same style; check names (Lily, Max, Bunny, Mommy, family) with song_tools.py before joining.",
            },
        },
        "sections": sections,
        "metadata": {
            "audio_architecture": "music-only (sung song; no narrator, no SFX)",
            "character_beats": beats,
            "cast": "crayon Mom, Lily, Max, Bunny (AnimatedDrawings rigs in .claude/skills/animate-song/assets/cast)",
            "scenes_needed": ["bedroom (done, sample)", "night garden under a big starry sky with the moon and the big star", "bedtime picture: kids and Bunny asleep, Mom tucking in, star at the curtains"],
            "required_emotions": ["wonder at the star", "playful tiptoeing", "joy in the garden", "sleepy and safe"],
            "required_actions": used,
            "lyrics_provenance": "Verse 1 and verse 6 are Jane Taylor's 'The Star' (1806, public domain; verse 6 lightly modernised). Verses 2-5 and 7 are original personalised verses for this episode.",
            "timing_note": "Estimates at 84 BPM; re-timed to the generated vocals before the scene plan.",
        },
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--approved")
    a = ap.parse_args()
    s = build()
    if a.approved:
        s["metadata"]["approval_note"] = a.approved
        write_checkpoint(PD, PID, "script", "completed", {"script": s},
                         pipeline_type="character-animation", human_approval_required=True, human_approved=True)
    else:
        write_checkpoint(PD, PID, "script", "awaiting_human", {"script": s},
                         pipeline_type="character-animation", human_approval_required=True)
    print("ok", s["total_duration_seconds"])
