---
name: ink-songs
description: Make a kids' nursery-rhyme / sing-along music video in the hand-drawn Ink Theater stick-figure style, starring the series family (Mom, Lily, Max and Bunny) moving with real motion capture, with a sung song from ACE-Step, rendered with HyperFrames — like "Rain, Rain, Go Away" on the Doodle Family Sing-Along channel (@DoodleFamilySingAlong). Use this whenever the user asks for a kids' song, nursery rhyme, sing-along, toddler song, kids' music video, or "another one like Rain, Rain, Go Away" (e.g. Twinkle Twinkle, Row Your Boat, Wheels on the Bus), even if they don't mention ink, mocap or the characters. Also use it to make or convert an ink song into a mobile, vertical, portrait, 9:16, phone or Shorts/Reels/TikTok version (under 3 minutes, or under a minute), or when the user wants an ink episode to "fit Shorts", be "cut to under 3 minutes" or "redone for mobile". Not for narrated bedtime stories (those use the watercolor storytime kit).
---

# Ink Songs: kids' sing-along videos

You are making an episode of the **Kids' Ink Sing-Along** series: a nursery rhyme sung by a sweet vocal over ukulele and glockenspiel, while the family (Mom, Lily, Max and his Bunny) draw themselves in as black-ink stick figures on warm paper and act the song out with real motion-capture moves. Colour is held back as a reward (rain blue, then a full-colour sun and rainbow at the payoff). The reference episode is **Rain, Rain, Go Away** (`projects/rain-rain-go-away/`, 5:00, 1920×1080).

Everything that worked on that episode is packaged here, so a new song is mostly new lyrics, choreography and scenery. The style, cast and engine are settled: don't re-ask about them. Confirm only what is song-specific (which song, verse ideas, length, landscape or Shorts).

## What's in this skill

| Path | Use |
|---|---|
| `assets/kit/ink-family.js` | `window.InkFamily`: the cast, mocap pose engine, scenery, captions, camera. Read `references/build.md` for its API |
| `assets/template/index.html`, `film.js` | The Rain episode rebuilt on the kit (frame-identical to the release). Copy and edit its 4 sections |
| `assets/template-shorts/` | The Rain **Short** (1080×1920, 163 s): portrait film + example Shorts lyric sheet |
| `assets/style_examples/` | Rain thumbnail, YouTube description, contact sheet: the house style for the package; `*_shorts.*` for the Short |
| `scripts/new_episode.py` | Scaffold `projects/<id>/build/` (engine + kit + template + font) |
| `scripts/song_tools.py` | `check` takes for the right names; `words` for word timings (faster-whisper) |
| `scripts/speak.py` | Spoken lines in the family's Edge TTS voices (optional intro / call-outs) |
| `scripts/thumb.py` | Series thumbnail from a video frame |
| `scripts/thumb_shorts.py` | 1080×1920 Shorts thumbnail (title card + badge) from a frame |
| `scripts/pipeline_examples/` | The Rain checkpoint writers (proposal → publish) to copy and adapt |
| `references/cast.md` | Who the family are (looks, voices, prompts), ink designs, mocap moves and their quirks, choreography |
| `references/song.md` | ACE-Step prompt and settings, lyric format, take checking, timing, spoken lines |
| `references/build.md` | Kit API, the 4 sections of `film.js`, preview, render, QA |
| `references/pipeline.md` | The gated pipeline and the YouTube package |
| `references/shorts.md` | **YouTube Shorts**: convert an episode (or make one Shorts-first): replan, one fresh song take, portrait layout, slide/star transitions, package |
| `evals/` | Test prompts for the Shorts mode (from the Rain episode; under-one-minute Reels) |

The engine underneath is Ink Theater (`ink-theater/ink-theater.js`, `ink-puppet.js`, `mocap/clips.js`); `ink-theater/README.md` documents it if you need to go below the kit.

## Workflow

This runs on the OpenMontage `character-animation` pipeline, and **the user reviews every gate**: present the artifact, wait for an explicit approval, and only then write the checkpoint with `human_approved=True` (write `awaiting_human` before that). Details and the checkpoint scripts are in `references/pipeline.md`.

1. **Setup:** `init_project('<id>', …, pipeline_type='character-animation')`, open Backlot.
2. **Research** (≥5 real, searched sources) → **Proposal** (gate): 3 concepts, recommend one, HyperFrames runtime, ACE-Step music ($0).
3. **Sample** (gate): 10–15 s of the cast drawing in plus a short sung clip.
4. **Script** (gate): lyrics in two ~150 s parts (or one take for Shorts) + a beat sheet: line → who → mocap move → scenery change. Read `references/song.md` and `references/cast.md` first.
5. **Character design** (gate): the series cast unchanged; list any new props. **Rig plan:** automatic.
6. **Song:** generate 3–4 seeds per part, keep the take that sings every name in the right verse (`song_tools.py check`), join, get word timings. Then **scene plan** (gate) timed to the real vocals; send the song with it.
7. **Build:** `python .claude/skills/ink-songs/scripts/new_episode.py <id> --title "…" --sub "a … sing-along"`, put the song at `build/assets/song.mp3`, then edit `build/film.js` (SCENERY, PLANS, LYRICS, CAMERA). See `references/build.md`.
8. **Check, then render:** lint, preview in the browser pane (`seek(t, false)`), screenshot ~15 moments; render in the background (~4.5 min for 5 min); contact sheet.
9. **Package:** title, description, thumbnail (`thumb.py`) in the house style of `assets/style_examples/`. **Never upload** — the user uploads.

## Things that will bite you

These each cost a debugging round on the first episode; the kit handles most, but know them:

- **Motion only from mocap clips.** Never hand-animate limbs: pick clips, frame ranges and holds, and slide the figure sideways with `plan.x` keyframes (clips play in place). New moves come from CMU via `ink-theater/mocap/add-motion.mjs`.
- **ACE-Step swaps and repeats the personalised names.** Always check every take before building on it; one in four seeds being right is normal.
- **Whisper on a repetitive song copies earlier verses.** `song_tools.py` uses 12 s windows without text conditioning for this reason; it also hallucinates "thanks for watching" over instrumentals.
- **Browser preview must seek with `tl.seek(t, false)`.** A plain `seek()` suppresses `onUpdate`, so the director never runs and the cast looks frozen. Renders are unaffected.
- **Keep everything a pure function of time.** Anything that moves and isn't a plain GSAP tween goes in a `film.onRender(t => …)` function; no `Math.random()`, `Date` or per-frame state.
- **Check overlaps on the contact sheet:** title vs. wall decor, rainbow vs. heads, lyric band vs. "The End".

## Shorts

For a mobile / vertical / YouTube Shorts version (usually of an existing episode, or a Reel/TikTok under a
minute), read `references/shorts.md`. In short: don't cut the landscape song down; replan the lyrics to fit,
generate one fresh ACE-Step take of about 165 s, time it from its word timings, lay it out in portrait
(`new_episode.py <id> --shorts`) with slide and star transitions in the gaps between verses, then package it
with `thumb_shorts.py`. One gate (the plan), then build through to the render and present it before packaging.

## Other variants

- **Crayon cast**: colour crayon drawings of the family with a prerendered mocap clip library, used on Twinkle, Twinkle, Little Star (Kids' Bedtime Picture Book Stories). That is the **animate-song** skill, not this ink kit; use it only if the user asks for the crayon look.
