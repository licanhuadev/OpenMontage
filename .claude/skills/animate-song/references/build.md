# Building the film

`new_episode.py` copies two files into `projects/<id>/scripts/`. They are the Twinkle, Twinkle film, so the
quickest path is to edit them section by section.

## plans.py: who does what, when

`BLOCKS[id] = (character, t0, t1, 0, [S(move, start, wanted_duration), ...])`, times in **global film seconds**.
A block is one character in one location (Twinkle: `bed_lily` 4-150 s, `garden_lily` 150-263 s). Write moves from
the scene plan, anchored to the vocal timings (a wave on the character's name, jumps on a count). Overlapping
segments are pushed later; gaps become idle. Each move plays as a round trip (`<move>` then `<move>_rev`, back to
standing on the same spot); repeats = round(wanted / round-trip length). A round trip can push the next move
off its word: check `artifacts/library_schedule.json` for the hero moves (e.g. the wave on a name).

## build_film.py: layout, scenes, effects

1. **CONFIG**: duration, where part 2 starts, song, lyrics, word-timing files, backgrounds.
2. **VIDS**: `(block_id, character, start, duration, centre_x, feet_y)`. Feet around y 985-1010 on a floor in the
   bottom third; something standing on furniture (Bunny on the quilt) gets a smaller feet_y. Keep ~250 px between
   centres so characters don't overlap; check it on the contact sheet.
3. **TEMPLATE (HTML + GSAP)**: the scenes and effects. Every element and tween is a pure function of time on
   one paused timeline `window.__timelines["main"]`. Helpers in the JS:
   - `reveal(".v-<block>", t)`: the character colours itself in from the feet up (crayon wipe).
   - `show(sel, t)`; `travel(sel, t, move, dx, trips, full)` for walking in / tiptoeing out (clips play in place):
     it slides only during the forward half of each round trip (the reversed half steps backwards), so start it at
     the move's start in `plans.py` and give the move `trips` round trips (6 s each for walk/shuffle, 4 s run);
     `full=true` slides through both halves (hops). `slide()` is for moving a character who is not stepping.
   - `twinkle(glow, sparks, a, b)`, `flare(glow, t)`, `burst(sparks, t)`: star glow and sparkles.
   - backgrounds swap with a clip-path wipe (bedroom -> garden) or a cross-dissolve (-> sleeping picture);
     the last scene has a slow push-in, then "The End" and the channel name, then a fade.
   All pieces of one character share the class `.v-<block>`, so tween the class, never a single clip.

Then `python projects/<id>/scripts/build_film.py`: copies backgrounds, font, song and all library clips into
`film/assets/`, aligns lyrics, schedules ~200 clips, writes `film/index.html`, `artifacts/lyric_cues.json` and
`artifacts/library_schedule.json`.

## Lyrics

`timed_lines()` aligns each lyric line to the faster-whisper words (difflib), interpolates lines whisper missed,
and shows each line from its first sung word until the next line (max 7 s). Lines are Patrick Hand 72 px, cream
with a brown outline, along the floor (y 990). Check the printed cue list against the names: a line that starts
far from its vocal anchor means whisper copied a verse; fix by hand in `lyric_cues()` if needed.

## Check and render

```
npx hyperframes lint projects/<id>/film                 # 0 errors; the "file too large" warning is fine
npx hyperframes render projects/<id>/film -o projects/<id>/renders/film_v1.mp4 --quality delivery --quiet   # ~7 min for 5 min, run in background
```

Contact sheet: grab ~20 frames with ffmpeg (`-ss t -frames:v 1 -vf scale=480:-1`) and tile them with PIL. Look for:
- glows or sparkles from a later scene showing early (fromTo tweens that start after 0 need `immediateRender: false`)
- characters floating above furniture or overlapping each other
- the title / "The End" clashing with the lyric band
- joins: tile 12 consecutive frames around a clip change (`-vf "crop=...,scale=150:-1,tile=12x1" -frames:v 1`)

Upload copy: `ffmpeg -i film_vN.mp4 -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -c:a copy -movflags +faststart final.mp4`
(~235 MB for 5 min instead of ~460 MB).

HyperFrames rules that bit before: each `<video>` is a direct child of `#root` with its own `id` and
`data-track-index`; `muted playsinline`; only the `<audio>` carries sound.
