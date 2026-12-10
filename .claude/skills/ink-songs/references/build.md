# Building the film

## Scaffold

```
python .claude/skills/ink-songs/scripts/new_episode.py <project-id> --title "Twinkle, Twinkle" --sub "a starry night sing-along" --duration 300
python .claude/skills/ink-songs/scripts/new_episode.py <project-id>-shorts --shorts --duration 165      # portrait Shorts
```

This creates `projects/<id>/build/` with the engine (`ink-theater.js`, `ink-puppet.js`, `clips.js`), `ink-family.js`, the font, and the template `index.html` + `film.js`. It never overwrites an existing `film.js` unless you pass `--force`, so it is also the way to refresh engine files. Put the song at `build/assets/song.mp3` and make sure every `data-duration` in `index.html` matches the song length (`--duration` sets them).

## Page shell (`index.html`)

- `#root` (1920×1080, or 1080×1920 for Shorts) → `section#scene` with one SVG: a `#boil` filter (`#boilTurb`), a `#winClip` clip path for the window, and the layer groups `#world > #garden, #outside (clipped), #room, #cast, #fx`. Everything in `#world` is in world coordinates; the camera transforms `#world`.
- HTML caption divs over the SVG (webfonts don't apply to SVG text in HyperFrames): `#title`, `#sub`, `#lyrics` (container), `#theend`, `#channel` ("Kids' Bedtime Picture Book Stories"), `#fade`.
- `<audio id="el-song" … data-track-index="10">` at the root. Extra audio (spoken lines) gets its own root-level `<audio>` on track 11+.
- Ends with `window.__timelines["main"] = window.buildFilm();`.

To retitle: `#title` and `#sub` text (the scaffold's `--title/--sub` does it). Move `#title` if new wall decor would collide with it.

## `film.js`: four sections to edit

The template is the Rain episode; keep its structure and replace the content.

1. **SCENERY**: what is drawn, where and when. World coordinates: each set is 1920 wide (set A x 0–1920, set B x 1920–3840), ground at y=900. Things that draw themselves get a start time; keep the intro to 15–20 s of the room drawing in under the title.
2. **PLANS**: per character `{ draw, segs, x }` (and `bunnyDroop` for Max). Only clips, frame ranges, holds and x slides; see `cast.md`.
3. **LYRICS**: `[start, end, text]` from the word timings; optional chant words.
4. **CAMERA**: shots as `{from, to, cx, cy, s, ease}`; omit `to` for a shot that stays (e.g. the pan to set B).

Shorts template has a fifth section, **TRANSITIONS** (page slide / star wipe), see `shorts.md`.

## `InkFamily` API (`assets/kit/ink-family.js`)

Load order: gsap → ink-theater.js → ink-puppet.js → clips.js → ink-family.js → film.js.

**Film and timing**
- `f = K.film({duration, ground})` → `f.tl` (paused GSAP timeline), `f.T` (InkTheater), `f.ground`.
- `f.ink(points, width, color, parent, at, dur, seed, wobble)`: a hand-drawn line that draws itself at `at` (pass `at = null` to show it from the start).
- `f.drawOn(path, at, dur)`, `f.fadeIn(node, at, dur)`.
- `f.onRender(fn(t))`: register per-frame work; must be a pure function of `t`.
- `return f.finish()`: adds the director tween + line boil and returns the timeline. Call it last.

**Cast**
- `cast = K.cast(f, $("cast"), { mom: {...}, lily: {...}, max: {...} })`: creates only the ids you pass. Each plan: `draw` (draw-in start), `segs`, `x` keyframes `[[t, x], …]`, Max's optional `bunnyDroop`.
- `K.moves`: `seg(clip, start, dur, opts)`, `jumps([t…])`, `waves([t…])`, `sitDown(t)`, `sitHold(a, b)`, `sitUp(t)`, `sitBetween(a, b)`. Options: `loop: false` (play once, hold last frame), `f0/f1` (frame range), `bin/bout: false` (no blend in/out).
- `cast.events("jump" | "kick", afterT)` → `[{id, t, x, scale}]` for splashes and other effects.
- `K.DESIGN`, `K.SIT_HIP` (282), `K.EVENTS` (`{jump: 2.4, kick: 4.77}`).

**Scenery**
- `K.windowFrame(f, parent, {x, y, w, h, at})`
- `K.clouds(f, parent, [[cx, cy, size]…], {appear, leaveAt, shakeAt})`
- `K.rain(f, parent, {x, y, w, h, level: [[t, 0..1]…], count, seed})`
- `K.lightning(f, parent, {x, y, w, h, at})`
- `K.sun(f, parent, {cx, cy, r, appear})` (rays rotate; `appear` omitted = always visible)
- `K.rainbow(f, parent, {cx, cy, r, band, at})`
- `K.puddles(parent, ground, [[x, rx]…])`, `K.splashes(f, parent, events)`
- `K.flowers(f, parent, [x…], at, {seed})`, `K.tree(f, parent, x)`, `K.birds(f, parent, {start, dur, x0, x1, y, count})`

**Captions and camera**
- `K.lyrics(f, $("lyrics"), LY)`, `K.chant(f, $("lyrics"), "Hooray!", [[t0, t1]…])`
- `K.bookends(f, {titleOut, endAt})`: title in, title out, "The End" + channel, fade to paper.
- `K.camera(f, world, shots)`

**Helpers:** `K.el`, `K.stroke`, `K.ss` (smoothstep), `K.lerp`, `K.clamp`, `K.rng(seed)` (deterministic), `K.keys(keyframes, t)`, `K.arc`, `K.C` (palette).

New scenery for a new song (moon and stars, a boat, a bus) goes in `film.js` with the same tools: ink strokes from `T.inkPath`, `drawOn` for reveals, `f.onRender` for anything that moves. If it would help a later episode too, add it to the kit as a new helper.

## Check before rendering

1. `npx hyperframes lint projects/<id>/build`: the only expected warning is `nested_structure_needs_subcomposition`.
2. Preview: start the `mockups` launch config (http.server on port 4788 at the repo root), open `http://localhost:4788/projects/<id>/build/index.html`, zoom the page to the pane width (`document.documentElement.style.zoom = innerWidth/1920`), then seek with
   `window.__timelines.main.seek(t, false)` (the `false` matters, or the cast freezes) and screenshot.
3. Look at ~15 key moments: each draw-in, each hero move, sits on the bench, the camera moves, the payoff, the finale, the end card.

## Render and QA

```
npx hyperframes render projects/<id>/build -o projects/<id>/renders/final.mp4 --quality delivery --quiet
```

About 4.5 minutes for 5 minutes of video; run it in the background. Then:
- `ffprobe` the duration (should equal the song) and check audio levels.
- Make a contact sheet (~15 frames, ffmpeg `select` + `tile`) and look for overlaps: title vs. decor, rainbow vs. heads, lyric band vs. "The End", characters walking through furniture.
