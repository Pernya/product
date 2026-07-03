#!/usr/bin/env python3
"""Export/import bridge for Colab-based STT over remaining lecture video tails."""
from __future__ import annotations

import argparse
import concurrent.futures
import contextlib
import json
import shutil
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
DEFAULT_SYNC_STATE = DEFAULT_VAULT_ROOT / "automation" / "state" / "lecture_sync_state.json"
DEFAULT_COLAB_DIR = DEFAULT_OUTPUT_ROOT / "manifests" / "colab_stt"
DEFAULT_UPLOAD_READY_DIR = DEFAULT_COLAB_DIR / "upload_ready"
DEFAULT_DOWNLOADS_NEXT_QUICK = Path.home() / "Downloads" / "colab_next_quick_batch.json"
NOTEBOOK_PATH = Path(__file__).with_name("lecture_kinescope_retry_colab.ipynb")


def normalize_filter_terms(values: Sequence[str] | None) -> list[str]:
    return [clean_whitespace(value).casefold() for value in values or [] if clean_whitespace(value)]


def matches_all_terms(value: Any, terms: Sequence[str]) -> bool:
    if not terms:
        return True
    haystack = clean_whitespace(value).casefold()
    return all(term in haystack for term in terms)


def resolve_existing_note_path(note_path: str, vault_root: Path) -> Path | None:
    raw_path = clean_whitespace(note_path)
    if not raw_path:
        return None
    path = Path(raw_path)
    if not path.is_absolute():
        path = vault_root / path
    if path.exists():
        return path
    names = [path.name]
    if path.name.startswith("2036-"):
        names.append(path.name.replace("2036-", "2026-", 1))
    candidates: list[Path] = []
    for name in names:
        if not name:
            continue
        candidates.extend(vault_root.rglob(name))
    candidates = [
        candidate
        for candidate in candidates
        if candidate.is_file()
        and "automation/quarantine" not in candidate.as_posix()
        and "/.trash/" not in candidate.as_posix()
    ]
    if not candidates:
        return None
    return sorted(candidates, key=lambda item: ("/10 Дисциплины/" not in item.as_posix(), len(item.as_posix()), item.as_posix()))[0]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def read_json_file(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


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


def write_queue_markdown(
    output_dir: Path,
    *,
    progress: dict[str, Any],
    quickstart_summary: dict[str, Any],
    balanced_summary: dict[str, Any],
) -> Path:
    lines = [
        "# Colab STT Queue",
        "",
        f"- processed_from_video_tail: {progress['processed_from_video_tail']}",
        f"- remaining_video_tail: {progress['remaining_video_tail']}",
        "",
        "## Next Quickstart Batches",
    ]
    if quickstart_summary.get("batches"):
        for batch in quickstart_summary["batches"][:8]:
            lines.append(f"- `{batch['batch_id']}` — {batch['duration_minutes']} min — {batch['jobs_count']} jobs")
            for title in batch["titles"][:3]:
                lines.append(f"  - {title}")
    else:
        lines.append("- none")
    lines.extend(["", "## Next Balanced Batches"])
    if balanced_summary.get("batches"):
        for batch in balanced_summary["batches"][:8]:
            lines.append(f"- `{batch['batch_id']}` — {batch['duration_minutes']} min — {batch['jobs_count']} jobs")
            for title in batch["titles"][:3]:
                lines.append(f"  - {title}")
    else:
        lines.append("- none")
    target = output_dir / "QUEUE.md"
    target.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return target


def write_next_batch_aliases(output_dir: Path, *, quickstart_summary: dict[str, Any], balanced_summary: dict[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    quick_batches = quickstart_summary.get("batches", [])
    quick_target = output_dir / "next_quick_batch.json"
    if quick_batches:
        source_path = Path(quick_batches[0]["manifest_path"])
        if source_path.exists():
            quick_target.write_text(source_path.read_text(encoding="utf-8"), encoding="utf-8")
            out["next_quick_batch"] = str(quick_target)
    else:
        _unlink_if_exists(quick_target)
    balanced_batches = balanced_summary.get("batches", [])
    balanced_target = output_dir / "next_balanced_batch.json"
    if balanced_batches:
        source_path = Path(balanced_batches[0]["manifest_path"])
        if source_path.exists():
            balanced_target.write_text(source_path.read_text(encoding="utf-8"), encoding="utf-8")
            out["next_balanced_batch"] = str(balanced_target)
    else:
        _unlink_if_exists(balanced_target)
    return out


def resolve_results_manifest_path(results_path: Path, output_dir: Path) -> Path:
    if not results_path.exists():
        raise FileNotFoundError(
            "Results manifest not found: "
            f"{results_path}\n"
            "Pass a real path to either:\n"
            "- a Colab results zip, for example "
            "`~/Downloads/colab_stt_results.zip`\n"
            "- or an extracted JSON manifest, for example "
            "`~/Downloads/colab_stt_results/colab_stt_results.json`"
        )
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


def _copy_if_exists(source_path: Path, target_path: Path) -> bool:
    if not source_path.exists():
        return False
    target_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_path, target_path)
    return True


def _unlink_if_exists(path: Path) -> None:
    with contextlib.suppress(FileNotFoundError):
        path.unlink()


def _write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _result_titles(changed: list[dict[str, Any]], limit: int = 2) -> list[str]:
    out: list[str] = []
    for row in changed[:limit]:
        title = clean_whitespace(row.get("title"))
        if title:
            out.append(title)
    return out


def refresh_upload_ready(
    *,
    output_dir: Path = DEFAULT_COLAB_DIR,
    upload_ready_dir: Path = DEFAULT_UPLOAD_READY_DIR,
    downloads_next_quick: Path = DEFAULT_DOWNLOADS_NEXT_QUICK,
) -> dict[str, Any]:
    output_dir = output_dir.resolve()
    upload_ready_dir = upload_ready_dir.resolve()
    upload_ready_dir.mkdir(parents=True, exist_ok=True)

    quick_source = output_dir / "next_quick_batch.json"
    balanced_source = output_dir / "next_balanced_batch.json"
    quick_target = upload_ready_dir / "colab_next_quick_batch.json"
    balanced_target = upload_ready_dir / "colab_next_balanced_batch.json"
    copied_quick = _copy_if_exists(quick_source, quick_target)
    copied_balanced = _copy_if_exists(balanced_source, balanced_target)

    downloads_copy_ok = False
    downloads_copy_error = ""
    if quick_source.exists():
        try:
            _copy_if_exists(quick_source, downloads_next_quick.expanduser())
            downloads_copy_ok = True
        except Exception as exc:
            downloads_copy_error = f"{type(exc).__name__}: {exc}"
    else:
        _unlink_if_exists(quick_target)
        _unlink_if_exists(downloads_next_quick.expanduser())
    if not balanced_source.exists():
        _unlink_if_exists(balanced_target)

    quick_payload = read_json_file(quick_source) if quick_source.exists() else {}
    balanced_payload = read_json_file(balanced_source) if balanced_source.exists() else {}
    import_summary_path = output_dir / "colab_stt_import_summary.json"
    import_summary = read_json_file(import_summary_path) if import_summary_path.exists() else {}

    quick_jobs = list(quick_payload.get("jobs", [])) if isinstance(quick_payload, dict) else []
    balanced_jobs = list(balanced_payload.get("jobs", [])) if isinstance(balanced_payload, dict) else []
    changed_rows = list(import_summary.get("changed", [])) if isinstance(import_summary, dict) else []

    current_batch_lines = [
        "# Current Batch",
        "",
        "- state: `READY`",
        "- batch_file: `colab_next_quick_batch.json`",
        f"- local_copy: `{downloads_next_quick.expanduser()}`",
        f"- batch_id: `{clean_whitespace(quick_payload.get('batch_id')) or '-'}`",
        f"- generated_at: `{clean_whitespace(quick_payload.get('generated_at')) or '-'}`",
        f"- duration_minutes: `{quick_payload.get('duration_minutes', '-')}`",
        f"- jobs_total: `{len(quick_jobs)}`",
        "",
        "## Jobs",
    ]
    if quick_jobs:
        for index, job in enumerate(quick_jobs, start=1):
            current_batch_lines.append(f"{index}. `{clean_whitespace(job.get('title'))}`")
    else:
        current_batch_lines.append("1. `No quick batch available`")
    current_batch_lines.extend(
        [
            "",
            "## Next Action",
            f"Upload `{downloads_next_quick.expanduser()}` into `lecture_kinescope_retry_colab.ipynb`.",
            "",
            "## Alternative",
            "- batch_file: `colab_next_balanced_batch.json`",
            f"- batch_id: `{clean_whitespace(balanced_payload.get('batch_id')) or '-'}`",
            f"- duration_minutes: `{balanced_payload.get('duration_minutes', '-')}`",
            f"- jobs_total: `{len(balanced_jobs)}`",
        ]
    )
    _write_text(upload_ready_dir / "CURRENT_BATCH.md", "\n".join(current_batch_lines).rstrip() + "\n")

    last_import_lines = [
        "# Last Imported Results",
        "",
        f"- imported_at: `{clean_whitespace(import_summary.get('generated_at')) or '-'}`",
        f"- results_manifest: `{clean_whitespace(import_summary.get('results_manifest')) or '-'}`",
        f"- resolved_manifest: `{clean_whitespace(import_summary.get('resolved_results_manifest')) or '-'}`",
        f"- changed_notes_total: `{len(changed_rows)}`",
        f"- skipped_total: `{len(import_summary.get('skipped', [])) if isinstance(import_summary, dict) else 0}`",
        "",
        "## Changed Notes",
    ]
    if changed_rows:
        for index, row in enumerate(changed_rows, start=1):
            last_import_lines.extend(
                [
                    f"{index}. `{clean_whitespace(row.get('title'))}`",
                    f"   `{clean_whitespace(row.get('note_path'))}`",
                    f"   `status={clean_whitespace(row.get('status'))}`, `text_chars={row.get('text_chars', 0)}`",
                ]
            )
    else:
        last_import_lines.append("1. `No imported results yet`")
    progress_snapshot = output_dir / "colab_stt_progress_snapshot.json"
    remaining_jobs = "-"
    if progress_snapshot.exists():
        with contextlib.suppress(Exception):
            remaining_jobs = str(read_json_file(progress_snapshot).get("remaining_video_tail", "-"))
    last_import_lines.extend(
        [
            "",
            "## Queue Snapshot",
            f"- remaining_video_tail_jobs: `{remaining_jobs}`",
            f"- handoff_bundle: `{output_dir / 'colab_stt_handoff_bundle.zip'}`",
        ]
    )
    _write_text(upload_ready_dir / "LAST_IMPORTED.md", "\n".join(last_import_lines).rstrip() + "\n")

    status_lines = [
        "# Colab STT Status",
        "",
        "- state: `READY`",
        "- current_batch_type: `quick`",
        "- current_batch_file: `colab_next_quick_batch.json`",
        f"- current_batch_copy: `{downloads_next_quick.expanduser()}`",
        f"- current_batch_id: `{clean_whitespace(quick_payload.get('batch_id')) or '-'}`",
        f"- current_batch_duration_minutes: `{quick_payload.get('duration_minutes', '-')}`",
        f"- current_batch_jobs_total: `{len(quick_jobs)}`",
        "- alternative_batch_file: `colab_next_balanced_batch.json`",
        f"- alternative_batch_id: `{clean_whitespace(balanced_payload.get('batch_id')) or '-'}`",
        f"- alternative_batch_duration_minutes: `{balanced_payload.get('duration_minutes', '-')}`",
        f"- last_import_at: `{clean_whitespace(import_summary.get('generated_at')) or '-'}`",
        f"- last_import_results: `{clean_whitespace(import_summary.get('results_manifest')) or '-'}`",
    ]
    if downloads_copy_error:
        status_lines.append(f"- downloads_copy_error: `{downloads_copy_error}`")
    status_lines.extend(
        [
            "",
            "## Meaning",
            "- `READY`: batch prepared locally and ready for upload into Colab.",
            "- `UPLOADED`: batch already sent to Colab, waiting for result zip.",
            "- `IMPORTED`: result zip already merged back into vault, next batch should be prepared.",
            "",
            "## Current Action",
            "Upload `colab_next_quick_batch.json` into `lecture_kinescope_retry_colab.ipynb`.",
            "",
            "## Marker Notes",
            "- current_batch: `CURRENT_BATCH.md`",
            "- last_import: `LAST_IMPORTED.md`",
        ]
    )
    _write_text(upload_ready_dir / "STATUS.md", "\n".join(status_lines).rstrip() + "\n")

    upload_lines = [
        "# Colab Upload Ready",
        "",
        "Upload `colab_next_quick_batch.json` into `lecture_kinescope_retry_colab.ipynb` first.",
        "Use `colab_next_balanced_batch.json` if you want a single larger job instead of the quickstart pair.",
        "",
        f"Quick batch: {clean_whitespace(quick_payload.get('batch_id')) or '-'} ({quick_payload.get('duration_minutes', '-')} min, {len(quick_jobs)} jobs)",
        f"Balanced batch: {clean_whitespace(balanced_payload.get('batch_id')) or '-'} ({balanced_payload.get('duration_minutes', '-')} min, {len(balanced_jobs)} jobs)",
    ]
    _write_text(upload_ready_dir / "UPLOAD.md", "\n".join(upload_lines).rstrip() + "\n")

    bundle_path = upload_ready_dir / "colab_next_batch_upload_bundle.zip"
    with zipfile.ZipFile(bundle_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in [
            "colab_next_quick_batch.json",
            "colab_next_balanced_batch.json",
            "UPLOAD.md",
            "STATUS.md",
            "CURRENT_BATCH.md",
            "LAST_IMPORTED.md",
        ]:
            path = upload_ready_dir / name
            if path.exists():
                zf.write(path, arcname=name)

    return {
        "upload_ready_dir": str(upload_ready_dir),
        "quick_batch_id": clean_whitespace(quick_payload.get("batch_id")),
        "quick_jobs_total": len(quick_jobs),
        "balanced_batch_id": clean_whitespace(balanced_payload.get("batch_id")),
        "downloads_copy_ok": downloads_copy_ok,
        "downloads_copy_target": str(downloads_next_quick.expanduser()),
        "downloads_copy_error": downloads_copy_error,
        "bundle_path": str(bundle_path),
        "last_import_titles": _result_titles(changed_rows),
        "copied_quick_manifest": copied_quick,
        "copied_balanced_manifest": copied_balanced,
    }


def create_export_state(
    *,
    config_path: Path,
    summary_manifest: Path,
    vault_root: Path,
    output_dir: Path,
    limit: int,
    metadata_workers: int,
    target_batch_minutes: int,
    route_id_contains: Sequence[str] | None = None,
    course_title_contains: Sequence[str] | None = None,
    title_contains: Sequence[str] | None = None,
    note_path_contains: Sequence[str] | None = None,
) -> dict[str, Any]:
    config_payload, hse_routes, bmstu_routes = load_route_configs(config_path.resolve(), vault_root.resolve())
    del config_payload
    route_by_id = {route.route_id: route for route in [*hse_routes, *bmstu_routes]}
    route_id_terms = normalize_filter_terms(route_id_contains)
    course_title_terms = normalize_filter_terms(course_title_contains)
    title_terms = normalize_filter_terms(title_contains)
    note_path_terms = normalize_filter_terms(note_path_contains)
    candidates: list[dict[str, Any]] = []
    for note in load_retry_candidates(summary_manifest.resolve()):
        if note.get("transcript_status") != "needs-stt-runtime":
            continue
        original_note_path = clean_whitespace(note.get("note_path"))
        resolved_note_path = resolve_existing_note_path(original_note_path, vault_root.resolve())
        if resolved_note_path is None:
            continue
        note_path = str(resolved_note_path)
        if current_note_transcript_status(note_path) == "extracted":
            continue
        route = route_by_id.get(clean_whitespace(note.get("route_id")))
        if route is None:
            continue
        if not matches_all_terms(route.route_id, route_id_terms):
            continue
        if not matches_all_terms(route.course_title, course_title_terms):
            continue
        if not matches_all_terms(note.get("title"), title_terms):
            continue
        if not matches_all_terms(note_path, note_path_terms):
            continue
        candidates.append({**note, "note_path": note_path, "original_note_path": original_note_path})
    if limit > 0:
        candidates = candidates[:limit]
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
                "original_note_path": clean_whitespace(note.get("original_note_path")),
                "lecture_date": clean_whitespace(note.get("lecture_date")) or infer_lecture_date_from_note_path(note_path),
                "current_transcript_status": current_note_transcript_status(note_path) or "needs-stt-runtime",
                "existing_artifact_path": read_note_scalar(note_path, "artifact_path"),
            }
        )
    workers = max(1, metadata_workers)
    enriched: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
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
    batches = build_batches(jobs_sorted, target_batch_minutes=target_batch_minutes)

    output_dir.mkdir(parents=True, exist_ok=True)
    jobs_manifest = {
        "generated_at": utc_now_iso(),
        "source_summary_manifest": str(summary_manifest.resolve()),
        "filters": {
            "route_id_contains": list(route_id_contains or []),
            "course_title_contains": list(course_title_contains or []),
            "title_contains": list(title_contains or []),
            "note_path_contains": list(note_path_contains or []),
        },
        "jobs_total": len(jobs_sorted),
        "target_batch_minutes": target_batch_minutes,
        "jobs": jobs_sorted,
        "batches": [{"batch_id": batch["batch_id"], "duration_minutes": batch["duration_minutes"], "jobs_count": len(batch["jobs"])} for batch in batches],
    }
    atomic_write_json(output_dir / "colab_stt_jobs_remaining.json", jobs_manifest)

    batches_summary = {
        "generated_at": utc_now_iso(),
        "source_summary_manifest": str(summary_manifest.resolve()),
        "filters": jobs_manifest["filters"],
        "target_batch_minutes": target_batch_minutes,
        "batches": [],
    }
    batch_dir = output_dir / "batches"
    batch_dir.mkdir(parents=True, exist_ok=True)
    for batch in batches:
        batch_payload = {
            "generated_at": utc_now_iso(),
            "source_summary_manifest": str(summary_manifest.resolve()),
            "filters": jobs_manifest["filters"],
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
    atomic_write_json(output_dir / "colab_stt_batches.json", batches_summary)

    quickstart_batches = build_quickstart_batches(jobs_sorted, target_batch_minutes=target_batch_minutes)
    quickstart_summary = {
        "generated_at": utc_now_iso(),
        "source_summary_manifest": str(summary_manifest.resolve()),
        "filters": jobs_manifest["filters"],
        "target_batch_minutes": target_batch_minutes,
        "batches": [],
    }
    quick_dir = output_dir / "quickstart"
    quick_dir.mkdir(parents=True, exist_ok=True)
    for batch in quickstart_batches:
        batch_payload = {
            "generated_at": utc_now_iso(),
            "source_summary_manifest": str(summary_manifest.resolve()),
            "filters": jobs_manifest["filters"],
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
    atomic_write_json(output_dir / "colab_stt_quickstart_batches.json", quickstart_summary)
    progress = write_progress_manifest(summary_manifest.resolve(), output_dir / "colab_stt_progress_snapshot.json")
    queue_path = write_queue_markdown(output_dir, progress=progress, quickstart_summary=quickstart_summary, balanced_summary=batches_summary)
    next_aliases = write_next_batch_aliases(output_dir, quickstart_summary=quickstart_summary, balanced_summary=batches_summary)
    bundle_path = build_handoff_bundle(output_dir)
    return {
        "output_dir": str(output_dir),
        "jobs_total": len(jobs_sorted),
        "batches_total": len(batches),
        "quickstart_batches_total": len(quickstart_batches),
        "filters": jobs_manifest["filters"],
        "processed_from_video_tail": progress["processed_from_video_tail"],
        "remaining_video_tail": progress["remaining_video_tail"],
        "handoff_bundle": str(bundle_path),
        "queue_path": str(queue_path),
        **next_aliases,
    }


def create_export_state_from_sync_state(
    *,
    sync_state: Path,
    vault_root: Path,
    output_dir: Path,
    limit: int,
    metadata_workers: int,
    target_batch_minutes: int,
    source_id_contains: Sequence[str] | None = None,
    course_title_contains: Sequence[str] | None = None,
    title_contains: Sequence[str] | None = None,
    note_path_contains: Sequence[str] | None = None,
) -> dict[str, Any]:
    payload = read_json_file(sync_state.resolve())
    sources = payload.get("sources", {}) if isinstance(payload, dict) else {}
    source_id_terms = normalize_filter_terms(source_id_contains)
    course_title_terms = normalize_filter_terms(course_title_contains)
    title_terms = normalize_filter_terms(title_contains)
    note_path_terms = normalize_filter_terms(note_path_contains)
    candidates: list[dict[str, Any]] = []
    processed_video_rows: list[dict[str, Any]] = []
    for source_id, source_state in sources.items():
        if not matches_all_terms(source_id, source_id_terms):
            continue
        source_id_text = clean_whitespace(source_id)
        items = source_state.get("items", {}) if isinstance(source_state, dict) else {}
        for item_id, item in items.items():
            if not isinstance(item, dict):
                continue
            title = clean_whitespace(item.get("title"))
            ref = clean_whitespace(item.get("ref"))
            note_path_raw = clean_whitespace(item.get("note_path"))
            transcript_status = clean_whitespace(item.get("transcript_status"))
            has_text = bool(item.get("has_extracted_text"))
            if "kinescope.io" not in ref.casefold():
                continue
            resolved_note_path = resolve_existing_note_path(note_path_raw, vault_root.resolve())
            if resolved_note_path is None or not resolved_note_path.is_file():
                continue
            note_path = str(resolved_note_path)
            current_status = current_note_transcript_status(note_path)
            row = {
                "sync_source_id": source_id_text,
                "source_item_id": clean_whitespace(item_id),
                "title": title,
                "source": ref,
                "note_path": note_path,
                "lecture_date": clean_whitespace(item.get("lecture_date")) or infer_lecture_date_from_note_path(note_path),
                "current_transcript_status": current_status or transcript_status or "metadata_only",
            }
            if current_status == "extracted" or has_text:
                processed_video_rows.append(row)
                continue
            if not matches_all_terms(source_id_text, course_title_terms) and not matches_all_terms(title, course_title_terms):
                continue
            if not matches_all_terms(title, title_terms):
                continue
            if not matches_all_terms(note_path, note_path_terms):
                continue
            candidates.append(
                {
                    "job_id": stable_id(f"{source_id_text}|{item_id}|{ref}|{note_path}"),
                    "route_id": source_id_text,
                    "sync_source_id": source_id_text,
                    "source_item_id": clean_whitespace(item_id),
                    "provider": "lecture-sync",
                    "course_id": source_id_text,
                    "course_title": source_id_text,
                    "domain_name": "",
                    "domain_slug": "",
                    "platform": "kinescope",
                    "title": title,
                    "source": ref,
                    "note_path": note_path,
                    "original_note_path": note_path_raw,
                    "lecture_date": clean_whitespace(item.get("lecture_date")) or infer_lecture_date_from_note_path(note_path),
                    "current_transcript_status": current_status or transcript_status or "metadata_only",
                    "existing_artifact_path": clean_whitespace(item.get("artifact_path")) or read_note_scalar(note_path, "artifact_path"),
                }
            )
    if limit > 0:
        candidates = candidates[:limit]
    workers = max(1, metadata_workers)
    enriched: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(enrich_kinescope_job, job) for job in candidates]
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
    batches = build_batches(jobs_sorted, target_batch_minutes=target_batch_minutes)

    output_dir.mkdir(parents=True, exist_ok=True)
    filters = {
        "source_id_contains": list(source_id_contains or []),
        "course_title_contains": list(course_title_contains or []),
        "title_contains": list(title_contains or []),
        "note_path_contains": list(note_path_contains or []),
    }
    jobs_manifest = {
        "generated_at": utc_now_iso(),
        "source_sync_state": str(sync_state.resolve()),
        "filters": filters,
        "jobs_total": len(jobs_sorted),
        "target_batch_minutes": target_batch_minutes,
        "jobs": jobs_sorted,
        "batches": [{"batch_id": batch["batch_id"], "duration_minutes": batch["duration_minutes"], "jobs_count": len(batch["jobs"])} for batch in batches],
    }
    atomic_write_json(output_dir / "colab_stt_jobs_remaining.json", jobs_manifest)

    batches_summary = {
        "generated_at": utc_now_iso(),
        "source_sync_state": str(sync_state.resolve()),
        "filters": filters,
        "target_batch_minutes": target_batch_minutes,
        "batches": [],
    }
    batch_dir = output_dir / "batches"
    batch_dir.mkdir(parents=True, exist_ok=True)
    for batch in batches:
        batch_payload = {
            "generated_at": utc_now_iso(),
            "source_sync_state": str(sync_state.resolve()),
            "filters": filters,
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
    atomic_write_json(output_dir / "colab_stt_batches.json", batches_summary)

    quickstart_batches = build_quickstart_batches(jobs_sorted, target_batch_minutes=target_batch_minutes)
    quickstart_summary = {
        "generated_at": utc_now_iso(),
        "source_sync_state": str(sync_state.resolve()),
        "filters": filters,
        "target_batch_minutes": target_batch_minutes,
        "batches": [],
    }
    quick_dir = output_dir / "quickstart"
    quick_dir.mkdir(parents=True, exist_ok=True)
    for batch in quickstart_batches:
        batch_payload = {
            "generated_at": utc_now_iso(),
            "source_sync_state": str(sync_state.resolve()),
            "filters": filters,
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
    atomic_write_json(output_dir / "colab_stt_quickstart_batches.json", quickstart_summary)

    progress = {
        "generated_at": utc_now_iso(),
        "source_sync_state": str(sync_state.resolve()),
        "processed_from_video_tail": len(processed_video_rows),
        "remaining_video_tail": len(jobs_sorted),
        "processed_notes": processed_video_rows,
        "remaining_notes": jobs_sorted,
    }
    atomic_write_json(output_dir / "colab_stt_progress_snapshot.json", progress)
    queue_path = write_queue_markdown(output_dir, progress=progress, quickstart_summary=quickstart_summary, balanced_summary=batches_summary)
    next_aliases = write_next_batch_aliases(output_dir, quickstart_summary=quickstart_summary, balanced_summary=batches_summary)
    bundle_path = build_handoff_bundle(output_dir)
    return {
        "output_dir": str(output_dir),
        "jobs_total": len(jobs_sorted),
        "batches_total": len(batches),
        "quickstart_batches_total": len(quickstart_batches),
        "filters": filters,
        "processed_from_video_tail": progress["processed_from_video_tail"],
        "remaining_video_tail": progress["remaining_video_tail"],
        "handoff_bundle": str(bundle_path),
        "queue_path": str(queue_path),
        **next_aliases,
    }


def export_jobs(args: argparse.Namespace) -> int:
    summary = create_export_state(
        config_path=args.config,
        summary_manifest=args.summary_manifest,
        vault_root=args.vault_root,
        output_dir=args.output_dir,
        limit=args.limit,
        metadata_workers=args.metadata_workers,
        target_batch_minutes=args.target_batch_minutes,
        route_id_contains=args.route_id_contains,
        course_title_contains=args.course_title_contains,
        title_contains=args.title_contains,
        note_path_contains=args.note_path_contains,
    )
    if not args.no_refresh_upload_ready:
        summary["upload_ready"] = refresh_upload_ready(
            output_dir=args.output_dir,
            upload_ready_dir=args.upload_ready_dir or args.output_dir / "upload_ready",
            downloads_next_quick=args.downloads_next_quick,
        )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def export_sync_state_jobs(args: argparse.Namespace) -> int:
    summary = create_export_state_from_sync_state(
        sync_state=args.sync_state,
        vault_root=args.vault_root,
        output_dir=args.output_dir,
        limit=args.limit,
        metadata_workers=args.metadata_workers,
        target_batch_minutes=args.target_batch_minutes,
        source_id_contains=args.source_id_contains,
        course_title_contains=args.course_title_contains,
        title_contains=args.title_contains,
        note_path_contains=args.note_path_contains,
    )
    if not args.no_refresh_upload_ready:
        summary["upload_ready"] = refresh_upload_ready(
            output_dir=args.output_dir,
            upload_ready_dir=args.upload_ready_dir or args.output_dir / "upload_ready",
            downloads_next_quick=args.downloads_next_quick,
        )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def render_existing_note_with_transcript(note_path: Path, *, status: str, raw_text: str, warnings: list[str]) -> str:
    existing = note_path.read_text(encoding="utf-8", errors="replace") if note_path.exists() else ""
    lines = existing.splitlines()
    updated_lines: list[str] = []
    replaced_status = False
    for line in lines:
        if line.startswith("transcript_status:"):
            updated_lines.append(f'transcript_status: "{status}"')
            replaced_status = True
        else:
            updated_lines.append(line)
    if not replaced_status and updated_lines:
        try:
            closing = updated_lines.index("---", 1)
            updated_lines.insert(closing, f'transcript_status: "{status}"')
        except ValueError:
            pass
    head = "\n".join(updated_lines)
    if "\n# Raw Text" in head:
        head = head.split("\n# Raw Text", 1)[0].rstrip()
    body = raw_text.strip() or "> No text extracted."
    warning_block = ""
    if warnings:
        warning_block = "\n\n> [!warning]\n" + "\n".join(f"> - {warning}" for warning in warnings)
    return f"{head.rstrip()}\n\n# Raw Text\n{body}{warning_block}\n"


def import_results(args: argparse.Namespace) -> int:
    results_manifest = args.results_manifest.expanduser()
    if not results_manifest.exists():
        raise FileNotFoundError(
            "Results manifest not found: "
            f"{results_manifest}\n"
            "Replace `/path/to/colab_stt_results.zip` with the real file path."
        )
    resolved_results_manifest = resolve_results_manifest_path(results_manifest.resolve(), args.output_dir.resolve())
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
        note_path_raw = clean_whitespace(job.get("note_path"))
        if not note_path_raw:
            skipped.append({"reason": "note_missing", "title": clean_whitespace(job.get("title")), "route_id": route_id})
            continue
        note_path = Path(note_path_raw)
        status = clean_whitespace(job.get("status")) or clean_whitespace(job.get("transcript_status")) or "failed"
        warnings = [clean_whitespace(item) for item in job.get("warnings", []) if clean_whitespace(item)]
        if status != "extracted" and clean_whitespace(job.get("error")):
            warnings.append(clean_whitespace(job.get("error")))
        raw_text = str(job.get("raw_text", "") or "")
        if route is None:
            content = render_existing_note_with_transcript(note_path, status=status, raw_text=raw_text, warnings=warnings)
        else:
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
        if not args.no_refresh_export:
            if args.source_id_contains:
                summary["refresh_export"] = create_export_state_from_sync_state(
                    sync_state=args.sync_state,
                    vault_root=args.vault_root,
                    output_dir=args.output_dir,
                    limit=0,
                    metadata_workers=args.metadata_workers,
                    target_batch_minutes=args.target_batch_minutes,
                    source_id_contains=args.source_id_contains,
                    course_title_contains=args.course_title_contains,
                    title_contains=args.title_contains,
                    note_path_contains=args.note_path_contains,
                )
            else:
                summary["refresh_export"] = create_export_state(
                    config_path=args.config,
                    summary_manifest=args.summary_manifest,
                    vault_root=args.vault_root,
                    output_dir=args.output_dir,
                    limit=0,
                    metadata_workers=args.metadata_workers,
                    target_batch_minutes=args.target_batch_minutes,
                    route_id_contains=args.route_id_contains,
                    course_title_contains=args.course_title_contains,
                    title_contains=args.title_contains,
                    note_path_contains=args.note_path_contains,
                )
        if not args.no_refresh_upload_ready:
            summary["upload_ready"] = refresh_upload_ready(
                output_dir=args.output_dir,
                upload_ready_dir=args.upload_ready_dir or args.output_dir / "upload_ready",
                downloads_next_quick=args.downloads_next_quick,
            )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def refresh_upload_ready_command(args: argparse.Namespace) -> int:
    summary = refresh_upload_ready(
        output_dir=args.output_dir,
        upload_ready_dir=args.upload_ready_dir,
        downloads_next_quick=args.downloads_next_quick,
    )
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
    export_parser.add_argument("--route-id-contains", action="append", default=[])
    export_parser.add_argument("--course-title-contains", action="append", default=[])
    export_parser.add_argument("--title-contains", action="append", default=[])
    export_parser.add_argument("--note-path-contains", action="append", default=[])
    export_parser.add_argument("--upload-ready-dir", type=Path)
    export_parser.add_argument("--downloads-next-quick", type=Path, default=DEFAULT_DOWNLOADS_NEXT_QUICK)
    export_parser.add_argument("--no-refresh-upload-ready", action="store_true")

    export_state_parser = sub.add_parser("export-sync-state", help="Export remaining Kinescope jobs from lecture_sync_state.json")
    export_state_parser.add_argument("--sync-state", type=Path, default=DEFAULT_SYNC_STATE)
    export_state_parser.add_argument("--vault-root", type=Path, default=DEFAULT_VAULT_ROOT)
    export_state_parser.add_argument("--output-dir", type=Path, default=DEFAULT_COLAB_DIR / "sync_state")
    export_state_parser.add_argument("--limit", type=int, default=0)
    export_state_parser.add_argument("--metadata-workers", type=int, default=6)
    export_state_parser.add_argument("--target-batch-minutes", type=int, default=240)
    export_state_parser.add_argument("--source-id-contains", action="append", default=[])
    export_state_parser.add_argument("--course-title-contains", action="append", default=[])
    export_state_parser.add_argument("--title-contains", action="append", default=[])
    export_state_parser.add_argument("--note-path-contains", action="append", default=[])
    export_state_parser.add_argument("--upload-ready-dir", type=Path)
    export_state_parser.add_argument("--downloads-next-quick", type=Path, default=DEFAULT_DOWNLOADS_NEXT_QUICK)
    export_state_parser.add_argument("--no-refresh-upload-ready", action="store_true")

    import_parser = sub.add_parser("import", help="Import Colab STT results back into the vault")
    import_parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    import_parser.add_argument("--summary-manifest", type=Path, default=DEFAULT_SUMMARY_MANIFEST)
    import_parser.add_argument("--sync-state", type=Path, default=DEFAULT_SYNC_STATE)
    import_parser.add_argument("--results-manifest", type=Path, required=True)
    import_parser.add_argument("--vault-root", type=Path, default=DEFAULT_VAULT_ROOT)
    import_parser.add_argument("--output-dir", type=Path, default=DEFAULT_COLAB_DIR)
    import_parser.add_argument("--metadata-workers", type=int, default=6)
    import_parser.add_argument("--target-batch-minutes", type=int, default=240)
    import_parser.add_argument("--source-id-contains", action="append", default=[])
    import_parser.add_argument("--route-id-contains", action="append", default=[])
    import_parser.add_argument("--course-title-contains", action="append", default=[])
    import_parser.add_argument("--title-contains", action="append", default=[])
    import_parser.add_argument("--note-path-contains", action="append", default=[])
    import_parser.add_argument("--upload-ready-dir", type=Path)
    import_parser.add_argument("--downloads-next-quick", type=Path, default=DEFAULT_DOWNLOADS_NEXT_QUICK)
    import_parser.add_argument("--no-refresh-export", action="store_true")
    import_parser.add_argument("--no-refresh-upload-ready", action="store_true")
    import_parser.add_argument("--dry-run", action="store_true")

    refresh_parser = sub.add_parser("refresh-upload-ready", help="Refresh upload_ready marker notes and bundle")
    refresh_parser.add_argument("--output-dir", type=Path, default=DEFAULT_COLAB_DIR)
    refresh_parser.add_argument("--upload-ready-dir", type=Path, default=DEFAULT_UPLOAD_READY_DIR)
    refresh_parser.add_argument("--downloads-next-quick", type=Path, default=DEFAULT_DOWNLOADS_NEXT_QUICK)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if args.command == "export":
        return export_jobs(args)
    if args.command == "export-sync-state":
        return export_sync_state_jobs(args)
    if args.command == "import":
        return import_results(args)
    if args.command == "refresh-upload-ready":
        return refresh_upload_ready_command(args)
    raise SystemExit(f"Unsupported command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
