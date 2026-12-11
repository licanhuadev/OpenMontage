---
name: animate-song
description: Make a kids' song / nursery-rhyme / lullaby music video in the CRAYON style — the family (Mom, Lily, Max and Bunny) as a child's crayon drawings that colour themselves in and move with real motion capture (Meta AnimatedDrawings rigs + a prerendered mocap clip library, so no character rendering per film), over crayon backgrounds, with a sung ACE-Step song, rendered with HyperFrames — like "Twinkle, Twinkle, Little Star" on Kids' Bedtime Picture Book Stories. Use this whenever the user asks for a crayon / animated-drawing / AnimatedDrawings / "like Twinkle Twinkle" kids' song or lullaby, wants to reuse the crayon characters or their clip library, or asks for another bedtime-channel sing-along with the crayon family, including a vertical / mobile / YouTube Shorts version of a crayon song (under 3 minutes), even if they don't say "skill". Not for the ink stick-figure songs (ink-songs skill, Doodle Family Sing-Along) or narrated bedtime stories (watercolor storytime kit).
---

# Animate Song: crayon-cast sing-alongs

You are making a sing-along where the family appear as a **child's crayon drawings brought to life**: each
character colours itself in from the feet up, then waves, hops, dances, marches and tiptoes with real CMU motion
capture, over hand-drawn crayon scenes, with the lyrics written along the floor. The reference episode is
**Twinkle, Twinkle, Little Star** (`projects/twinkle-twinkle-little-star/`, 5:00, 1920x1080; contact sheet and
package in `assets/style_examples/`).

The cast, their rigs and every move are **already rendered** as a clip library. A new song is new lyrics, new
backgrounds, a choreography plan and a composition — not new character renders. Don't re-ask about style, cast or
engine; confirm only the song, the verse ideas (which character gets which verse) and the length.

## What's in this skill

| Path | Use |
|---|---|
| `assets/cast/<mom,lily,max,bunny>/` | rig (`char_cfg.yaml`), cut-out (`texture.png`, `mask.png`), drawing, joint overlay |
| `assets/cast/<name>/library/` | **the prerendered clips** (idle_static, idle_breathe, and each move as a round trip: `wave` + `wave_rev`, jump, walk, run, twist, dance_spin, dance_glide, march, shuffle) + `library.json` lengths |
| `assets/template/plans.py`, `build_film.py` | the Twinkle film: character moves per block, and the HyperFrames builder (layout, scenes, FX, lyric alignment, clip scheduling) |
| `assets/template-shorts/` | the Twinkle **Short** (1080x1920, 168 s): portrait builder + example sections/lyrics |
| `assets/style_examples/` | Twinkle thumbnail, description, contact sheet, cast sheet; `*_shorts.*` for the Short |
| `scripts/new_episode.py` | scaffold `projects/<id>/` with the template files (`--shorts` for a Short) |
| `scripts/thumb.py` | crayon-style thumbnail from a film frame |
| `scripts/ad_tools.py`, `fix_masks.py`, `*.patch`, `cmu_una*.yaml` | AnimatedDrawings tooling: only to re-render a library or add a character |
| `scripts/pipeline_examples/` | the Twinkle checkpoint writers (proposal -> publish) |
| `references/cast.md` | who the family are, sizes, every move with its length and what it reads as, scene prompts |
| `references/build.md` | editing `plans.py` and `build_film.py`, lyrics, lint, render, contact-sheet QA |
| `references/pipeline.md` | gates and schema traps, the ACE-Step song recipe, the YouTube package |
| `references/shorts.md` | **YouTube Shorts**: replan, one fresh song take, portrait layout, slide/star transitions, package |
| `references/library.md` | re-rendering the library, adding a move or a character (Docker + rigging) |

Song tools are shared with the ink kit: `.claude/skills/ink-songs/scripts/song_tools.py` (`words` for timings).

## Workflow

Runs on the `character-animation` pipeline and **the user reviews every gate** (proposal, sample, script,
character design, scene plan, publish): present, wait for an explicit approval, then write the checkpoint as
approved. Read `references/pipeline.md` first.

1. **Setup:** `init_project` (series "Kids' Bedtime Picture Book Stories"), then
   `python .claude/skills/animate-song/scripts/new_episode.py <id> --title "…" --sub "a … sing-along"`.
2. **Research -> Proposal** (gate): 3 concepts, recommend one, HyperFrames, local generation ($0).
3. **Sample** (gate): one crayon background + the cast colouring in and doing a few library moves over the first
   sung lines (~15 s). Built with the same template; nothing to render but the film.
4. **Script** (gate): two ~150 s parts + beat sheet (verse -> who -> moves from `references/cast.md` -> scene).
   Give each family member a verse with their name; name the moves that only the library has.
5. **Character design** (gate): the crayon cast unchanged. **Rig plan:** automatic.
6. **Song + scenes:** 4 seeds for part 1, 2 for part 2, transcribe, keep the takes that sing every name in order,
   join; generate the backgrounds (2 each, pick). **Scene plan** (gate) timed to the real vocals; send the song
   and the backgrounds with it.
7. **Build:** put the song, lyrics and word timings in `assets/music/`, backgrounds in `assets/images/`; write
   `plans.py` from the scene plan; edit `build_film.py` (CONFIG, VIDS, scene JS); run it. See `references/build.md`.
8. **Check, render, review:** lint, render in the background (~7 min), contact sheet of ~20 frames; fix overlaps
   and early glows before showing the user. Present the film (gate before packaging).
9. **Package:** CRF 19 upload copy, thumbnail (`thumb.py`), description in the house style, then the assets / edit
   / compose / publish checkpoints. **Never upload**; the channel is Kids' Bedtime Picture Book Stories.

## Shorts

For a vertical / mobile / Shorts version (usually of an existing episode), read `references/shorts.md`: it
follows the ink-songs Shorts rules (one new ACE-Step take written for the Short, never cut the long song;
under 3:00; slide and star transitions in the gaps between verses) with the same cast and clip library.

## Things that will bite you

- **Don't re-render characters for a film.** If a move looks wrong, change the plan or the layout. Re-render a
  library only for a rig or render fix (`references/library.md`), one character at a time.
- **Every move is a round trip.** `<move>` eases out of the standing pose, `<move>_rev` plays it backwards home
  to the same pose and spot; the builders always schedule the pair, so the joins are seamless. Plan moves as
  separate beats (wave, then spin) and round durations to whole round trips (`references/cast.md`).
- **Clips play in place.** Walking in, running out, a parade across the lawn: slide the character's class with GSAP.
- **Tween the class, not a clip:** one character is 30-60 `<video>` pieces sharing `.v-<block>`.
- **ACE-Step drops verses and swaps names.** One good take in four is normal; transcribe every take.
- **No touching, sitting or lying down.** Use a painted still for hugs and sleeping (Twinkle's ending).
- **fromTo tweens that start later** need `immediateRender: false`, or their start values show from frame 0
  (Twinkle had a garden glow in the bedroom because of this).
