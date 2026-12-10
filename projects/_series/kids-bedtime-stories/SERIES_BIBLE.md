# Kids' Bedtime Picture Book Stories — series bible

The YouTube channel is **Kids' Bedtime Picture Book Stories**. Every episode follows the same pattern: Mom reads a classic fairy tale to her two kids at bedtime and pauses for the viewer's child to answer.

Episodes so far:
- `projects/snow-white-storytime/` (Snow White, 11:46)
- `projects/three-little-pigs-storytime/` (The Three Little Pigs)
- `projects/little-red-hen-storytime/` (The Little Red Hen, 11:07)

## Characters (keep identical every episode)
| Who | Look | Voice (Edge TTS) |
|---|---|---|
| **Mom** | Shoulder-length wavy chestnut hair, lavender cardigan, warm smile | `en-US-AvaNeural`, rate `-8%`, pitch `+0Hz` ("Ava") |
| **Lily** (daughter, ~6) | Curly brown hair in two puffs, pink star pajamas | `en-US-AnaNeural`, rate `+0%`, pitch `+0Hz` ("Ana") |
| **Max** (son, ~4) | Messy straw-blond hair, light-blue dinosaur pajamas, stuffed bunny | `en-GB-MaisieNeural`, rate `-5%`, pitch `-30Hz` ("Maisie-low") |

- **Setting:** a cozy lamp-lit bedroom at night, with a big wooden bed, a patchwork quilt and a moon in the window.
- **Reference images:** in `characters/`. `ref_family.png` plus the `bed_*.png` shots: wide, Mom looking at the camera, kids excited, worried, huffing, laughing and sleepy.
- **Prompts and seeds:** the exact prompts and seeds are in `characters/prompts.md`. Reuse those images for the bedroom framing scenes instead of regenerating them.
- **Words per second for timing:** MOM 2.1, LILY 2.4, MAX 2.4. Leave a 0.45 s gap between lines.

## Image tips
- FLUX.2 klein can't count: for chicks, place each one ("one on the left, one in the middle, one on the right") and generate 4 candidates. For counting props (seeds), clone items in by hand.
- Write "A wordless picture with no text" or garbled speech bubbles appear; say "only one hen" to avoid duplicates.
- comfy-gateway only takes images by URL: serve `assets/images` with `python -m http.server 8765`. Job files only appear after `get_job`.

## Visual style
- **Style anchor:** start every image prompt with "Soft watercolor children's picture-book illustration with gentle pencil linework". Use warm amber in the bedroom and a pastel palette in the story world. Faces are rounded and friendly, with no scary imagery.
- **Images:** comfy-gateway `flux2-klein-txt2img` at 1536x864, `batch_size` 2 so you can pick the better one, steps 4.
- **Motion clips:** comfy-gateway `wan-i2v` at 1280x704, 5 s, steps 20, about 4 minutes each. Use about 4 per episode for the key moments.
- **Composition:** Remotion `Explainer` in templated mode.
  - Story scenes use `anime_scene` cuts with gentle camera moves and particles.
  - Cuts crossfade with a 0.5 s overlap.
- **Overlays** (`remotion-composer/src/components/StoryOverlays.tsx`):
  - `story_title`: the title card.
  - `countdown`: a cream question pill, a pink "Your turn! ✋" badge and a ring timer, 5–8 s.
  - `count_badges`: rainbow numbered circles for counting questions.
  - `name_row`: character names.
  - Colors are CREAM `rgba(255,250,240,0.92)`, INK `#4A3B52`, PINK accent `#EC78A0`, font Space Grotesk.
- **Content rules:** ages 4–6 and gentle.
  - Villains are grumpy, not frightening.
  - Show safety lessons correctly. For example, Snow White never opens the door to a stranger.
  - Romance is a forehead kiss at most.
  - End with a sleepy goodnight in the bedroom and a "The End / Sweet dreams! 🌙" card.

## Audio mix
- Each voice line is placed on the timeline.
- A music-box lullaby loops under everything, ducked to 0.14 under speech and 0.36 in gaps (attack 150 ms, release 600 ms).
- A two-note bell chime marks each pause.
- Fade in over 3 s and out over 5 s, then loudnorm to I=-16, TP=-1.5.
- The narration must not be longer than the video.

## Episode shape (about 11–12 minutes)
1. **Bedroom intro:** "Story time!", then the title card.
2. **The story:** 10–12 chapters, with Mom looking at the camera before each "Your turn!" pause. Pause questions to use:
   - Colors
   - Counting
   - Finishing a familiar rhyme
   - Feelings
   - Safety ("what do you do if a stranger knocks?")
   - Predicting what happens next
3. **Bedroom outro:** favorite part, then sleepy goodnight, then The End.

## Rendering
- `npx remotion render Explainer <out> --props=... --codec=h264 --crf=18 --concurrency=20`
- Set TEMP/TMP to a folder on D:, because C: is nearly full.
- Export the 1080p master only; no 720p copy (user, 2026-12-09).

## YouTube package (see `style_examples/`)
- **Title:** `<Story> Story for Kids | Interactive Bedtime Story with Mom (Ages 4-6)`
- **Description:**
  - A hook
  - A "✋ When you see 'Your turn!'…" list of the real pause questions
  - A gentle-version note
  - Length and age
  - Chapters
  - A "Parents:" learning line
  - About 7 hashtags (#BedtimeStory #KidsStories #StoryTime #InteractiveStory #Kindergarten #FairyTales + story tag)
- **Thumbnail:** 1280x720. Use the most recognizable story still with the main character visible, a big "TITLE" in a cream pill with a pink outline (Segoe UI Black), and a pink "YOUR TURN!" badge in the bottom right. Script: `scripts/thumb2.py`.
- **Uploading:** never upload. Prepare a private draft only, and the user uploads it.

## Scripts
`scripts/` holds copies of the Snow White build scripts:
- `build_script`, `gen_voices`, `build_scenes`, `build_manifest`, `build_edit`, `build_publish`: the episode build steps.
- `thumb2`, `yt_meta`: the thumbnail and YouTube text.

Adapt the paths and the IMG/plan tables for a new story.
