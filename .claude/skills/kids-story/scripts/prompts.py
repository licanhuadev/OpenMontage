"""story.py PICTURES + CLIPS + MUSIC -> assets/images/prompts.json: the exact comfy-gateway calls to make.

    python .claude/skills/kids-story/scripts/prompts.py <project-id> [--seed 3000]

Each entry is ready to pass to run_workflow as params. Batch 4 where counts or crowds make
FLUX likely to slip (exact counts, three or more characters), batch 2 otherwise.
"""
import re
import sys

from _story import dump, load_story, paths, project_id

pid = project_id()
s = load_story(pid)
P = paths(pid)
base = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 3000
counted = set(getattr(s, "COUNT_BADGES", {}))


def risky(key, prompt):
    many = len(re.findall(r"\b(one|only one)\b", prompt.lower())) >= 3
    return key in counted or "exactly" in prompt.lower() or many


images = []
for i, (k, (cap, prompt)) in enumerate(s.PICTURES.items(), 1):
    images.append({"key": k, "workflow": "flux2-klein-txt2img",
                   "params": {"prompt": prompt, "width": 1536, "height": 864, "steps": 4, "seed": base + i,
                              "batch_size": 4 if risky(k, prompt) else 2},
                   "check": cap})
clips = [{"key": k, "workflow": "wan-i2v", "image_from": f"assets/images/{k}.png",
          "params": {"prompt": motion, "width": 1280, "height": 704, "duration": 5, "steps": 20, "seed": base + 200 + i}}
         for i, (k, (cap, motion)) in enumerate(s.CLIPS.items(), 1)]
m = getattr(s, "MUSIC", {})
music = [{"key": f"music_{j}", "workflow": "ace-step-music",
          "params": {"lyrics": "[Instrumental]", **m, "seed": base + 100 + j}} for j in (1, 2)]
dump({"images": images, "clips": clips, "music": music}, P["img"] / "prompts.json")
print(f"{len(images)} pictures ({sum(1 for x in images if x['params']['batch_size'] == 4)} at batch 4), "
      f"{len(clips)} clips, {len(music)} music takes -> {P['img'] / 'prompts.json'}")
