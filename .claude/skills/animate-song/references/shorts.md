# Crayon-cast YouTube Shorts (1080x1920, under 3:00)

Reference: the **Twinkle, Twinkle, Little Star Short** (168 s, approved 2026-12-10), made from the 5-minute
episode. Project `projects/twinkle-twinkle-little-star-shorts/` (gitignored); its builder is bundled as
`assets/template-shorts/build_film.py`, with `sections.example.json` and `lyrics_shorts.example.txt`.
Look at `assets/style_examples/*_shorts.*` for the result.

The rules come from the ink-song-shorts skill (`.claude/skills/ink-song-shorts/SKILL.md`); read its sections on
"regenerate the song, don't cut it", replanning and the package. This file covers what is different for the
crayon cast.

## Workflow

1. **Plan (gate).** Lyric sheet + section -> scene -> transition table + target length (~165 s; never 3:00 or
   more). One 4-line verse per family member with their name, a family verse, a payoff/goodnight verse. Show it
   and wait for a yes.
2. **Scaffold.** `init_project('<src>-shorts', ...)`, then
   `python .claude/skills/animate-song/scripts/new_episode.py <src>-shorts --shorts --title "…" --sub "…"`.
3. **Song.** comfy-gateway `ace-step-music`, 4 seeds in parallel, same lyrics, duration 168, bpm ~10% over the
   desktop song (Twinkle 84 -> 92), the desktop style prompt (a lullaby stays calm: add "light hand percussion",
   not "bouncy"). Then:
   - word timings: `PYTHONIOENCODING=utf-8 python .claude/skills/ink-songs/scripts/song_tools.py words <takes>/words_all.json <takes>/s*.flac`
     (without the env var it crashes on Windows printing a 🎶);
   - section edges from those word timings (first word to last word + ~0.5 s); where whisper invents words over an
     instrumental, re-transcribe a cropped 20-30 s clip and add the crop start back. Don't use Demucs: the take is
     one whole song with no joins.
   Pick the take that sings every name in its own verse **and** leaves a gap of 3-5 s between verses (the slides
   need it). Twinkle: seed 31337, verses at 10/36/62/88/114/140 s, singing ends 161 s.
4. **sections.json** (`assets/music/`): `dur`, verse edges `v1..v6` ([sung start, end] from the word timings),
   `names` (word time of each name), scene cues (`in_lily`, `out`, `spin`, `reach`, `home`, `end`) and
   transitions `tr1..tr4` in the middle of the gaps. Copy the chosen take's words to `assets/music/words.json`
   (`{"part1": [...]}`) and trim the song:
   `ffmpeg -i s<seed>.flac -af "atrim=0:<dur>,afade=t=out:st=<dur-4>:d=4,alimiter=limit=0.95" -b:a 192k song.mp3`.
5. **Portrait backgrounds.** `flux2-klein-txt2img` at **1088x1920**, 2 each, pick. Same crayon prompt as
   `references/cast.md` but "tall portrait view", with the set piece in the upper half and "the bottom third is a
   wide empty floor/lawn". The ending is a painted still of the family asleep (prompt the looks from cast.md).
6. **Build.** Edit `blocks()` (character, scene, t0, t1, scale k, cx, feet y, moves) and the scene markup/JS,
   then `python scripts/build_film.py`, `npx hyperframes lint film` (only warning: file too large).
7. **Check.** `npx hyperframes snapshot film -o review/snap --at <~20 times> --no-end`: each name, each
   transition midpoint, the star wipes, The End. Then render (`--quality delivery`, ~5 min), ffprobe
   1080x1920 / <180 s / audio.
8. **Package.** Thumbnail with `python .claude/skills/ink-song-shorts/scripts/thumb_shorts.py renders/final.mp4 <t> "LINE 1|LINE 2" renders/thumbnail.png --badge "BEDTIME SING-ALONG" --top 680`
   (`--top` puts the title card in the sky so it doesn't cover the cast; pick `t` in an instrumental gap with the
   whole family visible). Title ≤ 100 chars ending `#Shorts`, description like
   `style_examples/youtube_description_twinkle_shorts.txt`, credited to **Kids' Bedtime Picture Book Stories**.
   CRF 19 upload copy. Never upload.

## Portrait layout (what the template does)

- No camera: each scene is a full-frame background; characters are placed per block with a **scale k**
  (one character 0.9-1.0, three or four in a row 0.74-0.82, the whole family in the garden 0.64-0.66).
- Feet at **y 1445** on the floor; lyrics 70 px at **y 1462**, just under the feet; all text above y 1600
  (the Shorts UI covers the bottom).
- Title + sub on the wall at y 975-1130 for the first ~5 s; fade them before the characters colour in.

## Transitions

Every element of a scene carries the class `sc-<scene>` (background, glows, sparkles, every `<video>` piece).
Videos must stay direct children of `#root`, so there is no scene container:

- **Slide** (`slideTo(from, to, t)`): `x: "-=1080"` on the old scene's elements, `fromTo x 1080 -> 0` on the
  new. Not `marginLeft` (lint error: non-transform motion). Show the new scene's characters at `t + 0.01`,
  not before, or they flash in the old scene.
- **Star wipe** (`starTo(from, to, t)`): an SVG overlay (navy rect with a star-shaped hole, gold outline) scales
  30 -> 0.003 to close on the old scene and back to 30 to open on the new; the whole old scene is hidden at `t`.
- Character travel (walk in, tiptoe out through the door, walk home) is also `x`, so it composes with the
  slides as long as nothing tweens a character absolutely *during* a slide. Keep each travel slide to ~3 s
  (the forward half of the walk round trip) and start a walk-in ~6.5 s before the name it must wave on.
