"""Rebuild AnimatedDrawings cut-outs from the original drawing (after auto-rig).

The detector's box can clip hands at the edge, and its segmentation loses pale parts (Bunny's white arms).
For a crayon drawing on white paper the outline is closed, so: mark inked/coloured pixels, close small gaps,
flood-fill the paper from the border, and everything not reached is the character. The crop is padded so
nothing is clipped; joint locations are shifted by the padding. The AD originals are kept as *_ad.*.

    python fix_masks.py <char_dir> [<char_dir> ...]
"""
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
import yaml

PAD = 40


def fix(d: Path):
    cfg_p = d / "char_cfg.yaml"
    if not (d / "char_cfg_ad.yaml").exists():
        for n in ("char_cfg.yaml", "texture.png", "mask.png"):
            shutil.copy2(d / n, d / n.replace(".", "_ad."))
    cfg = yaml.safe_load((d / "char_cfg_ad.yaml").read_text())
    bb = yaml.safe_load((d / "bounding_box.yaml").read_text())
    img = cv2.imread(str(d / "image.png"))
    H, W = img.shape[:2]
    l, t = max(0, bb["left"] - PAD), max(0, bb["top"] - PAD)
    r, b = min(W, bb["right"] + PAD), min(H, bb["bottom"] + PAD)
    crop = img[t:b, l:r]

    f = crop.astype(np.int16)
    darkness = 255 - f.min(axis=2)
    chroma = f.max(axis=2) - f.min(axis=2)
    ink = ((darkness > 38) | (chroma > 22)).astype(np.uint8) * 255
    ink = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    # flood the paper from every border pixel
    paper = np.zeros((ink.shape[0] + 2, ink.shape[1] + 2), np.uint8)
    fill = ink.copy()
    for y in range(fill.shape[0]):
        for x in (0, fill.shape[1] - 1):
            if fill[y, x] == 0:
                cv2.floodFill(fill, paper, (x, y), 128)
    for x in range(fill.shape[1]):
        for y in (0, fill.shape[0] - 1):
            if fill[y, x] == 0:
                cv2.floodFill(fill, paper, (x, y), 128)
    mask = np.where(fill == 128, 0, 255).astype(np.uint8)
    # keep the largest blob (drops stray specks), then smooth the edge a touch
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    if n > 1:
        big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        mask = np.where(lab == big, 255, 0).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))

    tex = cv2.cvtColor(crop, cv2.COLOR_BGR2BGRA)
    tex[:, :, 3] = mask
    cv2.imwrite(str(d / "texture.png"), tex)
    cv2.imwrite(str(d / "mask.png"), mask)

    dx, dy = bb["left"] - l, bb["top"] - t
    for j in cfg["skeleton"]:
        j["loc"] = [int(j["loc"][0] + dx), int(j["loc"][1] + dy)]
    cfg["width"], cfg["height"] = int(crop.shape[1]), int(crop.shape[0])
    cfg_p.write_text(yaml.safe_dump(cfg, sort_keys=False))
    print(f"{d.name}: crop {crop.shape[1]}x{crop.shape[0]}, mask {int((mask > 0).mean() * 100)}% filled")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        fix(Path(a))
