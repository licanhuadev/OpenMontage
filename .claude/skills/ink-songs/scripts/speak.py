"""Spoken lines in the family's series voices (Edge TTS), for intros, call-outs and sign-offs.

    python .claude/skills/ink-songs/scripts/speak.py <project-id> lines.txt

lines.txt holds one line per row, `SPEAKER: text`, with SPEAKER one of MOM, LILY, MAX, e.g.
    LILY: Hi! It's raining again!
    MAX: Can we sing the rain away?
    MOM: Let's sing it together!

Writes projects/<id>/build/assets/voice/NN_speaker.mp3 plus voice_lines.json with each
file's duration. Place each one in index.html as its own root-level audio element on a
free track, during an instrumental gap of the song, e.g.:
    <audio id="el-v00" src="assets/voice/00_lily.mp3" data-start="4.0" data-duration="1.9" data-track-index="11"></audio>
These are the same voices as the bedtime stories; listen to the
projects/_series/kids-bedtime-stories/voice_samples/*.mp3 files for reference.
"""
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
VOICE = {  # identical to the Kids' Bedtime Picture Book Stories series
    "MOM": ("en-US-AvaNeural", "-8%", "+0Hz"),
    "LILY": ("en-US-AnaNeural", "+0%", "+0Hz"),
    "MAX": ("en-GB-MaisieNeural", "-5%", "-30Hz"),
}


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    pid, lines_file = sys.argv[1], Path(sys.argv[2])
    sys.path.insert(0, str(REPO))
    from tools.tool_registry import registry
    registry.discover()
    tts = registry._tools["tts_selector"]
    out = REPO / "projects" / pid / "build" / "assets" / "voice"
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    rows = [r for r in lines_file.read_text(encoding="utf-8").splitlines() if r.strip()]
    for i, row in enumerate(rows):
        speaker, text = (s.strip() for s in row.split(":", 1))
        speaker = speaker.upper()
        if speaker not in VOICE:
            sys.exit(f"line {i + 1}: unknown speaker {speaker!r} (use MOM, LILY or MAX)")
        voice, rate, pitch = VOICE[speaker]
        f = out / f"{i:02d}_{speaker.lower()}.mp3"
        for _ in range(3):
            res = tts.execute({"text": text, "preferred_provider": "edge", "voice": voice, "rate": rate, "pitch": pitch, "output_path": str(f)})
            if res.success:
                break
        if not res.success:
            sys.exit(f"TTS failed on line {i + 1}: {res.error}")
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                   capture_output=True, text=True).stdout)
        manifest.append({"file": f"assets/voice/{f.name}", "speaker": speaker, "text": text, "seconds": round(dur, 2)})
        print(f"{f.name:16s} {dur:5.2f}s  {text}")
    (out / "voice_lines.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote", out / "voice_lines.json")


if __name__ == "__main__":
    main()
