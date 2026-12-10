"""Scaffold a crayon-cast song episode.

    python .claude/skills/animate-song/scripts/new_episode.py <project-id> [--shorts] [--title "Song Title"] [--sub "a ... sing-along"] [--force]

--shorts scaffolds a 1080x1920 YouTube Short instead (template = the Twinkle Short): scripts/build_film.py only
(moves live in its blocks()), plus assets/music/sections.example.json and lyrics_shorts.example.txt.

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
    ap.add_argument("--shorts", action="store_true", help="1080x1920 YouTube Short (<= 3 min) template")
    ap.add_argument("--force", action="store_true", help="overwrite existing build_film.py / plans.py")
    a = ap.parse_args()

    pd = REPO / "projects" / a.project_id
    for d in ("scripts", "assets/music", "assets/images", "film", "artifacts", "renders"):
        (pd / d).mkdir(parents=True, exist_ok=True)
    tpl = SKILL / "assets" / ("template-shorts" if a.shorts else "template")
    files = [("build_film.py", "scripts")] + ([("sections.example.json", "assets/music"),
                                                 ("lyrics_shorts.example.txt", "assets/music")]
                                                if a.shorts else [("plans.py", "scripts")])
    for name, sub in files:
        dst = pd / sub / name
        if dst.exists() and not a.force:
            print(f"keep existing {dst} (use --force to overwrite)")
            continue
        shutil.copy2(tpl / name, dst)
    bf = pd / "scripts" / "build_film.py"
    s = bf.read_text(encoding="utf-8")
    if a.title:
        s = re.sub(r'(<div id="title" class="cap">)[^<]*', lambda m: m.group(1) + a.title, s)
    if a.sub:
        s = re.sub(r'(<div id="sub" class="cap">)[^<]*', lambda m: m.group(1) + a.sub, s)
    bf.write_text(s, encoding="utf-8")
    print(f"scaffolded {pd}")
    if a.shorts:
        print("next: lyrics -> assets/music/lyrics_shorts.txt; 4 ACE-Step seeds; pick the take (names, breaks); "
              "song.mp3 + words.json + sections.json (from sections.example.json) in assets/music/; portrait "
              "backgrounds -> assets/images/; edit blocks()/scenes in scripts/build_film.py; python scripts/build_film.py "
              "(see references/shorts.md)")
        return
    print("next: song -> assets/music/song.mp3 (+ lyrics.json, p1_words.json, p2_words.json); "
          "backgrounds -> assets/images/; edit scripts/plans.py and the CONFIG/VIDS/JS of scripts/build_film.py; "
          "then python scripts/build_film.py")


if __name__ == "__main__":
    main()
