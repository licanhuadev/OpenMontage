# Pipeline and package

## Gates

Pipeline `character-animation`, checkpoints via `lib/checkpoint.write_checkpoint`, artifacts validated against `schemas/artifacts/*.schema.json`. The user reviews every gate: show the artifact (and files: sample video, song, contact sheet), ask, and wait.

- Before approval, write the checkpoint with status `awaiting_human`. Write `human_approved=True` only after the user explicitly approves in chat; the approval's words go in `user_notes`.
- `scripts/pipeline_examples/` has the Rain writers for every stage. Copy them into `projects/<id>/scripts/`, change the content, keep the shapes. They already satisfy the schemas.

| Stage | Gate | Content |
|---|---|---|
| research | – | ≥5 real sources found by web search (schema minimum), object-shaped `existing_content`, misconceptions as objects |
| proposal | yes | 3 concepts, one recommended; runtime HyperFrames (Remotion as the alternative); music ACE-Step $0; decisions in the decision log (`option_id`, `label`, `score`, `reason`) |
| sample | yes | 10–15 s: the room drawing in, one character's draw-in and a move, a sung clip |
| script | yes | lyrics per part + beat sheet; `provider_notes.bpm` is a string |
| character_design | yes | the series cast unchanged + any new props |
| rig_plan | – | the mocap rig (unchanged) |
| scene_plan | yes | timed to the real vocals; send the joined song with it |
| assets / edit / compose | – | song + build + render |
| publish | yes | title, description, thumbnail |

Schema errors seen before: extra fields in `selected_concept` are not allowed; `line_items` need `tool` and `operation`.

## YouTube package

Match `assets/style_examples/`.

- **Title:** `<Song> | Nursery Rhyme Sing-Along for Kids with Mom, Lily & Max (Ages 2-6)`
- **Description**, in this order:
  - a one-line hook;
  - "🎵 Sing with us" with 3–5 join-in actions (wave on your name, jump in the puddles…);
  - a line on the hand-drawn ink style and real motion capture;
  - length and age range;
  - chapters (`0:00 …`, one per verse/section);
  - a "Parents:" line on what the song practises (names, weather words, counting);
  - the channel line, "Doodle Family Sing-Along" (and, if wanted, a pointer to the sister channel Kids' Bedtime Picture Book Stories for bedtime stories with the same family);
  - about 7 hashtags: #NurseryRhymes #KidsSongs #SingAlong #ToddlerSongs #Preschool #DoodleFamilySingAlong + one for the song.
- **Thumbnail:**
  ```
  python .claude/skills/ink-songs/scripts/thumb.py projects/<id>/renders/final.mp4 <time> "TITLE IN CAPS" projects/<id>/renders/thumbnail.png
  ```
  Cream pill title with a pink outline (Segoe UI Black) and a pink **SING ALONG!** badge (`--badge` to change). Pick a frame with no lyric line and a readable action (a mid-jump under the rainbow). It crops the lyric band away.
- Save as `renders/youtube_description.txt` and `renders/thumbnail.png`.
- **Never upload.** The user uploads (as a private draft first).
