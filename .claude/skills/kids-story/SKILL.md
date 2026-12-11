---
name: kids-story
description: Make a narrated interactive bedtime-story video for the "Kids' Bedtime Picture Book Stories" YouTube channel — Mom reads a story to Lily (~6) and Max (~4) in a lamp-lit bedroom and stops for "Your turn!" questions the viewer's child answers — in soft watercolor picture-book style, ~12 minutes, built with local comfy-gateway pictures and clips, Edge TTS voices and Remotion, like "The Pirate Lost His Parrot", "The Little Red Hen", "Snow White" or "The Three Little Pigs". Use this whenever the user asks for a kids' story, bedtime story, fairy tale, storytime or read-aloud video, or names a story to make ("create kids story The Gingerbread Man", "another one like the pirate one", "make Goldilocks for the channel"), even if they don't mention Mom, Lily, Max, the channel or watercolor. Not for sung nursery rhymes or sing-alongs (those use ink-songs).
---

# Kids' bedtime story videos

You are making an episode of **Kids' Bedtime Picture Book Stories**. Mom reads a gentle story to Lily and Max in bed. Before each "Your turn!" pause she looks at the camera and asks the viewer's child a question (a color, a count, a feeling, a refrain, a safety rule). The episode ends with a sleepy goodnight and a "The End" card. It runs about 12 minutes for ages 4–6. The reference episode is **The Pirate Lost His Parrot** (11:58), and `assets/example/story.py` is that whole episode.

The cast, voices, look, music style, overlays, mix and YouTube format are settled. Don't re-ask about them. Confirm only story-specific choices: which story, which version or twist, and any new characters' voices.

## How it fits together

You write **one file per episode, `projects/<id>/story.py`**. It holds the chapters, the picture prompts, the scene plan, the clips, the count badges, the thumbnail and the YouTube text. Everything else is generated from it by the scripts here, so to change the story you edit `story.py` and re-run them. Don't hand-edit their output. `load_story` checks the file every time and names the line that's wrong. Fix what it reports and don't work around it.

| Path | Use |
|---|---|
| `scripts/new_episode.py <id>` | Creates `projects/<id>/` with the bedroom pictures, `bed_wide.mp4` and a `story.py` copied from the example |
| `scripts/build_script.py <id>` | Writes `script.json` and `script.md` for the script gate |
| `scripts/build_scenes.py <id>` | Writes `scene_plan.json` and `scene_plan.md` for the scene-plan gate |
| `scripts/prompts.py <id>` | Writes `assets/images/prompts.json`: every gateway call (pictures, clips, music) with its parameters |
| `scripts/gen_voices.py <id>` | Writes the Edge TTS line files and `lines_manifest.json` (about 10 min; run it in the background) |
| `scripts/picks.py <id> copy` / `sheet` | Copies the chosen gateway pictures into the project / makes contact sheets of them |
| `scripts/build_manifest.py <id>` | Times everything to the real voices and writes `asset_manifest.json` for the assets gate |
| `scripts/build_edit.py <id>` | Mixes the audio and writes the Remotion props and `edit_decisions.json` |
| `scripts/check_render.py <id>` | Probes the render, measures loudness, finds black frames, and makes `render_frames.jpg` and `pauses.jpg` |
| `scripts/thumbs.py <id>` | Makes the thumbnail options and `renders/thumbnail.png` |
| `scripts/build_publish.py <id>` | Writes the captions SRT, `description.txt`, `render_report`, `final_review` and `publish_log` |
| `scripts/checkpoint.py <id> <stage> [--awaiting\|--approved]` | Writes the pipeline checkpoints |
| `references/story-file.md` | **Read before writing `story.py`.** The story shape, pause questions, word budget, picture-prompt rules, scene-plan rules |
| `references/pipeline.md` | **Read before the assets stage.** Each stage's commands, comfy-gateway mechanics, picture checking, render and fixes |
| `assets/bedroom/` | The series bedroom pictures (as JPGs; `new_episode` turns them into PNGs), `bed_wide.mp4`, `ref_family.jpg`, and their prompts |
| `assets/example/` | The pirate episode's `story.py`, `research_brief`, `proposal_packet` and `decision_log` to adapt |
| `assets/style_examples/` | Past thumbnails and YouTube descriptions, plus the pirate's render contact sheet: the house style |

Run every script from the repo root (`D:\videos\OpenMontage`) with `PYTHONIOENCODING=utf-8`. Each takes the project id first. Project ids are `<story>-storytime`.

## Workflow

This is the OpenMontage `animation` pipeline. **The user approves every gated stage**: proposal, script, scene plan, assets and publish. At each gate:
1. Write `checkpoint.py <id> <stage> --awaiting`.
2. Show the user the artifact.
3. End your turn.
4. Run `--approved` only after they say so in chat.

Research, edit and compose are ungated: run `checkpoint.py <id> <stage>`. The checkpoints have to run in pipeline order. `references/pipeline.md` has each step's commands.

1. **Research → proposal (gate).** Follow AGENT_GUIDE.md's research rules: at least 5 real, searched sources. Then:
   - Write `research_brief.json`, `proposal_packet.json` and `decision_log.json` by adapting the pirate ones in `assets/example/`.
   - Offer 3 concepts and recommend one.
   - Fix the runtime: Remotion, $0, all local.
   - For a classic tale, plan a gentle version. For an original story, plan a twist that turns worry into warmth.
2. **Script (gate).** Run `new_episode.py`. Rewrite `story.py`'s identity, voices and `CHAPTERS`, following `references/story-file.md`. Then run `build_script.py`. Show the user `script.md` with the word count, pause count and estimated minutes.
3. **Scene plan (gate).** Write `PICTURES`, `CLIPS`, `PLAN`, `MUSIC` and a first `COUNT_BADGES` guess. Run `build_scenes.py` and show the user `scene_plan.md`.
4. **Assets (gate).** Run `prompts.py`, start `gen_voices.py` in the background, and generate the pictures, music and clips through comfy-gateway. **Check every picture** (see below), then pick, copy, and run `build_manifest.py`. Show the user `picks.py sheet` contact sheets and frames from each clip, and list what you redid and why.
5. **Edit.** Run `build_edit.py`. Check the mix is about -16 LUFS.
6. **Compose.** Render the 1080p master in the background (~70 min; the command is in `references/pipeline.md`). Then:
   - Run `check_render.py` and look at both sheets.
   - Fix anything wrong by re-rendering only that stretch and splicing it in.
7. **Publish (gate).** Run `thumbs.py`, then `build_publish.py`, then write the compose checkpoint and the publish `--awaiting` checkpoint. Show the user the thumbnail options and `description.txt`. **Never upload.** The user uploads a private draft themselves, marked "Made for Kids", with the SRT added as captions.

## Checking pictures

The user looks closely and catches every slip, so check each candidate before you pick it:
- **Counts:** exactly the number of animals or objects the story says. Watch for one parrot that should be two, merged animals, or a doubled ship.
- **Anatomy:** count each character's eyes, ears and legs. A face in profile shows one eye, and the user reads that as a missing eye, so ask for faces turned toward the viewer. Also check for a missing beak, human fingers on wings or claws, extra tails, and an animal standing on two legs in boots.
- **Design details:** the hero's fixed features match every time (the Gingerbread Man's three buttons in a line, not two, and not on his hips).
- **Hidden things:** look inside stoves, windows, doorways and the background. A toy asleep in the fire, or a second grandfather in the doorway, is easy to miss at sheet size.
- **Text:** no garbled writing (on hulls, signs, hats) and no speech bubbles.
- **Story match:** the right state (asleep vs. awake), the prop the narration mentions, the right mood.

Contact sheets are too small for these checks. Look at each candidate at about 1150 px wide, and before the assets gate look again at every pick, six to a sheet.

**When a candidate is right except for one detail, edit it rather than redrawing it.** Run `flux2-klein-9b-edit` with the picture as image 1 and one change (references/pipeline.md, "Fixing a picture by editing"). On the Gingerbread Man, moving his buttons this way kept everything else exactly as it was. Redrawing the same picture took 3–4 rounds, because each redraw brought new slips (a doubled grandfather, two buttons again, four farmers).

Redraw only when the whole picture is wrong. Then rewrite the prompt and run it again at batch 4. The fixes that work:
- Say "only one X", or "only two grown-ups in the whole picture".
- Place each item ("one on the left, one in the middle…"), including buttons and eyes.
- Put a must-have detail in its own sentence near the end of the prompt. The same detail buried in a character description gets ignored.
- Name what the character is doing instead of what to avoid.
- Say "No bird in the picture" when the parrot shouldn't be there.

A missing prop is fine only if the narration over that picture doesn't mention it; check the lines in the timeline. Record each pick in `picks.txt` as you decide, and append redos so the later line wins.

## Things that will bite you

Each of these cost a round on earlier episodes:
- **comfy-gateway can't read your files.** Local paths are rejected unless they sit in an allowed input folder, and its own file URLs aren't served. Serve the pictures yourself with `python -m http.server 8765 --bind 127.0.0.1` and pass `http://127.0.0.1:8765/<key>.png`.
- **Gateway output files appear only after `get_job`.** A finished job has no file on disk until you call `get_job` on it, so call it before you copy or wait on files.
- **Count badges are positioned on the rendered frame, not the source picture.** The camera move crops and shifts the picture. The badges also must not touch the question pill at the top. After the render, grab a frame late in the counting pause and adjust `COUNT_BADGES`. Then re-render only that stretch (`--frames=a-b --muted`) and overlay it into the master with ffmpeg, copying the audio unchanged. Don't re-render the whole hour.
- **Wan clips morph late.** Hands, crowds and small animals melt after 2–3 s. Pick calm wide shots or a single character for clips, check frames at 0.5, 2.5 and 4.6 s, and use `CLIP_TRIM` in `story.py` to keep only the clean start.
- **Long renders hide progress.** With `--log=error` there's no progress bar, and the partial file can't be read until it's finished. Expect roughly 25 minutes for 12 minutes of video at `--concurrency=28 --gl=angle` (a 300-frame test ran ~3x faster than the old 70-minute renders without `--gl=angle`). Keep TEMP and TMP on D:, because C: is nearly full.
- **Voices run about 0.93× the word-count estimate.** A 12.9-minute script estimate became a 12-minute video. Aim the estimate at 12.5–13.5 minutes.
- **Open JSON as UTF-8.** Windows defaults to gbk; the scripts already handle it, but code you add must too.
