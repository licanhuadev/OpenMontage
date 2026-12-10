"""Song checking + word timings for ACE-Step takes (faster-whisper medium.en, windowed).

  python projects/_series/kids-ink-songs/scripts/song_tools.py check  take1.flac take2.flac ...
      -> prints every "... wants to play"-style line (default key word: 'wants'; change with --key)
         so you can see which take sang every personalised name in the right order.
  python projects/_series/kids-ink-songs/scripts/song_tools.py words  out.json part1.flac part2.flac ...
      -> word timings per part (seconds within that part) -> out.json; also printed.

Why windowed: whole-file transcription of a repetitive song copies earlier verses
(it 'hears' the previous name again). 12 s windows every 8 s with
condition_on_previous_text=False avoid that. Whisper also hallucinates
"thanks for watching" over instrumentals and mishears "Rain" as "Ring": ignore.
"""
import argparse
import json
import sys

from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio


def words_of(model, path):
    a = decode_audio(path, sampling_rate=16000)
    words = {}
    for t0 in range(0, len(a) // 16000, 8):
        segs, _ = model.transcribe(a[t0 * 16000:(t0 + 12) * 16000], language="en", condition_on_previous_text=False, word_timestamps=True)
        for s in segs:
            for w in (s.words or []):
                t = round(t0 + w.start, 2)
                if not any(abs(t - k) < 0.4 for k in words):
                    words[t] = (w.word.strip(), round(t0 + w.end, 2))
    return [{"w": w, "s": s, "e": e} for s, (w, e) in sorted(words.items())]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["check", "words"])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--key", default="wants")
    ap.add_argument("--model", default="medium.en")
    a = ap.parse_args()
    m = WhisperModel(a.model, device="cpu", compute_type="int8")
    if a.mode == "check":
        for p in a.files:
            seq = words_of(m, p)
            print("==", p)
            for i, x in enumerate(seq):
                if x["w"].lower().strip(",.!?").startswith(a.key):
                    print(f"  {x['s']:6.1f}  ...{' '.join(y['w'] for y in seq[max(0, i - 4):i])} {x['w']}")
    else:
        out_path, parts = a.files[0], a.files[1:]
        out = {}
        for i, p in enumerate(parts, 1):
            out[f"part{i}"] = words_of(m, p)
            print(f"== part{i} ({p})")
            print(" ".join(f"{x['w']}@{x['s']:.1f}" for x in out[f"part{i}"]))
        json.dump(out, open(out_path, "w", encoding="utf-8"), indent=0)
        print("wrote", out_path)


if __name__ == "__main__":
    sys.exit(main())
