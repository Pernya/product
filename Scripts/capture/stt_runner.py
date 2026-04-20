#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Transcribe Telegram voice attachments locally.")
    parser.add_argument("audio_path", help="Path to .ogg or other audio file")
    parser.add_argument("--model", default=os.getenv("WHISPER_MODEL", "small"))
    parser.add_argument("--device", default=os.getenv("WHISPER_DEVICE", "cpu"))
    args = parser.parse_args()

    audio_path = Path(args.audio_path).expanduser().resolve()
    if not audio_path.exists():
        print(f"Audio file does not exist: {audio_path}", file=sys.stderr)
        return 2

    try:
        from faster_whisper import WhisperModel
    except Exception as exc:  # pragma: no cover - dependency check
        print(
            "faster-whisper is not installed. Install dependencies from "
            "Scripts/capture/requirements-stt.txt before using voice capture.",
            file=sys.stderr,
        )
        print(str(exc), file=sys.stderr)
        return 3

    try:
        model = WhisperModel(args.model, device=args.device, compute_type="int8")
        segments, _ = model.transcribe(str(audio_path), beam_size=5, vad_filter=True)
        transcript = " ".join(segment.text.strip() for segment in segments).strip()
    except Exception as exc:  # pragma: no cover - runtime dependent
        print(
            "Voice transcription failed. Check ffmpeg availability, model cache and input file.",
            file=sys.stderr,
        )
        print(str(exc), file=sys.stderr)
        return 4

    if not transcript:
        print("Transcript is empty.", file=sys.stderr)
        return 5

    print(transcript)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
