"""Scaffold a new bedtime-story episode.

    python .claude/skills/kids-story/scripts/new_episode.py <project-id>

Creates projects/<id>/ with the asset folders, the series bedroom pictures (as PNG) and
bed_wide.mp4, and a story.py copied from the Pirate example for you to rewrite.
It never overwrites an existing story.py or picture.
"""
import shutil
import sys

from PIL import Image

from _story import SKILL, paths, project_id

pid = project_id()
if not pid.endswith("-storytime"):
    print(f"note: series projects are named <story>-storytime (got {pid!r})")
P = paths(pid)
for k in ("art", "img", "vid", "lines", "music", "review", "renders"):
    P[k].mkdir(parents=True, exist_ok=True)

story = P["p"] / "story.py"
if story.exists():
    print("kept existing", story)
else:
    shutil.copy(SKILL / "assets/example/story.py", story)
    print("wrote", story, "(the Pirate example: rewrite every section for the new story)")

n = 0
for jpg in sorted((SKILL / "assets/bedroom").glob("bed_*.jpg")):
    out = P["img"] / (jpg.stem + ".png")
    if not out.exists():
        Image.open(jpg).convert("RGB").save(out)
        n += 1
clip = P["vid"] / "bed_wide.mp4"
if not clip.exists():
    shutil.copy(SKILL / "assets/bedroom/bed_wide.mp4", clip)
    n += 1
print(f"bedroom set: {n} files copied into {P['img'].relative_to(P['p'].parent.parent)} and assets/video")
print("next: write story.py, then build_script.py", pid)
