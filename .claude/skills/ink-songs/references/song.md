# The song

## Generation: ACE-Step on the local comfy-gateway

Use the comfy-gateway workflow `ace-step-music` (local, $0). Read its `describe_workflow` once for parameter names.

- **Style prompt (series sound):**
  `children's nursery rhyme song, gentle acoustic sing-along, sweet clear female vocal, ukulele, glockenspiel, soft hand percussion, light piano, warm, cheerful, playful, simple melody, studio-polished`
  For a happier second half add `hand claps, bright, bouncy`.
- **Settings:** bpm 100 (112 for Shorts), steps 8. A take renders in about 15 s, so seeds are cheap.
- **Length:** at most 240 s per take. For a 5-minute landscape video make **two parts of about 150 s** and butt-join them:
  `ffmpeg -i part1.flac -i part2.flac -filter_complex "[0][1]concat=n=2:v=0:a=1,alimiter=limit=0.95" song.mp3`
  For Shorts make one take of about 165 s instead (see `shorts.md`).
- **Timing guide at bpm 100:** about 20 s of intro before the first vocal, about 24 s per 4-line verse.

## Writing the lyrics

- Use section tags, one sung line per line:
  ```
  [Intro]
  [Verse 1]
  Rain, rain, go away
  Come again another day
  Little Lily wants to play
  Rain, rain, go away
  [Instrumental]
  [Verse 2]
  ...
  [Outro]
  ```
- Keep the traditional verse first, then **personalise**: one verse per family member ("Little Lily / Little Max / Mommy / Bunny wants to play"), then "All the family", then new verses that turn the story (rain stops, rainbow, sunshine, thank-you). That gives every character a moment to be the hero of.
- `[Instrumental]` between sections gives natural breaks for scene changes, draw-ins and spoken lines.
- A planned instrumental may come out sung (Rain's outro became a "Hooray" chant). If it fits, keep it and show it with `InkFamily.chant`.
- A very short `[Outro]` line is often dropped; let the instrumental tail carry "The End".

## Checking takes (do this every time)

ACE-Step often swaps or repeats names ("Mommy" sung in Max's verse). Generate 3–4 seeds per part and list the name lines of each:

```
python .claude/skills/ink-songs/scripts/song_tools.py check take_s31337.flac take_s4242.flac take_s7.flac
```

It prints every "… wants …" line with its time (change the key word with `--key`). Keep a take only if every name is right and in order. For Rain part 1 only seed 31337 of four was right; that's normal. Listen to the winner before building on it. `song_tools.py` needs `faster-whisper` (ask before installing).

## Word timings → LYRICS

```
python .claude/skills/ink-songs/scripts/song_tools.py words words.json part1.flac part2.flac
```

Build `LYRICS` in `film.js` as `[start, end, text]`, using whisper's word times only as anchors (it mishears sung words: "Rain" as "Ring"); the text is always your lyric sheet. Add the part-1 length (150 s) to every part-2 time. Show a line from its first word to the next line's first word.

For a finer edge (e.g. where exactly the voice comes back after an instrumental, where whisper often invents "thanks for watching"), crop 20–30 s around it with ffmpeg, transcribe just that clip with word timestamps and `condition_on_previous_text=False`, and add the crop start back. Don't separate vocals with Demucs; the word timings are enough.

## Spoken lines (optional): the family's own voices

The song is sung by the ACE-Step vocal, but short spoken lines in the family's series voices make an episode feel like part of the channel, e.g. Lily: "Oh no, it's raining again!" in the intro, Max: "Bunny wants to play too!" before Bunny's verse, Mom: "Bye-bye! See you next time!" at the end.

```
python .claude/skills/ink-songs/scripts/speak.py <project-id> lines.txt     # lines: "LILY: Oh no, it's raining again!"
```

It writes `build/assets/voice/NN_speaker.mp3` and `voice_lines.json` (durations). Put each line **in an instrumental gap** (never over the singing) as its own root-level `<audio … data-start=… data-duration=… data-track-index="11">` in `index.html`, and show it as a speech balloon or caption (`InkTheater.balloon`, or a `.cap` div). Reference recordings: `projects/_series/kids-bedtime-stories/voice_samples/`.

Ask the user whether they want spoken lines at the script gate; Rain had none (sung only).
