#!/usr/bin/env python3
"""Generate a Colab notebook for manifest-first Kinescope STT retries."""
from __future__ import annotations

import json
from pathlib import Path


NOTEBOOK_PATH = Path(__file__).with_name("lecture_kinescope_retry_colab.ipynb")


def markdown_cell(text: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in text.strip().splitlines()],
    }


def code_cell(text: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in text.strip("\n").splitlines()],
    }


def build_notebook() -> dict:
    cells = [
        markdown_cell(
            """
            # Lecture Kinescope Retry STT

            Manifest-first Colab pipeline for the remaining HSE Kinescope lecture tail.

            Workflow:
            1. Локально запустите `lecture_colab_stt_sync.py export`.
            2. Загрузите в этот notebook `colab_stt_jobs_remaining.json` или любой `batch-XX.json`.
            3. Прогоните transcription на GPU.
            4. Скачайте `colab_stt_results.zip`.
            5. Локально выполните `lecture_colab_stt_sync.py import --results-manifest ...`.
            """
        ),
        code_cell(
            """
            !pip -q install faster-whisper requests beautifulsoup4 tqdm
            !apt-get -qq update
            !apt-get -qq install -y ffmpeg
            """
        ),
        code_cell(
            """
            from pathlib import Path
            import json
            import os
            import re
            import shutil
            import subprocess
            import time
            import zipfile

            import requests
            from tqdm.auto import tqdm

            try:
                from google.colab import files
            except Exception:
                files = None

            USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/136 Safari/537.36"
            OUTPUT_ROOT = Path("/content/lecture_colab_stt")
            DOWNLOADS_DIR = OUTPUT_ROOT / "downloads"
            RESULTS_DIR = OUTPUT_ROOT / "results"
            MANIFESTS_DIR = OUTPUT_ROOT / "manifests"

            WHISPER_MODEL = "large-v3"
            LANGUAGE = "ru"
            COMPUTE_TYPE = "float16"
            BATCH_SIZE = 16
            BEAM_SIZE = 1
            VAD_FILTER = True
            MAX_JOBS = 0
            KEEP_AUDIO = False

            OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
            DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
            RESULTS_DIR.mkdir(parents=True, exist_ok=True)
            MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)
            """
        ),
        code_cell(
            """
            KINESCOPE_PLAYER_OPTIONS_RE = re.compile(r"var\\s+playerOptions\\s*=\\s*(\\{.*?\\});", re.S)

            def clean_whitespace(value):
                return re.sub(r"\\s+", " ", str(value or "")).strip()

            def slugify(value, limit=120):
                text = clean_whitespace(value).lower().replace("ё", "е")
                text = re.sub(r"[^a-z0-9а-я_-]+", "-", text)
                text = re.sub(r"-{2,}", "-", text).strip("-")
                return (text or "lecture")[:limit]

            def fetch_html_text(url, timeout=30):
                try:
                    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
                    response.raise_for_status()
                    return response.text
                except Exception:
                    cp = subprocess.run(
                        ["curl", "-L", "--fail", "--silent", "--show-error", "-A", USER_AGENT, url],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    if cp.returncode:
                        raise RuntimeError(cp.stderr[-2000:] or f"curl failed for {url}")
                    return cp.stdout

            def parse_kinescope_player_options(html_text):
                match = KINESCOPE_PLAYER_OPTIONS_RE.search(html_text or "")
                if not match:
                    return {}
                payload = json.loads(match.group(1))
                playlist = payload.get("playlist")
                if isinstance(playlist, list) and playlist:
                    item = playlist[0]
                elif isinstance(playlist, dict):
                    item = playlist
                else:
                    return {}
                sources = item.get("sources") if isinstance(item.get("sources"), dict) else {}
                hls = sources.get("hls") if isinstance(sources.get("hls"), dict) else {}
                meta = item.get("meta") if isinstance(item.get("meta"), dict) else {}
                return {
                    "title": clean_whitespace(item.get("title") or payload.get("title") or meta.get("title")),
                    "duration_seconds": float(meta.get("duration") or 0.0),
                    "audio_only_url": clean_whitespace(hls.get("q0")),
                    "stream_url": clean_whitespace(hls.get("src")),
                }

            def pretty_clock(seconds):
                seconds = int(seconds or 0)
                h, rem = divmod(seconds, 3600)
                m, s = divmod(rem, 60)
                return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"

            def load_manifest():
                if files is None:
                    raise RuntimeError("This notebook expects Google Colab files.upload() support.")
                uploaded = files.upload()
                if not uploaded:
                    raise RuntimeError("No manifest uploaded.")
                manifest_path = next(iter(uploaded))
                payload = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
                jobs = payload.get("jobs", []) if isinstance(payload, dict) else payload
                if MAX_JOBS and MAX_JOBS > 0:
                    jobs = jobs[:MAX_JOBS]
                print(f"Loaded jobs: {len(jobs)}")
                return Path(manifest_path), jobs
            """
        ),
        code_cell(
            """
            from faster_whisper import WhisperModel

            try:
                from faster_whisper import BatchedInferencePipeline
            except Exception:
                BatchedInferencePipeline = None

            model = WhisperModel(WHISPER_MODEL, device="cuda", compute_type=COMPUTE_TYPE)
            batched_model = BatchedInferencePipeline(model=model) if BatchedInferencePipeline is not None else None

            def download_audio(job):
                source = clean_whitespace(job.get("source"))
                html = fetch_html_text(source)
                meta = parse_kinescope_player_options(html)
                audio_url = meta.get("audio_only_url") or meta.get("stream_url") or source
                stem = slugify(meta.get("title") or job.get("title") or job.get("job_id"))
                target = DOWNLOADS_DIR / f"{stem}.m4a"
                cmd = [
                    "ffmpeg",
                    "-hide_banner",
                    "-nostdin",
                    "-y",
                    "-reconnect",
                    "1",
                    "-reconnect_streamed",
                    "1",
                    "-reconnect_delay_max",
                    "10",
                    "-user_agent",
                    USER_AGENT,
                    "-i",
                    audio_url,
                    "-vn",
                    "-c:a",
                    "copy",
                    str(target),
                ]
                cp = subprocess.run(cmd, capture_output=True, text=True, check=False)
                if cp.returncode:
                    raise RuntimeError(cp.stderr[-4000:] or f"ffmpeg failed for {source}")
                return target, meta

            def transcribe_audio(audio_path):
                kwargs = {
                    "language": LANGUAGE,
                    "beam_size": BEAM_SIZE,
                    "vad_filter": VAD_FILTER,
                    "condition_on_previous_text": False,
                }
                if batched_model is not None:
                    segments, info = batched_model.transcribe(str(audio_path), batch_size=BATCH_SIZE, **kwargs)
                else:
                    segments, info = model.transcribe(str(audio_path), **kwargs)
                rows = []
                for segment in segments:
                    text = clean_whitespace(segment.text)
                    if text:
                        rows.append(f"[{pretty_clock(segment.start)}] {text}")
                return "\\n".join(rows).strip(), info
            """
        ),
        code_cell(
            """
            def process_job(job):
                started = time.time()
                title = clean_whitespace(job.get("title"))
                try:
                    audio_path, remote_meta = download_audio(job)
                    raw_text, info = transcribe_audio(audio_path)
                    transcript_path = RESULTS_DIR / f"{job['job_id']}.md"
                    transcript_path.write_text(raw_text, encoding="utf-8")
                    result = {
                        **job,
                        "status": "extracted" if raw_text else "failed",
                        "raw_text": raw_text,
                        "artifact_path": str(audio_path),
                        "artifact_name": audio_path.name,
                        "remote_title": clean_whitespace(remote_meta.get("title")) or clean_whitespace(job.get("remote_title")),
                        "duration_seconds": float(remote_meta.get("duration_seconds") or job.get("duration_seconds") or 0.0),
                        "transcription_backend": "faster-whisper",
                        "transcription_model": WHISPER_MODEL,
                        "transcription_language": getattr(info, "language", "") if info else "",
                        "elapsed_seconds": round(time.time() - started, 2),
                        "warnings": list(job.get("warnings", [])),
                    }
                    if not KEEP_AUDIO:
                        with contextlib.suppress(Exception):
                            audio_path.unlink()
                    return result
                except Exception as exc:
                    return {
                        **job,
                        "status": "failed",
                        "raw_text": "",
                        "error": f"{type(exc).__name__}: {exc}",
                        "elapsed_seconds": round(time.time() - started, 2),
                        "warnings": list(job.get("warnings", [])),
                    }
            """
        ),
        code_cell(
            """
            import contextlib

            manifest_path, jobs = load_manifest()
            results = []
            for job in tqdm(jobs, desc="Transcribing jobs"):
                results.append(process_job(job))

            result_manifest = {
                "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "source_manifest": str(manifest_path),
                "jobs_total": len(results),
                "jobs": results,
            }
            result_manifest_path = MANIFESTS_DIR / "colab_stt_results.json"
            result_manifest_path.write_text(json.dumps(result_manifest, ensure_ascii=False, indent=2), encoding="utf-8")

            zip_path = OUTPUT_ROOT / "colab_stt_results.zip"
            with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                zf.write(result_manifest_path, arcname="colab_stt_results.json")
                for transcript in sorted(RESULTS_DIR.glob("*.md")):
                    zf.write(transcript, arcname=f"transcripts/{transcript.name}")

            print("result manifest:", result_manifest_path)
            print("zip:", zip_path)
            """
        ),
        code_cell(
            """
            if files is not None:
                files.download(str(OUTPUT_ROOT / "colab_stt_results.zip"))
            """
        ),
    ]
    return {
        "cells": cells,
        "metadata": {
            "colab": {"name": NOTEBOOK_PATH.name, "provenance": []},
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def main() -> int:
    NOTEBOOK_PATH.write_text(json.dumps(build_notebook(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(NOTEBOOK_PATH)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
