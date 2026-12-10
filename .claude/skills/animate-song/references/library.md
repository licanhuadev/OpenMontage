# The clip library: when and how to re-render

**Default: don't.** Every episode reuses `assets/cast/<name>/library/*.webm` as-is. Re-render a library only when
a rig, a mask or the render itself changes (e.g. a layering fix), or to add a new move or character.

## Setup (only if `.tmp/AnimatedDrawings` is missing)

1. Clone `facebookresearch/AnimatedDrawings` to `.tmp/AnimatedDrawings`, make a Python 3.8 uv venv at `.venv`,
   `pip install -e .`.
2. `git apply .claude/skills/animate-song/scripts/animated_drawings.patch` (PNG-frame `.frames` writer, suffix check,
   `render_order` fixed layering, fixed TorchServe Dockerfile). Copy `scripts/cmu_una.yaml` and
   `scripts/cmu_una_front.yaml` to `.tmp/AnimatedDrawings/examples/config/retarget/`.
3. CMU BVHs (una-dinosauria repo) in `.tmp/ad_bvh/`: walk 02_01, march 15_01, twist 141_12, dance_spin 05_02,
   dance_glide 05_10, jump 13_11, sit 13_01, run 09_01, shuffle 77_29, wave 141_16.

## Re-render a library

```
PY=.tmp/AnimatedDrawings/.venv/Scripts/python.exe
$PY .claude/skills/animate-song/scripts/ad_tools.py library <name> .claude/skills/animate-song/assets/cast/<name>/library [clip ...]
```

~6 min per character for all clips; name moves to redo only some. Each move renders `<move>.webm` (ease from
standing into the move, no ease out) and writes `<move>_rev.webm` as its exact reverse with ffmpeg, so a round
trip ends on the standing pose at the same spot. It writes `library.json` (both halves' lengths), which
`build_film.schedule()` reads. Forward length, looping and start frame per move are `LIB` in `ad_tools.py`
(start = the mocap frame closest to standing; frame 0 of every CMU clip is a T-pose and is never played);
`RAMP` is the ease. Blends use quaternion slerp: per-channel Euler lerp twisted limbs for a frame.

Checking joins: decode with `-c:v libvpx-vp9` (keeps alpha) and diff consecutive alpha frames across
idle_static -> move -> move_rev -> idle_static; every join should be ~0.00 and nothing in the ease should
jump far above the move's own frame-to-frame motion.

- **One render at a time.** Two OpenGL renders at once crash (exit 0xCFFFFFFF).
- Layering: `cmu_una_front.yaml` (default) always draws arms last, so a hand that dips behind the hips stays in
  front of the trousers, and its Lower Limbs use `sagittal` (front view) for every clip: `pca` drew some clips
  with crossed side-view legs. `AD_RETARGET=cmu_una.yaml` restores AnimatedDrawings' mocap-depth ordering.
- Camera: `CAMERA_FWD [0, 0.5, 2.0]`, position `[0, 0.7, 1.7]`, 600x800; other values give blank or tiny frames.
  Root X/Z are locked: clips play in place.
- Output is VP9 WebM with alpha (binary alpha, slightly jagged edges).

## Add a new move

Resample a CMU BVH into `.tmp/ad_bvh/` with the same skeleton, add it to `LIB` in `ad_tools.py` (seconds, loop),
render it for all four characters, and add it to the table in `references/cast.md`.

## Add or redraw a character

1. Draw it: comfy-gateway `flux2-klein-txt2img`, 768x1024, prompt pattern in the Twinkle character-design writer
   (`scripts/pipeline_examples/write_character_design.py`): full body, facing the viewer, arms held out at an angle,
   legs apart with a gap, plain white background, crayon style. Pajama trousers, not a nightgown, so legs can move.
2. Rig: start Docker, `docker build -t docker_torchserve .tmp/AnimatedDrawings/torchserve`,
   `docker run -d --name ad_torchserve -p 8080:8080 -p 8081:8081 docker_torchserve`, then
   `$PY scripts/ad_tools.py rig <name> <drawing.png>` (writes `assets/cast/<name>/`).
3. Clean the cut-out: `$PY scripts/fix_masks.py assets/cast/<name>` (rebuilds the mask from the crayon outline;
   the auto mask loses pale parts and clips hands). Check `joint_overlay.png`.
4. Render its library (above), pick an on-screen size, add it to `references/cast.md`.
