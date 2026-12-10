# Mobile / YouTube Shorts edition

A Short is 1080×1920 and at most 3:00. The reference is the Rain Shorts edition (163 s), bundled as `assets/template-shorts/` (scaffold with `new_episode.py <id> --shorts`).

Converting an existing episode? The **ink-song-shorts** skill (`.claude/skills/ink-song-shorts/`) walks through it end to end. It also has `scripts/vocal_map.py` (Demucs per-second singing map) and `scripts/thumb_shorts.py` (1080×1920 series thumbnail).

## Make a new song take; don't cut the landscape one

The user tried and rejected cutting the 5-minute song down: butt-joined cuts gave sudden voice jumps, fading to silence felt weird, and stem-filled gaps didn't work either. So:

- Write **tighter lyrics**: one verse per character, a family verse, a bridge, a chorus.
- Put `[Instrumental]` between sections; each gives a natural ~5 s break for a transition.
- Generate **one ACE-Step take of about 165 s** (fits the 240 s limit), bpm 112, series style prompt + `hand claps, bouncy`.
- Check names as usual (of 4 seeds only seed 7 had Lily → Max → Mommy in the right verses). A short `[Outro]` line may be dropped; let the instrumental tail carry the "Hooray" and The End.
- Map the vocals: Demucs `--two-stems=vocals` (it ran from a uv venv in the scratchpad; `uv run --with` failed), plus per-line timings from `song_tools.py words`. Choreograph directly on the take's timeline; no time remapping.

## Portrait layout

- Camera: `translate(540,960) scale(s) translate(-cx,-cy)`, ground at screen y≈1300.
- Scale: about 1.0 in the room, 0.8 for the whole family, 0.72 at the window, 0.9 in the garden. Put the garden sun high (cx 3250, cy -230) so it's in frame.
- Lyrics: 82 px at y≈1390. Keep all text above y≈1600: the Shorts UI covers the bottom.

## Transitions

The user asked for **slide or star** transitions, not fades, placed in the instrumental breaks:

- **Slide:** translateX on `#scene` over a sun-yellow `#root` background, like turning a page.
- **Star:** a star-shaped `clip-path` closes the picture and the next scene opens out of a star.
- The camera and the characters' x positions may jump only at a transition's hidden midpoint.

The template's TRANSITIONS section implements both; set `TRANS = [[t, "slide" | "star"], …]` to your breaks.
