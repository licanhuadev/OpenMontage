# Writing story.py

`assets/example/story.py` is a complete episode: read it alongside this guide and replace every section. The sections are in the order you fill them, matching the gates: identity and chapters for the script gate; pictures, clips, plan and music for the scene-plan gate; count badges and the publish text later.

## Contents
1. The episode shape
2. Writing the chapters
3. Pause questions
4. New characters' voices
5. Pictures
6. The scene plan (PLAN)
7. Clips, music, count badges
8. Thumbnail and YouTube text

## 1. The episode shape

| | Target | Pirate |
|---|---|---|
| Chapters | intro + 10–12 story chapters + outro | intro + 11 + outro |
| Spoken words | 1,300–1,450 | 1,385 |
| Pauses | 10–12, 5–8 s each | 10 |
| Estimated minutes (`build_script.py`) | 12.5–13.5 | 12.9 → real 11.97 |
| New pictures | 24–30 | 28 |
| Motion clips | 3 new + `bed_wide` | p01, p19, p27 |

- **intro (bedroom).** Mom checks pajamas and teeth. One of the kids makes a joke tied to the story (Max "brushed them like a pirate"). Mom names the story and explains the game ("whenever I ask a question, you can shout out the answer, and you too, my friend watching at home!"). The title card appears over the opening.
- **Story chapters.** 6–13 lines each. Each one tells one beat and usually has one pause.
- **outro (bedroom).** Recap the lesson, then a "favorite part?" pause, the kids' answers, a goodnight to the kids and to the viewer, and The End on `bed_sleepy`.

## 2. Writing the chapters

```python
("ch3", "Where's Coco?", [
    ("MOM", "But one morning, the sun came up, and the waves went swish, swish... and there was no song."),
    ("MOM", "So Captain Barnaby cupped his hands and called out over the sea. Let's call with him. Say it with me: Yo-ho, yo-ho, where did Coco go?"),
    ("PAUSE", 6, "Yo-ho, yo-ho, where did Coco go?"),
    ("LILY", "Yo-ho, yo-ho, where did Coco go?"),
    ("MAX", "Yo-ho, yo-ho, where did Coco GO?"),
    ("MOM", "What a loud crew! But the only answer was the swish, swish of the waves."),
]),
```

- **Mom narrates almost everything**, in short, read-aloud sentences with sound words ("swish, swish", "flitter, flutter") and repetition the child can predict.
- **Give the story a join-in refrain** that comes back two or three times: "Not I!", "huff and puff", "Yo-ho, where did Coco go?". It's the episode's hook.
- **Lily is about 6:** confident, gives the right answer, sometimes kind ("When Coco gave him the shiny shell"). **Max is about 4:** excited, silly, literal, ties things to his bunny ("I would be scared if I lost my bunny"). Each answers the pause in one short line; Mom praises them and moves on.
- **Characters speak only when it's charming,** with short lines in their own voice (see section 4). Otherwise Mom reports what they said ("I saw a little green bird, she said").
- **Keep it gentle (ages 4–6):**
  - Villains are grumpy or silly, never frightening.
  - Nobody is ever really in danger.
  - Worry is named and soothed ("do you know what helps when we feel worried? A big, slow breath").
  - Safety lessons are shown correctly (stay where you are when lost; never open the door to a stranger).
  - Romance is a forehead kiss at most.
  - For classic tales, soften as earlier episodes did: the lazy friends say sorry and share the bread, and the wolf runs off rather than being eaten.
- **End warm:** a hug, a sorry or a sharing, then everyone goes to sleep.

## 3. Pause questions

A pause is `("PAUSE", seconds, "on-screen question")`. The line before it is Mom asking the question (she looks at the camera there; the plan shows `bed_mom_camera` just before most pauses). The lines after it are Lily and Max answering. Mix these kinds across the episode:

| Kind | Example | Seconds |
|---|---|---|
| Colors | "What colors is Coco?" | 6 |
| Counting (with count badges) | "How many feathers?" | 6 |
| Join the refrain | "Yo-ho, yo-ho, where did Coco go?" | 6 |
| Feelings | "How does the captain feel?" | 6 |
| Predict | "Why did Coco fly away?" | 6 |
| Safety | "What should Coco do if she's lost?" | 7 |
| Finish the phrase | "Follow the ..." | 5 |
| Say something together | "What do we say on a birthday?" | 5 |
| Favorite part (always in the outro) | "What was your favorite part?" | 6 |

Keep the on-screen question under about 40 characters; a longer one wraps to two lines in the pill.

## 4. New characters' voices

Mom voices every story character, shifted so children can tell them apart. Add each speaker to `EXTRA_VOICES` and `EXTRA_WPS`:

| Kind of character | Voice, rate, pitch | WPS |
|---|---|---|
| Big, kind man or bear (Captain Barnaby) | `en-US-AvaNeural`, `-10%`, `-40Hz` | 2.0 |
| Small animal or bird (Coco) | `en-US-AvaNeural`, `+5%`, `+40Hz` | 2.3 |
| Grumpy or silly "villain" (untested; try a short sample first) | `en-US-AvaNeural`, `-5%`, `-25Hz` | 2.0 |

The series voices (MOM, LILY, MAX) are built into the scripts and never change. Speaker names are UPPERCASE single words.

## 5. Pictures

`PICTURES` maps `p01`, `p02`, … (in story order) to `(caption, prompt)`. The caption goes in the scene plan; the prompt goes to `flux2-klein-txt2img` at 1536×864.

- **Every prompt starts with `{S}`:** "Soft watercolor children's picture-book illustration with gentle pencil linework, warm pastel colors, rounded friendly shapes. A wordless picture with no text."
- **Define each recurring character and place once, as a constant, and paste it in** (`CAP`, `COCO`, `SHIP`). Name the colors and the distinctive marks, and what they lack ("two friendly eyes and no eyepatch"). FLUX keeps a character consistent only if it's described the same way every time.
- **Count everything:** "only one seagull", "one small parrot", and "exactly three feathers in a straight row: one red on the left, one blue in the middle, one yellow on the right". FLUX can't count past two without placing each item.
- **Say who is absent** when the story says so: "Only the empty perch, no bird anywhere", "No bird in the picture".
- **Describe the action and mood,** end with the shot ("medium shot", "wide establishing shot", "close-up"), and keep light and colors soft ("gentle bright daylight, soft friendly mood").
- FLUX has no negative prompt: say what is there, not what isn't, except for the absence lines above.
- **Plan 24–30 pictures.** Reuse one picture across adjacent beats with a different camera rather than generating near-duplicates. The bedroom set covers all the framing scenes, so don't regenerate it.

The bedroom pictures you can use in `PLAN`:

| Key | Use |
|---|---|
| `bed_wide` | opening, outro, page-turn moments (also a clip) |
| `bed_mom_camera` | Mom asking the viewer a question, before a pause |
| `bed_kids_excited` | the kids answering a pause |
| `bed_kids_worried` | worried beats, quilt pulled up |
| `bed_kids_laugh` | after a funny or happy answer |
| `bed_kids_huff` | the kids blowing or puffing along |
| `bed_sleepy` | the final goodnight and The End |

## 6. The scene plan (PLAN)

`PLAN[chapter]` is a list of rows `(first_line, last_line, picture, camera, particles, extras)` that covers every line of the chapter once, in order. Line numbers count the PAUSE entries too.

- **Cameras:** `zoom-in`, `zoom-out`, `pan-left`, `pan-right`, `ken-burns`, `drift-up`, `drift-down`, `static`. Use `static` for `bed_mom_camera` and for counting pictures, so the badges line up.
- **Particles:** `fireflies` (bedroom, night), `sparkles` (happy story beats), `petals`, `mist` (sad or quiet), `light-rays` (sunny, hopeful), `none`.
- **extras:**
  - `{"pause": 1}`: the row starts on a PAUSE line. Every PAUSE line gets its own row with this; show the story picture the question is about.
  - `{"clip": 1}`: use the motion clip for this picture (it must be in `CLIPS`, or be `bed_wide`).
  - `{"count": 3}`: count badges for this picture (it must be in `COUNT_BADGES`).
  - `{"overlay": "Title: …"}` on the intro's first row, and `{"overlay": "The End"}` on the outro's last row (`bed_sleepy`).
  - `{"overlay": {"names": ["Doc", "Happy", …]}}` for a row of character names along the bottom.
- **A typical pause beat** is three rows: the story picture while Mom asks → `bed_mom_camera` → the story picture again with `pause`, then `bed_kids_excited` for the answers. See `ch1` in the example.
- Rows of 1–3 lines feel right; more than 3 lines on one still drags.

## 7. Clips, music, count badges

- **`CLIPS`:** 3 story pictures that become 5 s `wan-i2v` clips, as `key: (caption, motion prompt)`.
  - Good picks are an establishing shot, one lively moment and the ending. Calm, wide, single-subject pictures survive; hands, hugs and groups morph.
  - The motion prompt describes only what moves next, then the camera: "Soft watercolor picture-book animation. The little ship bobs gently…, Static shot, calm and peaceful."
  - Optional `CLIP_TRIM = {"p19": (0, 1.8, 0.6)}` keeps the clean start of a clip that morphs late, given as (start, seconds, speed).
- **`MUSIC`:** an ACE-Step style prompt (comma-separated tags: "gentle music-box and soft felt piano lullaby, …, instrumental, no drums, no vocals") tinted to the story (sea-shanty, harvest folk, forest), with `bpm` 70–80 and `duration` 120. It loops under the whole story.
- **`COUNT_BADGES`:** `{"p14": {"xs": [0.28, 0.51, 0.73], "y": 0.27}}`.
  - `xs` are the object centers as fractions of the frame width. `y` is the badges' height, above the objects and below the question pill.
  - Guess them from the picture at the scene-plan stage, then correct them from a rendered frame (see `pipeline.md`).

## 8. Thumbnail and YouTube text

- **`THUMBNAIL`:**
  - `text` is short and bold, at most about 14 characters ("LOST PARROT!", "LITTLE RED HEN").
  - `options` lists 3 pictures with the main character clearly visible and room at the top for the title. Use `("p24", "left")` to put the badge on the left.
  - `pick` is the one you recommend. A happy picture with clear faces beats a dramatic one.
- **`YOUTUBE`:**
  - **title:** `<Story> | Interactive Bedtime Story for Kids with Mom (Ages 4-6)`, or `<Story> Story for Kids | …` for classic tales.
  - **hook:** "Snuggle up for story time! 🌙 Mom reads … and stops {pauses} times so YOUR child can join in too."
  - **summary:** 2 sentences of story with no spoilers past the middle.
  - **questions:** 6–8 of the real pause questions in child-friendly words.
  - **gentle_note:** what makes this version gentle.
  - **parents:** the skills practiced and the lesson.
  - **hashtags:** 7, the story tag first, then #BedtimeStory #KidsStories #StoryTime #InteractiveStory #Kindergarten and #FairyTales (or a theme tag).
  - `assets/style_examples/youtube_description_*.txt` shows the finished result.
