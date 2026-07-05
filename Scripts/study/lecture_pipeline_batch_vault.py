#!/usr/bin/env python3
"""Vault-aware batch intake for HSE iSpring and BMSTU MTS Link sources."""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import json
import shutil
import subprocess
import sys
from dataclasses import dataclass, field, asdict
from datetime import date
from pathlib import Path
from typing import Any, Sequence
from urllib.parse import urlparse

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lecture_pipeline_pro import (  # noqa: E402
    ENGINE_VERSION,
    MEDIA_EXTENSIONS,
    Artifact,
    LecturePipeline,
    PipelineConfig,
    atomic_write_json,
    atomic_write_text,
    clean_whitespace,
    dedupe_keep_order,
    extract_highlights,
    host_of,
    is_url,
    looks_downloadable,
    safe_target_path,
    slugify,
    stable_id,
)

DEFAULT_CONFIG_PATH = Path(__file__).with_name("lecture_pipeline_batch_config.json")
DEFAULT_OUTPUT_ROOT = Path(__file__).resolve().parent / "output" / "lecture_pipeline_pro_vault"
DEFAULT_VAULT_ROOT = Path(__file__).resolve().parents[2]
TEXTLIKE_EXTENSIONS = {".txt", ".md", ".html", ".htm", ".srt", ".vtt", ".csv", ".json", ".pdf", ".docx", ".pptx", ".xlsx"}
MAX_STAGE_BYTES = 64 * 1024 * 1024


@dataclass(frozen=True)
class RouteConfig:
    route_id: str
    provider: str
    course_id: str
    course_title: str
    domain_name: str
    domain_slug: str
    platform: str
    raw_note_folder: Path
    source_folder: Path
    integration_targets: list[str]
    inventory_only: bool = False
    skip_filing: bool = False
    tags: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    sync_mode: str = "course"
    course_ref: str = ""


@dataclass
class NoteResult:
    route_id: str
    source: str
    note_path: str
    title: str
    transcript_status: str
    artifact_path: str = ""
    discovered_children: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def dump_frontmatter(frontmatter: dict[str, Any]) -> str:
    return yaml.safe_dump(frontmatter, allow_unicode=True, sort_keys=False, width=1000).strip()


def safe_note_fragment(value: str, limit: int = 120) -> str:
    text = clean_whitespace(value)
    text = text.replace("/", " - ")
    text = text.replace(":", " - ")
    text = text.replace("|", " - ")
    text = text.replace("\\", " - ")
    text = text.replace("?", "")
    text = text.replace("*", "")
    text = text.replace("\"", "'")
    text = text.replace("<", "(")
    text = text.replace(">", ")")
    text = " ".join(text.split()).strip(" .-")
    return (text or "Lecture")[:limit]


def build_cookie_header(domain_name: str, *, cookie_file: Path | None = None) -> str:
    import browser_cookie3

    kwargs: dict[str, Any] = {"domain_name": domain_name}
    if cookie_file:
        kwargs["cookie_file"] = cookie_file
    jar = browser_cookie3.chrome(**kwargs)
    pairs: dict[str, str] = {}
    for cookie in jar:
        if domain_name in clean_whitespace(cookie.domain):
            pairs[cookie.name] = cookie.value
    return "; ".join(f"{name}={value}" for name, value in pairs.items())


def load_route_configs(config_path: Path, vault_root: Path) -> tuple[dict[str, Any], list[RouteConfig], list[RouteConfig]]:
    payload = json.loads(config_path.read_text(encoding="utf-8"))
    hse_routes = [
        RouteConfig(
            route_id=item["route_id"],
            provider=item["provider"],
            course_id=item["course_id"],
            course_title=item["course_title"],
            domain_name=item["domain_name"],
            domain_slug=item["domain_slug"],
            platform=item["platform"],
            raw_note_folder=vault_root / item["raw_note_folder"],
            source_folder=vault_root / item["source_folder"],
            integration_targets=list(item.get("integration_targets", [])),
            inventory_only=bool(item.get("inventory_only", False)),
            skip_filing=bool(item.get("skip_filing", False)),
            tags=list(item.get("tags", [])),
            sources=list(item.get("sources", [])),
            sync_mode=clean_whitespace(item.get("sync_mode", "course")) or "course",
            course_ref=clean_whitespace(item.get("course_ref", "")),
        )
        for item in payload.get("hse", {}).get("routes", [])
    ]
    bmstu_routes = [
        RouteConfig(
            route_id=item["route_id"],
            provider=item["provider"],
            course_id=item["course_id"],
            course_title=item["course_title"],
            domain_name=item["domain_name"],
            domain_slug=item["domain_slug"],
            platform=item["platform"],
            raw_note_folder=vault_root / item["raw_note_folder"],
            source_folder=vault_root / item["source_folder"],
            integration_targets=list(item.get("integration_targets", [])),
            inventory_only=bool(item.get("inventory_only", False)),
            skip_filing=bool(item.get("skip_filing", False)),
            tags=list(item.get("tags", [])),
            sources=list(item.get("sources", [])),
            sync_mode=clean_whitespace(item.get("sync_mode", "course")) or "course",
            course_ref=clean_whitespace(item.get("course_ref", "")),
        )
        for item in payload.get("bmstu", {}).get("routes", [])
    ]
    return payload, hse_routes, bmstu_routes


def runtime_capabilities() -> dict[str, bool]:
    return {
        "openai_whisper": importlib.util.find_spec("whisper") is not None,
        "mlx_whisper": importlib.util.find_spec("mlx_whisper") is not None,
        "whisper": importlib.util.find_spec("whisper") is not None or importlib.util.find_spec("mlx_whisper") is not None,
        "yt_dlp": importlib.util.find_spec("yt_dlp") is not None,
        "ffmpeg": shutil.which("ffmpeg") is not None,
    }


def can_transcribe_media(runtime: dict[str, bool]) -> bool:
    return runtime["whisper"] and runtime["ffmpeg"]


def course_id_from_ref(url: str) -> str:
    path = urlparse(url).path.strip("/")
    if path.startswith("content/info/"):
        return path.rsplit("/", 1)[-1]
    if "learning-track/" in path:
        return path.rsplit("/", 1)[-1]
    return ""


def classify_platform(source: str, route: RouteConfig) -> str:
    host = host_of(source)
    low = source.lower()
    if "kinescope.io" in host or ".m3u8" in low:
        return "kinescope"
    if "mts-link" in host or "webinar" in host:
        return "mts-link"
    if "disk.yandex" in host or "yadi.sk" in host:
        return "yandex-disk"
    if "ispringlearn.ru" in host or "hse" in host:
        return route.platform
    return route.platform or host or "generic-http"


def note_title_for(route: RouteConfig, item_title: str, source: str) -> str:
    source_label = safe_note_fragment(item_title or urlparse(source).path or source, limit=90)
    provider_prefix = "HSE" if route.provider == "hse" else "BMSTU"
    return f"{provider_prefix} - {route.course_title} - {source_label}"


def note_path_for(route: RouteConfig, title: str, lecture_date: str, source: str) -> Path:
    stamp = lecture_date or date.today().isoformat()
    year, month = stamp[:4], stamp[5:7]
    folder = route.raw_note_folder / year / month
    filename = f"{stamp} - {safe_note_fragment(title, 110)} - {stable_id(source)}.md"
    return folder / filename


def should_stage_artifact(path: Path) -> bool:
    suffix = path.suffix.lower()
    if suffix in MEDIA_EXTENSIONS:
        return False
    if path.stat().st_size > MAX_STAGE_BYTES:
        return False
    return suffix in TEXTLIKE_EXTENSIONS or suffix == ".zip"


def stage_artifact(path: Path, route: RouteConfig) -> Path:
    route.source_folder.mkdir(parents=True, exist_ok=True)
    target = route.source_folder / path.name
    if target.exists() and target.stat().st_size == path.stat().st_size:
        return target
    if target.exists():
        target = safe_target_path(route.source_folder, path.name)
    shutil.copy2(path, target)
    return target


def obsidian_link(path: Path, vault_root: Path) -> str:
    with contextlib.suppress(Exception):
        rel = path.resolve().relative_to(vault_root.resolve())
        return f"[[{rel.as_posix()}|{path.name}]]"
    return f"`{path}`"


def transcript_warning(transcript_status: str, warnings: list[str]) -> str:
    details = "\n".join(f"> - {item}" for item in warnings if item)
    if not details:
        return ""
    return "\n".join(["> [!warning]", *details.splitlines()])


def render_capture_note(
    *,
    vault_root: Path,
    route: RouteConfig,
    title: str,
    source: str,
    lecture_date: str,
    platform: str,
    artifact_path: str,
    transcript_status: str,
    raw_text: str,
    warnings: list[str],
    discovered_children: list[str],
) -> str:
    highlights = extract_highlights(raw_text or "")
    if discovered_children:
        highlights["discovered_children"] = discovered_children[:30]
    frontmatter = {
        "title": title,
        "kind": "capture",
        "module": "Capture Drafts",
        "domain": route.domain_slug,
        "domain_candidate": route.domain_name,
        "learning_stage": "capture",
        "status": "raw",
        "processed": False,
        "capture_source": "lecture-pipeline-pro",
        "capture_stage": "raw",
        "platform": platform,
        "course": route.course_title,
        "lecture_date": lecture_date,
        "source_url": source if is_url(source) else "",
        "artifact_path": artifact_path,
        "integration_targets": route.integration_targets,
        "transcript_status": transcript_status,
        "engine_version": ENGINE_VERSION,
        "tags": dedupe_keep_order(
            [
                "technical-product-management",
                route.domain_slug,
                "capture-draft",
                "lecture-pipeline-pro",
                *route.tags,
            ],
            40,
        ),
    }
    lines = [
        "---",
        dump_frontmatter(frontmatter),
        "---",
        "",
        f"# {title}",
        "",
        "> [!summary]",
        f"> Raw lecture intake из `{platform}` для курса `{route.course_title}`. Заметка ещё не разложена в канонические notes.",
        "",
    ]
    warning_block = transcript_warning(transcript_status, warnings)
    if warning_block:
        lines.extend([warning_block, ""])
    lines.extend(
        [
            "# Контекст",
            f"- course: {route.course_title}",
            f"- domain_candidate: {route.domain_name}",
            f"- platform: {platform}",
            f"- lecture_date: {lecture_date or '-'}",
            f"- source_url: {source}",
            f"- artifact_path: {artifact_path or '-'}",
            f"- source_folder: `{route.source_folder}`",
            f"- transcript_status: {transcript_status}",
            "",
            "# Быстрые сигналы",
        ]
    )
    for key, values in highlights.items():
        lines.append(f"## {key}")
        if values:
            lines.extend(f"- {value}" for value in values)
        else:
            lines.append("- -")
    lines.extend(["", "## Куда раскладывать дальше"])
    if route.integration_targets:
        lines.extend(f"- {target}" for target in route.integration_targets)
    else:
        lines.append("- -")
    if artifact_path:
        artifact = Path(artifact_path)
        lines.extend(["", "## Артефакт", f"- {obsidian_link(artifact, vault_root)}"])
    lines.extend(["", "# Raw Text"])
    if raw_text.strip():
        lines.append(raw_text.strip())
    else:
        lines.append("> No text extracted.")
    return "\n".join(lines).strip() + "\n"


def persist_note(note_path: Path, content: str, *, dry_run: bool) -> None:
    if dry_run:
        return
    note_path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(note_path, content)


def process_item(
    *,
    pipeline: LecturePipeline,
    vault_root: Path,
    route: RouteConfig,
    source: str,
    item_title: str,
    lecture_date: str,
    runtime: dict[str, bool],
    dry_run: bool,
    title_override: str = "",
    note_path_override: Path | None = None,
) -> NoteResult:
    platform = classify_platform(source, route)
    title = clean_whitespace(title_override) or note_title_for(route, item_title, source)
    note_path = note_path_override or note_path_for(route, title, lecture_date, source)
    warnings: list[str] = []
    discovered_children: list[str] = []
    artifact_path = ""
    raw_text = ""
    transcript_status = "metadata_only"

    media_source = any(token in source.lower() for token in ("kinescope.io", ".m3u8")) or Path(urlparse(source).path).suffix.lower() in MEDIA_EXTENSIONS
    unresolved_shell = ("mts-link" in host_of(source) or "webinar" in host_of(source)) and not looks_downloadable(source)

    if route.inventory_only and not looks_downloadable(source) and not ("disk.yandex" in host_of(source) or "yadi.sk" in host_of(source)):
        transcript_status = "inventory_only"
        warnings.append("Inventory only mode: прямого артефакта нет, поэтому note фиксирует ссылку и discovery-слой.")
        with contextlib.suppress(Exception):
            discovered_children = pipeline.discover_source(source)
    elif unresolved_shell:
        transcript_status = "needs-export-or-runtime"
        warnings.append("MTS Link отдаёт shell-страницу без прямого media artifact. Нужен export записи, captions или прямой файл.")
        with contextlib.suppress(Exception):
            discovered_children = pipeline.discover_source(source)
    elif media_source and not can_transcribe_media(runtime):
        transcript_status = "needs-stt-runtime"
        if not runtime["whisper"]:
            warnings.append("STT runtime не установлен: нужен `openai-whisper` или `mlx_whisper`.")
        if not runtime["ffmpeg"]:
            warnings.append("ffmpeg не найден, поэтому media pipeline не может собрать артефакт для транскрибации.")
        if not runtime["yt_dlp"]:
            warnings.append("yt-dlp не установлен. Kinescope теперь можно тянуть через ffmpeg, но YouTube и часть внешних media-source останутся без auto-download.")
    elif dry_run:
        transcript_status = "dry-run-pending"
        warnings.append("Dry-run: note path и routing проверены без скачивания артефакта.")
    else:
        artifact = pipeline.process_leaf(source)
        raw_text = str((artifact.metadata or {}).get("text", "") or "")
        if artifact.path:
            artifact_file = Path(artifact.path)
            if artifact_file.exists() and should_stage_artifact(artifact_file) and not dry_run:
                artifact_file = stage_artifact(artifact_file, route)
            artifact_path = str(artifact_file)
        if raw_text.strip():
            transcript_status = "extracted"
        elif artifact.ok and artifact_path:
            transcript_status = "metadata_only"
            warnings.append("Артефакт скачан, но extractor не дал поисковый текст. Нужен OCR, STT или ручной разбор.")
        else:
            transcript_status = "failed"
            warnings.append(artifact.error or "Leaf processing failed.")

    content = render_capture_note(
        vault_root=vault_root,
        route=route,
        title=title,
        source=source,
        lecture_date=lecture_date,
        platform=platform,
        artifact_path=artifact_path,
        transcript_status=transcript_status,
        raw_text=raw_text,
        warnings=warnings,
        discovered_children=discovered_children,
    )
    persist_note(note_path, content, dry_run=dry_run)
    return NoteResult(
        route_id=route.route_id,
        source=source,
        note_path=str(note_path),
        title=title,
        transcript_status=transcript_status,
        artifact_path=artifact_path,
        discovered_children=discovered_children,
        warnings=warnings,
    )


def write_inventory_report(path: Path, title: str, rows: list[dict[str, Any]], *, dry_run: bool) -> None:
    lines = [
        f"# {title}",
        "",
        f"- items: {len(rows)}",
        "",
        "| title | content_type | lecture_date | ref |",
        "| --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(f"| {row.get('title', '')} | {row.get('content_type', '')} | {row.get('lecture_date', '')} | {row.get('ref', '')} |")
    if not dry_run:
        atomic_write_text(path, "\n".join(lines).strip() + "\n")


def infer_lecture_date_from_note_path(note_path: str) -> str:
    name = Path(note_path).name
    if len(name) >= 10 and name[4] == "-" and name[7] == "-":
        return name[:10]
    return ""


def load_retry_candidates(summary_manifest: Path) -> list[dict[str, Any]]:
    payload = json.loads(summary_manifest.read_text(encoding="utf-8"))
    if isinstance(payload, dict):
        return list(payload.get("notes", []))
    if isinstance(payload, list):
        notes: list[dict[str, Any]] = []
        for item in payload:
            if isinstance(item, dict):
                notes.extend(item.get("notes", []))
        return notes
    return []


def current_note_transcript_status(note_path: str) -> str:
    path = Path(note_path)
    if not path.exists():
        return ""
    try:
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines()[:60]:
            if line.startswith("transcript_status:"):
                return clean_whitespace(line.split(":", 1)[1]).strip("'").strip('"')
    except Exception:
        return ""
    return ""


def run_hse(
    *,
    pipeline: LecturePipeline,
    config_payload: dict[str, Any],
    routes: list[RouteConfig],
    vault_root: Path,
    dry_run: bool,
    runtime: dict[str, bool],
) -> dict[str, Any]:
    route_by_course = {route.course_id: route for route in routes}
    portal_url = config_payload.get("hse", {}).get("portal_url", "")
    portal_items = pipeline.discover_ispring_portal_items(portal_url, max_children=32)
    print(f"[hse] portal items: {len(portal_items)}", flush=True)
    reports_dir = pipeline.config.reports_dir
    manifests_dir = pipeline.config.manifests_dir
    write_inventory_report(reports_dir / "hse_portal_inventory.md", "HSE portal inventory", portal_items, dry_run=dry_run)
    if not dry_run:
        atomic_write_json(manifests_dir / "hse_portal_inventory.json", portal_items)

    note_results: list[NoteResult] = []
    skipped: list[dict[str, Any]] = []
    courses_seen: list[str] = []
    for portal_item in portal_items:
        ref = portal_item.get("ref", "")
        course_id = course_id_from_ref(ref)
        route = route_by_course.get(course_id)
        if not route:
            skipped.append({"reason": "route_missing", **portal_item})
            continue
        courses_seen.append(course_id)
        if route.skip_filing:
            print(f"[hse] skip filing for {course_id}: {route.course_title}", flush=True)
            skipped.append({"reason": "skip_filing", **portal_item})
            continue
        print(f"[hse] course {course_id}: {route.course_title}", flush=True)
        child_items = pipeline.discover_ispring_course_items(ref, max_children=120)
        print(f"[hse] course {course_id} items: {len(child_items)}", flush=True)
        course_inventory_path = reports_dir / f"hse_course_{course_id}_inventory.md"
        write_inventory_report(course_inventory_path, f"HSE inventory - {route.course_title}", child_items, dry_run=dry_run)
        if not dry_run:
            atomic_write_json(manifests_dir / f"hse_course_{course_id}_inventory.json", child_items)
        for index, child in enumerate(child_items, start=1):
            child_ref = clean_whitespace(child.get("ref"))
            if not child_ref:
                continue
            note_results.append(
                process_item(
                    pipeline=pipeline,
                    vault_root=vault_root,
                    route=route,
                    source=child_ref,
                    item_title=clean_whitespace(child.get("title")),
                    lecture_date=clean_whitespace(child.get("lecture_date")),
                    runtime=runtime,
                    dry_run=dry_run,
                )
            )
            if index % 10 == 0 or index == len(child_items):
                print(f"[hse] processed {course_id}: {index}/{len(child_items)}", flush=True)
    summary = {
        "mode": "hse",
        "portal_items": len(portal_items),
        "courses_seen": sorted(set(courses_seen)),
        "notes_created": len(note_results),
        "notes_by_status": summarize_statuses(note_results),
        "skipped": skipped,
        "notes": [asdict(note) for note in note_results],
    }
    if not dry_run:
        atomic_write_json(manifests_dir / "hse_vault_batch_summary.json", summary)
    return summary


def summarize_statuses(notes: list[NoteResult]) -> dict[str, int]:
    out: dict[str, int] = {}
    for note in notes:
        out[note.transcript_status] = out.get(note.transcript_status, 0) + 1
    return out


def bmstu_title_from_source(source: str) -> str:
    parsed = urlparse(source)
    parts = [segment for segment in parsed.path.split("/") if segment]
    if parts:
        return parts[-1]
    return parsed.netloc or source


def run_bmstu(
    *,
    pipeline: LecturePipeline,
    routes: list[RouteConfig],
    vault_root: Path,
    dry_run: bool,
    runtime: dict[str, bool],
) -> dict[str, Any]:
    note_results: list[NoteResult] = []
    manifests_dir = pipeline.config.manifests_dir
    all_sources: list[str] = []
    for route in routes:
        for source in route.sources:
            if source not in all_sources:
                all_sources.append(source)
    total_sources = len(all_sources)
    for route in routes:
        print(f"[bmstu] route {route.route_id}: {len(route.sources)} sources", flush=True)
        for source in route.sources:
            note_results.append(
                process_item(
                    pipeline=pipeline,
                    vault_root=vault_root,
                    route=route,
                    source=source,
                    item_title=bmstu_title_from_source(source),
                    lecture_date="",
                    runtime=runtime,
                    dry_run=dry_run,
                )
            )
            if len(note_results) % 10 == 0 or len(note_results) == total_sources:
                print(f"[bmstu] processed {len(note_results)}/{total_sources}", flush=True)
    summary = {
        "mode": "bmstu",
        "sources": len(all_sources),
        "notes_created": len(note_results),
        "notes_by_status": summarize_statuses(note_results),
        "notes": [asdict(note) for note in note_results],
    }
    if not dry_run:
        atomic_write_json(manifests_dir / "bmstu_vault_batch_summary.json", summary)
    return summary


def run_retry_stt(
    *,
    pipeline: LecturePipeline,
    routes: list[RouteConfig],
    vault_root: Path,
    dry_run: bool,
    runtime: dict[str, bool],
    summary_manifest: Path,
    limit: int,
) -> dict[str, Any]:
    route_by_id = {route.route_id: route for route in routes}
    candidates = [
        note
        for note in load_retry_candidates(summary_manifest)
        if note.get("transcript_status") == "needs-stt-runtime"
        and current_note_transcript_status(clean_whitespace(note.get("note_path"))) != "extracted"
    ]
    if limit > 0:
        candidates = candidates[:limit]
    print(f"[retry-stt] candidates: {len(candidates)}", flush=True)
    note_results: list[NoteResult] = []
    skipped: list[dict[str, Any]] = []
    for index, note in enumerate(candidates, start=1):
        route = route_by_id.get(clean_whitespace(note.get("route_id")))
        source = clean_whitespace(note.get("source"))
        if not route or not source:
            skipped.append({"reason": "route_or_source_missing", **note})
            continue
        note_results.append(
            process_item(
                pipeline=pipeline,
                vault_root=vault_root,
                route=route,
                source=source,
                item_title="",
                lecture_date=infer_lecture_date_from_note_path(clean_whitespace(note.get("note_path"))),
                runtime=runtime,
                dry_run=dry_run,
                title_override=clean_whitespace(note.get("title")),
                note_path_override=Path(clean_whitespace(note.get("note_path"))),
            )
        )
        if index % 5 == 0 or index == len(candidates):
            print(f"[retry-stt] processed {index}/{len(candidates)}", flush=True)
    summary = {
        "mode": "retry-stt",
        "summary_manifest": str(summary_manifest),
        "notes_attempted": len(candidates),
        "notes_by_status": summarize_statuses(note_results),
        "skipped": skipped,
        "notes": [asdict(note) for note in note_results],
    }
    if not dry_run:
        atomic_write_json(pipeline.config.manifests_dir / "retry_stt_summary.json", summary)
    return summary


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Vault-aware lecture batch intake for HSE/BMSTU")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--mode", choices=("all", "hse", "bmstu", "retry-stt"), default="all")
    parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT_ROOT)
    parser.add_argument("--vault-root", type=Path, default=DEFAULT_VAULT_ROOT)
    parser.add_argument("--summary-manifest", type=Path, default=DEFAULT_OUTPUT_ROOT / "manifests" / "hse_vault_batch_summary.json")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--max-depth", type=int, default=2)
    parser.add_argument("--max-children", type=int, default=120)
    parser.add_argument("--max-download-mb", type=int, default=4096)
    parser.add_argument("--whisper-model", default="small")
    parser.add_argument("--language", default="ru")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    config_payload, hse_routes, bmstu_routes = load_route_configs(args.config, args.vault_root.resolve())
    cookie_header_by_host: dict[str, str] = {}
    hse_cookie_domain = clean_whitespace(config_payload.get("hse", {}).get("cookie_domain"))
    hse_cookie_file = Path(config_payload.get("hse", {}).get("chrome_cookie_file", "")).expanduser() if config_payload.get("hse", {}).get("chrome_cookie_file") else None
    if args.mode in {"all", "hse"} and hse_cookie_domain:
        cookie_header_by_host[hse_cookie_domain] = build_cookie_header(hse_cookie_domain, cookie_file=hse_cookie_file)
    config = PipelineConfig(
        output_root=args.output_root.resolve(),
        max_depth=args.max_depth,
        max_children=args.max_children,
        max_download_mb=args.max_download_mb,
        whisper_model=args.whisper_model,
        language=None if args.language.lower() in {"", "auto", "none"} else args.language,
        dry_run=args.dry_run,
        resume=not args.force,
        force=args.force,
        cookie_header_by_host=cookie_header_by_host,
    )
    pipeline = LecturePipeline(config)
    runtime = runtime_capabilities()
    summaries: list[dict[str, Any]] = []

    if args.mode in {"all", "hse"}:
        summaries.append(
            run_hse(
                pipeline=pipeline,
                config_payload=config_payload,
                routes=hse_routes,
                vault_root=args.vault_root.resolve(),
                dry_run=args.dry_run,
                runtime=runtime,
            )
        )
    if args.mode in {"all", "bmstu"}:
        summaries.append(
            run_bmstu(
                pipeline=pipeline,
                routes=bmstu_routes,
                vault_root=args.vault_root.resolve(),
                dry_run=args.dry_run,
                runtime=runtime,
            )
        )
    if args.mode == "retry-stt":
        summaries.append(
            run_retry_stt(
                pipeline=pipeline,
                routes=[*hse_routes, *bmstu_routes],
                vault_root=args.vault_root.resolve(),
                dry_run=args.dry_run,
                runtime=runtime,
                summary_manifest=args.summary_manifest.resolve(),
                limit=max(0, args.limit),
            )
        )

    summary_path = config.manifests_dir / "vault_batch_summary.json"
    if not args.dry_run:
        atomic_write_json(summary_path, summaries)
    print(json.dumps({"output_root": str(config.output_root), "dry_run": args.dry_run, "summaries": summaries}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
