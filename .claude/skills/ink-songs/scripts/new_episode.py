"""Scaffold a new Kids' Ink Sing-Along episode build folder.

    python .claude/skills/ink-songs/scripts/new_episode.py <project-id> [--title "Song Title"] [--sub "a ... sing-along"] [--duration 300] [--shorts]

Creates projects/<project-id>/build/ with:
  - engine files (ink-theater.js, ink-puppet.js, clips.js) copied from ink-theater/
  - assets/kit/ink-family.js (series cast + mocap engine + scenery helpers)
  - template index.html + film.js (the Rain, Rain, Go Away reference episode) to edit;
    --shorts uses the 1080x1920 YouTube Shorts edition (slide/star transitions) instead
  - assets/patrickhand.ttf (handwriting font, OFL)
Drop the song at build/assets/song.mp3, then edit film.js (SCENERY / PLANS / LYRICS / CAMERA).
Re-copy clips.js after adding moves with `node ink-theater/mocap/add-motion.mjs`.
"""
import argparse
import re
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SKILL = Path(__file__).resolve().parents[1]  # .claude/skills/ink-songs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_id")
    ap.add_argument("--title")
    ap.add_argument("--sub")
    ap.add_argument("--duration", type=float)
    ap.add_argument("--shorts", action="store_true", help="portrait 1080x1920 Shorts template")
    ap.add_argument("--force", action="store_true", help="overwrite an existing build/film.js")
    a = ap.parse_args()

    build = REPO / "projects" / a.project_id / "build"
    (build / "assets").mkdir(parents=True, exist_ok=True)
    for src in ("ink-theater/ink-theater.js", "ink-theater/ink-puppet.js", "ink-theater/mocap/clips.js"):
        shutil.copy2(REPO / src, build)
    shutil.copy2(REPO / "ink-theater/assets/patrickhand.ttf", build / "assets")
    shutil.copy2(SKILL / "assets/kit/ink-family.js", build)
    for name in ("index.html", "film.js"):
        dst = build / name
        if dst.exists() and not a.force:
            print(f"keep existing {dst.name} (use --force to overwrite)")
            continue
        shutil.copy2(SKILL / ("assets/template-shorts" if a.shorts else "assets/template") / name, dst)

    html = (build / "index.html").read_text(encoding="utf-8")
    if a.title:
        html = re.sub(r'(<div id="title" class="cap">)[^<]*', lambda m: m.group(1) + a.title, html)
    if a.sub:
        html = re.sub(r'(<div id="sub" class="cap">)[^<]*', lambda m: m.group(1) + a.sub, html)
    if a.duration:
        d = f"{a.duration:g}"
        html = re.sub(r'data-duration="[0-9.]+"', f'data-duration="{d}"', html)
    (build / "index.html").write_text(html, encoding="utf-8")
    print(f"scaffolded {build}")
    if not (build / "assets" / "song.mp3").exists():
        print("next: put the joined song at build/assets/song.mp3")


if __name__ == "__main__":
    main()
