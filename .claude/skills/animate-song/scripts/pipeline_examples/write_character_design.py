"""Character design stage: crayon Mom, Lily, Max, Bunny (AnimatedDrawings rigs, reused across the series).

    python write_character_design.py              # awaiting_human
    python write_character_design.py --approved   # only after the user approves
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lib.checkpoint import write_checkpoint  # noqa: E402

PD = Path(__file__).resolve().parents[2]
PID = "twinkle-twinkle-little-star"
CAST = ".claude/skills/animate-song/assets/cast"
BASE = ("A child's crayon drawing on plain white paper of {who}, full body, standing facing the viewer, arms held out away from "
        "the body at an angle and legs apart with a clear gap of white paper between the two legs, hands and feet visible. {look} "
        "Bold waxy crayon outlines and scribbly crayon colouring, naive kid art style, only the one figure, centered, lots of empty "
        "white space around, plain white background, no shadow, no ground, no text.")
ALL_MOVES = ["walk", "march", "twist", "dance_spin", "dance_glide", "jump", "run", "shuffle", "wave"]

design = {
    "version": "1.0",
    "style": {
        "visual_style": "Crayon drawing comes to life: a child's crayon drawings on paper, cut out and moved by real mocap (Meta AnimatedDrawings ARAP warp)",
        "palette": ["crayon colours on warm paper", "deep blue scribbled night sky", "yellow star glow #ffe680", "warm lamp light"],
        "line_style": "Waxy crayon outlines (dark grey/brown), scribbled fills, slight paper grain",
        "texture": "Raster drawing; the warp bends it like a paper puppet",
    },
    "characters": [
        {
            "id": "mom", "display_name": "Mom", "role": "Lets the kids peek at the star, takes them to the garden, tucks them in",
            "body_type": "Crayon cut-out, tallest (on-screen ~600 px)",
            "style": "Shoulder-length wavy chestnut hair, lavender cardigan, light-blue pajamas, brown slippers, rosy cheeks",
            "silhouette_notes": "Tallest; cardigan + slippers. Drawn in pajama trousers (not a nightgown) so the legs can move",
            "required_emotions": ["warm smile"], "required_actions": ALL_MOVES, "required_views": ["front"], "props": [],
            "reference_image": f"{CAST}/mom/image.png",
            "generation": {"workflow": "comfy-gateway flux2-klein-txt2img", "seed": 3111, "batch_index": 1, "size": "768x1024",
                           "prompt": BASE.format(who="a smiling mother", look="She has shoulder-length wavy chestnut hair, a lavender cardigan, a light-blue pajama top and long light-blue pajama trousers, brown slippers, simple dot eyes, rosy cheeks and a big smile.")},
        },
        {
            "id": "lily", "display_name": "Lily (~6)", "role": "Big sister; first to wonder about the star",
            "body_type": "Crayon cut-out, ~0.78 of Mom",
            "style": "Curly brown hair in two round puffs, pink pajamas with little yellow stars, bare feet",
            "silhouette_notes": "Two hair puffs + pink",
            "required_emotions": ["wonder", "joy"], "required_actions": ALL_MOVES, "required_views": ["front"], "props": [],
            "reference_image": f"{CAST}/lily/image.png",
            "generation": {"workflow": "comfy-gateway flux2-klein-txt2img", "seed": 3201, "batch_index": 1, "size": "768x1024",
                           "prompt": BASE.format(who="a happy six-year-old girl", look="She has curly brown hair in two round puffs on top of her head, pink pajamas with little yellow stars, pink pajama trousers, bare feet, simple dot eyes, rosy cheeks and a big smile.")},
        },
        {
            "id": "max", "display_name": "Max (~4)", "role": "Little brother; waves the biggest, jumps the most",
            "body_type": "Crayon cut-out, ~0.66 of Mom, big round head",
            "style": "Messy spiky straw-blond hair, light-blue pajamas with a green dinosaur, bare feet",
            "silhouette_notes": "Spiky blond hair + dinosaur",
            "required_emotions": ["excited", "sleepy"], "required_actions": ALL_MOVES, "required_views": ["front"], "props": [],
            "reference_image": f"{CAST}/max/image.png",
            "generation": {"workflow": "comfy-gateway flux2-klein-txt2img", "seed": 3301, "batch_index": 4, "size": "768x1024",
                           "prompt": BASE.format(who="a cheerful four-year-old boy", look="He has messy spiky straw-blond hair, light-blue pajamas with a little green dinosaur on the chest, light-blue pajama trousers, bare feet, a big round head, simple dot eyes, rosy cheeks and a big open smile.")},
        },
        {
            "id": "bunny", "display_name": "Bunny", "role": "Max's stuffed bunny, who comes alive at night and hops along",
            "body_type": "Crayon cut-out rigged as a little humanoid, ~0.5 of Mom",
            "style": "White toy bunny, long pink-lined ears, blue bow, pink nose",
            "silhouette_notes": "Long upright ears",
            "required_emotions": ["playful"], "required_actions": ALL_MOVES, "required_views": ["front"], "props": [],
            "reference_image": f"{CAST}/bunny/image.png",
            "generation": {"workflow": "comfy-gateway flux2-klein-txt2img", "seed": 3401, "batch_index": 3, "size": "768x1024",
                           "prompt": "A child's crayon drawing on plain white paper of a cute white stuffed toy bunny standing up like a little person, full body, facing the viewer, two long upright ears, its two arms held out away from its body at an angle and its two legs apart with a clear gap of white paper between the legs, round tummy, pink inside the ears, pink nose, simple dot eyes, a little smile, light grey crayon outline and a tiny blue bow at the neck. Bold waxy crayon outlines and scribbly crayon colouring, naive kid art style, only the one figure, centered, lots of empty white space around it, plain white background, no shadow, no ground, no text."},
        },
    ],
    "metadata": {
        "reference_render": "projects/twinkle-twinkle-little-star/renders/sample.mp4",
        "rig": "Meta AnimatedDrawings auto-rig (TorchServe detector + pose estimator), 16 joints; masks rebuilt from the crayon outline (fix_masks.py); saved per character in " + CAST,
        "motion_source": "CMU mocap BVHs (same clips as the ink kit), 30 fps, root travel locked, blended per character by ad_tools.py perform",
        "idle_pose": "wave clip at 2.45 s (relaxed stand, arms down)",
        "on_screen_scale": {"mom": 1.2, "lily": 0.95, "max": 0.8, "bunny": 0.62},
        "approved_in_sample": "User replied 'Approve, write script' after the 15 s sample (2026-12-10)",
    },
}

# the schema keeps characters[] strict: move references + generation recipes into metadata
design["metadata"]["references"] = {}
for ch in design["characters"]:
    design["metadata"]["references"][ch["id"]] = {"image": ch.pop("reference_image"), "generation": ch.pop("generation")}

if __name__ == "__main__":
    approved = "--approved" in sys.argv
    write_checkpoint(PD, PID, "character_design", "completed" if approved else "awaiting_human",
                     {"character_design": design}, pipeline_type="character-animation",
                     human_approval_required=True, human_approved=approved)
    print("ok", "approved" if approved else "awaiting_human")
