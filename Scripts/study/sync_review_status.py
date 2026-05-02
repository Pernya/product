#!/usr/bin/env python3

from __future__ import annotations

import re
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]
TPM_ROOT = ROOT / "Технический продакт-менеджмент"

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n?(.*)$", re.S)
SR_RE = re.compile(r"<!--SR:![^,]*,(\d+),")

CONTENT_KINDS = {
    "theory",
    "concept",
    "method",
    "framework",
    "practice",
    "phase",
    "process",
    "domain",
    "tooling",
    "governance",
    "security",
    "architecture",
}

DOMAIN_BY_PATH = {
    "Архитектура предприятия": "enterprise-architecture",
    "Машинное обучение и Data Science": "machine-learning",
    "Продуктовая аналитика и бизнес-анализ": "product-analytics",
    "Инженерная база и основы разработки ПО": "software-engineering",
}

SKIP_PARTS = {
    "_templates",
    "_bases",
    "Inbox",
    "95 Flashcards",
}


def split_note(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    frontmatter = yaml.safe_load(match.group(1)) or {}
    body = match.group(2)
    return frontmatter, body


def dump_frontmatter(frontmatter: dict) -> str:
    return yaml.safe_dump(frontmatter, allow_unicode=True, sort_keys=False, width=1000).strip()


def normalize_tags(raw_tags) -> list[str]:
    if raw_tags is None:
        return []
    if isinstance(raw_tags, str):
        return [raw_tags]
    if isinstance(raw_tags, list):
        return [str(tag) for tag in raw_tags if str(tag).strip()]
    return []


def infer_domain(path: Path, frontmatter: dict) -> str:
    raw = str(frontmatter.get("domain", "")).strip()
    if raw and raw != "cross-domain":
        return raw
    for folder_name, domain in DOMAIN_BY_PATH.items():
        if folder_name in path.parts:
            return domain
    return "cross-domain"


def parse_interval(body: str) -> int:
    match = SR_RE.search(body)
    return int(match.group(1)) if match else 0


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


def should_skip(path: Path) -> bool:
    return any(part in SKIP_PARTS for part in path.parts)


def write_note(path: Path, frontmatter: dict, body: str) -> None:
    path.write_text(f"---\n{dump_frontmatter(frontmatter)}\n---\n\n{body.lstrip()}", encoding="utf-8")


def sync_file(path: Path) -> bool:
    frontmatter, body = split_note(path)
    if not frontmatter:
        return False

    kind = str(frontmatter.get("kind", "")).strip()
    domain = infer_domain(path, frontmatter)
    interval = parse_interval(body)
    tags = normalize_tags(frontmatter.get("tags"))
    is_flashcard_note = "flashcards" in tags or frontmatter.get("review_type") == "flashcards"
    changed = False

    def ensure_tag(tag: str) -> None:
        nonlocal changed
        if tag not in tags:
            tags.append(tag)
            changed = True

    if is_flashcard_note:
        filtered_tags = [tag for tag in tags if tag != "review" and not tag.startswith("review/")]
        if filtered_tags != tags:
            tags = filtered_tags
            changed = True
        for field in ("study_read", "study_practiced", "review_interval_days", "completion_state_auto"):
            if field in frontmatter:
                del frontmatter[field]
                changed = True
        ensure_tag(domain)

    elif kind in CONTENT_KINDS:
        ensure_tag(domain)
        ensure_tag("review")
        ensure_tag(f"review/{domain}")
        ensure_tag("review/concepts")
        if "study_read" not in frontmatter:
            frontmatter["study_read"] = False
            changed = True
        if "study_practiced" not in frontmatter:
            frontmatter["study_practiced"] = False
            changed = True
        if "review_group" not in frontmatter or not frontmatter.get("review_group"):
            frontmatter["review_group"] = frontmatter.get("module", "")
            changed = True
        read = bool(frontmatter.get("study_read"))
        practiced = bool(frontmatter.get("study_practiced"))
        state = compute_completion_state(read, practiced, interval)
        if frontmatter.get("review_interval_days") != interval:
            frontmatter["review_interval_days"] = interval
            changed = True
        if frontmatter.get("completion_state_auto") != state:
            frontmatter["completion_state_auto"] = state
            changed = True

    elif kind == "review":
        ensure_tag(domain)
        ensure_tag("review")
        ensure_tag(f"review/{domain}")
        ensure_tag("review/concepts")
        if "review_type" not in frontmatter:
            frontmatter["review_type"] = "note-review"
            changed = True
        if "review_group" not in frontmatter or not frontmatter.get("review_group"):
            frontmatter["review_group"] = frontmatter.get("module", "Повторение")
            changed = True
        if frontmatter.get("review_interval_days") != interval:
            frontmatter["review_interval_days"] = interval
            changed = True

    if changed:
        frontmatter["domain"] = domain
        frontmatter["tags"] = tags
        write_note(path, frontmatter, body)

    return changed


def main() -> None:
    changed_paths: list[Path] = []
    for path in sorted(TPM_ROOT.rglob("*.md")):
        if should_skip(path):
            continue
        if sync_file(path):
            changed_paths.append(path)

    print(f"updated {len(changed_paths)} notes")
    for path in changed_paths:
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
