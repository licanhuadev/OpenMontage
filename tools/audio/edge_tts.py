"""Microsoft Edge read-aloud text-to-speech provider tool (via the edge-tts package)."""

from __future__ import annotations

import asyncio
import importlib.util
import json
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

from tools.base_tool import (
    BaseTool,
    Determinism,
    ExecutionMode,
    ResourceProfile,
    RetryPolicy,
    ToolResult,
    ToolRuntime,
    ToolStability,
    ToolStatus,
    ToolTier,
)

DEFAULT_VOICE = "en-US-AriaNeural"


class EdgeTTS(BaseTool):
    name = "edge_tts"
    version = "0.1.0"
    tier = ToolTier.VOICE
    capability = "tts"
    provider = "edge"
    stability = ToolStability.EXPERIMENTAL
    execution_mode = ExecutionMode.SYNC
    determinism = Determinism.DETERMINISTIC
    runtime = ToolRuntime.API

    dependencies = ["python:edge_tts"]
    install_instructions = (
        "Install the edge-tts package (no API key needed):\n"
        "  pip install edge-tts\n"
        "List voices with: edge-tts --list-voices"
    )
    agent_skills = ["text-to-speech"]

    capabilities = [
        "text_to_speech",
        "word_timestamps",
    ]
    supports = {
        "voice_cloning": False,
        "multilingual": True,
        "offline": False,
        "native_audio": True,
        "word_timestamps": True,
    }
    best_for = [
        "free neural narration without an API key",
        "multi-character dialogue using different stock neural voices",
        "drafts and long-form narration on a zero budget",
    ]
    not_good_for = [
        "voice clone matching",
        "fine emotional direction (no SSML styles through this endpoint)",
        "offline or privacy-sensitive text (text is sent to Microsoft's online service)",
    ]

    input_schema = {
        "type": "object",
        "required": ["text"],
        "properties": {
            "text": {"type": "string"},
            "voice": {
                "type": "string",
                "default": DEFAULT_VOICE,
                "description": "Edge neural voice short name, e.g. en-US-AriaNeural, en-US-AnaNeural",
            },
            "rate": {
                "type": "string",
                "default": "+0%",
                "description": "Speaking rate change, e.g. -10% for slower",
            },
            "pitch": {
                "type": "string",
                "default": "+0Hz",
                "description": "Pitch change, e.g. +20Hz for a younger-sounding voice",
            },
            "volume": {"type": "string", "default": "+0%"},
            "output_path": {
                "type": "string",
                "description": ".mp3 is written directly; .wav is converted with ffmpeg",
            },
            "word_timings_path": {
                "type": "string",
                "description": "Optional JSON path for word-level timings (seconds)",
            },
        },
    }

    resource_profile = ResourceProfile(
        cpu_cores=1, ram_mb=256, vram_mb=0, disk_mb=50, network_required=True
    )
    retry_policy = RetryPolicy(max_retries=2, retryable_errors=["timeout", "connection"])
    idempotency_key_fields = ["text", "voice", "rate", "pitch", "volume"]
    side_effects = ["writes audio file to output_path", "sends text to Microsoft's Edge TTS service"]
    user_visible_verification = ["Listen to generated audio for voice fit and pacing"]

    def get_status(self) -> ToolStatus:
        if importlib.util.find_spec("edge_tts") is not None:
            return ToolStatus.AVAILABLE
        return ToolStatus.UNAVAILABLE

    def estimate_cost(self, inputs: dict[str, Any]) -> float:
        return 0.0

    def execute(self, inputs: dict[str, Any]) -> ToolResult:
        if self.get_status() != ToolStatus.AVAILABLE:
            return ToolResult(success=False, error="edge-tts not available. " + self.install_instructions)

        start = time.time()
        try:
            result = asyncio.run(self._generate(inputs))
        except Exception as exc:
            return ToolResult(success=False, error=f"Edge TTS generation failed: {exc}")

        result.duration_seconds = round(time.time() - start, 2)
        return result

    async def _generate(self, inputs: dict[str, Any]) -> ToolResult:
        import edge_tts

        voice = inputs.get("voice", DEFAULT_VOICE)
        output_path = Path(inputs.get("output_path", "tts_output.mp3"))
        output_path.parent.mkdir(parents=True, exist_ok=True)
        want_wav = output_path.suffix.lower() == ".wav"
        mp3_path = output_path.with_suffix(".mp3") if want_wav else output_path

        communicate = edge_tts.Communicate(
            inputs["text"],
            voice,
            rate=inputs.get("rate", "+0%"),
            pitch=inputs.get("pitch", "+0Hz"),
            volume=inputs.get("volume", "+0%"),
            boundary="WordBoundary",
        )

        words: list[dict[str, Any]] = []
        try:
            await self._stream_to(communicate, mp3_path, words)
        except Exception:
            mp3_path.unlink(missing_ok=True)  # don't leave an empty/partial file behind
            raise

        if not mp3_path.exists() or mp3_path.stat().st_size == 0:
            mp3_path.unlink(missing_ok=True)
            return ToolResult(success=False, error=f"Edge TTS returned no audio for voice {voice}")

        return self._finish(inputs, voice, output_path, mp3_path, want_wav, words)

    @staticmethod
    async def _stream_to(communicate: Any, mp3_path: Path, words: list[dict[str, Any]]) -> None:
        with open(mp3_path, "wb") as fh:
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    fh.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    # offsets/durations are in 100-nanosecond ticks
                    words.append({
                        "word": chunk["text"],
                        "start": round(chunk["offset"] / 1e7, 3),
                        "end": round((chunk["offset"] + chunk["duration"]) / 1e7, 3),
                    })

    def _finish(
        self,
        inputs: dict[str, Any],
        voice: str,
        output_path: Path,
        mp3_path: Path,
        want_wav: bool,
        words: list[dict[str, Any]],
    ) -> ToolResult:
        if want_wav:
            if not shutil.which("ffmpeg"):
                return ToolResult(success=False, error="ffmpeg is required to write .wav output")
            proc = subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(mp3_path), str(output_path)],
                capture_output=True, text=True, timeout=120,
            )
            if proc.returncode != 0:
                return ToolResult(success=False, error=f"ffmpeg conversion failed: {proc.stderr}")
            mp3_path.unlink(missing_ok=True)

        artifacts = [str(output_path)]
        timings_path = inputs.get("word_timings_path")
        if timings_path:
            Path(timings_path).parent.mkdir(parents=True, exist_ok=True)
            Path(timings_path).write_text(json.dumps(words, indent=1), encoding="utf-8")
            artifacts.append(str(timings_path))

        return ToolResult(
            success=True,
            data={
                "provider": self.provider,
                "voice": voice,
                "text_length": len(inputs["text"]),
                "output": str(output_path),
                "format": output_path.suffix.lstrip("."),
                "word_count": len(words),
                "word_timings": timings_path,
            },
            artifacts=artifacts,
            model=voice,
        )
