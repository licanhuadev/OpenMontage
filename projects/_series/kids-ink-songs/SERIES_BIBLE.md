# Kids' Ink Sing-Along: Series Bible

Nursery-rhyme and kids'-song music videos for the **Kids' Bedtime Picture Book Stories** channel. The cast is the same family as the bedtime stories (Mom, Lily, Max and Bunny), drawn as hand-drawn ink stick figures that draw themselves in and move with real motion capture.

The first episode is **Rain, Rain, Go Away** (2026-12-09): `projects/rain-rain-go-away/`. Its output is in `renders/final.mp4`. The episode is rebuilt on this kit as `template/`.

**Use this kit whenever the user asks for a kids' song, nursery rhyme, sing-along or kids' music video.**
- It doesn't apply to bedtime *stories*. Those use the watercolor kit in `../kids-bedtime-stories/`.
- Don't re-ask about the style, cast or engine. Confirm only the song-specific choices: which song, the verse ideas, the length.

---

## Look

| | |
|---|---|
| Style | Ink Theater (`ink-sketch`): black ink (#333) on warm paper (#fcfbf8), a subtle line boil, and everything draws itself in |
| Colour | Muted, mostly ink. Colour is a reward: rain blue (#7c9cc0), then a full-colour sun and rainbow at the payoff moment. The palette is in `InkFamily.C` |
| Text | Patrick Hand handwriting font (`ink-theater/assets/patrickhand.ttf`). One sung line at a time, 70 px, in the band at y≈958 below the floor. A title card at the top right in the intro, and "The End" plus the channel name in the bottom band at the end |
| Frame | 1920×1080, 30 fps. Floor/ground at y=900. Each "set" is 1920 px wide in world coordinates (set A at x 0–1920, set B at x 1920–3840) and the camera pans between them |
| Render | HyperFrames in atelier mode: one paused GSAP timeline, about 4.5 minutes to render 5 minutes of video. `npx hyperframes render <build> -o <renders>/final.mp4 --quality delivery` |

## Cast: identical in every episode (data in `kit/ink-family.js` → `DESIGN`)

| id | Who | Size | Look |
|---|---|---|---|
| `mom` | Mom | scale 1.0, head 44 | Shoulder-length wavy hair stroke, dot eyes, smile |
| `lily` | Lily (~6) | scale 0.74, head 48 | Two curly hair puffs |
| `max` | Max (~4) | scale 0.6, head 52 (big head = younger) | Three messy tufts. **Bunny** is always in his left hand (about 2× size, pink nose). Bunny's ears can droop via `bunnyDroop: [[t0, t1]]` |

- All three have dot eyes and a smile.
- One rig is shared at three sizes; the characters differ only in data, never in their own code.
- Each character draws itself in with a pencil reveal the first time they appear, ideally on their own verse.

## Motion: real motion capture only, never hand-animated

The clips are named in `ink-theater/mocap/catalog.json`. All 12 are from CMU and free for any use:
- **Locomotion:** walk, run, climb, march, shuffle (a sneaky tiptoe)
- **Action:** jump, kick
- **Posture:** sit
- **Gesture:** wave
- **Dance:** dance_spin, dance_glide, twist

To add a move, run `node ink-theater/mocap/add-motion.mjs <name> <cmu-id|url|bvh> <category> "<desc>"`, then re-copy `clips.js` into the build.

Measured facts. The kit already handles these:
- Frame 0 of every clip is a **T-pose**; the kit skips it.
- Clip skeletons are about 25% taller than `InkPuppet.STAND`. After the draw-in, the figure blends into REST (wave frame 1).
- **jump** lands 2.4 s into the clip. **kick** peaks at about 4.77 s. `cast.events('jump', after)` gives the landing times, for splashes.
- **sit** lowers the hips only about 60 px. Sitting down is frames 90→162. Put a bench of height `SIT_HIP (282) × scale` under the character, or it reads as a crouch. Helpers: `moves.sitDown / sitHold / sitUp / sitBetween`.
- All clips play **in place**. To move a character across the page, add x keyframes in `plan.x`.
- wave lasts 2.5 s, walk 2.87 s, twist 4.77 s, run 1.27 s (it loops); most others are 6 s.

Choreography tips:
- Vary the moves. Never loop one clip for a whole verse.
- Put a character's "hero" move on their name in the lyrics: Lily waves on "Little Lily".
- Everyone does the same move on "All the family" lines, such as marching together.

## Song: ACE-Step on the local comfy-gateway (`ace-step-music`)

- **Style prompt:** `children's nursery rhyme song, gentle acoustic sing-along, sweet clear female vocal, ukulele, glockenspiel, soft hand percussion, light piano, warm, cheerful, playful, simple melody, studio-polished`. For a happy second half, add `hand claps, bright, bouncy`.
- **Settings:** bpm 100, steps 8. A take renders in about 15 s.
- **Length:** at most 240 s per take. For 5 minutes, make **two parts of 150 s each** and butt-join them: `ffmpeg -i p1 -i p2 -filter_complex "[0][1]concat=n=2:v=0:a=1,alimiter=limit=0.95" song.mp3`.
- **Lyrics:** use `[Intro] [Verse 1] … [Instrumental] … [Outro]` tags, one sung line per line.
- **Personalised verses** fit well: "Little Lily / Little Max / Mommy / Bunny / All the family wants to…".
- **Verse length:** expect about 24 s per 4-line verse at bpm 100, with about 20 s of intro before the first vocal.
- **ACE-Step often swaps or repeats names.** Make 3–4 seeds of each part and pick the take where every name is right:
  `python projects/_series/kids-ink-songs/scripts/song_tools.py check take*.flac`
  For Rain part 1 only seed 31337 worked; part 2 worked on seed 4242.
- **A planned instrumental may come out sung,** like the "Hooray" chant in Rain. Keep it if it fits, and show it with `InkFamily.chant`.
- **Timing:** get word timings with `song_tools.py words words.json part1.flac part2.flac`, then build the `LYRICS` list as `[start, end, text]`, adding 150 to every part-2 time. Whisper mishears some sung words, so use them only as timing anchors.

## Episode workflow (pipeline: `character-animation`; the user reviews every gate)

1. **Setup:** `init_project('<id>', title=…, pipeline_type='character-animation')`, then `python -m backlot open <id>`.
2. **Research:** at least 5 real sources (schema minimum). Search the web; never invent sources.
3. **Proposal (gate):** 3 concepts, recommend one. Present both runtimes (HyperFrames recommended, since the kit is HyperFrames-native). Music is ACE-Step and costs $0. Record the decisions in the log.
4. **Sample (gate):** 10–15 s of the cast drawing in, plus a short sung clip.
5. **Script (gate):** lyrics for two 150 s parts plus a beat sheet (verse → moves → scenery).
6. **Character design (gate):** reuse the DESIGN above; note any new props.
7. **Rig plan:** automatic.
8. **Song** (generate, check names, word timings) **→ scene plan (gate)**, timed to the real vocals. Send the joined song with the scene plan.
9. **Build:**
   - Scaffold with `python projects/_series/kids-ink-songs/scripts/new_episode.py <id> --title "…" --sub "a … sing-along"`.
   - Copy the song to `build/assets/song.mp3`.
   - Edit `build/film.js` in its four sections: SCENERY, PLANS, LYRICS, CAMERA.
10. **Check before rendering:**
    - `npx hyperframes lint build`. The only expected warning is `nested_structure_needs_subcomposition`.
    - Preview with `.claude/launch.json` "mockups" (http.server on 4788). Open `/projects/<id>/build/index.html` and seek with `window.__timelines.main.seek(t, false)`. The `false` is required: a plain `seek()` suppresses updates, so the characters look frozen.
    - Screenshot about 15 key moments.
11. **Render:** about 4.5 min, run in the background. Make a contact sheet of about 15 frames and check for overlaps, such as title vs. decor or rainbow vs. heads.
12. **Assets / edit / compose / publish checkpoints:** `scripts/pipeline_examples/` has the Rain versions of every writer; copy and edit them.

## YouTube package (see `style_examples/`)

- **Title:** `<Song> | Nursery Rhyme Sing-Along for Kids with Mom, Lily & Max (Ages 2-6)`
- **Description:**
  - A hook
  - A "🎵 Sing with us" list of join-in actions
  - A note on the ink style and real motion capture
  - Length and age
  - Chapters
  - A "Parents:" learning line
  - The channel line
  - About 7 hashtags, e.g. #NurseryRhymes #KidsSongs #SingAlong #ToddlerSongs #Preschool #KidsStories plus a song tag
- **Thumbnail:** run `scripts/thumb.py <final.mp4> <t> "TITLE" out.png`. It uses the series cream pill with a pink outline and a pink **SING ALONG!** badge. Pick a frame with no lyric on screen and a readable action, such as a mid-jump under the rainbow.
- **Never upload.** Prepare the files; the user uploads them as a private draft.

## Folder map

```
kids-ink-songs/
  SERIES_BIBLE.md            this file
  kit/ink-family.js          cast + mocap engine + scenery/caption/camera helpers (window.InkFamily)
  template/index.html        page shell: svg layers (#garden #outside #room #cast #fx), caption divs, <audio>
  template/film.js           reference episode (Rain, Rain, Go Away) in 4 editable sections
  scripts/new_episode.py     scaffold projects/<id>/build from engine + kit + template
  scripts/song_tools.py      check takes for names / export word timings (faster-whisper)
  scripts/thumb.py           series thumbnail from a video frame
  scripts/pipeline_examples/ checkpoint writers used for Rain (proposal → publish)
  style_examples/            Rain thumbnail, YouTube description, contact sheet
```

## Song ideas that suit the kit

Each song's existing pieces, plus what to add:
- **Twinkle Twinkle Little Star:** night sky, sun → moon and stars. Add a night palette.
- **Row, Row, Row Your Boat:** add a simple boat; the cast sways.
- **If You're Happy and You Know It:** clap/stomp moves. You'd need to add clap/stomp clips via add-motion.
- **Wheels on the Bus:** a bus with a window per character.
- **Head, Shoulders, Knees and Toes:** needs touching moves added from CMU.
- **The More We Get Together** and **Five Little Ducks** (with simple duck props).
