"""Where is the singing? Split a song take into vocals / music with Demucs and print a
per-second activity map, so sections, breaks and the instrumental tail can be read at a glance.

    python vocal_map.py <take.flac|mp3> [--out <dir>] [--venv <path>]

Output (one character per second, 60 per row):
    vocals
       0 .........########.####+###.....########.###+####.....#######
    no_vocals
       0 ############################################################
    '#' loud (> -25 dB)   '+' quiet (> -35 dB)   '.' silent

Demucs runs from its own uv-managed venv (default ~/.cache/ink-song-shorts/demucs-venv),
created on first use, so nothing is installed into the system Python. `uv run --with demucs`
fails on Windows with a trampoline error, which is why a real venv is used.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

import numpy as np


def ensure_venv(venv: Path) -> Path:
    py = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not py.exists():
        print(f"creating Demucs venv at {venv} (first run downloads torch + model, a few hundred MB)", file=sys.stderr)
        subprocess.run(["uv", "venv", "--python", "3.11", str(venv)], check=True)
        env = dict(os.environ, VIRTUAL_ENV=str(venv))
        subprocess.run(["uv", "pip", "install", "demucs", "torch<2.6", "torchaudio<2.6", "soundfile"], check=True, env=env)
    return py


def level_map(wav: Path) -> str:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    n = 16000
    db = [20 * np.log10(np.sqrt(np.mean(a[i * n:(i + 1) * n] ** 2)) + 1e-9) for i in range(len(a) // n)]
    return "".join("#" if x > -25 else ("+" if x > -35 else ".") for x in db)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("take")
    ap.add_argument("--out", default=None, help="stems folder (default: <take dir>/stems)")
    ap.add_argument("--venv", default=str(Path.home() / ".cache/ink-song-shorts/demucs-venv"))
    a = ap.parse_args()
    take = Path(a.take).resolve()
    out = Path(a.out) if a.out else take.parent / "stems"
    stem_dir = out / "htdemucs" / take.stem
    if not (stem_dir / "vocals.wav").exists():
        py = ensure_venv(Path(a.venv))
        subprocess.run([str(py), "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-o", str(out), str(take)], check=True)
    for name in ("vocals", "no_vocals"):
        s = level_map(stem_dir / f"{name}.wav")
        print(name)
        for i in range(0, len(s), 60):
            print(f"{i:4d} {s[i:i + 60]}")
    print(f"stems: {stem_dir}")


if __name__ == "__main__":
    main()
