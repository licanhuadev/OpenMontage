---
name: ink-song-shorts
description: Companion to the ink-songs skill. Turn an existing Kids' Ink Sing-Along episode (ink stick-figure Mom/Lily/Max nursery-rhyme film, desktop 16:9) into a vertical YouTube Short under 3 minutes. Reads the existing project, reuses its characters, lyrics, scenery and choreography, replans to the Shorts limit, regenerates one continuous ACE-Step song, re-choreographs a 1080x1920 HyperFrames film with slide/star transitions, then makes the Shorts thumbnail, title and description. Use this whenever the user asks for a mobile, vertical, portrait, 9:16, phone or Shorts/Reels/TikTok version of an ink song or nursery-rhyme video, or wants to "make it fit Shorts", "cut it to under 3 minutes", or "redo it for mobile", even if they don't say "skill" or name the series.
---

# Ink Song → YouTube Short

Re-make a finished ink sing-along (desktop, ~5 min, 1920×1080) as a **vertical YouTube Short**: 1080×1920, **≤ 180 s** (YouTube's Shorts maximum), one natural continuous song, same family and look.

This skill builds on the **ink-songs** skill (`.claude/skills/ink-songs/`), which owns the series kit, scaffold, song tools and the portrait template. Read its `SKILL.md` and `references/shorts.md` first. This skill adds the workflow for converting an *existing* episode, plus a helper, `scripts/thumb_shorts.py`.

The reference result is the Rain, Rain, Go Away Short (163 s), made from `projects/rain-rain-go-away/`. `projects/` is gitignored, so that project may exist in only one checkout, or none. Its film is bundled as `.claude/skills/ink-songs/assets/template-shorts/film.js`. Read it before writing a new film; it is the shape every new Short should take.

If a Short of the requested episode already exists, say so before planning. If the user still wants a new one, build it under a new id (e.g. `<src>-shorts-v2`) so nothing is overwritten.

## The one decision that matters: regenerate the song, don't cut it

The obvious approach is to cut the 5-minute song down and remap the film. It was tried and rejected three times:
- **Butt-joined cuts:** heard as "sudden voice transitions".
- **Music faded to silence at the joins:** "weird".
- **Gaps filled with a separated instrumental stem:** still stitched; replaced.

What the user accepted is **one fresh ACE-Step take written for the Short**:
- The lyrics are tightened to fit, with `[Instrumental]` breaks where the scenes change.
- The film is choreographed directly on that take's timeline, with no remapping.

A take costs about 15 s on the local comfy-gateway, so regenerating is cheaper than any amount of audio surgery.

The tradeoff to mention once: it's a new performance, so the melody and voice differ slightly from the desktop video.

## Workflow

The series runs gated (`ink-songs/references/pipeline.md`): show the plan and get a yes before generating. After that, go through without stopping unless something breaks. Never upload anything.

### 1. Read the existing project

You need:
- `projects/<src>/build/film.js` — the **LYRICS** list (every verse, with names), **PLANS** (each character's hero move on their name, draw-in order, props such as Lily's bench and Bunny), **SCENERY** (sets, rain/sun/rainbow beats) and any chant (`K.chant`, e.g. "Hooray!").
- `projects/<src>/checkpoint_script.json` / `checkpoint_proposal.json` — the song's style prompt and bpm, the lyric provenance (traditional vs original lines), and the title/sub.
- `.claude/skills/ink-songs/references/cast.md`, `song.md` and `build.md` — the cast, mocap facts, song settings and the kit API (`assets/kit/ink-family.js`).
- `projects/<src>/renders/youtube_description.txt` if it exists. Reuse its voice and hashtags.

The desktop project may live in the main checkout (e.g. `D:/videos/OpenMontage/projects/`) rather than the current worktree. Look there if `projects/<src>` is missing.

### 2. Replan to fit the Shorts limit (gate)

Target **160–170 s** of video. That leaves headroom under 180 s, and ACE-Step adds a tail.

If the user names a different limit, use theirs and scale the cut. For example, "under a minute" or a TikTok/Reels target means about 2 verses + the payoff chorus.

When a minute is too short for a verse per character:
- give each name its own line, with the character's hero move, inside one shared verse;
- keep every family member named;
- tell the user about this tradeoff.

**Other platforms.** The film is identical; the packaging changes.

| | Instagram Reels | TikTok |
|---|---|---|
| Title | none: the first caption line acts as the title | |
| Hashtags | about 5 | |
| Cover | keep the title and badge inside the centre 4:5 area (the profile grid crops it) | |
| UI to avoid | bottom ~420 px and right ~140 px | similar to Reels |
| "Made for kids" setting | none | |

YouTube Shorts keep the title + description below.

A 4-line verse is about 20 s at 112 bpm. The intro is about 9 s, and each `[Instrumental]` break is about 5 s.

What to keep:
- **One verse per character**, each with that character's name. This is the heart of the series; kids wait for their name.
- **One "All the family" verse.**
- **The payoff:** whatever turns the story (rain stops, rainbow, "Look!").
- **One celebratory chorus.**

What to drop:
- repeated choruses;
- secondary verses (Bunny, "dance inside", the closing reprise);
- long instrumental sections.

Rain went from 10 sung blocks to 7.

Other settings:
- **Tempo:** bpm about 10% faster than the desktop song (100 → 112) for a bouncier feel. Add `hand claps, bouncy` to the series style prompt.
- **Breaks:** ACE-Step leaves about 5 s of music between 4-line verses even without a tag. That's enough room for a slide (Rain's Lily → Max → Mommy slides used these untagged gaps). Add an `[Instrumental]` line where you want a longer breath: before the big change (the star into a new set) and around the payoff. Either way, every transition goes in a gap, and the word timings show where the gaps really are. A take can also sing verses back to back: the Twinkle Short's seed 7 left under 1 s between its first three verses, so its slides had to be shortened (`HALF` 0.6) to fit. If slides between character verses matter, put an `[Instrumental]` line between those verses too.
- **Outro:** a short `[Outro]` line is often dropped by ACE-Step, which leaves an instrumental tail. That's fine: the tail carries the celebration and The End. Don't put an important lyric there.

Use `templates/lyrics.example.txt` as the pattern.

Show the user:
- the lyric sheet;
- the section → scene → transition table;
- the target length.

### 3. Scaffold

```bash
python -c "from lib.checkpoint import init_project; init_project('<src>-shorts', title='<Song> (Shorts)', pipeline_type='character-animation')"
python .claude/skills/ink-songs/scripts/new_episode.py <src>-shorts --shorts --title "<Song>" --sub "<same sub as desktop>"
```

`--shorts` copies the 1080x1920 Shorts template (`assets/template-shorts/`). Set every `data-duration` in index.html to the trimmed song length once you know it.

The portrait page differs from the series template:
- 1080×1920;
- `#scene` has its own paper background over a sun-yellow `#root` (that's what the transitions reveal);
- the lyric band is at y 1390, 82 px.

### 4. Generate and pick the song

Run the comfy-gateway `ace-step-music` workflow with **4 seeds in parallel** (e.g. 31337, 4242, 2025, 7), the same lyrics, duration about 165 and the new bpm. Copy the outputs into `assets/music/shorts_takes/s<seed>.flac`.

ACE-Step often drops or swaps names: in Rain, 3 of the 4 takes lost Max or put Mommy in his verse. Get word timings for all four:

```bash
python .claude/skills/ink-songs/scripts/song_tools.py words <takes>/words_all.json <takes>/s*.flac
```

This takes about 10 min on CPU, so run it in the background. Pick the take where every name lands in its own verse, in order. If none qualifies, run 4 more seeds before settling.

Then write down a section table from the chosen take's word timings:
- **Sung start** of a section is its first word.
- **Sung end** is its last word + about 0.5 s.
- **Breaks** are the gaps between sections.
- **The music end** is the take's length; ACE-Step leaves an instrumental tail after the last line.

**Don't use Demucs or vocal separation.** The user ruled it out: the song is one whole regenerated take with no joins, so the word timings are enough.

Whisper mishears sung words and invents phrases over instrumentals ("thanks for watching", "subscribe"), often right where a section starts. Where a section edge is unclear, re-transcribe just that stretch: crop 20–30 s with ffmpeg (`-ss <start> -t 25`), transcribe it with word timestamps and `condition_on_previous_text=False`, and add `<start>` back to the times. On the Twinkle Short this pinned the bridge's "Look!" (92.5 s), which the full pass had hidden under "thanks for watching".

Trim and fade the take to the film length:

```bash
ffmpeg -i s<seed>.flac -af "atrim=0:<DUR>,afade=t=out:st=<DUR-4>:d=4,alimiter=limit=0.95" -b:a 192k build/assets/song.mp3
```

### 5. Choreograph `film.js` on the new timeline

Edit the template's sections in place: SCENERY, PLANS, LYRICS, CAMERA and TRANSITIONS. Carry the characters, props and hero moves over from the desktop `film.js`; only the times change.

**Timing**
- Each character draws in during the break *before* their verse, and is on screen before their name is sung.
- The hero move lands on the name (a wave on "Little Lily", a glide on "Mommy"). Story beats land on their words: lightning on the family verse, rain stopping on "raindrops stop", the rainbow on "Look!".
- Lyric lines `[start, end, text]` come from the section table plus word anchors.
- The chant ("Hooray!") goes in the instrumental tail. "The End" goes at about 12 s before the end.

**Transitions** (the user asked for slide or star, never fades). Put each one in the middle of an instrumental break (±0.8 s around the cut time):
- **Slides** go between verses in the same room. The scene slides off to the left over yellow and the next slides in from the right.
- **A star wipe** goes at the big change (into the garden/outdoors) and optionally into the final section.
- Camera keys and character x-positions may jump **only** at a transition time; use the `J = 0.001` step pattern in the template. Everywhere else, move them smoothly.

**Portrait camera**

The camera transform is `translate(540,960) scale(s) translate(-cx,-cy)`, with the ground at screen y ≈ 1300. Visible width is 1080/s:

| Shot | s | Example (Rain) |
|---|---|---|
| One or two characters in the room | 1.0 | cx 700 (window + Lily), 1000 (Lily + Max), 1300 (Mom + door) |
| Whole family | 0.8 | cx 1000, cy 475 |
| Window payoff + family | 0.72 | cx 945, cy 428 |
| Garden | 0.9 | cx 2880, cy 522 |

- Move set dressing that falls off the narrow frame. In Rain, the picture frame moved to x 1080, and the garden sun went high (cx 3250, cy −230) so it sits above the rainbow.
- Keep all text above y ≈ 1600, where the Shorts UI covers the screen.

### 6. Check, then render

```bash
npx hyperframes lint projects/<id>/build        # only expected warning: nested_structure_needs_subcomposition
npx hyperframes snapshot projects/<id>/build -o projects/<id>/review/snap --at <t1,t2,...> --no-end
```

Snapshot about 15–17 moments: each hero name, each story beat, one frame inside each transition, the chant and The End. Read the contact sheets and fix:
- clipped limbs at the frame edge (nudge cx or lower s);
- a character missing during their verse;
- text overlaps.

Render (about 2 min):

```bash
npx hyperframes render projects/<id>/build -o projects/<id>/renders/final.mp4 --quality delivery
```

Verify with ffprobe that the result is 1080×1920 and ≤ 180 s and has audio. Pull a frame strip across the transitions to confirm them.

### 7. Thumbnail, title, description

**Thumbnail**

```bash
python .claude/skills/ink-song-shorts/scripts/thumb_shorts.py renders/final.mp4 <t> "LINE 1|LINE 2" renders/thumbnail.png
```

- Pick `t` in the instrumental tail. It should have no lyric on screen, a readable action (a mid-jump under the rainbow), and ideally the chant word in the sky.
- Sample candidate frames first: `ffmpeg ... select=eq(n\,N)+... ,tile=8x1`.
- Look at the result to check the badge isn't cut off.

**Title** (≤ 100 characters; check with `len()`):
`<Song> 🌈 Sing-Along for Kids with Mom, Lily & Max | Nursery Rhyme #Shorts`

**Description**: follow `templates/youtube_description.example.txt`. It has:
- a hook naming the kids and the story turn;
- a "🎵 Sing with us" list;
- the ink style + real motion capture note, with "Under 3 minutes, for ages 2-6";
- the Parents line;
- "🎬 Watch the full 5-minute sing-along";
- the channel line;
- 7 hashtags starting with `#Shorts`.

No chapters: Shorts don't show them.

Add the upload notes:
- **Draft:** upload as a private draft.
- **Made for kids:** set "Yes, it's made for kids".
- **Thumbnail fallback:** if Studio won't accept a custom thumbnail for the Short, choose the same frame instead.
- **Related video:** link the desktop video as the Related video.

Save the title, description and notes to `renders/youtube_description.txt`.

## Report back

Tell the user:
- the length and resolution;
- which seed was picked and why (names correct);
- the section → scene → transition table;
- what was checked and what wasn't (e.g. not watched straight through with sound);
- the file paths.
