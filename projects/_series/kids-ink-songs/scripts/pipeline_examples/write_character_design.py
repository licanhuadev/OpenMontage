"""Character design stage: Mom, Lily, Max as Ink Puppet stick figures (from the approved sample)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lib.checkpoint import write_checkpoint  # noqa: E402

PD = Path(__file__).resolve().parents[2]
PID = "rain-rain-go-away"

design = {
    "version": "1.0",
    "style": {
        "visual_style": "Ink Theater: hand-drawn black ink on warm white paper, line boil, self-drawing reveal",
        "palette": ["#333333 ink", "#fcfbf8 paper", "#7c9cc0 rain", "#e3e1dc/#9c978d clouds", "rainbow + sun colour only after the rain stops"],
        "line_style": "Round-capped ink strokes, ~6 px at Mom's scale, scaled by 1/sqrt(size) so kids' lines stay bold",
        "texture": "seek-safe feTurbulence boil at 10 fps",
    },
    "characters": [
        {
            "id": "mom", "display_name": "Mom", "role": "Warm parent; cheers the kids up, joins the puddle jumping",
            "body_type": "Ink Puppet stick figure, scale 1.0 (tallest), head radius 44",
            "style": "Dot eyes + smile; shoulder-length wavy hair drawn as one curved stroke framing the head",
            "silhouette_notes": "Tallest; hair outline reads at any distance",
            "required_emotions": ["warm smile", "playful"],
            "required_actions": ["walk", "dance_glide", "dance_spin", "march", "jump", "wave"],
            "required_views": ["front"], "props": [],
        },
        {
            "id": "lily", "display_name": "Lily (~6)", "role": "Big sister; first to want to play, first to spot the rainbow",
            "body_type": "Ink Puppet stick figure, scale 0.74, head radius 48",
            "style": "Dot eyes + smile; two curly hair puffs (circles) on top of the head",
            "silhouette_notes": "Mid height; the two puffs are her silhouette key",
            "required_emotions": ["wistful at the window", "excited", "joyful"],
            "required_actions": ["sit", "wave", "twist", "march", "walk", "dance_spin", "run", "jump"],
            "required_views": ["front"],
            "props": ["window-seat cushion (scenery) so 'sit' reads as sitting"],
        },
        {
            "id": "max", "display_name": "Max (~4)", "role": "Little brother; marches, waves at the rain, puddle-jumps hardest",
            "body_type": "Ink Puppet stick figure, scale 0.6 (smallest), head radius 52 (bigger head = younger)",
            "style": "Dot eyes + smile; three messy hair tufts",
            "silhouette_notes": "Smallest, big head, always carries Bunny",
            "required_emotions": ["determined", "silly", "joyful"],
            "required_actions": ["march", "wave", "shuffle", "jump", "twist", "run", "kick"],
            "required_views": ["front"],
            "props": ["Bunny: stuffed toy riding his left hand, drawn about 2x the sample size; droopy ears in verse 4"],
        },
    ],
    "metadata": {
        "reference_render": "projects/rain-rain-go-away/renders/sample.mp4",
        "rig": "One shared Ink Puppet rig; character differences are data (scale, headR, accessory strokes)",
        "motion_source": "Named CMU mocap clips from ink-theater/mocap/catalog.json only; no hand-tuned motion",
        "changes_from_sample": ["Bunny ~2x larger", "window-seat cushion under Lily", "Bunny stays in the hand that is not waving"],
    },
}

if __name__ == "__main__":
    approved = "--approved" in sys.argv
    write_checkpoint(PD, PID, "character_design", "completed" if approved else "awaiting_human",
                     {"character_design": design}, pipeline_type="character-animation",
                     human_approval_required=True, human_approved=approved)
    print("ok", "approved" if approved else "awaiting_human")
