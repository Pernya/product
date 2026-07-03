#!/usr/bin/env python3
"""Extract Kinescope videos from an iSpring SCORM note and prepare Colab STT batches."""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import sys
from pathlib import Path
from typing import Any, Sequence

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lecture_colab_stt_sync import (  # noqa: E402
    DEFAULT_COLAB_DIR,
    DEFAULT_DOWNLOADS_NEXT_QUICK,
    DEFAULT_VAULT_ROOT,
    build_batches,
    build_handoff_bundle,
    build_quickstart_batches,
    current_note_transcript_status,
    enrich_kinescope_job,
    refresh_upload_ready,
    utc_now_iso,
    write_next_batch_aliases,
    write_queue_markdown,
)
from lecture_pipeline_pro import (  # noqa: E402
    DEFAULT_HEADERS,
    atomic_write_json,
    clean_whitespace,
    slugify,
    stable_id,
)


DEFAULT_OUTPUT_DIR = DEFAULT_COLAB_DIR / "ispring_scorm"


def yaml_quote(value: Any) -> str:
    text = str(value or "")
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def markdown_table_cell(value: Any) -> str:
    text = clean_whitespace(value)
    return text.replace("|", "\\|")


def note_scalar(note_text: str, key: str) -> str:
    if not note_text.startswith("---"):
        return ""
    end = note_text.find("\n---", 3)
    if end < 0:
        return ""
    for line in note_text[3:end].splitlines():
        if line.startswith(f"{key}:"):
            return clean_whitespace(line.split(":", 1)[1]).strip("'").strip('"')
    return ""


def extract_source_ref(note_text: str) -> str:
    for pattern in [
        r"- source ref:\s*(https?://\S+)",
        r"source_ref:\s*[\"']?(https?://[^\"'\n]+)",
        r"source_url:\s*[\"']?(https?://[^\"'\n]+)",
    ]:
        match = re.search(pattern, note_text)
        if match:
            return clean_whitespace(match.group(1))
    return ""


def fetch_text(session: requests.Session, url: str) -> str:
    response = session.get(url, timeout=60)
    response.raise_for_status()
    return response.text


def resolve_scorm_data_url(source_ref: str) -> str:
    if source_ref.endswith("/imsmanifest.xml"):
        return source_ref.rsplit("/", 1)[0] + "/res/data-1.json"
    if source_ref.endswith("/res/data-1.json"):
        return source_ref
    return source_ref.rstrip("/") + "/res/data-1.json"


def ca_text(value: Any) -> str:
    if not isinstance(value, dict):
        return ""
    fragments: list[str] = []
    for row in value.get("v", []):
        if isinstance(row, dict):
            fragments.append(str(row.get("t", "") or ""))
    return clean_whitespace("".join(fragments))


def extract_kinescope_videos(scorm_payload: dict[str, Any]) -> list[dict[str, Any]]:
    root = scorm_payload.get("content", {}).get("c", {})
    courses = root.get("B", {}) if isinstance(root, dict) else {}
    ordered_course_ids = root.get("o", []) if isinstance(root, dict) else []
    videos: list[dict[str, Any]] = []

    for course_id in ordered_course_ids:
        course = courses.get(course_id, {})
        blocks = course.get("cs", {}).get("b", {}) if isinstance(course, dict) else {}
        order = blocks.get("o", []) if isinstance(blocks, dict) else []
        block_map = blocks.get("B", {}) if isinstance(blocks, dict) else {}
        for block_id in order:
            block = block_map.get(block_id, {})
            if not isinstance(block, dict):
                continue
            source = clean_whitespace(block.get("s"))
            if "kinescope.io" not in source.casefold():
                continue
            title = ca_text(block.get("ca")) or clean_whitespace(block.get("n")) or clean_whitespace(block_id)
            videos.append(
                {
                    "order": len(videos) + 1,
                    "course_id": clean_whitespace(course_id),
                    "slide_id": clean_whitespace(block_id),
                    "title": title,
                    "source": source,
                }
            )

    if videos:
        return videos

    def walk(value: Any) -> None:
        if isinstance(value, dict):
            source = clean_whitespace(value.get("s"))
            if "kinescope.io" in source.casefold():
                title = ca_text(value.get("ca")) or clean_whitespace(value.get("n")) or f"SCORM video {len(videos) + 1}"
                videos.append(
                    {
                        "order": len(videos) + 1,
                        "course_id": "",
                        "slide_id": clean_whitespace(value.get("k")),
                        "title": title,
                        "source": source,
                    }
                )
            for child in value.values():
                walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)

    walk(scorm_payload)
    seen: set[str] = set()
    deduped: list[dict[str, Any]] = []
    for video in videos:
        source = video["source"]
        if source in seen:
            continue
        seen.add(source)
        video["order"] = len(deduped) + 1
        deduped.append(video)
    return deduped


def vault_link(path: Path, vault_root: Path, label: str) -> str:
    try:
        rel = path.resolve().relative_to(vault_root.resolve()).with_suffix("")
    except ValueError:
        rel = path.with_suffix("")
    return f"[[{rel.as_posix()}|{label}]]"


def child_note_content(
    *,
    parent_note: Path,
    child_title: str,
    video: dict[str, Any],
    vault_root: Path,
    course: str,
    domain_candidate: str,
    parent_source_item_id: str,
    route_id: str,
    lecture_date: str,
) -> str:
    parent_rel = parent_note.resolve().relative_to(vault_root.resolve()).as_posix()
    source_item_id = f"{parent_source_item_id}:{video['slide_id'] or video['order']}"
    frontmatter = [
        "---",
        f"title: {yaml_quote(child_title + ' - raw capture')}",
        'kind: "capture"',
        'domain: "cross-domain"',
        'status: "raw"',
        "processed: false",
        'capture_source: "ispring-scorm-kinescope-extract"',
        'capture_type: "scorm-video"',
        'capture_stage: "raw"',
        'platform: "kinescope"',
        f"course: {yaml_quote(course)}",
        f"lecture_date: {yaml_quote(lecture_date)}",
        f"domain_candidate: {yaml_quote(domain_candidate)}",
        f"source_item_id: {yaml_quote(source_item_id)}",
        f"parent_source_item_id: {yaml_quote(parent_source_item_id)}",
        f"parent_note: {yaml_quote(parent_rel)}",
        f"route_id: {yaml_quote(route_id)}",
        f"scorm_slide_id: {yaml_quote(video['slide_id'])}",
        f"scorm_order: {video['order']}",
        f"source_url: {yaml_quote(video['source'])}",
        'artifact_path: ""',
        'transcript_status: "needs-stt-runtime"',
        "tags:",
        '  - "technical-product-management"',
        '  - "lecture-capture"',
        '  - "ispring"',
        '  - "scorm"',
        '  - "kinescope"',
        '  - "product-analytics"',
        "---",
    ]
    return "\n".join(frontmatter) + f"""

# Контекст
- parent SCORM note: {vault_link(parent_note, vault_root, "Онлайн-курс SCORM index")}
- course: {course}
- route: `{route_id}`
- order: `{video['order']}`
- slide id: `{video['slide_id']}`
- source: {video['source']}

# Raw Text
> [!warning]
> Видео найдено внутри iSpring SCORM. Текст появится после Colab/local STT import.

# Что интегрировать в vault
- темы: {video['title']}
- термины: уточнить после транскрибации
- задачи и кейсы: уточнить после транскрибации
- формулы и ограничения: уточнить после транскрибации
- ссылки на target notes: [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/00 Карта темы|домен product analytics]]
"""


def update_parent_note(
    *,
    parent_note: Path,
    vault_root: Path,
    videos: list[dict[str, Any]],
    child_notes: list[Path],
    output_dir: Path,
) -> None:
    text = parent_note.read_text(encoding="utf-8", errors="replace")
    lines = []
    replaced_status = False
    inserted_total = False
    for line in text.splitlines():
        if line.startswith("transcript_status:"):
            lines.append('transcript_status: "scorm_video_index_extracted"')
            replaced_status = True
        elif line.startswith("scorm_child_videos_total:"):
            lines.append(f"scorm_child_videos_total: {len(videos)}")
            inserted_total = True
        else:
            lines.append(line)
    if text.startswith("---"):
        try:
            end = lines.index("---", 1)
            if not replaced_status:
                lines.insert(end, 'transcript_status: "scorm_video_index_extracted"')
                end += 1
            if not inserted_total:
                lines.insert(end, f"scorm_child_videos_total: {len(videos)}")
        except ValueError:
            pass
    updated = "\n".join(lines)

    table = [
        "> [!info]",
        "> iSpring SCORM разобран как индекс Kinescope-видео. Полный человеческий текст появится после STT import по child-notes ниже.",
        "",
        "## SCORM Kinescope video index",
        "",
        "| # | Тема | Длительность | Raw note | Source |",
        "|---:|---|---:|---|---|",
    ]
    child_by_source = {video["source"]: child for video, child in zip(videos, child_notes)}
    for video in videos:
        child = child_by_source[video["source"]]
        duration = f"{video.get('duration_minutes', 0)} min"
        table.append(
            "| "
            + " | ".join(
                [
                    str(video["order"]),
                    markdown_table_cell(video["title"]),
                    markdown_table_cell(duration),
                    vault_link(child, vault_root, "raw"),
                    f"[kinescope]({video['source']})",
                ]
            )
            + " |"
        )
    table.extend(
        [
            "",
            "## STT handoff",
            f"- output_dir: `{output_dir}`",
            f"- next_quick_batch: `{output_dir / 'next_quick_batch.json'}`",
            "- import mode: use `lecture_colab_stt_sync.py import --no-refresh-export` for this SCORM batch, then rerun this extractor to refresh remaining items.",
        ]
    )
    raw_section = "# Raw Text\n" + "\n".join(table).rstrip() + "\n"
    if "\n# Raw Text" in updated:
        before, after = updated.split("\n# Raw Text", 1)
        next_heading = re.search(r"\n# (?!#)", after)
        if next_heading:
            tail = after[next_heading.start() :].lstrip("\n")
        else:
            tail = ""
        updated = before.rstrip() + "\n\n" + raw_section + ("\n" + tail if tail else "")
    else:
        updated = updated.rstrip() + "\n\n" + raw_section
    parent_note.write_text(updated.rstrip() + "\n", encoding="utf-8")


def write_colab_export(
    *,
    jobs: list[dict[str, Any]],
    processed: list[dict[str, Any]],
    output_dir: Path,
    source_note: Path,
    scorm_data_path: Path,
    target_batch_minutes: int,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    batches = build_batches(jobs, target_batch_minutes=target_batch_minutes)
    quickstart_batches = build_quickstart_batches(jobs, target_batch_minutes=target_batch_minutes)
    filters = {"source": "ispring-scorm-kinescope", "source_note": str(source_note)}

    jobs_manifest = {
        "generated_at": utc_now_iso(),
        "source_scorm_note": str(source_note),
        "source_scorm_data": str(scorm_data_path),
        "filters": filters,
        "jobs_total": len(jobs),
        "target_batch_minutes": target_batch_minutes,
        "jobs": jobs,
        "batches": [{"batch_id": batch["batch_id"], "duration_minutes": batch["duration_minutes"], "jobs_count": len(batch["jobs"])} for batch in batches],
    }
    atomic_write_json(output_dir / "colab_stt_jobs_remaining.json", jobs_manifest)

    batch_dir = output_dir / "batches"
    batch_dir.mkdir(parents=True, exist_ok=True)
    batches_summary = {
        "generated_at": utc_now_iso(),
        "source_scorm_note": str(source_note),
        "source_scorm_data": str(scorm_data_path),
        "filters": filters,
        "target_batch_minutes": target_batch_minutes,
        "batches": [],
    }
    for batch in batches:
        path = batch_dir / f"{batch['batch_id']}.json"
        atomic_write_json(
            path,
            {
                "generated_at": utc_now_iso(),
                "source_scorm_note": str(source_note),
                "source_scorm_data": str(scorm_data_path),
                "filters": filters,
                "batch_id": batch["batch_id"],
                "duration_minutes": batch["duration_minutes"],
                "jobs": batch["jobs"],
            },
        )
        batches_summary["batches"].append(
            {
                "batch_id": batch["batch_id"],
                "duration_minutes": batch["duration_minutes"],
                "jobs_count": len(batch["jobs"]),
                "manifest_path": str(path),
                "titles": [job["title"] for job in batch["jobs"]],
            }
        )
    atomic_write_json(output_dir / "colab_stt_batches.json", batches_summary)

    quick_dir = output_dir / "quickstart"
    quick_dir.mkdir(parents=True, exist_ok=True)
    quickstart_summary = {
        "generated_at": utc_now_iso(),
        "source_scorm_note": str(source_note),
        "source_scorm_data": str(scorm_data_path),
        "filters": filters,
        "target_batch_minutes": target_batch_minutes,
        "batches": [],
    }
    for batch in quickstart_batches:
        path = quick_dir / f"{batch['batch_id']}.json"
        atomic_write_json(
            path,
            {
                "generated_at": utc_now_iso(),
                "source_scorm_note": str(source_note),
                "source_scorm_data": str(scorm_data_path),
                "filters": filters,
                "batch_id": batch["batch_id"],
                "duration_minutes": batch["duration_minutes"],
                "jobs": batch["jobs"],
            },
        )
        quickstart_summary["batches"].append(
            {
                "batch_id": batch["batch_id"],
                "duration_minutes": batch["duration_minutes"],
                "jobs_count": len(batch["jobs"]),
                "manifest_path": str(path),
                "titles": [job["title"] for job in batch["jobs"]],
            }
        )
    atomic_write_json(output_dir / "colab_stt_quickstart_batches.json", quickstart_summary)

    progress = {
        "generated_at": utc_now_iso(),
        "source_scorm_note": str(source_note),
        "source_scorm_data": str(scorm_data_path),
        "processed_from_video_tail": len(processed),
        "remaining_video_tail": len(jobs),
        "processed_notes": processed,
        "remaining_notes": jobs,
    }
    atomic_write_json(output_dir / "colab_stt_progress_snapshot.json", progress)
    queue_path = write_queue_markdown(output_dir, progress=progress, quickstart_summary=quickstart_summary, balanced_summary=batches_summary)
    next_aliases = write_next_batch_aliases(output_dir, quickstart_summary=quickstart_summary, balanced_summary=batches_summary)
    bundle_path = build_handoff_bundle(output_dir)
    return {
        "output_dir": str(output_dir),
        "jobs_total": len(jobs),
        "processed_from_video_tail": len(processed),
        "remaining_video_tail": len(jobs),
        "batches_total": len(batches),
        "quickstart_batches_total": len(quickstart_batches),
        "handoff_bundle": str(bundle_path),
        "queue_path": str(queue_path),
        **next_aliases,
    }


def extract(args: argparse.Namespace) -> int:
    vault_root = args.vault_root.resolve()
    parent_note = args.note_path.expanduser().resolve()
    note_text = parent_note.read_text(encoding="utf-8", errors="replace")
    source_ref = args.source_ref or extract_source_ref(note_text)
    if not source_ref:
        raise ValueError(f"Cannot find SCORM source ref in {parent_note}")

    session = requests.Session()
    session.headers.update({"User-Agent": DEFAULT_HEADERS["User-Agent"]})
    if args.cookie_file:
        cookie = args.cookie_file.expanduser().read_text(encoding="utf-8").strip()
        if cookie:
            session.headers.update({"Cookie": cookie})

    data_url = resolve_scorm_data_url(source_ref)
    scorm_payload = json.loads(fetch_text(session, data_url))
    videos = extract_kinescope_videos(scorm_payload)
    if not videos:
        raise ValueError(f"No Kinescope videos found in {data_url}")

    output_dir = args.output_dir.expanduser().resolve()
    source_cache_dir = output_dir / "source"
    source_cache_dir.mkdir(parents=True, exist_ok=True)
    scorm_data_path = source_cache_dir / "data-1.json"
    atomic_write_json(scorm_data_path, scorm_payload)

    course = args.course or note_scalar(note_text, "course") or "Продуктовая аналитика"
    domain_candidate = args.domain_candidate or note_scalar(note_text, "domain_candidate") or "Продуктовая аналитика и бизнес-анализ"
    parent_source_item_id = args.parent_source_item_id or note_scalar(note_text, "source_item_id") or stable_id(str(parent_note))
    route_id = args.route_id
    lecture_date = args.lecture_date or note_scalar(note_text, "lecture_date")
    notes_dir = args.notes_dir.expanduser().resolve() if args.notes_dir else parent_note.parent / "online-course-videos"
    notes_dir.mkdir(parents=True, exist_ok=True)

    child_notes: list[Path] = []
    seed_jobs: list[dict[str, Any]] = []
    for video in videos:
        child_title = f"HSE - {course} - Онлайн-курс - {video['order']:02d}. {video['title']}"
        note_name = f"scorm video raw - {video['order']:02d} - {slugify(video['title'], 90)}.md"
        child_path = notes_dir / note_name
        if not child_path.exists() or args.overwrite_notes:
            child_path.write_text(
                child_note_content(
                    parent_note=parent_note,
                    child_title=child_title,
                    video=video,
                    vault_root=vault_root,
                    course=course,
                    domain_candidate=domain_candidate,
                    parent_source_item_id=parent_source_item_id,
                    route_id=route_id,
                    lecture_date=lecture_date,
                ),
                encoding="utf-8",
            )
        child_notes.append(child_path)
        seed_jobs.append(
            {
                "job_id": stable_id(f"{parent_source_item_id}|{video['slide_id']}|{video['source']}|{child_path}"),
                "route_id": route_id,
                "sync_source_id": args.sync_source_id,
                "source_item_id": f"{parent_source_item_id}:{video['slide_id'] or video['order']}",
                "provider": "ispring-scorm-kinescope",
                "course_id": args.sync_source_id,
                "course_title": course,
                "domain_name": domain_candidate,
                "domain_slug": "product-analytics",
                "platform": "kinescope",
                "title": child_title,
                "source": video["source"],
                "note_path": str(child_path),
                "original_note_path": str(child_path),
                "lecture_date": lecture_date,
                "current_transcript_status": current_note_transcript_status(str(child_path)) or "needs-stt-runtime",
                "existing_artifact_path": "",
                "parent_note_path": str(parent_note),
                "scorm_slide_id": video["slide_id"],
                "scorm_order": video["order"],
            }
        )

    workers = max(1, args.metadata_workers)
    enriched_jobs: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(enrich_kinescope_job, job) for job in seed_jobs]
        for future in concurrent.futures.as_completed(futures):
            enriched_jobs.append(future.result())
    by_job_id = {job["job_id"]: job for job in enriched_jobs}
    ordered_jobs = [by_job_id[job["job_id"]] for job in seed_jobs if job["job_id"] in by_job_id]

    for video, child_path, job in zip(videos, child_notes, ordered_jobs):
        video["duration_seconds"] = job.get("duration_seconds", 0.0)
        video["duration_minutes"] = job.get("duration_minutes", 0.0)
        video["remote_title"] = job.get("remote_title", "")
        video["note_path"] = str(child_path)

    processed: list[dict[str, Any]] = []
    remaining: list[dict[str, Any]] = []
    for job in ordered_jobs:
        if current_note_transcript_status(clean_whitespace(job.get("note_path"))) == "extracted":
            processed.append(job)
        else:
            remaining.append(job)
    for index, job in enumerate(remaining, start=1):
        job["priority_rank"] = index

    update_parent_note(parent_note=parent_note, vault_root=vault_root, videos=videos, child_notes=child_notes, output_dir=output_dir)
    summary = write_colab_export(
        jobs=remaining,
        processed=processed,
        output_dir=output_dir,
        source_note=parent_note,
        scorm_data_path=scorm_data_path,
        target_batch_minutes=args.target_batch_minutes,
    )
    if not args.no_refresh_upload_ready:
        summary["upload_ready"] = refresh_upload_ready(
            output_dir=output_dir,
            upload_ready_dir=args.upload_ready_dir.expanduser().resolve() if args.upload_ready_dir else output_dir / "upload_ready",
            downloads_next_quick=args.downloads_next_quick,
        )

    summary.update(
        {
            "source_note": str(parent_note),
            "scorm_data_path": str(scorm_data_path),
            "child_notes_total": len(child_notes),
            "videos_total": len(videos),
            "duration_minutes_total": round(sum(float(video.get("duration_seconds") or 0.0) for video in videos) / 60.0, 1),
        }
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract iSpring SCORM Kinescope videos into vault notes and Colab STT batches")
    parser.add_argument("--note-path", type=Path, required=True)
    parser.add_argument("--source-ref", default="")
    parser.add_argument("--cookie-file", type=Path)
    parser.add_argument("--vault-root", type=Path, default=DEFAULT_VAULT_ROOT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--notes-dir", type=Path)
    parser.add_argument("--route-id", default="ispring-scorm-kinescope")
    parser.add_argument("--sync-source-id", default="hse-product-analytics-moodle")
    parser.add_argument("--course", default="")
    parser.add_argument("--domain-candidate", default="")
    parser.add_argument("--parent-source-item-id", default="")
    parser.add_argument("--lecture-date", default="")
    parser.add_argument("--metadata-workers", type=int, default=6)
    parser.add_argument("--target-batch-minutes", type=int, default=240)
    parser.add_argument("--downloads-next-quick", type=Path, default=DEFAULT_DOWNLOADS_NEXT_QUICK)
    parser.add_argument("--upload-ready-dir", type=Path)
    parser.add_argument("--overwrite-notes", action="store_true")
    parser.add_argument("--no-refresh-upload-ready", action="store_true")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    return extract(parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
