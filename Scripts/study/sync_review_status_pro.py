#!/usr/bin/env python3
"""Synchronize review metadata for Obsidian notes.

PRO level additions: backup snapshots, include/exclude regex filters, stricter validation,
frontmatter-only diff mode, and JSON reports designed for CI/cron automation.

Improvements over the original script:
- CLI with --root, --dry-run, --check, --json-report, and explicit include/exclude folders.
- Atomic idempotent writes.
- Safer frontmatter parsing and tag normalization.
- More robust SR interval detection, including multiple SR markers.
- Machine-readable report for automation / CI.
"""
from __future__ import annotations

import argparse
import difflib
import json
import shutil
import os
import re
import sys
import tempfile
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable, Sequence

import yaml

DEFAULT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TPM_ROOT = DEFAULT_ROOT / "Технический продакт-менеджмент"
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n?(.*)$", re.S)
SR_RE = re.compile(r"<!--SR:![^,>]*,(\d+),")

CONTENT_KINDS = {
    "theory", "concept", "method", "framework", "practice", "phase", "process", "domain", "tooling",
    "governance", "security", "architecture",
}
DOMAIN_BY_PATH = {
    "Архитектура предприятия": "enterprise-architecture",
    "Машинное обучение и Data Science": "machine-learning",
    "Продуктовая аналитика и бизнес-анализ": "product-analytics",
    "Инженерная база и основы разработки ПО": "software-engineering",
}
DEFAULT_SKIP_PARTS = {"_templates", "_bases", "Inbox", "95 Flashcards", ".obsidian", ".trash"}
REVIEW_FIELDS = ("study_read", "study_practiced", "review_interval_days", "completion_state_auto")


@dataclass
class SyncReport:
    changed: list[str]
    unchanged: int
    skipped: int
    errors: list[str]
    warnings: list[str] = None

    def __post_init__(self):
        if self.warnings is None:
            self.warnings = []


def split_note(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    frontmatter = yaml.safe_load(match.group(1)) or {}
    if not isinstance(frontmatter, dict):
        raise ValueError(f"Frontmatter is not a mapping in {path}")
    return frontmatter, match.group(2)


def dump_frontmatter(frontmatter: dict) -> str:
    return yaml.safe_dump(frontmatter, allow_unicode=True, sort_keys=False, width=1000).strip()


def normalize_tags(raw_tags) -> list[str]:
    if raw_tags is None:
        return []
    if isinstance(raw_tags, str):
        values = re.split(r"[,\s]+", raw_tags)
    elif isinstance(raw_tags, list):
        values = [str(tag) for tag in raw_tags]
    else:
        values = [str(raw_tags)]
    output: list[str] = []
    seen: set[str] = set()
    for value in values:
        tag = value.strip().lstrip("#")
        if tag and tag not in seen:
            seen.add(tag)
            output.append(tag)
    return output


def infer_domain(path: Path, frontmatter: dict) -> str:
    raw = str(frontmatter.get("domain", "")).strip()
    if raw and raw != "cross-domain":
        return raw
    for folder_name, domain in DOMAIN_BY_PATH.items():
        if folder_name in path.parts:
            return domain
    return raw or "cross-domain"


def parse_interval(body: str) -> int:
    intervals = [int(match.group(1)) for match in SR_RE.finditer(body)]
    return max(intervals) if intervals else 0


def compute_completion_state(read: bool, practiced: bool, interval: int) -> str:
    if read and practiced and interval >= 21:
        return "mastered"
    if read and practiced and interval >= 7:
        return "in-review"
    if read and practiced:
        return "practiced"
    if read:
        return "read"
    return "not-started"


def should_skip(path: Path, skip_parts: set[str]) -> bool:
    return any(part in skip_parts for part in path.parts)


def atomic_write_note(path: Path, frontmatter: dict, body: str) -> None:
    text = f"---\n{dump_frontmatter(frontmatter)}\n---\n\n{body.lstrip()}"
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        Path(tmp_name).replace(path)
    finally:
        if Path(tmp_name).exists():
            Path(tmp_name).unlink()


def ensure_tag(tags: list[str], tag: str) -> bool:
    if tag and tag not in tags:
        tags.append(tag)
        return True
    return False


def sync_frontmatter(path: Path, frontmatter: dict, body: str) -> tuple[dict, bool]:
    kind = str(frontmatter.get("kind", "")).strip()
    domain = infer_domain(path, frontmatter)
    interval = parse_interval(body)
    tags = normalize_tags(frontmatter.get("tags"))
    is_flashcard_note = "flashcards" in tags or frontmatter.get("review_type") == "flashcards"
    changed = False

    if is_flashcard_note:
        filtered_tags = [tag for tag in tags if tag != "review" and not tag.startswith("review/")]
        if filtered_tags != tags:
            tags = filtered_tags
            changed = True
        for field in REVIEW_FIELDS:
            if field in frontmatter:
                del frontmatter[field]
                changed = True
        changed |= ensure_tag(tags, domain)

    elif kind in CONTENT_KINDS:
        for tag in (domain, "review", f"review/{domain}", "review/concepts"):
            changed |= ensure_tag(tags, tag)
        if frontmatter.get("study_read") is None:
            frontmatter["study_read"] = False
            changed = True
        if frontmatter.get("study_practiced") is None:
            frontmatter["study_practiced"] = False
            changed = True
        if not frontmatter.get("review_group"):
            frontmatter["review_group"] = frontmatter.get("module", "")
            changed = True
        state = compute_completion_state(bool(frontmatter.get("study_read")), bool(frontmatter.get("study_practiced")), interval)
        if frontmatter.get("review_interval_days") != interval:
            frontmatter["review_interval_days"] = interval
            changed = True
        if frontmatter.get("completion_state_auto") != state:
            frontmatter["completion_state_auto"] = state
            changed = True

    elif kind == "review":
        for tag in (domain, "review", f"review/{domain}", "review/concepts"):
            changed |= ensure_tag(tags, tag)
        if "review_type" not in frontmatter:
            frontmatter["review_type"] = "note-review"
            changed = True
        if not frontmatter.get("review_group"):
            frontmatter["review_group"] = frontmatter.get("module", "Повторение")
            changed = True
        if frontmatter.get("review_interval_days") != interval:
            frontmatter["review_interval_days"] = interval
            changed = True

    if changed:
        frontmatter["domain"] = domain
        frontmatter["tags"] = tags
    return frontmatter, changed


def backup_file(path: Path, root: Path, backup_dir: Path | None) -> None:
    if not backup_dir:
        return
    rel = path.resolve().relative_to(root.resolve()) if path.resolve().is_relative_to(root.resolve()) else Path(path.name)
    target = backup_dir / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, target)


def frontmatter_diff(path: Path, old: dict, new: dict) -> str:
    old_text = dump_frontmatter(old).splitlines(keepends=True)
    new_text = dump_frontmatter(new).splitlines(keepends=True)
    return "".join(difflib.unified_diff(old_text, new_text, fromfile=str(path)+":old", tofile=str(path)+":new"))


def sync_file(path: Path, *, dry_run: bool = False, root: Path | None = None, backup_dir: Path | None = None, show_diff: bool = False) -> bool:
    frontmatter, body = split_note(path)
    if not frontmatter:
        return False
    new_frontmatter, changed = sync_frontmatter(path, dict(frontmatter), body)
    if changed:
        if show_diff:
            print(frontmatter_diff(path, frontmatter, new_frontmatter))
        if not dry_run:
            backup_file(path, root or path.parent, backup_dir)
            atomic_write_note(path, new_frontmatter, body)
    return changed


def iter_notes(root: Path, skip_parts: set[str]) -> Iterable[Path]:
    if not root.exists():
        return []
    return (path for path in sorted(root.rglob("*.md")) if not should_skip(path, skip_parts))


def run_sync(root: Path, *, dry_run: bool, skip_parts: set[str], include_regex: str | None = None, exclude_regex: str | None = None, backup_dir: Path | None = None, show_diff: bool = False) -> SyncReport:
    report = SyncReport(changed=[], unchanged=0, skipped=0, errors=[])
    for path in iter_notes(root, skip_parts):
        rel = str(path.relative_to(root)) if path.is_relative_to(root) else str(path)
        if include_regex and not re.search(include_regex, rel, re.I):
            report.skipped += 1
            continue
        if exclude_regex and re.search(exclude_regex, rel, re.I):
            report.skipped += 1
            continue
        try:
            changed = sync_file(path, dry_run=dry_run, root=root, backup_dir=backup_dir, show_diff=show_diff)
            if changed:
                report.changed.append(str(path))
            else:
                report.unchanged += 1
        except Exception as exc:  # keep automation moving; report at end
            report.errors.append(f"{path}: {exc}")
    return report


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_TPM_ROOT, help="Folder to scan. Default: TPM vault section.")
    parser.add_argument("--dry-run", action="store_true", help="Do not write files.")
    parser.add_argument("--check", action="store_true", help="Exit 1 if changes would be made.")
    parser.add_argument("--json-report", type=Path, help="Write machine-readable report JSON.")
    parser.add_argument("--skip", action="append", default=[], help="Folder name to skip. Can be repeated.")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--include", help="Regex over relative path to include.")
    parser.add_argument("--exclude", help="Regex over relative path to exclude.")
    parser.add_argument("--backup-dir", type=Path, help="Copy changed notes here before writing.")
    parser.add_argument("--diff", action="store_true", help="Print frontmatter diff for each changed file.")
    parser.add_argument("--max-errors", type=int, default=0, help="Exit 3 if errors exceed this number. 0 means any error fails.")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    skip_parts = DEFAULT_SKIP_PARTS | set(args.skip)
    root = args.root.resolve()
    backup_dir = args.backup_dir.resolve() if args.backup_dir else None
    report = run_sync(root, dry_run=args.dry_run or args.check, skip_parts=skip_parts, include_regex=args.include, exclude_regex=args.exclude, backup_dir=backup_dir, show_diff=args.diff)
    payload = asdict(report)
    if args.json_report:
        args.json_report.parent.mkdir(parents=True, exist_ok=True)
        args.json_report.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"review sync: changed={len(report.changed)} unchanged={report.unchanged} skipped={report.skipped} errors={len(report.errors)}")
    if args.verbose or args.dry_run or args.check:
        for path in report.changed:
            print(f"changed: {path}")
        for error in report.errors:
            print(f"error: {error}", file=sys.stderr)
    if len(report.errors) > args.max_errors:
        return 2
    if args.check and report.changed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
