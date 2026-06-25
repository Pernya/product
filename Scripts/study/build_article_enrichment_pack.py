#!/usr/bin/env python3

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import yaml


ROOT = Path(__file__).resolve().parents[2]
TPM_ROOT = ROOT / "Технический продакт-менеджмент"
QUEUE_ROOT = ROOT / "Scripts/study/article_enrichment_queue"
PROMPTS_DIR = QUEUE_ROOT / "prompts"
RESPONSES_DIR = QUEUE_ROOT / "responses"
BACKUPS_DIR = QUEUE_ROOT / "backups"

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n?(.*)$", re.S)
SUMMARY_RE = re.compile(r"^> \[!summary\]\n((?:>.*\n?)*)", re.M)
HEADING_RE = re.compile(r"^##+\s+(.+?)\s*$", re.M)


@dataclass(frozen=True)
class ContextNote:
    label: str
    path: Path
    title: str
    summary: str
    headings: list[str]


def split_note(path: Path) -> tuple[dict, str, str]:
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, text, text
    try:
        frontmatter = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError:
        frontmatter = {}
    body = match.group(2)
    return frontmatter, body, text


def normalize_refs(raw) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, str):
        return [raw]
    if isinstance(raw, list):
        return [str(item).strip() for item in raw if str(item).strip()]
    return []


def normalize_ref_token(ref: str) -> str:
    token = ref.strip().strip('"').strip("'")
    if token.startswith("[[") and token.endswith("]]"):
        token = token[2:-2].strip()
    if "|" in token:
        token = token.split("|", 1)[0].strip()
    if "#" in token:
        token = token.split("#", 1)[0].strip()
    if token.endswith(".md"):
        token = token[:-3]
    return token.strip()


def extract_summary(body: str) -> str:
    match = SUMMARY_RE.search(body)
    if not match:
        return ""
    lines = []
    for raw_line in match.group(1).splitlines():
        line = raw_line.lstrip("> ").strip()
        if line:
            lines.append(line)
    return " ".join(lines).strip()


def extract_headings(body: str, limit: int = 6) -> list[str]:
    return [heading.strip() for heading in HEADING_RE.findall(body)[:limit]]


def safe_slug(text: str) -> str:
    slug = re.sub(r"[^\w\-]+", "-", text, flags=re.U).strip("-").lower()
    return slug or "note"


def should_skip_index(path: Path) -> bool:
    return any(part in {"_templates", "95 Flashcards", "Inbox"} for part in path.parts)


def build_note_index() -> dict[str, list[Path]]:
    index: dict[str, list[Path]] = {}
    for path in sorted(TPM_ROOT.rglob("*.md")):
        if should_skip_index(path):
            continue
        frontmatter, _, _ = split_note(path)
        keys = {
            path.stem,
            path.relative_to(ROOT).with_suffix("").as_posix(),
            path.relative_to(ROOT).as_posix(),
            path.relative_to(TPM_ROOT).with_suffix("").as_posix(),
        }
        title = str(frontmatter.get("title", "")).strip()
        if title:
            keys.add(title)
        for key in keys:
            normalized = normalize_ref_token(key)
            if not normalized:
                continue
            index.setdefault(normalized, []).append(path)
    return index


def resolve_note(ref: str, note_index: dict[str, list[Path]], cache: dict[str, Path | None]) -> Path | None:
    raw_ref = ref.strip()
    if not raw_ref:
        return None
    if raw_ref in cache:
        return cache[raw_ref]

    ref = normalize_ref_token(raw_ref)
    if not ref:
        cache[raw_ref] = None
        return None

    candidates: list[Path] = []
    as_path = ROOT / ref
    with_suffix = ROOT / f"{ref}.md"
    if as_path.exists() and as_path.suffix == ".md":
        candidates.append(as_path.resolve())
    elif with_suffix.exists():
        candidates.append(with_suffix.resolve())

    if not candidates:
        candidates.extend(note_index.get(ref, []))

    resolved = sorted({candidate.resolve() for candidate in candidates}, key=lambda path: (len(path.parts), str(path)))[0] if candidates else None
    cache[raw_ref] = resolved
    return resolved


def build_context_note(label: str, path: Path) -> ContextNote:
    frontmatter, body, _ = split_note(path)
    title = str(frontmatter.get("title") or path.stem)
    return ContextNote(
        label=label,
        path=path,
        title=title,
        summary=extract_summary(body),
        headings=extract_headings(body),
    )


def collect_sibling_context(target_path: Path, seen_paths: set[Path], limit: int = 3) -> list[ContextNote]:
    siblings: list[ContextNote] = []
    for sibling in sorted(target_path.parent.glob("*.md")):
        resolved = sibling.resolve()
        if resolved == target_path.resolve() or resolved in seen_paths or should_skip_index(resolved):
            continue
        siblings.append(build_context_note("same_module", resolved))
        seen_paths.add(resolved)
        if len(siblings) >= limit:
            break
    return siblings


def collect_context(
    frontmatter: dict,
    target_path: Path,
    note_index: dict[str, list[Path]],
    cache: dict[str, Path | None],
) -> tuple[list[ContextNote], list[str]]:
    context_notes: list[ContextNote] = []
    unresolved_refs: list[str] = []
    seen_paths: set[Path] = set()
    for label in ("depends_on", "related"):
        for ref in normalize_refs(frontmatter.get(label)):
            resolved = resolve_note(ref, note_index, cache)
            if not resolved:
                unresolved_refs.append(ref)
                continue
            if not resolved.exists() or resolved.suffix != ".md":
                unresolved_refs.append(ref)
                continue
            if resolved in seen_paths:
                continue
            context_notes.append(build_context_note(label, resolved))
            seen_paths.add(resolved)
    if len(context_notes) < 3:
        context_notes.extend(collect_sibling_context(target_path, seen_paths))
    return context_notes, unresolved_refs


def render_context(notes: Iterable[ContextNote]) -> str:
    chunks: list[str] = []
    for note in notes:
        chunks.append(f"### {note.title}")
        chunks.append(f"- relation: `{note.label}`")
        chunks.append(f"- path: `{note.path}`")
        if note.summary:
            chunks.append(f"- summary: {note.summary}")
        if note.headings:
            chunks.append("- headings:")
            for heading in note.headings:
                chunks.append(f"  - {heading}")
        chunks.append("")
    return "\n".join(chunks).strip()


def build_pack(target_path: Path, note_index: dict[str, list[Path]] | None = None) -> tuple[Path, str]:
    frontmatter, body, full_text = split_note(target_path)
    if note_index is None:
        note_index = build_note_index()
    cache: dict[str, Path | None] = {}
    context_notes, unresolved_refs = collect_context(frontmatter, target_path, note_index, cache)
    title = str(frontmatter.get("title") or target_path.stem)
    prompt_name = f"{safe_slug(target_path.relative_to(ROOT).as_posix())}.prompt.md"
    prompt_path = PROMPTS_DIR / prompt_name

    frontmatter_yaml = yaml.safe_dump(frontmatter, allow_unicode=True, sort_keys=False, width=1000).strip()
    context_block = render_context(context_notes) or "_No resolved context notes._"
    unresolved_block = "\n".join(f"- {ref}" for ref in unresolved_refs) if unresolved_refs else "_None._"
    word_count = len(re.findall(r"\S+", body))

    content = f"""# Article Enrichment Pack

TARGET_PATH: {target_path}
TITLE: {title}

## Objective

Улучшить эту Obsidian-note так, чтобы она стала глубже, яснее и полезнее для студента технического продакт-менеджмента.

## Quality Bar

- Дай более глубокое объяснение, а не поверхностный пересказ.
- Добавь причинно-следственную логику, trade-offs и failure modes.
- Добавь минимум один короткий прикладной кейс или пример.
- Добавь разделы или подпункты про anti-patterns, типовые ошибки команды и вопросы для PM.
- Сохраняй хороший Obsidian-стиль: frontmatter, заголовки, wikilinks, callouts.
- Не придумывай внешние источники и не добавляй ложные цитаты.
- Можно улучшать структуру, но не ломай существующие поля frontmatter без причины.
- Если уместно, усили note для повторения: добавь более точные вопросы, distinctions и operational heuristics.

## Current Note Snapshot

- body word count: `{word_count}`
- resolved context notes: `{len(context_notes)}`
- unresolved refs: `{len(unresolved_refs)}`

## Current Frontmatter

```yaml
{frontmatter_yaml}
```

## Current Note

```markdown
{full_text}
```

## Related Context

{context_block}

## Unresolved References

{unresolved_block}

## Output Contract

Верни полный улучшенный markdown note в следующем формате:

```text
TARGET_PATH: {target_path}
```markdown
<FULL NOTE MARKDOWN WITH FRONTMATTER>
```
```

## Extra Guidance

- Пиши приятным и понятным тоном для студента, но без воды.
- Если note уже содержит PlantUML, не удаляй его без причины; при необходимости можешь улучшить surrounding explanation.
- Если видишь пробел в prerequisite logic, аккуратно добавь bridge между текущей note и зависимыми темами.
"""
    return prompt_path, content


def main() -> None:
    parser = argparse.ArgumentParser(description="Build ChatGPT enrichment prompt packs for Obsidian notes.")
    parser.add_argument("notes", nargs="+", help="Absolute or vault-relative paths to target notes.")
    args = parser.parse_args()

    PROMPTS_DIR.mkdir(parents=True, exist_ok=True)
    RESPONSES_DIR.mkdir(parents=True, exist_ok=True)
    BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
    note_index = build_note_index()
    generated: list[Path] = []

    for raw_note in args.notes:
        path = Path(raw_note)
        if not path.is_absolute():
            path = ROOT / raw_note
        path = path.resolve()
        if not path.exists():
            raise FileNotFoundError(path)
        prompt_path, content = build_pack(path, note_index=note_index)
        prompt_path.write_text(content, encoding="utf-8")
        generated.append(prompt_path)

    print(f"generated {len(generated)} prompt packs")
    for path in generated:
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
