"""Research checkpoint (completed) + proposal checkpoint (awaiting the user's approval).

    python projects/twinkle-twinkle-little-star/scripts/write_proposal.py            # proposal awaiting_human
    python projects/twinkle-twinkle-little-star/scripts/write_proposal.py --approved "<user's words>" --concept c1 --runtime hyperframes
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lib.checkpoint import init_project, write_checkpoint  # noqa: E402

PID = "twinkle-twinkle-little-star"
PIPE = "character-animation"
TODAY = "2026-12-10"

research = {
    "version": "1.0",
    "topic": "Twinkle, Twinkle, Little Star as a 5-minute crayon-drawing bedtime sing-along with the Mom/Lily/Max family",
    "research_date": TODAY,
    "landscape": {
        "existing_content": [
            {"title": "3D nursery-rhyme channel versions", "source": "YouTube kids channels", "angle": "glossy 3D babies, fast loops", "what_it_covers": "The classic verse repeated with bright, busy animation"},
            {"title": "Mozart's Twelve Variations on 'Ah vous dirai-je, Maman'", "source": "https://en.wikipedia.org/wiki/Twelve_Variations_on_%22Ah_vous_dirai-je,_Maman%22", "angle": "classical piano", "what_it_covers": "Same melody, instrumental variations"},
            {"title": "Poem pages for 'The Star'", "source": "https://poets.org/poem/star/print", "angle": "original five-stanza poem", "what_it_covers": "Jane Taylor's full text (the traveller in the dark, the window peeping)"},
        ],
        "saturated_angles": ["Loud, high-energy 3D animation of a lullaby"],
        "underserved_gaps": ["A calm, hand-made look (a child's own crayon drawings coming alive)", "Using the poem's lesser-known verses (the star peeping through the curtains) as a gentle bedtime story"],
    },
    "data_points": [
        {"claim": "The words come from Jane Taylor's poem 'The Star', published in 1806 in Rhymes for the Nursery by Jane and Ann Taylor; public domain.",
         "source_url": "https://en.wikipedia.org/wiki/Twinkle,_Twinkle,_Little_Star", "credibility": "secondary_source"},
        {"claim": "The tune is the 18th-century French melody 'Ah! vous dirai-je, maman' (1761), shared with the Alphabet Song and Baa, Baa, Black Sheep; Mozart wrote twelve piano variations on it.",
         "source_url": "https://en.wikipedia.org/wiki/Twelve_Variations_on_%22Ah_vous_dirai-je,_Maman%22", "credibility": "secondary_source"},
        {"claim": "The original poem has five stanzas, including the star 'peeping through my curtains' and lighting the traveller's way, which give natural bedtime story beats.",
         "source_url": "https://rpo.library.utoronto.ca/poems/star", "credibility": "primary_source"},
        {"claim": "In a nursery naptime study, toddlers fell asleep noticeably faster when lullabies were played, so a calm tempo and dimming visuals suit the ending.",
         "source_url": "https://www.npr.org/sections/goatsandsoda/2023/06/02/1179434534/a-lullaby-really-can-work-magic-science-tells-us-why-and-how", "credibility": "secondary_source"},
    ],
    "audience_insights": {
        "common_questions": ["What are stars?", "Why do stars twinkle?", "Where does the star go in the daytime?"],
        "misconceptions": [{"myth": "Stars are tiny", "reality": "They only look small because they are far away; a gentle line in the outro can say so"}],
        "knowledge_level": "beginner",
    },
    "angles_discovered": [
        {"name": "Starry Bedtime Family", "hook": "Lily and Max can't sleep, so Mom takes them out to wish on a star; they dance, then drift back to bed while the star keeps watch", "type": "narrative", "why_now": "Fits the channel's family and bedtime theme"},
        {"name": "The Star Comes to Play", "hook": "A little crayon star with arms and legs climbs down to dance with the kids", "type": "narrative", "why_now": "A new reusable character"},
        {"name": "Sing-along only", "hook": "Lyrics over a calm crayon night scene", "type": "evergreen", "why_now": "Simplest"},
    ],
    "sources": [
        {"url": "https://en.wikipedia.org/wiki/Twinkle,_Twinkle,_Little_Star", "title": "Twinkle, Twinkle, Little Star (Wikipedia)", "used_for": "history, authorship, tune"},
        {"url": "https://rpo.library.utoronto.ca/poems/star", "title": "The Star, Jane Taylor (Representative Poetry Online, Univ. of Toronto)", "used_for": "original five-stanza text"},
        {"url": "https://poets.org/poem/star/print", "title": "The Star (Poets.org)", "used_for": "public-domain status"},
        {"url": "https://en.wikipedia.org/wiki/Twelve_Variations_on_%22Ah_vous_dirai-je,_Maman%22", "title": "Twelve Variations on 'Ah vous dirai-je, Maman' (Wikipedia)", "used_for": "melody origin"},
        {"url": "https://www.npr.org/sections/goatsandsoda/2023/06/02/1179434534/a-lullaby-really-can-work-magic-science-tells-us-why-and-how", "title": "A lullaby really can work magic (NPR)", "used_for": "calm tempo and wind-down ending"},
        {"url": "https://scalar.usc.edu/works/sounding-childhood/twinkle-twinkle-little-star", "title": "Sounding Childhood: Twinkle, Twinkle, Little Star (USC)", "used_for": "cultural history"},
    ],
}

CAST = ("Mom, Lily, Max and Bunny redrawn as a child's crayon drawings (same looks as the series: Mom's wavy hair, "
        "Lily's two hair puffs, Max's tufts, Bunny), generated locally, auto-rigged once with Meta AnimatedDrawings and "
        "saved to the series kit so every future episode reuses the same rigged characters.")

proposal = {
    "version": "1.0",
    "concept_options": [
        {
            "id": "c1",
            "title": "Starry Bedtime Family",
            "hook": "Lily and Max can't sleep, so Mom takes them out to wish on the twinkling star. They dance under the sky, then drift back to bed while the star peeps through the curtains.",
            "narrative_structure": "story",
            "visual_approach": "A child's crayon drawings come to life: " + CAST + " Crayon night scenes (bedroom window, back garden under the stars) as painted backgrounds; the star glows and twinkles; the cast moves by real mocap retargeted onto their drawings.",
            "target_audience": "Ages 2-6",
            "target_platform": "youtube",
            "target_duration_seconds": 300,
            "why_this_works": "A calm bedtime arc that fits the channel; the poem's later verses (the traveller, the curtains) become story beats; the ending winds down for sleep.",
        },
        {
            "id": "c2",
            "title": "The Star Comes to Play",
            "hook": "A little crayon star with arms and legs climbs down a moonbeam to dance with the family, then floats back up to shine.",
            "narrative_structure": "story",
            "visual_approach": "Same crayon cast plus a fifth rigged character: Little Star (a drawn humanoid star). More playful, a little less sleepy.",
            "target_audience": "Ages 2-6",
            "target_platform": "youtube",
            "target_duration_seconds": 300,
            "why_this_works": "Adds a memorable new character the series can reuse.",
        },
        {
            "id": "c3",
            "title": "Sing-along Only",
            "hook": "Lyrics over a calm crayon night scene with the family swaying.",
            "narrative_structure": "story",
            "visual_approach": "Lyrics-led, minimal action.",
            "target_audience": "Ages 2-6",
            "target_platform": "youtube",
            "target_duration_seconds": 300,
            "why_this_works": "Simplest, least story.",
        },
    ],
    "selected_concept": {
        "concept_id": "c1",
        "rationale": "Recommended: fits the bedtime channel and the user's chosen cast (Mom, Lily, Max, Bunny as reusable crayon characters). 4 characters, each rigged once with AnimatedDrawings and reused.",
        "modifications": [
            "Song-only audio as in Rain, Rain, Go Away (no narrator, no SFX)",
            "Personalised verses: 'Lily wonders what you are', 'Max is waving from afar', 'Bunny too', 'Mommy', then the whole family",
        ],
    },
    "production_plan": {
        "pipeline": PIPE,
        "playbook": "crayon-drawing (animated-drawing, raster)",
        "composition_mode": "atelier",
        "stages": [
            {"stage": "sample", "tools": [], "approach": "10-15 s proof: the four crayon characters, rigged, waving and dancing in a crayon bedroom over a short sung clip."},
            {"stage": "script", "tools": [], "approach": "Lyrics for two ~150 s song parts plus a beat sheet (verse -> moves -> scene)."},
            {"stage": "character_design", "tools": [{"tool_name": "comfy-gateway image workflow", "role": "crayon character drawings", "available": True, "estimated_cost_usd": 0},
                                                    {"tool_name": "AnimatedDrawings (Docker TorchServe)", "role": "auto-rig: detect, segment, 16-joint skeleton", "available": True, "estimated_cost_usd": 0}],
             "approach": "Generate each character full-body, arms and legs apart, plain white background; rig; user approves; save rigs to the series kit."},
            {"stage": "assets", "tools": [{"tool_name": "comfy-gateway:ace-step-music", "role": "sung lullaby, two ~150 s parts", "available": True, "estimated_cost_usd": 0},
                                          {"tool_name": "AnimatedDrawings", "role": "render each character x motion as transparent clips (CMU + bundled mocap)", "available": True, "estimated_cost_usd": 0},
                                          {"tool_name": "comfy-gateway image workflow", "role": "crayon background scenes", "available": True, "estimated_cost_usd": 0}],
             "approach": "Song, crayon backgrounds and transparent character clips (VP9 WebM with alpha)."},
            {"stage": "compose", "tools": [{"tool_name": "hyperframes or remotion", "role": "composite + render", "available": True, "estimated_cost_usd": 0}], "approach": "1920x1080, 30 fps, 300 s."},
        ],
    },
    "cost_estimate": {
        "total_estimated_usd": 0,
        "line_items": [
            {"tool": "comfy-gateway image", "operation": "character drawings + backgrounds (local GPU)", "quantity": 12, "estimated_usd": 0},
            {"tool": "AnimatedDrawings", "operation": "rig 4 characters + render motion clips (local)", "quantity": 4, "estimated_usd": 0},
            {"tool": "comfy-gateway:ace-step-music", "operation": "sung song parts (local)", "quantity": 2, "estimated_usd": 0},
            {"tool": "hyperframes", "operation": "local 300 s render", "quantity": 1, "estimated_usd": 0},
        ],
        "budget_verdict": "within_budget",
    },
    "approval": {"status": "pending", "user_notes": ""},
}


def opts(*xs):
    out = []
    for x in xs:
        o = {"option_id": x[0], "label": x[0], "score": 1.0 if len(x) == 1 else 0.4, "reason": "recommended" if len(x) == 1 else x[1]}
        if len(x) > 1:
            o["rejected_because"] = x[1]
        out.append(o)
    return out


def decisions(concept, runtime, approved):
    who = "User choice." if approved else "Recommended; awaiting user approval."
    return {
        "version": "1.0",
        "project_id": PID,
        "decisions": [
            {"decision_id": "d1", "stage": "proposal", "category": "pipeline_selection", "subject": "Pipeline",
             "options_considered": opts(("character-animation",), ("animation", "mocap characters belong on character-animation")),
             "selected": "character-animation", "reason": "Mocap-driven characters."},
            {"decision_id": "d2", "stage": "proposal", "category": "provider_selection", "subject": "Character drawings and rig",
             "options_considered": opts(("generate crayon drawings + AnimatedDrawings auto-rig (Docker)",), ("user-supplied drawings", "user chose generate"), ("manual joint placement without Docker", "user chose Docker auto-rig")),
             "selected": "generate crayon drawings + AnimatedDrawings auto-rig (Docker)", "reason": "User choice (2026-12-10): Mom/Lily/Max + Bunny, generated locally, auto-rigged, reused across episodes."},
            {"decision_id": "d3", "stage": "proposal", "category": "concept_selection", "subject": "Concept",
             "options_considered": opts((concept,), *[(c, "not chosen") for c in ("c1", "c2", "c3") if c != concept]),
             "selected": concept, "reason": who},
            {"decision_id": "d4", "stage": "proposal", "category": "render_runtime_selection", "subject": "Render runtime",
             "options_considered": opts((runtime,), *[(r, "not chosen") for r in ("hyperframes", "remotion") if r != runtime]),
             "selected": runtime, "reason": who},
            {"decision_id": "d5", "stage": "proposal", "category": "music_source", "subject": "Song",
             "options_considered": opts(("comfy-gateway ace-step-music (sung)",), ("narrator + instrumental", "series sing-alongs are song only")),
             "selected": "comfy-gateway ace-step-music (sung)", "reason": "Local generation preferred; series format."},
        ],
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--approved")
    ap.add_argument("--concept", default="c1")
    ap.add_argument("--runtime", default="hyperframes")
    a = ap.parse_args()
    PD = init_project(PID, title="Twinkle, Twinkle, Little Star - Crayon Sing-Along", pipeline_type=PIPE, series="Kids' Ink Sing-Along").parent
    write_checkpoint(PD, PID, "research", "completed", {"research_brief": research}, pipeline_type=PIPE)
    if a.approved:
        proposal["selected_concept"]["concept_id"] = a.concept
        proposal["production_plan"]["render_runtime"] = a.runtime
        proposal["approval"] = {"status": "approved", "user_notes": a.approved}
        write_checkpoint(PD, PID, "proposal", "completed", {"proposal_packet": proposal, "decision_log": decisions(a.concept, a.runtime, True)},
                         pipeline_type=PIPE, human_approval_required=True, human_approved=True)
    else:
        write_checkpoint(PD, PID, "proposal", "awaiting_human", {"proposal_packet": proposal, "decision_log": decisions(a.concept, a.runtime, False)},
                         pipeline_type=PIPE, human_approval_required=True)
    print("ok")
