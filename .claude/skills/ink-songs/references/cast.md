# Cast and motion

## The family (same people as the bedtime stories)

The family comes from the sister channel **Kids' Bedtime Picture Book Stories** (`projects/_series/kids-bedtime-stories/`). In the ink songs they are stick figures, but they are the same characters: same names, ages, personalities, voices and signature details.

| id | Who | Picture-book look (from `characters/prompts.md`) | Ink design (`InkFamily.DESIGN`) | Voice (Edge TTS) |
|---|---|---|---|---|
| `mom` | Mom | Shoulder-length wavy chestnut hair, lavender cardigan, warm smile | scale 1.0, head 44, wavy hair stroke | `en-US-AvaNeural`, rate -8% |
| `lily` | Lily, ~6 | Curly brown hair in two puffs, pink star pajamas | scale 0.74, head 48, two hair puffs | `en-US-AnaNeural` |
| `max` | Max, ~4 | Messy straw-blond hair, light-blue dinosaur pajamas, always has his stuffed bunny | scale 0.6, head 52 (big head = younger), three tufts, **Bunny** in his left hand | `en-GB-MaisieNeural`, rate -5%, pitch -30Hz |

- All three have dot eyes and a smile; one rig at three sizes, so the characters differ only in data.
- **Bunny** is about twice toy size so it reads on screen, with a pink nose. Its ears can flop for a sad or comic beat: `bunnyDroop: [[t0, t1], …]` in Max's plan.
- **Colour accents** if a prop needs colour: Mom lavender, Lily pink, Max light blue (from their picture-book outfits). Keep the figures themselves ink-only.
- **Reference material to reuse, not regenerate:**
  - `projects/_series/kids-bedtime-stories/characters/prompts.md`: the exact image prompts and seeds that define the family's look (use their wording when describing the cast in the proposal, script or YouTube text).
  - `projects/_series/kids-bedtime-stories/characters/ref_family.png`: the family reference picture.
  - `projects/_series/kids-bedtime-stories/voice_samples/*.mp3`: what each voice sounds like (`all_voices_sample.mp3` has all three).
- Each character draws themselves in with a pencil reveal (`drawIn`) the first time they appear, ideally on their own verse ("Little Lily wants to play" → Lily draws in just before).
- In songs the singing is by the ACE-Step vocal; the family's own voices are for optional spoken lines (`scripts/speak.py`, see `song.md`).

## Mocap moves

Twelve CMU clips, all free for any use, listed in `ink-theater/mocap/catalog.json`:

| Category | Clips |
|---|---|
| Locomotion | walk, run, climb, march, shuffle (sneaky tiptoe) |
| Action | jump, kick |
| Posture | sit |
| Gesture | wave |
| Dance | dance_spin, dance_glide, twist |

Durations: wave 2.5 s, walk 2.87 s, twist 4.77 s, run 1.27 s (loops); most others about 6 s.

To add a move (clap, stomp, touch toes…), find a CMU take and run
`node ink-theater/mocap/add-motion.mjs <name> <cmu-id|url|bvh> <category> "<description>"`, then re-copy `ink-theater/mocap/clips.js` into the build (or re-run `new_episode.py`, which keeps your `film.js`).

### Measured quirks (handled by the kit, but know them when choreographing)

- **Frame 0 of every clip is a T-pose.** The kit skips it; if you index frames yourself, start at 1.
- **Clip skeletons are about 25% taller than the puppet's STAND pose.** After the draw-in the figure blends to REST (wave frame 1), so the size jump happens once, invisibly.
- **jump lands 2.4 s into the clip; kick peaks at ~4.77 s.** `cast.events('jump', afterT)` returns landing times and x positions for splashes.
- **sit lowers the hips only about 60 px.** Sitting down is frames 90→162. Put a bench of height `InkFamily.SIT_HIP × scale` (282 × scale) under the character, or it reads as a crouch. Use `moves.sitDown(t)`, `sitHold(a, b)`, `sitUp(t)`, or `sitBetween(a, b)`.
- **Clips play in place.** Moving across the page needs `plan.x` keyframes, timed to a walk/run segment.
- A segment blends in and out over 0.3 s; set `bin: false` / `bout: false` to chain two segments without passing through REST.

## Choreography that worked

- **Vary the moves.** Never loop one clip through a whole verse; change on the line or the half-line.
- **Hero move on the name.** Whoever the verse is about does something on their name (Lily waves on "Little Lily", Max marches with Bunny on "Little Max").
- **Unison on "all the family"** lines (everyone marches), then let them split into their own dances on the next chorus.
- **Use the scenery as a beat:** thunder on a sad line (flash + cloud shake), sun on "the raindrops stop", rainbow on "Look!", flowers drawing themselves in on the last verse.
- **Kids at the window:** Lily sits on the bench and watches the rain during the early verses; Max shuffles sneakily and jumps on his own verse.
- **Garden finale:** pan to the second set, everyone on a puddle, jumps timed so splashes land on the beat, with the "Hooray!" chant.
