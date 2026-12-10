# Pipeline, song and package

## Gates

Pipeline `character-animation`; checkpoints via `lib/checkpoint.write_checkpoint` (schemas in
`schemas/artifacts/`). `init_project('<id>', ..., pipeline_type='character-animation', series="Kids' Bedtime Picture Book Stories")`.
The user reviews every gate: show the artifact (and files), ask, wait. Write `awaiting_human` first;
`human_approved=True` only after an explicit approval in chat, with their words in the approval note.

`scripts/pipeline_examples/` has the Twinkle writers for every stage; copy them into `projects/<id>/scripts/`,
change the content, keep the shapes. Schema traps they already handle: `characters[]` in character_design
allows no extra keys (references and generation recipes go in `metadata`); rig_plan `rig_type` must be one of
`svg_rig|canvas_procedural|lottie|hybrid` (use `hybrid`) and every joint needs a `pivot` (read from `char_cfg.yaml`);
publish needs assets, edit and compose checkpoints first.

| Stage | Gate | Content |
|---|---|---|
| research | – | >=5 real sources (web search) |
| proposal | yes | 3 concepts, recommend one; HyperFrames; ACE-Step + FLUX locally, $0 |
| sample | yes | ~15 s: one background, the cast colouring in and doing 2-3 library moves, the first sung lines. Build it with the same template (DURATION 15, one block per character) |
| script | yes | lyrics in two ~150 s parts + beat sheet: verse -> who -> move -> scene |
| character_design | yes | the crayon cast unchanged (+ any new character: `references/library.md`) |
| rig_plan | – | automatic |
| scene_plan | yes | timed to the real vocals; send the joined song and the backgrounds with it |
| assets / edit / compose | – | after the film is approved |
| publish | yes | final.mp4 + thumbnail + description |

## Song (ACE-Step on comfy-gateway, `ace-step-music`)

- Style (Twinkle): "children's lullaby, gentle bedtime sing-along, sweet clear soft female vocal, music box, celesta,
  glockenspiel, soft acoustic guitar, warm pad, slow, dreamy, calm, simple melody, studio-polished"; part 2 may add
  "light hand percussion". bpm 84, steps 8, duration 150 per part. Faster songs: raise bpm, swap the instruments.
- Lyrics with `[Intro]`, `[Verse N]`, `[Instrumental]`, `[Outro]` tags; save both parts to `assets/music/lyrics.json`
  as `{"p1": ..., "p2": ...}` (build_film aligns against these).
- Generate 4 seeds for part 1 and 2 for part 2, in parallel. ACE-Step skips verses and swaps names: transcribe each
  take (`python .claude/skills/ink-songs/scripts/song_tools.py words <out.json> <take.flac>`, ~3 min per take,
  run in background) and keep the take that sings every verse in order with each name in its verse.
- Join: `ffmpeg -i p1.flac -i p2.flac -filter_complex "[0:a]atrim=0:150,asetpts=N/SR/TB[a];[1:a]atrim=0:150,asetpts=N/SR/TB,afade=t=out:st=144:d=6[b];[a][b]concat=n=2:v=0:a=1" -c:a libmp3lame -q:a 2 song.mp3`
- Word timings of the kept takes become `p1_words.json` / `p2_words.json`; read the anchors (names, counts) from
  them to time the scene plan and `plans.py`.

## YouTube package

Match `assets/style_examples/` (Twinkle).
- **Title:** `<Song> | Bedtime Lullaby Sing-Along for Kids with Mom, Lily, Max & Bunny (Ages 2-6)` (say
  "Nursery Rhyme Sing-Along" for a non-lullaby).
- **Description:** a hook; "🎵 Sing with us" with 3-4 join-in actions; a line on the crayon drawings that colour
  themselves in and real motion capture; length and ages; chapters; a "Parents:" line; the channel line
  "Kids' Bedtime Picture Book Stories — songs and stories with Mom, Lily, Max and Bunny."; ~8 hashtags.
- **Thumbnail:** `python .claude/skills/animate-song/scripts/thumb.py renders/final.mp4 <t> "Twinkle, Twinkle," "Little Star" renders/thumbnail.png`
  then look at it: a long title can run off the right edge (`--x`).
- **Channel:** crayon-cast videos go on **Kids' Bedtime Picture Book Stories**, never Doodle Family Sing-Along
  (that channel is only the ink stick-figure songs).
- **Never upload.** The user uploads.
