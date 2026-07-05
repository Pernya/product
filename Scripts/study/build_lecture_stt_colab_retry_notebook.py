#!/usr/bin/env python3
"""Generate a Colab notebook for manifest-first Kinescope STT retries."""
from __future__ import annotations

import json
import textwrap
from pathlib import Path


NOTEBOOK_PATH = Path(__file__).with_name("lecture_kinescope_retry_colab.ipynb")


def normalize_cell_text(text: str) -> str:
    text = textwrap.dedent(text).strip("\n")
    lines = text.splitlines()
    first = next((line for line in lines if line.strip()), "")
    indent = len(first) - len(first.lstrip())
    if indent:
        lines = [line[indent:] if line.startswith(" " * indent) else line for line in lines]
    return "\n".join(lines)


def markdown_cell(text: str) -> dict:
    text = normalize_cell_text(text).strip()
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in text.splitlines()],
    }


def code_cell(text: str) -> dict:
    text = normalize_cell_text(text)
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in text.splitlines()],
    }


def build_notebook() -> dict:
    cells = [
        markdown_cell(
            """
            # Lecture Kinescope Retry STT

            Manifest-first Colab pipeline for the remaining HSE Kinescope lecture tail.

            Workflow:
            1. Локально запустите `lecture_colab_stt_sync.py export`.
            2. Загрузите в этот notebook `colab_stt_jobs_remaining.json` или любой `batch-XX.json`, либо положите manifest в Google Drive queue.
            3. Прогоните transcription на GPU. Notebook сохраняет результат после каждого video job в Google Drive.
            4. Заберите `colab_stt_results.json` или `colab_stt_results.zip` из `MyDrive/lecture_stt_queue/outbox`.
            5. Локально выполните `lecture_colab_stt_sync.py import --results-manifest ...`.

            Crash-resumable mode:
            - `queue.json` хранит `pending/processing/done/failed`.
            - `outbox/<job_id>.result.json` пишется сразу после каждого видео.
            - При повторном запуске уже готовые `outbox/*.result.json` пропускаются.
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
            import contextlib
            from datetime import datetime, timezone

            import requests
            from tqdm.auto import tqdm

            try:
                from google.colab import files
                from google.colab import drive
            except Exception:
                files = None
                drive = None

            USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/136 Safari/537.36"
            OUTPUT_ROOT = Path("/content/lecture_colab_stt")
            DOWNLOADS_DIR = OUTPUT_ROOT / "downloads"
            RESULTS_DIR = OUTPUT_ROOT / "results"
            MANIFESTS_DIR = OUTPUT_ROOT / "manifests"
            DRIVE_QUEUE_ROOT = Path("/content/drive/MyDrive/lecture_stt_queue")
            DRIVE_INBOX_DIR = DRIVE_QUEUE_ROOT / "inbox"
            DRIVE_PROCESSING_DIR = DRIVE_QUEUE_ROOT / "processing"
            DRIVE_OUTBOX_DIR = DRIVE_QUEUE_ROOT / "outbox"
            DRIVE_FAILED_DIR = DRIVE_QUEUE_ROOT / "failed"
            DRIVE_LOGS_DIR = DRIVE_QUEUE_ROOT / "logs"

            WHISPER_MODEL = "large-v3"
            LANGUAGE = "ru"
            COMPUTE_TYPE = "float16"
            BATCH_SIZE = 16
            BEAM_SIZE = 1
            VAD_FILTER = True
            MAX_JOBS = 0
            KEEP_AUDIO = False
            USE_GOOGLE_DRIVE_QUEUE = True
            STALE_PROCESSING_MINUTES = 90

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

            def utc_now_iso():
                return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

            def read_json(path, default=None):
                path = Path(path)
                if not path.exists():
                    return default
                return json.loads(path.read_text(encoding="utf-8"))

            def atomic_write_json(path, payload):
                path = Path(path)
                path.parent.mkdir(parents=True, exist_ok=True)
                tmp = path.with_suffix(path.suffix + ".tmp")
                tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
                tmp.replace(path)

            def mount_drive_if_needed():
                if not USE_GOOGLE_DRIVE_QUEUE:
                    return False
                if drive is None:
                    print("Google Drive module is unavailable; falling back to upload-only mode.")
                    return False
                drive.mount("/content/drive", force_remount=False)
                for path in [DRIVE_QUEUE_ROOT, DRIVE_INBOX_DIR, DRIVE_PROCESSING_DIR, DRIVE_OUTBOX_DIR, DRIVE_FAILED_DIR, DRIVE_LOGS_DIR]:
                    path.mkdir(parents=True, exist_ok=True)
                return True

            def load_manifest_from_upload():
                if files is None:
                    raise RuntimeError("This notebook expects Google Colab files.upload() support when Drive queue is empty.")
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

            def job_id(job):
                return clean_whitespace(job.get("job_id")) or slugify(f"{job.get('route_id')}-{job.get('title')}-{job.get('source')}", 64)

            def initialize_or_load_queue():
                drive_ready = mount_drive_if_needed()
                queue_path = DRIVE_QUEUE_ROOT / "queue.json" if drive_ready else MANIFESTS_DIR / "queue.json"
                existing = read_json(queue_path)
                if existing and isinstance(existing, dict) and existing.get("jobs"):
                    print("Loaded existing queue:", queue_path)
                    return queue_path, existing

                if drive_ready:
                    manifests = sorted(DRIVE_INBOX_DIR.glob("*.json"))
                    if manifests:
                        manifest_path = manifests[0]
                        payload = read_json(manifest_path, {})
                        jobs = payload.get("jobs", []) if isinstance(payload, dict) else payload
                    else:
                        manifest_path, jobs = load_manifest_from_upload()
                        shutil.copy2(manifest_path, DRIVE_INBOX_DIR / manifest_path.name)
                else:
                    manifest_path, jobs = load_manifest_from_upload()

                if MAX_JOBS and MAX_JOBS > 0:
                    jobs = jobs[:MAX_JOBS]
                now = utc_now_iso()
                queue = {
                    "created_at": now,
                    "updated_at": now,
                    "source_manifest": str(manifest_path),
                    "jobs_total": len(jobs),
                    "pending": [job_id(job) for job in jobs],
                    "processing": [],
                    "done": [],
                    "failed": [],
                    "jobs": {
                        job_id(job): {
                            **job,
                            "job_id": job_id(job),
                            "queue_status": "pending",
                            "queue_updated_at": now,
                        }
                        for job in jobs
                    },
                }
                atomic_write_json(queue_path, queue)
                print("Initialized queue:", queue_path, "jobs:", len(jobs))
                return queue_path, queue

            def save_queue(queue_path, queue):
                queue["updated_at"] = utc_now_iso()
                atomic_write_json(queue_path, queue)

            def result_paths(job_id_value):
                if USE_GOOGLE_DRIVE_QUEUE and DRIVE_OUTBOX_DIR.exists():
                    return DRIVE_OUTBOX_DIR / f"{job_id_value}.result.json"
                return RESULTS_DIR / f"{job_id_value}.result.json"

            def failed_path(job_id_value):
                if USE_GOOGLE_DRIVE_QUEUE and DRIVE_FAILED_DIR.exists():
                    return DRIVE_FAILED_DIR / f"{job_id_value}.failed.json"
                return RESULTS_DIR / f"{job_id_value}.failed.json"

            def reconcile_queue(queue_path, queue):
                now_ts = time.time()
                for jid in list(queue.get("pending", [])):
                    if result_paths(jid).exists():
                        queue["pending"].remove(jid)
                        if jid not in queue["done"]:
                            queue["done"].append(jid)
                        queue["jobs"][jid]["queue_status"] = "done"
                for jid in list(queue.get("processing", [])):
                    result_path = result_paths(jid)
                    if result_path.exists():
                        queue["processing"].remove(jid)
                        if jid not in queue["done"]:
                            queue["done"].append(jid)
                        queue["jobs"][jid]["queue_status"] = "done"
                        continue
                    started = queue["jobs"].get(jid, {}).get("started_at")
                    try:
                        started_ts = datetime.fromisoformat(started.replace("Z", "+00:00")).timestamp() if started else now_ts
                    except Exception:
                        started_ts = now_ts
                    if now_ts - started_ts > STALE_PROCESSING_MINUTES * 60:
                        queue["processing"].remove(jid)
                        if jid not in queue["pending"]:
                            queue["pending"].insert(0, jid)
                        queue["jobs"][jid]["queue_status"] = "pending"
                        queue["jobs"][jid]["recovered_at"] = utc_now_iso()
                save_queue(queue_path, queue)
                return queue

            def write_aggregate_results(queue_path, queue):
                result_files = sorted((DRIVE_OUTBOX_DIR if DRIVE_OUTBOX_DIR.exists() else RESULTS_DIR).glob("*.result.json"))
                results = [read_json(path) for path in result_files]
                results = [item for item in results if isinstance(item, dict)]
                manifest = {
                    "generated_at": utc_now_iso(),
                    "source_manifest": queue.get("source_manifest", ""),
                    "queue_path": str(queue_path),
                    "jobs_total": len(results),
                    "jobs": results,
                }
                local_path = MANIFESTS_DIR / "colab_stt_results.json"
                atomic_write_json(local_path, manifest)
                target_dir = DRIVE_OUTBOX_DIR if DRIVE_OUTBOX_DIR.exists() else MANIFESTS_DIR
                drive_path = target_dir / "colab_stt_results.json"
                atomic_write_json(drive_path, manifest)
                zip_path = target_dir / "colab_stt_results.zip"
                with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                    zf.write(drive_path, arcname="colab_stt_results.json")
                    for result_file in result_files:
                        zf.write(result_file, arcname=f"jobs/{result_file.name}")
                    for transcript in sorted(RESULTS_DIR.glob("*.md")):
                        zf.write(transcript, arcname=f"transcripts/{transcript.name}")
                return drive_path, zip_path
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
            queue_path, queue = initialize_or_load_queue()
            queue = reconcile_queue(queue_path, queue)

            processed_this_run = 0
            pending = list(queue.get("pending", []))
            if MAX_JOBS and MAX_JOBS > 0:
                pending = pending[:MAX_JOBS]

            for jid in tqdm(pending, desc="Transcribing queue"):
                if result_paths(jid).exists():
                    continue
                job = queue["jobs"][jid]
                now = utc_now_iso()
                if jid in queue["pending"]:
                    queue["pending"].remove(jid)
                if jid not in queue["processing"]:
                    queue["processing"].append(jid)
                job["queue_status"] = "processing"
                job["started_at"] = now
                job["queue_updated_at"] = now
                save_queue(queue_path, queue)

                result = process_job(job)
                result["job_id"] = jid
                result["queue_completed_at"] = utc_now_iso()
                if result.get("status") == "extracted":
                    atomic_write_json(result_paths(jid), result)
                    if jid in queue["processing"]:
                        queue["processing"].remove(jid)
                    if jid not in queue["done"]:
                        queue["done"].append(jid)
                    job["queue_status"] = "done"
                else:
                    atomic_write_json(failed_path(jid), result)
                    if jid in queue["processing"]:
                        queue["processing"].remove(jid)
                    if jid not in queue["failed"]:
                        queue["failed"].append(jid)
                    job["queue_status"] = "failed"
                job["queue_updated_at"] = utc_now_iso()
                save_queue(queue_path, queue)
                result_manifest_path, zip_path = write_aggregate_results(queue_path, queue)
                processed_this_run += 1
                print("saved:", jid, "status:", result.get("status"), "aggregate:", result_manifest_path)

            result_manifest_path, zip_path = write_aggregate_results(queue_path, queue)
            print("processed_this_run:", processed_this_run)
            print("queue:", queue_path)
            print("result manifest:", result_manifest_path)
            print("zip:", zip_path)
            """
        ),
        code_cell(
            """
            if files is not None and not USE_GOOGLE_DRIVE_QUEUE:
                files.download(str(MANIFESTS_DIR / "colab_stt_results.zip"))
            else:
                print("Drive mode: download or sync results from", DRIVE_OUTBOX_DIR)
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
