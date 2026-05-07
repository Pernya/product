#!/usr/bin/env python3
"""Export/import bridge for Colab-based STT over remaining lecture video tails."""
from __future__ import annotations

import argparse
import concurrent.futures
import contextlib
import json
import subprocess
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lecture_pipeline_batch_vault import (  # noqa: E402
    DEFAULT_CONFIG_PATH,
    DEFAULT_OUTPUT_ROOT,
    DEFAULT_VAULT_ROOT,
    current_note_transcript_status,
    infer_lecture_date_from_note_path,
    load_retry_candidates,
    load_route_configs,
    persist_note,
    render_capture_note,
)
from lecture_pipeline_pro import (  # noqa: E402
    DEFAULT_HEADERS,
    atomic_write_json,
    clean_whitespace,
    parse_kinescope_player_options,
    stable_id,
)

DEFAULT_SUMMARY_MANIFEST = DEFAULT_OUTPUT_ROOT / "manifests" / "hse_vault_batch_summary.json"
DEFAULT_PROGRESS_MANIFEST = DEFAULT_OUTPUT_ROOT / "manifests" / "retry_stt_progress.json"
DEFAULT_COLAB_DIR = DEFAULT_OUTPUT_ROOT / "manifests" / "colab_stt"
NOTEBOOK_PATH = Path(__file__).with_name("lecture_kinescope_retry_colab.ipynb")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def read_note_scalar(note_path: str, key: str) -> str:
    path = Path(note_path)
    if not path.exists():
        return ""
    try:
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines()[:80]:
            if line.startswith(f"{key}:"):
                return clean_whitespace(line.split(":", 1)[1]).strip("'").strip('"')
    except Exception:
        return ""
    return ""


def fetch_html_text(url: str, timeout: int = 30) -> str:
    try:
        response = requests.get(url, headers={"User-Agent": DEFAULT_HEADERS["User-Agent"]}, timeout=timeout)
        response.raise_for_status()
        return response.text
    except Exception:
        cp = subprocess.run(
            ["curl", "-L", "--fail", "--silent", "--show-error", "-A", DEFAULT_HEADERS["User-Agent"], url],
            capture_output=True,
            text=True,
            check=False,
        )
        if cp.returncode:
            raise RuntimeError(cp.stderr[-2000:] or f"curl failed for {url}")
        return cp.stdout


def enrich_kinescope_job(job: dict[str, Any]) -> dict[str, Any]:
    source = clean_whitespace(job.get("source"))
    duration_seconds = 0.0
    remote_title = ""
    warnings: list[str] = []
    if "kinescope.io" in source.lower():
        try:
            meta = parse_kinescope_player_options(fetch_html_text(source))
            duration_seconds = float(meta.get("duration_seconds") or 0.0)
            remote_title = clean_whitespace(meta.get("title"))
        except Exception as exc:
            warnings.append(f"metadata fetch failed: {type(exc).__name__}: {exc}")
    return {
        **job,
        "duration_seconds": duration_seconds,
        "duration_minutes": round(duration_seconds / 60.0, 1) if duration_seconds else 0.0,
        "remote_title": remote_title,
        "warnings": warnings,
    }


def build_batches(jobs: list[dict[str, Any]], *, target_batch_minutes: int) -> list[dict[str, Any]]:
    target_seconds = max(60, target_batch_minutes * 60)
    bins: list[dict[str, Any]] = []
    for job in sorted(jobs, key=lambda item: float(item.get("duration_seconds") or 0.0), reverse=True):
        placed = False
        duration_seconds = float(job.get("duration_seconds") or 0.0)
        candidate_index = -1
        candidate_total = 0.0
        for index, bucket in enumerate(bins):
            projected = float(bucket["duration_seconds"]) + duration_seconds
            if projected <= target_seconds and projected > candidate_total:
                candidate_index = index
                candidate_total = projected
        if candidate_index >= 0:
            bins[candidate_index]["jobs"].append(job)
            bins[candidate_index]["duration_seconds"] += duration_seconds
            placed = True
        if not placed:
            bins.append({"jobs": [job], "duration_seconds": duration_seconds})
    for index, bucket in enumerate(bins, start=1):
        bucket["batch_id"] = f"batch-{index:02d}"
        bucket["duration_minutes"] = round(float(bucket["duration_seconds"]) / 60.0, 1)
        bucket["jobs"] = sorted(bucket["jobs"], key=lambda item: float(item.get("duration_seconds") or 0.0))
    return bins


def build_quickstart_batches(jobs: list[dict[str, Any]], *, target_batch_minutes: int) -> list[dict[str, Any]]:
    target_seconds = max(60, target_batch_minutes * 60)
    batches: list[dict[str, Any]] = []
    current_jobs: list[dict[str, Any]] = []
    current_seconds = 0.0
    for job in jobs:
        duration_seconds = float(job.get("duration_seconds") or 0.0)
        if current_jobs and current_seconds + duration_seconds > target_seconds:
            batches.append({"jobs": current_jobs, "duration_seconds": current_seconds})
            current_jobs = []
            current_seconds = 0.0
        current_jobs.append(job)
        current_seconds += duration_seconds
    if current_jobs:
        batches.append({"jobs": current_jobs, "duration_seconds": current_seconds})
    for index, bucket in enumerate(batches, start=1):
        bucket["batch_id"] = f"quick-{index:02d}"
        bucket["duration_minutes"] = round(float(bucket["duration_seconds"]) / 60.0, 1)
    return batches


def write_progress_manifest(summary_manifest: Path, output_path: Path) -> dict[str, Any]:
    notes = [note for note in load_retry_candidates(summary_manifest) if note.get("transcript_status") == "needs-stt-runtime"]
    processed: list[dict[str, Any]] = []
    remaining: list[dict[str, Any]] = []
    for note in notes:
        current = current_note_transcript_status(clean_whitespace(note.get("note_path")))
        row = {
            "route_id": clean_whitespace(note.get("route_id")),
            "title": clean_whitespace(note.get("title")),
            "source": clean_whitespace(note.get("source")),
            "note_path": clean_whitespace(note.get("note_path")),
            "current_transcript_status": current or clean_whitespace(note.get("transcript_status")),
        }
        if current == "extracted":
            processed.append(row)
        else:
            remaining.append(row)
    payload = {
        "generated_at": utc_now_iso(),
        "source_summary_manifest": str(summary_manifest),
        "processed_from_video_tail": len(processed),
        "remaining_video_tail": len(remaining),
        "processed_notes": processed,
        "remaining_notes": remaining,
    }
    atomic_write_json(output_path, payload)
    return payload


def write_handoff_readme(output_dir: Path) -> Path:
    content = "\n".join(
        [
            "# Colab STT Handoff",
            "",
            "1. Open `lecture_kinescope_retry_colab.ipynb` in Google Colab.",
            "2. Upload one manifest from `quickstart/` first, or a larger batch from `batches/`.",
            "3. Run all notebook cells and download `colab_stt_results.zip`.",
            "4. Back locally, run:",
            "   `python3 Scripts/study/lecture_colab_stt_sync.py import --results-manifest /path/to/colab_stt_results.zip`",
            "",
            "Files in this folder:",
            "- `colab_stt_jobs_remaining.json`: all remaining video-tail jobs.",
            "- `colab_stt_quickstart_batches.json`: shortest-first batches for fast progress.",
            "- `colab_stt_batches.json`: more balanced packing by batch duration.",
            "- `colab_stt_progress_snapshot.json`: current local progress at export time.",
            "",
            "Recommended starting point:",
            "- `quickstart/quick-01.json`",
            "- `quickstart/quick-02.json`",
            "- `quickstart/quick-03.json`",
            "",
        ]
    ).strip() + "\n"
    target = output_dir / "README.md"
    target.write_text(content, encoding="utf-8")
    return target


def build_handoff_bundle(output_dir: Path) -> Path:
    bundle_path = output_dir / "colab_stt_handoff_bundle.zip"
    readme_path = write_handoff_readme(output_dir)
    with zipfile.ZipFile(bundle_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel_path in [
            "README.md",
            "colab_stt_jobs_remaining.json",
            "colab_stt_batches.json",
            "colab_stt_quickstart_batches.json",
            "colab_stt_progress_snapshot.json",
        ]:
            path = output_dir / rel_path
            if path.exists():
                zf.write(path, arcname=rel_path)
        if NOTEBOOK_PATH.exists():
            zf.write(NOTEBOOK_PATH, arcname=NOTEBOOK_PATH.name)
        for folder_name in ("batches", "quickstart"):
            folder = output_dir / folder_name
            if folder.exists():
                for child in sorted(folder.glob("*.json")):
                    zf.write(child, arcname=f"{folder_name}/{child.name}")
    return bundle_path


def resolve_results_manifest_path(results_path: Path, output_dir: Path) -> Path:
    if results_path.suffix.lower() != ".zip":
        return results_path
    extract_dir = output_dir / "imported_results" / stable_id(f"{results_path.resolve()}|{results_path.stat().st_mtime}")
    extract_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(results_path) as zf:
        zf.extractall(extract_dir)
    preferred = extract_dir / "colab_stt_results.json"
    if preferred.exists():
        return preferred
    json_files = sorted(extract_dir.rglob("*.json"))
    if json_files:
        return json_files[0]
    raise FileNotFoundError(f"No JSON manifest found in {results_path}")


def export_jobs(args: argparse.Namespace) -> int:
    config_payload, hse_routes, bmstu_routes = load_route_configs(args.config.resolve(), args.vault_root.resolve())
    del config_payload
    route_by_id = {route.route_id: route for route in [*hse_routes, *bmstu_routes]}
    candidates = [
        note
        for note in load_retry_candidates(args.summary_manifest.resolve())
        if note.get("transcript_status") == "needs-stt-runtime"
        and current_note_transcript_status(clean_whitespace(note.get("note_path"))) != "extracted"
    ]
    if args.limit > 0:
        candidates = candidates[: args.limit]
    jobs: list[dict[str, Any]] = []
    for note in candidates:
        route = route_by_id.get(clean_whitespace(note.get("route_id")))
        if route is None:
            continue
        note_path = clean_whitespace(note.get("note_path"))
        jobs.append(
            {
                "job_id": stable_id(f"{note_path}|{clean_whitespace(note.get('source'))}"),
                "route_id": route.route_id,
                "provider": route.provider,
                "course_id": route.course_id,
                "course_title": route.course_title,
                "domain_name": route.domain_name,
                "domain_slug": route.domain_slug,
                "platform": "kinescope",
                "title": clean_whitespace(note.get("title")),
                "source": clean_whitespace(note.get("source")),
                "note_path": note_path,
                "lecture_date": clean_whitespace(note.get("lecture_date")) or infer_lecture_date_from_note_path(note_path),
                "current_transcript_status": current_note_transcript_status(note_path) or "needs-stt-runtime",
                "existing_artifact_path": read_note_scalar(note_path, "artifact_path"),
            }
        )
    metadata_workers = max(1, args.metadata_workers)
    enriched: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=metadata_workers) as executor:
        futures = [executor.submit(enrich_kinescope_job, job) for job in jobs]
        for future in concurrent.futures.as_completed(futures):
            enriched.append(future.result())
    jobs_sorted = sorted(
        enriched,
        key=lambda item: (
            float(item.get("duration_seconds") or 0.0) <= 0.0,
            float(item.get("duration_seconds") or 0.0),
            item.get("title", ""),
        ),
    )
    for index, job in enumerate(jobs_sorted, start=1):
        job["priority_rank"] = index
    batches = build_batches(jobs_sorted, target_batch_minutes=args.target_batch_minutes)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    jobs_manifest = {
        "generated_at": utc_now_iso(),
        "source_summary_manifest": str(args.summary_manifest.resolve()),
        "jobs_total": len(jobs_sorted),
        "target_batch_minutes": args.target_batch_minutes,
        "jobs": jobs_sorted,
        "batches": [{"batch_id": batch["batch_id"], "duration_minutes": batch["duration_minutes"], "jobs_count": len(batch["jobs"])} for batch in batches],
    }
    atomic_write_json(args.output_dir / "colab_stt_jobs_remaining.json", jobs_manifest)

    batches_summary = {
        "generated_at": utc_now_iso(),
        "source_summary_manifest": str(args.summary_manifest.resolve()),
        "target_batch_minutes": args.target_batch_minutes,
        "batches": [],
    }
    batch_dir = args.output_dir / "batches"
    batch_dir.mkdir(parents=True, exist_ok=True)
    for batch in batches:
        batch_payload = {
            "generated_at": utc_now_iso(),
            "source_summary_manifest": str(args.summary_manifest.resolve()),
            "batch_id": batch["batch_id"],
            "duration_minutes": batch["duration_minutes"],
            "jobs": batch["jobs"],
        }
        atomic_write_json(batch_dir / f"{batch['batch_id']}.json", batch_payload)
        batches_summary["batches"].append(
            {
                "batch_id": batch["batch_id"],
                "duration_minutes": batch["duration_minutes"],
                "jobs_count": len(batch["jobs"]),
                "manifest_path": str(batch_dir / f"{batch['batch_id']}.json"),
                "titles": [job["title"] for job in batch["jobs"]],
            }
        )
    atomic_write_json(args.output_dir / "colab_stt_batches.json", batches_summary)

    quickstart_batches = build_quickstart_batches(jobs_sorted, target_batch_minutes=args.target_batch_minutes)
    quickstart_summary = {
        "generated_at": utc_now_iso(),
        "source_summary_manifest": str(args.summary_manifest.resolve()),
        "target_batch_minutes": args.target_batch_minutes,
        "batches": [],
    }
    quick_dir = args.output_dir / "quickstart"
    quick_dir.mkdir(parents=True, exist_ok=True)
    for batch in quickstart_batches:
        batch_payload = {
            "generated_at": utc_now_iso(),
            "source_summary_manifest": str(args.summary_manifest.resolve()),
            "batch_id": batch["batch_id"],
            "duration_minutes": batch["duration_minutes"],
            "jobs": batch["jobs"],
        }
        atomic_write_json(quick_dir / f"{batch['batch_id']}.json", batch_payload)
        quickstart_summary["batches"].append(
            {
                "batch_id": batch["batch_id"],
                "duration_minutes": batch["duration_minutes"],
                "jobs_count": len(batch["jobs"]),
                "manifest_path": str(quick_dir / f"{batch['batch_id']}.json"),
                "titles": [job["title"] for job in batch["jobs"]],
            }
        )
    atomic_write_json(args.output_dir / "colab_stt_quickstart_batches.json", quickstart_summary)
    progress = write_progress_manifest(args.summary_manifest.resolve(), args.output_dir / "colab_stt_progress_snapshot.json")
    bundle_path = build_handoff_bundle(args.output_dir)

    print(
        json.dumps(
            {
                "output_dir": str(args.output_dir),
                "jobs_total": len(jobs_sorted),
                "batches_total": len(batches),
                "quickstart_batches_total": len(quickstart_batches),
                "processed_from_video_tail": progress["processed_from_video_tail"],
                "remaining_video_tail": progress["remaining_video_tail"],
                "handoff_bundle": str(bundle_path),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def import_results(args: argparse.Namespace) -> int:
    resolved_results_manifest = resolve_results_manifest_path(args.results_manifest.resolve(), args.output_dir.resolve())
    payload = json.loads(resolved_results_manifest.read_text(encoding="utf-8"))
    jobs = list(payload.get("jobs", [])) if isinstance(payload, dict) else []
    config_payload, hse_routes, bmstu_routes = load_route_configs(args.config.resolve(), args.vault_root.resolve())
    del config_payload
    route_by_id = {route.route_id: route for route in [*hse_routes, *bmstu_routes]}
    changed: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []
    for job in jobs:
        route_id = clean_whitespace(job.get("route_id"))
        route = route_by_id.get(route_id)
        note_path = Path(clean_whitespace(job.get("note_path")))
        if route is None or not note_path:
            skipped.append({"reason": "route_or_note_missing", "title": clean_whitespace(job.get("title")), "route_id": route_id})
            continue
        status = clean_whitespace(job.get("status")) or clean_whitespace(job.get("transcript_status")) or "failed"
        warnings = [clean_whitespace(item) for item in job.get("warnings", []) if clean_whitespace(item)]
        if status != "extracted" and clean_whitespace(job.get("error")):
            warnings.append(clean_whitespace(job.get("error")))
        raw_text = str(job.get("raw_text", "") or "")
        artifact_path = read_note_scalar(str(note_path), "artifact_path")
        content = render_capture_note(
            vault_root=args.vault_root.resolve(),
            route=route,
            title=clean_whitespace(job.get("title")),
            source=clean_whitespace(job.get("source")),
            lecture_date=clean_whitespace(job.get("lecture_date")) or infer_lecture_date_from_note_path(str(note_path)),
            platform=clean_whitespace(job.get("platform")) or "kinescope",
            artifact_path=artifact_path,
            transcript_status=status,
            raw_text=raw_text,
            warnings=warnings,
            discovered_children=[],
        )
        persist_note(note_path, content, dry_run=args.dry_run)
        changed.append(
            {
                "title": clean_whitespace(job.get("title")),
                "note_path": str(note_path),
                "status": status,
                "text_chars": len(raw_text),
            }
        )
    summary = {
        "generated_at": utc_now_iso(),
        "results_manifest": str(args.results_manifest.resolve()),
        "resolved_results_manifest": str(resolved_results_manifest),
        "dry_run": args.dry_run,
        "changed": changed,
        "skipped": skipped,
    }
    if not args.dry_run:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_json(args.output_dir / "colab_stt_import_summary.json", summary)
        write_progress_manifest(args.summary_manifest.resolve(), DEFAULT_PROGRESS_MANIFEST)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Colab STT bridge for lecture notes")
    sub = parser.add_subparsers(dest="command", required=True)

    export_parser = sub.add_parser("export", help="Export remaining video-tail jobs for Colab")
    export_parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    export_parser.add_argument("--summary-manifest", type=Path, default=DEFAULT_SUMMARY_MANIFEST)
    export_parser.add_argument("--vault-root", type=Path, default=DEFAULT_VAULT_ROOT)
    export_parser.add_argument("--output-dir", type=Path, default=DEFAULT_COLAB_DIR)
    export_parser.add_argument("--limit", type=int, default=0)
    export_parser.add_argument("--metadata-workers", type=int, default=6)
    export_parser.add_argument("--target-batch-minutes", type=int, default=240)

    import_parser = sub.add_parser("import", help="Import Colab STT results back into the vault")
    import_parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    import_parser.add_argument("--summary-manifest", type=Path, default=DEFAULT_SUMMARY_MANIFEST)
    import_parser.add_argument("--results-manifest", type=Path, required=True)
    import_parser.add_argument("--vault-root", type=Path, default=DEFAULT_VAULT_ROOT)
    import_parser.add_argument("--output-dir", type=Path, default=DEFAULT_COLAB_DIR)
    import_parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if args.command == "export":
        return export_jobs(args)
    if args.command == "import":
        return import_results(args)
    raise SystemExit(f"Unsupported command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
