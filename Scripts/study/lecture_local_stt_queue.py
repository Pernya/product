#!/usr/bin/env python3
"""Local queue + worker + outbox bridge for lecture STT."""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

sys_path_added = str(Path(__file__).resolve().parent)
import sys

if sys_path_added not in sys.path:
    sys.path.insert(0, sys_path_added)

from lecture_colab_stt_sync import (  # noqa: E402
    DEFAULT_COLAB_DIR,
    DEFAULT_SUMMARY_MANIFEST,
    DEFAULT_SYNC_STATE,
    create_export_state,
    create_export_state_from_sync_state,
    import_results,
    refresh_upload_ready,
    utc_now_iso,
)
from lecture_pipeline_batch_vault import DEFAULT_CONFIG_PATH, DEFAULT_OUTPUT_ROOT, DEFAULT_VAULT_ROOT  # noqa: E402
from lecture_pipeline_pro import atomic_write_json, clean_whitespace, stable_id  # noqa: E402


DEFAULT_LOCAL_STT_DIR = DEFAULT_OUTPUT_ROOT / "manifests" / "local_stt"
DEFAULT_QUEUE_DIR = DEFAULT_LOCAL_STT_DIR / "queue"
DEFAULT_OUTBOX_DIR = DEFAULT_LOCAL_STT_DIR / "outbox"
DEFAULT_IMPORTED_DIR = DEFAULT_LOCAL_STT_DIR / "imported"
DEFAULT_REQUESTS_DIR = DEFAULT_VAULT_ROOT / "automation" / "local_stt_requests"
DEFAULT_DOWNLOAD_ROOT = DEFAULT_OUTPUT_ROOT / "downloads" / "local_stt"
DEFAULT_LOCAL_BATCH_MANIFEST = DEFAULT_COLAB_DIR / "next_local_batch.json"
MEDIA_EXTENSIONS = {
    ".mp3",
    ".m4a",
    ".wav",
    ".aac",
    ".ogg",
    ".opus",
    ".mp4",
    ".mkv",
    ".mov",
    ".avi",
    ".webm",
}


def json_dump(path: Path, payload: dict[str, Any]) -> None:
    atomic_write_json(path, payload)


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def safe_slug(value: str) -> str:
    normalized = re.sub(r"[^A-Za-z0-9._-]+", "-", clean_whitespace(value)).strip(".-").lower()
    return normalized or "item"


def ensure_runtime_dirs(
    queue_dir: Path,
    outbox_dir: Path,
    imported_dir: Path,
    download_root: Path,
    requests_dir: Path,
) -> dict[str, Path]:
    dirs = {
        "queue_root": queue_dir,
        "inbox": queue_dir / "inbox",
        "processing": queue_dir / "processing",
        "done": queue_dir / "done",
        "failed": queue_dir / "failed",
        "locks": queue_dir / "locks",
        "state": queue_dir / "state",
        "logs": queue_dir / "logs",
        "outbox": outbox_dir,
        "imported": imported_dir,
        "downloads": download_root,
        "requests_root": requests_dir,
        "requests_inbox": requests_dir / "inbox",
        "requests_processing": requests_dir / "processing",
        "requests_done": requests_dir / "done",
        "requests_failed": requests_dir / "failed",
    }
    for path in dirs.values():
        path.mkdir(parents=True, exist_ok=True)
    return dirs


def runtime_capabilities() -> dict[str, bool]:
    yt_dlp_path = resolve_yt_dlp_binary()
    return {
        "faster_whisper": importlib.util.find_spec("faster_whisper") is not None,
        "whisper": importlib.util.find_spec("whisper") is not None,
        "yt_dlp_module": importlib.util.find_spec("yt_dlp") is not None,
        "yt_dlp_cli": yt_dlp_path is not None,
        "ffmpeg": shutil.which("ffmpeg") is not None,
    }


_FW_CACHE: dict[tuple[str, str, str], Any] = {}
_WHISPER_CACHE: dict[str, Any] = {}


def get_faster_whisper_model(model_name: str, device: str, compute_type: str) -> Any:
    key = (model_name, device, compute_type)
    if key not in _FW_CACHE:
        from faster_whisper import WhisperModel

        _FW_CACHE[key] = WhisperModel(model_name, device=device, compute_type=compute_type)
    return _FW_CACHE[key]


def get_whisper_model(model_name: str) -> Any:
    if model_name not in _WHISPER_CACHE:
        import whisper

        _WHISPER_CACHE[model_name] = whisper.load_model(model_name)
    return _WHISPER_CACHE[model_name]


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def resolve_yt_dlp_binary() -> str | None:
    candidates = [
        Path(sys.executable).parent / "yt-dlp",
        Path(sys.executable).parent / "yt_dlp",
        Path(sys.executable).resolve().parent / "yt-dlp",
        Path(sys.executable).resolve().parent / "yt_dlp",
        Path.home() / ".local" / "bin" / "yt-dlp",
        Path.home() / ".local" / "bin" / "yt_dlp",
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return shutil.which("yt-dlp")


def resolve_batch_manifest(path: Path) -> Path:
    candidate = path.expanduser().resolve()
    if not candidate.exists():
        raise FileNotFoundError(f"Batch manifest not found: {candidate}")
    return candidate


def task_fingerprint(batch_payload: dict[str, Any]) -> str:
    jobs = batch_payload.get("jobs", [])
    signature = {
        "batch_id": clean_whitespace(batch_payload.get("batch_id")),
        "generated_at": clean_whitespace(batch_payload.get("generated_at")),
        "titles": [clean_whitespace(job.get("title")) for job in jobs],
        "sources": [clean_whitespace(job.get("source")) for job in jobs],
    }
    return stable_id(json.dumps(signature, ensure_ascii=False, sort_keys=True))


def task_filename(task_id: str) -> str:
    return f"task-{safe_slug(task_id)}.json"


def find_existing_task(queue_dir: Path, task_id: str) -> Path | None:
    name = task_filename(task_id)
    for folder_name in ("inbox", "processing", "done", "failed"):
        candidate = queue_dir / folder_name / name
        if candidate.exists():
            return candidate
    return None


def enqueue_batch(args: argparse.Namespace) -> int:
    dirs = ensure_runtime_dirs(args.queue_dir, args.outbox_dir, args.imported_dir, args.download_root, args.requests_dir)
    batch_path = resolve_batch_manifest(args.batch_manifest)
    batch_payload = read_json(batch_path)
    batch_id = clean_whitespace(batch_payload.get("batch_id")) or "batch"
    jobs = list(batch_payload.get("jobs", []))
    if not jobs:
        print(
            json.dumps(
                {
                    "queued": False,
                    "reason": "empty_batch",
                    "batch_id": batch_id,
                    "batch_manifest": str(batch_path),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    fingerprint = task_fingerprint(batch_payload)
    task_id = f"local-stt-{batch_id}-{fingerprint[:12]}"
    existing = find_existing_task(args.queue_dir, task_id)
    if existing and not args.force:
        summary = {
            "queued": False,
            "reason": "task_already_exists",
            "task_id": task_id,
            "existing_path": str(existing),
            "batch_manifest": str(batch_path),
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    payload = {
        "task_id": task_id,
        "created_at": utc_now_iso(),
        "source": args.source,
        "type": "local_stt_batch",
        "payload": {
            "batch_id": batch_id,
            "batch_generated_at": clean_whitespace(batch_payload.get("generated_at")),
            "batch_manifest_path": str(batch_path),
            "model": args.model,
            "language": args.language,
            "device": args.device,
            "compute_type": args.compute_type,
            "jobs": jobs,
        },
    }
    target = dirs["inbox"] / task_filename(task_id)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=dirs["inbox"], delete=False) as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        tmp_path = Path(handle.name)
    tmp_path.replace(target)
    summary = {
        "queued": True,
        "task_id": task_id,
        "queue_path": str(target),
        "batch_id": batch_id,
        "jobs_total": len(payload["payload"]["jobs"]),
        "model": args.model,
        "language": args.language,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def prepare_local_batch(args: argparse.Namespace) -> int:
    manifest_path = args.remaining_manifest.expanduser().resolve()
    if not manifest_path.exists():
        raise FileNotFoundError(f"Remaining jobs manifest not found: {manifest_path}")
    payload = read_json(manifest_path)
    jobs = list(payload.get("jobs", [])) if isinstance(payload, dict) else []
    min_duration = max(0.0, float(args.min_duration_minutes))
    max_duration = max(0.0, float(args.max_duration_minutes))

    def duration(job: dict[str, Any]) -> float:
        return float(job.get("duration_minutes") or 0.0)

    eligible = [job for job in jobs if min_duration <= duration(job) <= max_duration]
    eligible_sorted = sorted(
        eligible,
        key=lambda job: (
            duration(job) <= 0.0,
            duration(job),
            int(job.get("priority_rank") or 0),
            clean_whitespace(job.get("title")),
        ),
    )
    selected = eligible_sorted[: max(1, args.max_jobs)]
    status_value = "ready" if selected else "no_eligible_jobs"
    batch_id = clean_whitespace(args.batch_id) or f"local-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"
    batch_payload = {
        "generated_at": utc_now_iso(),
        "source": "local-stt-selector",
        "status": status_value,
        "batch_id": batch_id,
        "selection": {
            "remaining_manifest": str(manifest_path),
            "min_duration_minutes": min_duration,
            "max_duration_minutes": max_duration,
            "max_jobs": max(1, args.max_jobs),
            "eligible_jobs_total": len(eligible_sorted),
            "remaining_jobs_total": len(jobs),
        },
        "duration_minutes": round(sum(duration(job) for job in selected), 1),
        "jobs": selected,
    }
    output_path = args.output.expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_json(output_path, batch_payload)
    micro_alias_path = None
    if args.update_micro_alias:
        micro_alias_path = DEFAULT_COLAB_DIR / "next_micro_batch.json"
        atomic_write_json(micro_alias_path, batch_payload)
    print(
        json.dumps(
            {
                "status": status_value,
                "output": str(output_path),
                "micro_alias": str(micro_alias_path) if micro_alias_path else "",
                "batch_id": batch_id,
                "jobs_total": len(selected),
                "duration_minutes": batch_payload["duration_minutes"],
                "eligible_jobs_total": len(eligible_sorted),
                "remaining_jobs_total": len(jobs),
                "jobs": [
                    {
                        "route_id": clean_whitespace(job.get("route_id") or job.get("sync_source_id")),
                        "title": clean_whitespace(job.get("title")),
                        "duration_minutes": duration(job),
                        "priority_rank": job.get("priority_rank"),
                    }
                    for job in selected
                ],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def download_job_media(job: dict[str, Any], download_root: Path) -> tuple[Path | None, list[str]]:
    warnings: list[str] = []
    existing_artifact_path = clean_whitespace(job.get("existing_artifact_path"))
    if existing_artifact_path:
        path = Path(existing_artifact_path)
        if path.exists() and path.suffix.lower() in MEDIA_EXTENSIONS:
            return path, warnings

    source = clean_whitespace(job.get("source"))
    if not source:
        return None, ["source missing"]
    source_path = Path(source)
    if source_path.exists() and source_path.suffix.lower() in MEDIA_EXTENSIONS:
        return source_path, warnings

    yt_dlp_binary = resolve_yt_dlp_binary()
    if not yt_dlp_binary:
        return None, ["yt-dlp is not installed"]
    if not shutil.which("ffmpeg"):
        return None, ["ffmpeg is not installed"]

    job_root = download_root / safe_slug(clean_whitespace(job.get("job_id")) or clean_whitespace(job.get("title")) or stable_id(source))
    job_root.mkdir(parents=True, exist_ok=True)
    out_template = str(job_root / "media.%(ext)s")
    cmd = [
        yt_dlp_binary,
        "--no-playlist",
        "--extract-audio",
        "--audio-format",
        "m4a",
        "--audio-quality",
        "0",
        "-o",
        out_template,
        source,
    ]
    cp = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if cp.returncode != 0:
        warnings.append(clean_whitespace(cp.stderr)[-1200:] or "yt-dlp failed")
        fallback = [yt_dlp_binary, "--no-playlist", "-o", out_template, source]
        cp = subprocess.run(fallback, capture_output=True, text=True, check=False)
        if cp.returncode != 0:
            warnings.append(clean_whitespace(cp.stderr)[-1200:] or "yt-dlp fallback failed")
            return None, warnings
    candidates = sorted(job_root.glob("media.*"), key=lambda item: item.stat().st_mtime, reverse=True)
    if not candidates:
        return None, warnings + ["yt-dlp did not produce media file"]
    return candidates[0], warnings


def transcribe_path(path: Path, *, model_name: str, language: str, device: str, compute_type: str) -> tuple[str, dict[str, Any]]:
    language_value = clean_whitespace(language) or None
    if importlib.util.find_spec("faster_whisper") is not None:
        model = get_faster_whisper_model(model_name, device, compute_type)
        segments, info = model.transcribe(str(path), language=language_value, vad_filter=True)
        parts: list[str] = []
        count = 0
        for segment in segments:
            text = clean_whitespace(getattr(segment, "text", ""))
            if text:
                parts.append(text)
            count += 1
        return (
            clean_whitespace(" ".join(parts)),
            {
                "extractor": "faster-whisper",
                "language": getattr(info, "language", language_value or ""),
                "duration": getattr(info, "duration", 0.0),
                "segments_count": count,
            },
        )
    if importlib.util.find_spec("whisper") is not None:
        model = get_whisper_model(model_name)
        result = model.transcribe(str(path), fp16=False, language=language_value, verbose=False)
        segments = list(result.get("segments", []))
        return (
            clean_whitespace(result.get("text", "")),
            {
                "extractor": "openai-whisper",
                "language": clean_whitespace(result.get("language")) or clean_whitespace(language),
                "duration": 0.0,
                "segments_count": len(segments),
            },
        )
    raise RuntimeError("No local STT runtime available. Install `faster-whisper` or `whisper`.")


def process_job(job: dict[str, Any], *, model_name: str, language: str, device: str, compute_type: str, download_root: Path) -> dict[str, Any]:
    media_path, warnings = download_job_media(job, download_root)
    if media_path is None:
        return {
            **job,
            "status": "failed",
            "transcript_status": "failed",
            "raw_text": "",
            "warnings": warnings,
            "error": "; ".join(warnings) or "media unavailable",
        }
    try:
        raw_text, meta = transcribe_path(media_path, model_name=model_name, language=language, device=device, compute_type=compute_type)
        all_warnings = list(warnings)
        if not raw_text:
            all_warnings.append("empty transcript")
        return {
            **job,
            "status": "extracted" if raw_text else "failed",
            "transcript_status": "extracted" if raw_text else "failed",
            "raw_text": raw_text,
            "warnings": all_warnings,
            "local_media_path": str(media_path),
            **meta,
        }
    except Exception as exc:
        return {
            **job,
            "status": "failed",
            "transcript_status": "failed",
            "raw_text": "",
            "warnings": warnings + [f"{type(exc).__name__}: {exc}"],
            "error": f"{type(exc).__name__}: {exc}",
            "local_media_path": str(media_path),
        }


def write_state(queue_dir: Path, task_id: str, payload: dict[str, Any]) -> None:
    json_dump(queue_dir / "state" / task_filename(task_id), payload)


def acquire_lock(queue_dir: Path, task_id: str) -> Path | None:
    path = queue_dir / "locks" / f"{task_filename(task_id)}.lock"
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return None
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(f"{os.getpid()}\n")
    return path


def release_lock(path: Path | None) -> None:
    if path:
        path.unlink(missing_ok=True)


def process_one_task(task_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    task = read_json(task_path)
    task_id = clean_whitespace(task.get("task_id"))
    lock = acquire_lock(args.queue_dir, task_id)
    if lock is None:
        return {"task_id": task_id, "skipped": True, "reason": "locked"}
    processing_path = args.queue_dir / "processing" / task_path.name
    done_path = args.queue_dir / "done" / task_path.name
    failed_path = args.queue_dir / "failed" / task_path.name
    try:
        task_path.replace(processing_path)
        payload = task.get("payload", {})
        jobs = list(payload.get("jobs", []))
        write_state(args.queue_dir, task_id, {"task_id": task_id, "status": "processing", "started_at": utc_now_iso()})
        results = [
            process_job(
                job,
                model_name=clean_whitespace(payload.get("model")) or args.model,
                language=clean_whitespace(payload.get("language")) or args.language,
                device=clean_whitespace(payload.get("device")) or args.device,
                compute_type=clean_whitespace(payload.get("compute_type")) or args.compute_type,
                download_root=args.download_root,
            )
            for job in jobs
        ]
        summary = {
            "generated_at": utc_now_iso(),
            "results_manifest": "",
            "source_task_id": task_id,
            "source_batch_id": clean_whitespace(payload.get("batch_id")),
            "source_batch_manifest": clean_whitespace(payload.get("batch_manifest_path")),
            "jobs": results,
        }
        outbox_path = args.outbox_dir / f"local_stt_results_{safe_slug(task_id)}.json"
        json_dump(outbox_path, summary)
        success = any(clean_whitespace(job.get("status")) == "extracted" for job in results)
        write_state(
            args.queue_dir,
            task_id,
            {
                "task_id": task_id,
                "status": "done" if success else "failed",
                "finished_at": utc_now_iso(),
                "outbox_path": str(outbox_path),
                "jobs_total": len(results),
                "jobs_extracted": sum(1 for job in results if clean_whitespace(job.get("status")) == "extracted"),
            },
        )
        processing_path.replace(done_path if success else failed_path)
        return {
            "task_id": task_id,
            "success": success,
            "outbox_path": str(outbox_path),
            "jobs_total": len(results),
            "jobs_extracted": sum(1 for job in results if clean_whitespace(job.get("status")) == "extracted"),
        }
    except Exception as exc:
        with contextlib.suppress(Exception):
            if processing_path.exists():
                processing_path.replace(failed_path)
        write_state(
            args.queue_dir,
            task_id,
            {"task_id": task_id, "status": "failed", "finished_at": utc_now_iso(), "error": f"{type(exc).__name__}: {exc}"},
        )
        return {"task_id": task_id, "success": False, "error": f"{type(exc).__name__}: {exc}"}
    finally:
        release_lock(lock)


def run_worker(args: argparse.Namespace) -> int:
    ensure_runtime_dirs(args.queue_dir, args.outbox_dir, args.imported_dir, args.download_root, args.requests_dir)
    processed: list[dict[str, Any]] = []
    idle_loops = 0
    while True:
        inbox_tasks = sorted((args.queue_dir / "inbox").glob("task-*.json"))
        if inbox_tasks:
            idle_loops = 0
            for task_path in inbox_tasks[: max(1, args.max_tasks)]:
                processed.append(process_one_task(task_path, args))
            if args.once:
                break
        else:
            idle_loops += 1
            if args.once:
                break
            if args.max_idle_loops and idle_loops >= args.max_idle_loops:
                break
            time.sleep(args.poll_interval_seconds)
    print(json.dumps({"processed": processed, "runtime": runtime_capabilities()}, ensure_ascii=False, indent=2))
    return 0


def import_outbox(args: argparse.Namespace) -> int:
    ensure_runtime_dirs(args.queue_dir, args.outbox_dir, args.imported_dir, args.download_root, args.requests_dir)
    imported: list[dict[str, Any]] = []
    outbox_paths = sorted(args.outbox_dir.glob("local_stt_results_*.json"))
    for path in outbox_paths:
        target = args.imported_dir / path.name
        if target.exists() and not args.force:
            continue
        import_args = argparse.Namespace(
            config=args.config,
            summary_manifest=args.summary_manifest,
            results_manifest=path,
            vault_root=args.vault_root,
            output_dir=args.colab_output_dir,
            metadata_workers=args.metadata_workers,
            target_batch_minutes=args.target_batch_minutes,
            no_refresh_export=True,
            no_refresh_upload_ready=True,
            dry_run=args.dry_run,
        )
        import_results(import_args)
        if not args.dry_run:
            path.replace(target)
        imported.append({"outbox_path": str(path), "imported_path": str(target)})

    refresh_summary: dict[str, Any] | None = None
    export_summary: dict[str, Any] | None = None
    if imported and not args.dry_run:
        if not args.legacy_summary_refresh and args.sync_state.exists():
            export_summary = create_export_state_from_sync_state(
                sync_state=args.sync_state,
                vault_root=args.vault_root,
                output_dir=args.colab_output_dir,
                limit=0,
                metadata_workers=args.metadata_workers,
                target_batch_minutes=args.target_batch_minutes,
            )
        else:
            export_summary = create_export_state(
                config_path=args.config,
                summary_manifest=args.summary_manifest,
                vault_root=args.vault_root,
                output_dir=args.colab_output_dir,
                limit=0,
                metadata_workers=args.metadata_workers,
                target_batch_minutes=args.target_batch_minutes,
            )
        refresh_summary = refresh_upload_ready(output_dir=args.colab_output_dir)
    print(
        json.dumps(
            {
                "imported": imported,
                "refresh_export": export_summary,
                "upload_ready": refresh_summary,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def status(args: argparse.Namespace) -> int:
    dirs = ensure_runtime_dirs(args.queue_dir, args.outbox_dir, args.imported_dir, args.download_root, args.requests_dir)
    summary = {
        "runtime": runtime_capabilities(),
        "queue": {
            "inbox": len(list(dirs["inbox"].glob("task-*.json"))),
            "processing": len(list(dirs["processing"].glob("task-*.json"))),
            "done": len(list(dirs["done"].glob("task-*.json"))),
            "failed": len(list(dirs["failed"].glob("task-*.json"))),
            "outbox": len(list(dirs["outbox"].glob("local_stt_results_*.json"))),
            "imported": len(list(dirs["imported"].glob("local_stt_results_*.json"))),
        },
        "requests": {
            "inbox": len(list(dirs["requests_inbox"].glob("request-*.json"))),
            "processing": len(list(dirs["requests_processing"].glob("request-*.json"))),
            "done": len(list(dirs["requests_done"].glob("request-*.json"))),
            "failed": len(list(dirs["requests_failed"].glob("request-*.json"))),
        },
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def cycle(args: argparse.Namespace) -> int:
    if args.batch_manifest:
        batch_manifest = args.batch_manifest
    elif args.batch_type == "balanced":
        batch_manifest = args.colab_output_dir / "next_balanced_batch.json"
    else:
        prepare_local_batch(
            argparse.Namespace(
                remaining_manifest=args.colab_output_dir / "colab_stt_jobs_remaining.json",
                output=DEFAULT_LOCAL_BATCH_MANIFEST,
                batch_id="local-auto-next",
                min_duration_minutes=0.0,
                max_duration_minutes=float(getattr(args, "local_max_duration_minutes", 30.0)),
                max_jobs=int(getattr(args, "local_max_jobs", 1)),
                update_micro_alias=True,
            )
        )
        batch_manifest = DEFAULT_LOCAL_BATCH_MANIFEST
    enqueue_args = argparse.Namespace(
        queue_dir=args.queue_dir,
        outbox_dir=args.outbox_dir,
        imported_dir=args.imported_dir,
        requests_dir=args.requests_dir,
        download_root=args.download_root,
        batch_manifest=batch_manifest,
        source=args.source,
        model=args.model,
        language=args.language,
        device=args.device,
        compute_type=args.compute_type,
        force=False,
    )
    enqueue_batch(enqueue_args)
    worker_args = argparse.Namespace(**vars(args))
    worker_args.once = True
    worker_args.max_tasks = args.max_tasks
    run_worker(worker_args)
    import_outbox(args)
    return 0


def request_filename(request_id: str) -> str:
    return f"request-{safe_slug(request_id)}.json"


def request_exists(requests_dir: Path, request_id: str) -> Path | None:
    name = request_filename(request_id)
    for folder_name in ("inbox", "processing", "done", "failed"):
        candidate = requests_dir / folder_name / name
        if candidate.exists():
            return candidate
    return None


def enqueue_request(args: argparse.Namespace) -> int:
    dirs = ensure_runtime_dirs(args.queue_dir, args.outbox_dir, args.imported_dir, args.download_root, args.requests_dir)
    request_id = args.request_id or f"local-stt-request-{utc_now_iso()}-{safe_slug(args.batch_type)}"
    existing = request_exists(args.requests_dir, request_id)
    if existing and not args.force:
        print(
            json.dumps(
                {
                    "queued": False,
                    "reason": "request_already_exists",
                    "request_id": request_id,
                    "existing_path": str(existing),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    payload = {
        "request_id": request_id,
        "created_at": utc_now_iso(),
        "source": args.source,
        "action": "run_next_batch",
        "batch_type": args.batch_type,
        "batch_manifest": str(args.batch_manifest.resolve()) if args.batch_manifest else "",
        "model": args.model,
        "language": args.language,
        "device": args.device,
        "compute_type": args.compute_type,
        "max_tasks": args.max_tasks,
        "local_max_duration_minutes": args.local_max_duration_minutes,
        "local_max_jobs": args.local_max_jobs,
    }
    target = dirs["requests_inbox"] / request_filename(request_id)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=dirs["requests_inbox"], delete=False) as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        tmp_path = Path(handle.name)
    tmp_path.replace(target)
    print(json.dumps({"queued": True, "request_id": request_id, "request_path": str(target)}, ensure_ascii=False, indent=2))
    return 0


def consume_one_request(path: Path, args: argparse.Namespace) -> dict[str, Any]:
    payload = read_json(path)
    request_id = clean_whitespace(payload.get("request_id")) or path.stem
    processing_path = args.requests_dir / "processing" / path.name
    done_path = args.requests_dir / "done" / path.name
    failed_path = args.requests_dir / "failed" / path.name
    try:
        path.replace(processing_path)
        batch_type = clean_whitespace(payload.get("batch_type")) or "quick"
        batch_manifest = clean_whitespace(payload.get("batch_manifest"))
        cycle_args = argparse.Namespace(
            config=args.config,
            summary_manifest=args.summary_manifest,
            sync_state=args.sync_state,
            vault_root=args.vault_root,
            colab_output_dir=args.colab_output_dir,
            queue_dir=args.queue_dir,
            outbox_dir=args.outbox_dir,
            imported_dir=args.imported_dir,
            requests_dir=args.requests_dir,
            download_root=args.download_root,
            metadata_workers=args.metadata_workers,
            target_batch_minutes=args.target_batch_minutes,
            model=clean_whitespace(payload.get("model")) or args.model,
            language=clean_whitespace(payload.get("language")) or args.language,
            device=clean_whitespace(payload.get("device")) or args.device,
            compute_type=clean_whitespace(payload.get("compute_type")) or args.compute_type,
            dry_run=args.dry_run,
            legacy_summary_refresh=args.legacy_summary_refresh,
            batch_manifest=Path(batch_manifest).expanduser() if batch_manifest else None,
            batch_type=batch_type if batch_type in {"quick", "balanced"} else "quick",
            source=clean_whitespace(payload.get("source")) or "n8n",
            max_tasks=int(payload.get("max_tasks") or args.max_tasks),
            local_max_duration_minutes=float(payload.get("local_max_duration_minutes") or args.local_max_duration_minutes),
            local_max_jobs=int(payload.get("local_max_jobs") or args.local_max_jobs),
            poll_interval_seconds=5,
            max_idle_loops=1,
        )
        cycle(cycle_args)
        processing_path.replace(done_path)
        return {"request_id": request_id, "status": "done", "request_path": str(done_path)}
    except Exception as exc:
        with contextlib.suppress(Exception):
            if processing_path.exists():
                processing_path.replace(failed_path)
        return {"request_id": request_id, "status": "failed", "error": f"{type(exc).__name__}: {exc}", "request_path": str(failed_path)}


def consume_requests(args: argparse.Namespace) -> int:
    dirs = ensure_runtime_dirs(args.queue_dir, args.outbox_dir, args.imported_dir, args.download_root, args.requests_dir)
    processed: list[dict[str, Any]] = []
    idle_loops = 0
    while True:
        requests = sorted(dirs["requests_inbox"].glob("request-*.json"))
        if requests:
            idle_loops = 0
            for path in requests[: max(1, args.max_requests)]:
                processed.append(consume_one_request(path, args))
            if args.once:
                break
        else:
            idle_loops += 1
            if args.once:
                break
            if args.max_idle_loops and idle_loops >= args.max_idle_loops:
                break
            time.sleep(args.poll_interval_seconds)
    print(json.dumps({"processed_requests": processed}, ensure_ascii=False, indent=2))
    return 0


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Local STT queue for lecture video tails")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--summary-manifest", type=Path, default=DEFAULT_SUMMARY_MANIFEST)
    parser.add_argument("--sync-state", type=Path, default=DEFAULT_SYNC_STATE)
    parser.add_argument("--vault-root", type=Path, default=DEFAULT_VAULT_ROOT)
    parser.add_argument("--colab-output-dir", type=Path, default=DEFAULT_COLAB_DIR)
    parser.add_argument("--queue-dir", type=Path, default=DEFAULT_QUEUE_DIR)
    parser.add_argument("--outbox-dir", type=Path, default=DEFAULT_OUTBOX_DIR)
    parser.add_argument("--imported-dir", type=Path, default=DEFAULT_IMPORTED_DIR)
    parser.add_argument("--requests-dir", type=Path, default=DEFAULT_REQUESTS_DIR)
    parser.add_argument("--download-root", type=Path, default=DEFAULT_DOWNLOAD_ROOT)
    parser.add_argument("--metadata-workers", type=int, default=6)
    parser.add_argument("--target-batch-minutes", type=int, default=240)
    parser.add_argument("--model", default="small")
    parser.add_argument("--language", default="ru")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--compute-type", default="int8")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--legacy-summary-refresh", action="store_true")

    sub = parser.add_subparsers(dest="command", required=True)

    prepare_parser = sub.add_parser("prepare-local-batch", help="Prepare a duration-limited local STT batch from remaining jobs")
    prepare_parser.add_argument("--remaining-manifest", type=Path, default=DEFAULT_COLAB_DIR / "colab_stt_jobs_remaining.json")
    prepare_parser.add_argument("--output", type=Path, default=DEFAULT_LOCAL_BATCH_MANIFEST)
    prepare_parser.add_argument("--batch-id", default="")
    prepare_parser.add_argument("--min-duration-minutes", type=float, default=0.0)
    prepare_parser.add_argument("--max-duration-minutes", type=float, default=30.0)
    prepare_parser.add_argument("--max-jobs", type=int, default=1)
    prepare_parser.add_argument("--update-micro-alias", action="store_true")

    enqueue_parser = sub.add_parser("enqueue", help="Queue a local STT batch manifest")
    enqueue_parser.add_argument("--batch-manifest", type=Path, default=DEFAULT_COLAB_DIR / "next_quick_batch.json")
    enqueue_parser.add_argument("--source", default="manual")
    enqueue_parser.add_argument("--force", action="store_true")

    request_parser = sub.add_parser("enqueue-request", help="Queue a docker-safe local STT request")
    request_parser.add_argument("--request-id")
    request_parser.add_argument("--batch-manifest", type=Path)
    request_parser.add_argument("--batch-type", choices=("quick", "balanced"), default="quick")
    request_parser.add_argument("--source", default="n8n")
    request_parser.add_argument("--max-tasks", type=int, default=1)
    request_parser.add_argument("--local-max-duration-minutes", type=float, default=30.0)
    request_parser.add_argument("--local-max-jobs", type=int, default=1)
    request_parser.add_argument("--force", action="store_true")

    worker_parser = sub.add_parser("run-worker", help="Process local STT queue")
    worker_parser.add_argument("--once", action="store_true")
    worker_parser.add_argument("--max-tasks", type=int, default=1)
    worker_parser.add_argument("--poll-interval-seconds", type=int, default=30)
    worker_parser.add_argument("--max-idle-loops", type=int, default=0)

    sub.add_parser("import-outbox", help="Import local STT outbox manifests back into the vault")
    sub.add_parser("status", help="Show local STT queue status")

    consume_parser = sub.add_parser("consume-requests", help="Consume docker-safe local STT requests")
    consume_parser.add_argument("--once", action="store_true")
    consume_parser.add_argument("--max-requests", type=int, default=1)
    consume_parser.add_argument("--max-tasks", type=int, default=1)
    consume_parser.add_argument("--local-max-duration-minutes", type=float, default=30.0)
    consume_parser.add_argument("--local-max-jobs", type=int, default=1)
    consume_parser.add_argument("--poll-interval-seconds", type=int, default=30)
    consume_parser.add_argument("--max-idle-loops", type=int, default=0)

    cycle_parser = sub.add_parser("cycle", help="Enqueue next batch, process queue once, then import outbox")
    cycle_parser.add_argument("--batch-manifest", type=Path)
    cycle_parser.add_argument("--batch-type", choices=("quick", "balanced"), default="quick")
    cycle_parser.add_argument("--source", default="auto")
    cycle_parser.add_argument("--max-tasks", type=int, default=1)
    cycle_parser.add_argument("--local-max-duration-minutes", type=float, default=30.0)
    cycle_parser.add_argument("--local-max-jobs", type=int, default=1)
    cycle_parser.add_argument("--poll-interval-seconds", type=int, default=5)
    cycle_parser.add_argument("--max-idle-loops", type=int, default=1)

    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if args.command == "prepare-local-batch":
        return prepare_local_batch(args)
    if args.command == "enqueue":
        return enqueue_batch(args)
    if args.command == "enqueue-request":
        return enqueue_request(args)
    if args.command == "run-worker":
        return run_worker(args)
    if args.command == "import-outbox":
        return import_outbox(args)
    if args.command == "status":
        return status(args)
    if args.command == "consume-requests":
        return consume_requests(args)
    if args.command == "cycle":
        return cycle(args)
    raise SystemExit(f"Unsupported command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
