#!/usr/bin/env python3

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import yaml


ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class DeckConfig:
    glossary_path: Path
    output_dir: Path
    domain_tag: str
    title_prefix: str = "95 Термины - "


CONFIGS = [
    DeckConfig(
        glossary_path=ROOT
        / "Технический продакт-менеджмент/Архитектура предприятия/90 Сервисные материалы/90 Глоссарий.md",
        output_dir=ROOT
        / "Технический продакт-менеджмент/Архитектура предприятия/90 Сервисные материалы/95 Flashcards",
        domain_tag="enterprise-architecture",
    ),
    DeckConfig(
        glossary_path=ROOT
        / "Технический продакт-менеджмент/Машинное обучение и Data Science/90 Сервисные материалы/90 Глоссарий.md",
        output_dir=ROOT
        / "Технический продакт-менеджмент/Машинное обучение и Data Science/90 Сервисные материалы/95 Flashcards",
        domain_tag="machine-learning",
    ),
    DeckConfig(
        glossary_path=ROOT
        / "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/90 Глоссарий.md",
        output_dir=ROOT
        / "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/95 Flashcards",
        domain_tag="product-analytics",
    ),
    DeckConfig(
        glossary_path=ROOT
        / "Технический продакт-менеджмент/Инженерная база и основы разработки ПО/90 Сервисные материалы/90 Глоссарий.md",
        output_dir=ROOT
        / "Технический продакт-менеджмент/Инженерная база и основы разработки ПО/90 Сервисные материалы/95 Flashcards",
        domain_tag="software-engineering",
    ),
]

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n?(.*)$", re.S)
SECTION_RE = re.compile(r"^##\s+(.+?)\s*$", re.M)
LINK_RE = re.compile(r"\[\[[^\]]+\]\]")
TABLE_SEPARATOR_RE = re.compile(r"^\|\s*:?-{3,}")
BULLET_RE = re.compile(r"^-\s+`?(?P<term>[^`—]+?)`?\s+—\s+(?P<definition>.+?)\s*$")


def load_note(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError(f"Frontmatter not found in {path}")
    frontmatter = yaml.safe_load(match.group(1)) or {}
    body = match.group(2)
    return frontmatter, body


def split_sections(body: str) -> dict[str, list[str]]:
    matches = list(SECTION_RE.finditer(body))
    sections: dict[str, list[str]] = {}
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(body)
        title = match.group(1).strip()
        content = body[start:end].strip("\n")
        sections[title] = content.splitlines()
    return sections


def parse_table(lines: Iterable[str]) -> list[dict[str, str]]:
    rows = [line.strip() for line in lines if line.strip().startswith("|")]
    if len(rows) < 3:
        return []
    cards: list[dict[str, str]] = []
    for row in rows[2:]:
        if TABLE_SEPARATOR_RE.match(row):
            continue
        parts = [part.strip() for part in row.strip("|").split("|")]
        if len(parts) < 2:
            continue
        term = clean_inline(parts[0])
        definition = clean_inline(parts[1])
        source_link = first_link(parts[-1]) if len(parts) >= 3 else ""
        extra = clean_inline(parts[2]) if len(parts) >= 4 else ""
        if term and definition:
            cards.append(
                {
                    "term": term,
                    "definition": definition,
                    "source_link": source_link,
                    "extra": extra,
                }
            )
    return cards


def parse_bullets(lines: Iterable[str]) -> list[dict[str, str]]:
    cards: list[dict[str, str]] = []
    for raw_line in lines:
        line = raw_line.strip()
        match = BULLET_RE.match(line)
        if not match:
            continue
        cards.append(
            {
                "term": clean_inline(match.group("term")),
                "definition": clean_inline(match.group("definition")),
                "source_link": "",
                "extra": "",
            }
        )
    return cards


def first_link(text: str) -> str:
    match = LINK_RE.search(text)
    return match.group(0) if match else ""


def clean_inline(text: str) -> str:
    cleaned = re.sub(r"\s+", " ", text.replace("<br>", " ").replace("<br/>", " ").replace("<br />", " "))
    return cleaned.strip()


def safe_filename(name: str) -> str:
    return name.replace("/", " - ").replace(":", " - ").strip()


def dump_frontmatter(frontmatter: dict) -> str:
    return yaml.safe_dump(frontmatter, allow_unicode=True, sort_keys=False, width=1000).strip()


def build_note(frontmatter: dict, section_title: str, cards: list[dict[str, str]], config: DeckConfig) -> str:
    note_title = f"{config.title_prefix}{section_title}"
    note_frontmatter = {
        "title": note_title,
        "kind": "review",
        "review_type": "flashcards",
        "module": "Сервисные материалы",
        "domain": config.domain_tag,
        "learning_stage": "review",
        "pm_value": frontmatter.get("pm_value", "high"),
        "source_note": "[[90 Глоссарий]]",
        "review_group": section_title,
        "cards_total": len(cards),
        "tags": [
            "technical-product-management",
            config.domain_tag,
            "review",
            "flashcards",
            f"flashcards/{config.domain_tag}",
            "flashcards/terms",
        ],
    }

    lines = [
        f"# {note_title}",
        "",
        "> [!summary]",
        f'> Короткая колода по блоку "{section_title}". Отвечай вслух, потом сверяй определение и открывай опорную note, если контекст расплылся.',
        "",
        "## Карточки",
        "",
    ]

    for card in cards:
        lines.append(f'{card["term"]}::{card["definition"]}')
        if card["extra"]:
            lines.append(f'- Почему важно: {card["extra"]}')
        if card["source_link"]:
            lines.append(f'- Опорная заметка: {card["source_link"]}')
        lines.append("")

    lines.extend(
        [
            "## Как повторять",
            "- Делай быстрый проход без подсказки.",
            "- Если определение размылось, открывай опорную заметку сразу после ответа.",
            "- Не заучивай формулировку дословно: цель в понимании смысла и контекста.",
            "",
            "%% generated by Scripts/study/generate_term_flashcards.py %%",  # keep this idempotent
            "",
        ]
    )

    return f"---\n{dump_frontmatter(note_frontmatter)}\n---\n\n" + "\n".join(lines)


def generate_for_config(config: DeckConfig) -> list[Path]:
    frontmatter, body = load_note(config.glossary_path)
    sections = split_sections(body)
    config.output_dir.mkdir(parents=True, exist_ok=True)

    generated_paths: list[Path] = []
    for section_title, section_lines in sections.items():
        if section_title in {"Как пользоваться", "Связанные заметки", "Термины"}:
            cards = parse_table(section_lines) or parse_bullets(section_lines)
        else:
            cards = parse_table(section_lines) or parse_bullets(section_lines)
        if not cards:
            continue
        note_name = f"{config.title_prefix}{safe_filename(section_title)}.md"
        note_path = config.output_dir / note_name
        note_path.write_text(build_note(frontmatter, section_title, cards, config), encoding="utf-8")
        generated_paths.append(note_path)

    expected_names = {path.name for path in generated_paths}
    for existing in config.output_dir.glob(f"{config.title_prefix}*.md"):
        if existing.name not in expected_names:
            existing.unlink()

    return generated_paths


def main() -> None:
    created: list[Path] = []
    for config in CONFIGS:
        created.extend(generate_for_config(config))
    print(f"generated {len(created)} flashcard notes")
    for path in created:
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
