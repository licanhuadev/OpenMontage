"""Scaffold a crayon-cast song episode.

    python .claude/skills/animate-song/scripts/new_episode.py <project-id> [--title "Song Title"] [--sub "a ... sing-along"] [--force]

Creates in projects/<project-id>/:
  scripts/build_film.py   the film builder (template = Twinkle, Twinkle): CONFIG block, VIDS layout, JS scenes/FX
  scripts/plans.py        character moves per block (scheduled onto the prerendered clip library)
  assets/{music,images}/  where the song, word timings and backgrounds go
  film/                   build_film.py writes film/index.html + film/assets/ here (library clips are copied in)
Nothing is rendered: the characters come from .claude/skills/animate-song/assets/cast/<name>/library/.
"""
import argparse
import re
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SKILL = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_id")
    ap.add_argument("--title")
    ap.add_argument("--sub")
    ap.add_argument("--force", action="store_true", help="overwrite existing build_film.py / plans.py")
    a = ap.parse_args()

    pd = REPO / "projects" / a.project_id
    for d in ("scripts", "assets/music", "assets/images", "film", "artifacts", "renders"):
        (pd / d).mkdir(parents=True, exist_ok=True)
    for name in ("build_film.py", "plans.py"):
        dst = pd / "scripts" / name
        if dst.exists() and not a.force:
            print(f"keep existing {dst} (use --force to overwrite)")
            continue
        shutil.copy2(SKILL / "assets" / "template" / name, dst)
    bf = pd / "scripts" / "build_film.py"
    s = bf.read_text(encoding="utf-8")
    if a.title:
        s = re.sub(r'(<div id="title" class="cap">)[^<]*', lambda m: m.group(1) + a.title, s)
    if a.sub:
        s = re.sub(r'(<div id="sub" class="cap">)[^<]*', lambda m: m.group(1) + a.sub, s)
    bf.write_text(s, encoding="utf-8")
    print(f"scaffolded {pd}")
    print("next: song -> assets/music/song.mp3 (+ lyrics.json, p1_words.json, p2_words.json); "
          "backgrounds -> assets/images/; edit scripts/plans.py and the CONFIG/VIDS/JS of scripts/build_film.py; "
          "then python scripts/build_film.py")


if __name__ == "__main__":
    main()
