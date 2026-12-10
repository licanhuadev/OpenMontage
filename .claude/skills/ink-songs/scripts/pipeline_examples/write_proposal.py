"""Write the research checkpoint and the proposal checkpoint (awaiting the user's approval)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lib.checkpoint import write_checkpoint  # noqa: E402

PD = Path(__file__).resolve().parents[2]
PID = "rain-rain-go-away"
PIPE = "character-animation"
TODAY = "2026-12-09"

research = {
    "version": "1.0",
    "topic": "Rain, Rain, Go Away nursery rhyme as a 5-minute ink-doodle sing-along",
    "research_date": TODAY,
    "landscape": {
        "existing_content": [
            {"title": "3D nursery-rhyme channel versions", "source": "YouTube kids channels", "angle": "extended family verses", "what_it_covers": "One verse per family member who wants to play, glossy 3D babies"},
            {"title": "Classroom poem pages", "source": "https://orchidsinternationalschool.com/poems/rain-rain-go-away", "angle": "4-line poem", "what_it_covers": "Lyrics for recitation"},
            {"title": "History explainers", "source": "https://americansongwriter.com/behind-the-meaning-of-rain-rain-go-away", "angle": "origins", "what_it_covers": "Aubrey 1687 record, the little-Johnny variant"},
        ],
        "saturated_angles": ["Glossy 3D baby characters looping the identical family verse"],
        "underserved_gaps": ["Calm, minimal hand-drawn styles; a gentle story arc (stuck inside -> play indoors -> sunshine and puddles)"],
    },
    "data_points": [
        {"claim": "Traditional English rhyme, 17th century or earlier (Roud 19096); public domain.",
         "source_url": "https://en.wikipedia.org/wiki/Rain_Rain_Go_Away", "credibility": "secondary_source"},
        {"claim": "John Aubrey recorded in 1687 that little children used a version to 'charm away the rain'; the named-child line ('little Johnny') comes from a 19th-century Halliwell variant, the root of the family verses.",
         "source_url": "https://en.wikipedia.org/wiki/Rain_Rain_Go_Away", "credibility": "secondary_source"},
        {"claim": "Repetition in songs reinforces memory and routine for young children, so the repeated family verses are a feature, not filler.",
         "source_url": "https://www.library.pima.gov/blogs/post/lets-do-it-again-repetition-in-songs-reinforces-memory-and-routine/", "credibility": "anecdotal"},
        {"claim": "Singing rhymes with patterns supports toddlers' memory, sequencing and language learning (Head Start guidance).",
         "source_url": "https://headstart.gov/publication/using-music-infants-toddlers-their-families", "credibility": "secondary_source"},
    ],
    "audience_insights": {
        "common_questions": [
            "Why can't we go outside when it rains?",
            "Where does the rain go when it stops?",
            "Can I jump in the puddles now?",
        ],
        "misconceptions": [{"myth": "Rain is only bad", "reality": "Rain makes puddles to jump in and rainbows; the ending shows this"}],
        "knowledge_level": "beginner",
    },
    "angles_discovered": [
        {"name": "Rainy Day Family", "hook": "Each family member wants to play; the rain finally leaves and everyone jumps in puddles",
         "type": "narrative", "why_now": "Fits the channel's Mom/Lily/Max family"},
        {"name": "The Little Cloud", "hook": "A kid tries everything to send a grumpy cloud away", "type": "narrative", "why_now": "Character-driven alternative"},
        {"name": "Sing-along", "hook": "Lyrics on screen, sing with us", "type": "evergreen", "why_now": "Simplest format"},
    ],
    "sources": [
        {"url": "https://en.wikipedia.org/wiki/Rain_Rain_Go_Away", "title": "Rain Rain Go Away (Wikipedia)", "used_for": "history, variants, Roud number"},
        {"url": "https://americansongwriter.com/behind-the-meaning-of-rain-rain-go-away", "title": "Behind the meaning of Rain Rain Go Away (American Songwriter)", "used_for": "history context"},
        {"url": "https://www.library.pima.gov/blogs/post/lets-do-it-again-repetition-in-songs-reinforces-memory-and-routine/", "title": "Repetition in songs reinforces memory and routine (Pima County Library)", "used_for": "why repeated verses work"},
        {"url": "https://headstart.gov/publication/using-music-infants-toddlers-their-families", "title": "Using music with infants, toddlers and their families (Head Start)", "used_for": "developmental benefits"},
        {"url": "https://educationendowmentfoundation.org.uk/news/power-of-nursery-rhymes-early-communication-maths-and-self-regulation", "title": "The power of nursery rhymes (Education Endowment Foundation)", "used_for": "vocabulary and storytelling support"},
    ],
}

proposal = {
    "version": "1.0",
    "concept_options": [
        {
            "id": "c1",
            "title": "Rainy Day Family",
            "hook": "Lily, Max and Mom each want to play, but the rain keeps them in until the sun comes out and everyone jumps in puddles.",
            "narrative_structure": "story",
            "visual_approach": "Ink Theater: black ink on white paper. Mom/Lily/Max are self-drawing Ink Puppet stick figures moved by real CMU mocap; hand-drawn rain, window, puddles, sun, and a rainbow as the one full-colour moment.",
            "target_audience": "Ages 2-6",
            "target_platform": "youtube",
            "target_duration_seconds": 300,
            "why_this_works": "The traditional family verses give natural repetition; the story arc gives a payoff.",
        },
        {
            "id": "c2",
            "title": "The Little Cloud",
            "hook": "A kid tries everything to send a grumpy cloud away.",
            "narrative_structure": "story",
            "visual_approach": "Narration-led ink story with the song as chorus.",
            "target_duration_seconds": 300,
            "why_this_works": "Strong character, but needs narration.",
        },
        {
            "id": "c3",
            "title": "Sing-along Only",
            "hook": "Karaoke lyrics over a looping ink scene.",
            "narrative_structure": "story",
            "visual_approach": "Lyrics-led.",
            "target_duration_seconds": 300,
            "why_this_works": "Simplest, least story.",
        },
    ],
    "selected_concept": {
        "concept_id": "c1",
        "rationale": "User picked Rainy Day Family with the channel's Mom/Lily/Max cast. 3 characters; low rig complexity (one Ink Puppet rig at three sizes); all motion from named mocap clips.",
        "modifications": [
            "Family verses personalised: Lily, Max, Mommy, Bunny (Max's stuffed toy), then the whole family",
            "Song-only audio: no narrator, no SFX, no separate music bed",
        ],
    },
    "production_plan": {
        "pipeline": PIPE,
        "playbook": "ink-sketch",
        "composition_mode": "atelier",
        "render_runtime": "hyperframes",
        "stages": [
            {"stage": "sample", "tools": [], "approach": "10-15 s proof: the three figures draw themselves at a rainy window and Max waves at the rain, over a short ACE-Step sung clip."},
            {"stage": "script", "tools": [], "approach": "Lyrics for two ~150 s song parts plus a beat sheet mapping each verse to mocap moves and scenery."},
            {"stage": "assets", "tools": [{"tool_name": "comfy-gateway:ace-step-music", "role": "sung children's song, two ~150 s parts", "available": True, "estimated_cost_usd": 0}], "approach": "Generate song parts locally; time beats to the vocals."},
            {"stage": "compose", "tools": [{"tool_name": "hyperframes", "role": "render", "available": True, "estimated_cost_usd": 0}], "approach": "One HyperFrames composition, 1920x1080, 30 fps, 300 s."},
        ],
    },
    "cost_estimate": {
        "total_estimated_usd": 0,
        "line_items": [
            {"tool": "comfy-gateway:ace-step-music", "operation": "sung song parts (local)", "quantity": 2, "estimated_usd": 0},
            {"tool": "hyperframes", "operation": "local 300 s render", "quantity": 1, "estimated_usd": 0},
        ],
        "budget_verdict": "within_budget",
    },
    "approval": {
        "status": "approved",
        "user_notes": "User chose concept c1, Mom/Lily/Max cast, HyperFrames runtime, sung song only, then replied 'Approve, make sample' (2026-12-09).",
    },
}


def opts(*xs):
    out = []
    for i, x in enumerate(xs):
        o = {"option_id": x[0], "label": x[0], "score": 1.0 if len(x) == 1 else 0.4, "reason": "selected" if len(x) == 1 else x[1]}
        if len(x) > 1:
            o["rejected_because"] = x[1]
        out.append(o)
    return out


decisions = {
    "version": "1.0",
    "project_id": PID,
    "decisions": [
        {"decision_id": "d1", "stage": "proposal", "category": "pipeline_selection", "subject": "Pipeline",
         "options_considered": opts(("character-animation",), ("animation", "mocap characters belong on character-animation per AGENT_GUIDE")),
         "selected": "character-animation", "reason": "Ink Puppet mocap characters run on character-animation."},
        {"decision_id": "d2", "stage": "proposal", "category": "concept_selection", "subject": "Concept",
         "options_considered": opts(("c1 Rainy Day Family",), ("c2 The Little Cloud", "user chose c1"), ("c3 Sing-along Only", "user chose c1")),
         "selected": "c1 Rainy Day Family", "reason": "User choice."},
        {"decision_id": "d3", "stage": "proposal", "category": "render_runtime_selection", "subject": "Render runtime",
         "options_considered": opts(("hyperframes",), ("remotion", "Ink Theater engine is HyperFrames-native; porting adds risk"), ("ffmpeg", "post-processing only, cannot act characters")),
         "selected": "hyperframes", "reason": "User choice; engine is native to HyperFrames."},
        {"decision_id": "d4", "stage": "proposal", "category": "composition_mode", "subject": "Composition mode",
         "options_considered": opts(("atelier",), ("templated", "no ink scene-types exist")),
         "selected": "atelier", "reason": "Hand-authored Ink Theater composition."},
        {"decision_id": "d5", "stage": "proposal", "category": "music_source", "subject": "Song and music",
         "options_considered": opts(("comfy-gateway ace-step-music (sung)",), ("comfy-gateway music3", "fallback if ace-step vocals are weak"), ("narrator + SFX + instrumental bed", "user chose song only")),
         "selected": "comfy-gateway ace-step-music (sung)", "reason": "User prefers local comfy-gateway and chose a sung song only."},
        {"decision_id": "d6", "stage": "proposal", "category": "voice_selection", "subject": "Narration TTS provider",
         "options_considered": opts(("none (song only)",), ("Edge TTS series voices", "user declined narration")),
         "selected": "none (song only)", "reason": "User chose song only."},
    ],
}

if __name__ == "__main__":
    write_checkpoint(PD, PID, "research", "completed", {"research_brief": research}, pipeline_type=PIPE)
    write_checkpoint(PD, PID, "proposal", "completed", {"proposal_packet": proposal, "decision_log": decisions},
                     pipeline_type=PIPE, human_approval_required=True, human_approved=True)
    print("ok")
