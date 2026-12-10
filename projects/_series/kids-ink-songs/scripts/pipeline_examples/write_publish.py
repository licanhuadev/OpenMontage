"""Publish stage: prepare the YouTube package (never upload; the user uploads)."""
import sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from lib.checkpoint import write_checkpoint  # noqa: E402

PD = Path(__file__).resolve().parents[2]
PID = "rain-rain-go-away"
REL = f"projects/{PID}"
desc = (PD / PID / "renders" / "youtube_description.txt").read_text(encoding="utf-8")
entry = {
    "platform": "youtube",
    "status": "exported",
    "visibility": "private",
    "export_path": f"{REL}/renders/final.mp4",
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "metadata_used": {
        "title": desc.splitlines()[0],
        "description_file": f"{REL}/renders/youtube_description.txt",
        "thumbnail": f"{REL}/renders/thumbnail.png",
        "poster_frame": "229.1 s: Lily mid-jump under the rainbow, Mom and Max with Bunny on puddles",
        "visual_treatment": "Hand-drawn Ink Theater vector animation; Ink Puppet stick figures driven by CMU motion capture; HyperFrames render; song generated locally with ACE-Step",
        "export_notes": "1920x1080, 30 fps, H.264 + AAC, 300 s, delivery quality (~102 MB). Not uploaded: user uploads as private draft.",
        "limitations": "On-screen lyric timing derived from faster-whisper word timings; 'sit' reads as perching on a tall bench.",
    },
}
approved = "--approved" in sys.argv
write_checkpoint(PD, PID, "publish", "completed" if approved else "awaiting_human", {"publish_log": {"version": "1.0", "entries": [entry]}},
                 pipeline_type="character-animation", human_approval_required=True, human_approved=approved)
print("ok", "approved" if approved else "awaiting_human")
