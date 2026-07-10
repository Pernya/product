#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import shutil
import sys
import tempfile
import textwrap
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo


SCRIPT_DIR = Path(__file__).resolve().parent
VAULT_ROOT = Path(os.getenv("OBSIDIAN_VAULT", str(SCRIPT_DIR.parents[1]))).resolve()
TPM_ROOT = VAULT_ROOT / "Технический продакт-менеджмент"
SOURCE_ROOT = TPM_ROOT / "_source" / "ucp-site"
DEFAULT_OUTPUT_ROOT = VAULT_ROOT / "Scripts" / "webapp" / "ucp-miniapp"
CANONICAL_APP_ROOT = DEFAULT_OUTPUT_ROOT
LOCAL_TZ = ZoneInfo(os.getenv("AUTOPILOT_TIMEZONE", "Europe/Moscow"))

sys.path.insert(0, str(SCRIPT_DIR))
import personal_autopilot as pa  # noqa: E402


DISCIPLINES: list[dict[str, str]] = [
    {
        "slug": "sap",
        "short": "САП",
        "title": "Совершенствование архитектуры предприятия",
        "description": "Архитектурные практики, модели, TOGAF, ArchiMate и управление трансформацией предприятия.",
        "base_glob": "downloads__sap__baza-znaniy-sap.md",
        "rag_glob": "downloads__sap__rag-dannye-sap.md",
        "color": "#b8792f",
    },
    {
        "slug": "mucp",
        "short": "МУЦП",
        "title": "Модели управления цифровым продуктом",
        "description": "Продуктовые модели, discovery, JTBD, метрики, гипотезы, backlog и принятие решений.",
        "base_glob": "downloads__mucp__baza-znaniy-mucp.md",
        "rag_glob": "downloads__mucp__rag-dannye-i-formuly-mucp.md",
        "color": "#2f7d6f",
    },
    {
        "slug": "lowcode",
        "short": "Low Code",
        "title": "Low-code разработка",
        "description": "Платформы, n8n, интеграции, RAG и production-ready автоматизация без лишнего кода.",
        "base_glob": "downloads__lowcode__baza-znaniy-low-code.md",
        "rag_glob": "downloads__lowcode__baza-znaniy-low-code-rag.md",
        "color": "#5c6d2d",
    },
    {
        "slug": "dev",
        "short": "Dev",
        "title": "Разработка ПО",
        "description": "Инженерные практики, SDLC, архитектура, API, тестирование, DevOps и эксплуатация.",
        "base_glob": "downloads__dev__baza-znaniy-razrabotka-po.md",
        "rag_glob": "downloads__dev__voprosy-i-otvety-razrabotka-po.md",
        "color": "#335e91",
    },
    {
        "slug": "cbm",
        "short": "ЦБМ",
        "title": "Цифровые бизнес-модели",
        "description": "Платформы, экосистемы, AI-модели, подписки, маркетплейсы и цифровая трансформация.",
        "base_glob": "downloads__cbm__baza-znaniy-cbm.md",
        "rag_glob": "downloads__cbm__rag-dannye-cbm.md",
        "color": "#8b4d57",
    },
    {
        "slug": "leadership",
        "short": "Лидерство",
        "title": "Лидерство в корпоративной среде",
        "description": "Лидерство, власть, доверие, психологическая безопасность, EI, dark side и IT-команды.",
        "base_glob": "downloads__leadership__baza-znaniy-liderstvo.md",
        "rag_glob": "downloads__leadership__rag-dannye-liderstvo.md",
        "color": "#6d4e8e",
    },
]

DISCIPLINE_SOURCE_DIRS: dict[str, str] = {
    "sap": "ВШЭ/Архитектура предприятия",
    "mucp": "ВШЭ/Модели управления цифровым продуктом",
    "lowcode": "ВШЭ/Основы разработки ПО",
    "dev": "ВШЭ/Основы разработки ПО",
    "cbm": "ВШЭ/Цифровые бизнес-модели",
    "leadership": "ВШЭ/Лидерство в корпоративной среде",
}

COURSE_ROOTS = [TPM_ROOT / "ВШЭ", TPM_ROOT / "Бауманка"]
SKIP_COURSE_NAMES = {"Навигация"}
SKIP_NOTE_PARTS = {
    "_assets",
    "_bases",
    "_source",
    "07 Capture Drafts",
    "09 Capture Drafts",
    "06 Capture Drafts",
    "90 Сервисные материалы",
    "Источники",
}
COURSE_COLORS = [
    "#8f4d28",
    "#2f7d6f",
    "#335e91",
    "#8b4d57",
    "#6d4e8e",
    "#5c6d2d",
    "#9d3c36",
    "#5e6f91",
    "#8a6f2f",
    "#476f5f",
]
SECTION_FOLDER_PRIORITY = {
    "Навигация": 0,
    "Темы": 1,
    "Основы": 1,
    "Основы продукта": 1,
    "Метрики и аналитика": 1,
    "Эксперименты и причинность": 1,
    "Приоритизация и roadmap": 1,
    "Практика": 2,
    "Практика и повторение": 2,
    "Задания и кейсы": 2,
    "Экзамен": 3,
    "Повторение": 3,
    "Справочник": 4,
}


def now_local() -> datetime:
    return datetime.now(LOCAL_TZ)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def write_text_atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        handle.write(content)
        temp_path = Path(handle.name)
    temp_path.replace(path)
    path.chmod(0o644)


def write_json(path: Path, payload: Any) -> None:
    write_text_atomic(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def preserve_or_seed_asset(target: Path, relative_path: Path, fallback: str) -> None:
    """Keep the maintained UI shell while refreshing generated course data."""
    if target.exists():
        return
    canonical = CANONICAL_APP_ROOT / relative_path
    if canonical.exists() and canonical.resolve() != target.resolve():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(canonical, target)
        return
    write_text_atomic(target, fallback)


def newest_source(filename: str) -> Path | None:
    if not filename:
        return None
    matches = sorted((path for path in SOURCE_ROOT.glob(f"*/{filename}") if path.is_file()), key=lambda path: path.parent.name)
    return matches[-1] if matches else None


def strip_frontmatter(text: str) -> str:
    if not text.startswith("---\n"):
        return text
    end = text.find("\n---\n", 4)
    if end == -1:
        return text
    return text[end + 5 :]


def slugify(value: str, limit: int = 80) -> str:
    normalized = re.sub(r"[^\w\s-]+", " ", value, flags=re.UNICODE)
    normalized = re.sub(r"\s+", "-", normalized, flags=re.UNICODE).strip("-_ ").lower()
    return (normalized[:limit] or "item").strip("-")


def clean_inline(text: str) -> str:
    text = re.sub(r"\[\[([^|\]]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"[*_#>]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


SERVICE_SECTION_RE = re.compile(
    r"^##\s+(Источники|Связанные\s+(?:notes|заметки)|Инфографика|Опорные\s+слайды|"
    r"Диаграмм[аы]|Схема(?:\s|$)|Review prompts)\b",
    re.I,
)
SERVICE_NOTE_NAME_RE = re.compile(
    r"(доска|kanban|источники|правила структуры|assignment board|output workbench|active drafts|"
    r"карточки ispring)",
    re.I,
)
SERVICE_SECTION_FOLDERS = {"Навигация", "Библиотека и ресурсы", "Повторение"}
CORE_SECTION_FOLDERS = {
    "Темы",
    "Основы",
    "Основы продукта",
    "Метрики и аналитика",
    "Эксперименты и причинность",
    "Приоритизация и roadmap",
    "Процессы и delivery",
    "Практика",
    "Практика и экзамен",
    "Задания и кейсы",
    "Classical ML",
    "Data Layer",
    "Deep Learning",
    "MLOps",
}


def strip_plantuml_blocks(markdown: str) -> str:
    text = re.sub(r"```(?:plantuml|puml)\s*[\s\S]*?```", "", markdown, flags=re.I)
    return re.sub(r"@startuml[\s\S]*?@enduml", "", text, flags=re.I)


def clean_heading_text(text: str) -> str:
    text = re.sub(r"^[\s#>*`]+", "", text.strip())
    text = re.sub(r"^[^\wА-Яа-яЁё0-9]+", "", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def normalize_double_quote_bold(text: str) -> str:
    text = re.sub(r'""([^"\n]{2,120})""', r"**\1**", text)
    return re.sub(r'""([^"\n]{2,120})(?=[\s,.;:!?)]|$)', r"**\1**", text)


def strip_service_sections(markdown: str) -> str:
    lines = markdown.splitlines()
    kept: list[str] = []
    skipping = False
    for line in lines:
        if re.match(r"^##\s+", line):
            skipping = bool(SERVICE_SECTION_RE.match(line))
            if skipping:
                continue
        if not skipping:
            kept.append(line)
    return "\n".join(kept)


def normalize_web_markdown(text: str, *, strip_title: bool = True) -> str:
    text = strip_frontmatter(text).replace("\r\n", "\n")
    text = re.sub(r"<!--[\s\S]*?-->", "", text)
    text = strip_plantuml_blocks(text)
    text = strip_service_sections(text)
    text = re.sub(r"!\[\[[^\]]+\]\]\s*", "", text)
    text = re.sub(r"\[\[([^|\]]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", lambda match: Path(match.group(1)).name, text)
    text = normalize_double_quote_bold(text)

    normalized: list[str] = []
    title_stripped = False
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()
        if strip_title and not title_stripped and stripped.startswith("# "):
            title_stripped = True
            continue
        if stripped.startswith("> [!"):
            tail = re.sub(r"^>\s*\[![^\]]+\]\+?\s*", "", stripped).strip()
            if tail:
                normalized.append(f"> {tail}")
            continue
        line = re.sub(r"^>\s*\[![^\]]+\]\+?\s*", "> ", line)
        if re.match(r"^\s*---+\s*$", line):
            continue
        if re.match(r"^\s*source:\s+", line, flags=re.I):
            continue
        definition = re.match(r"^([^:\n]{2,80})::\s*(.+)$", stripped)
        if definition:
            term = clean_heading_text(definition.group(1))
            answer = definition.group(2).strip()
            if term and answer:
                normalized.append(f"- **{term}:** {answer}")
            continue
        heading = re.match(r"^(#{1,6})\s+(.+)$", line)
        if heading:
            level = max(3, min(5, len(heading.group(1)) + 1))
            normalized.append(f"{'#' * level} {clean_heading_text(heading.group(2))}")
            continue
        normalized.append(line)

    text = "\n".join(normalized)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def section_title_from_note(path: Path, course_dir: Path, raw: str) -> str:
    heading = path.stem
    for line in strip_frontmatter(raw).splitlines():
        if line.startswith("# "):
            heading = line[2:].strip() or heading
            break
    heading = clean_heading_text(heading)
    rel = path.relative_to(course_dir)
    folder = rel.parts[0] if len(rel.parts) > 1 else "Материал"
    if folder in SERVICE_SECTION_FOLDERS:
        return heading
    return f"{folder} · {heading}" if folder != heading else heading


def is_learning_note(path: Path, course_dir: Path) -> bool:
    rel = path.relative_to(course_dir)
    first = rel.parts[0] if rel.parts else ""
    if first in SERVICE_SECTION_FOLDERS:
        return False
    if SERVICE_NOTE_NAME_RE.search(path.stem):
        return False
    if "Output Workbench" in rel.parts:
        return False
    if first in CORE_SECTION_FOLDERS:
        return True
    return len(rel.parts) == 1 and not SERVICE_NOTE_NAME_RE.search(path.stem)


def excerpt(markdown: str, max_len: int = 180) -> str:
    lines: list[str] = []
    for raw in markdown.splitlines():
        line = clean_inline(raw)
        if not line or line.startswith("|") or line == "---":
            continue
        lines.append(line)
        if sum(len(item) for item in lines) >= max_len:
            break
    text = " ".join(lines)
    if len(text) > max_len:
        return text[: max_len - 1].rstrip() + "…"
    return text


def parse_markdown_document(text: str) -> dict[str, Any]:
    text = strip_service_sections(strip_plantuml_blocks(strip_frontmatter(text))).strip()
    lines = text.splitlines()
    title = "Материал"
    if lines and lines[0].startswith("# "):
        title = clean_heading_text(lines[0][2:].strip())
        lines = lines[1:]

    h2_positions: list[tuple[int, str]] = []
    for idx, line in enumerate(lines):
        match = re.match(r"^##\s+(.+?)\s*$", line)
        if match:
            h2_positions.append((idx, match.group(1).strip()))

    intro_lines = lines[: h2_positions[0][0]] if h2_positions else lines[:]
    sections: list[dict[str, Any]] = []
    for number, (start, heading) in enumerate(h2_positions, 1):
        end = h2_positions[number][0] if number < len(h2_positions) else len(lines)
        body_lines = lines[start + 1 : end]
        body = normalize_web_markdown("\n".join(body_lines).strip(), strip_title=False)
        subsections = [clean_heading_text(match.group(1).strip()) for line in body.splitlines() if (match := re.match(r"^#{3,5}\s+(.+?)\s*$", line))]
        section_id = f"s{number}"
        sections.append(
            {
                "id": section_id,
                "number": number,
                "title": clean_heading_text(heading),
                "summary": excerpt(body),
                "subsections": subsections[:24],
                "markdown": body,
                "plain": clean_inline(body)[:12_000],
            }
        )
    if not sections:
        body = normalize_web_markdown("\n".join(lines).strip(), strip_title=False)
        sections.append(
            {
                "id": "s1",
                "number": 1,
                "title": title,
                "summary": excerpt(body),
                "subsections": [],
                "markdown": body,
                "plain": clean_inline(body)[:12_000],
            }
        )
    return {
        "title": title,
        "intro": normalize_web_markdown("\n".join(intro_lines).strip(), strip_title=False),
        "intro_plain": clean_inline(normalize_web_markdown("\n".join(intro_lines).strip(), strip_title=False))[:6_000],
        "sections": sections,
        "section_count": len(sections),
    }


def course_short(title: str) -> str:
    known = {
        "Архитектор данных": "Data",
        "Архитектура предприятия": "САП",
        "Инновационное лидерство": "ИнЛид",
        "Лидерство в корпоративной среде": "Лидерство",
        "Маркетинг и запуск цифровых продуктов": "Маркетинг",
        "Модели управления цифровым продуктом": "МУЦП",
        "Наука о данных для бизнеса": "DS",
        "Основы проведения продуктовых исследований": "Исслед.",
        "Основы разработки ПО": "Dev",
        "Продуктовая аналитика": "ПА",
        "Техноброкер": "Техно",
        "Управление портфелем проектов": "Портфель",
        "Управление распределенными командами": "Команды",
        "UX-UI аналитика цифровых продуктов": "UX/UI",
        "Цифровые бизнес-модели": "ЦБМ",
    }
    if title in known:
        return known[title]
    words = re.findall(r"[\w]+", title, flags=re.UNICODE)
    return "".join(word[0].upper() for word in words[:3])[:8] or title[:8]


def course_description(course_dir: Path) -> str:
    provider = course_dir.parent.name
    return f"{provider}: материалы, темы, практика, повторение и навигация из Obsidian vault."


def course_slug(course_dir: Path) -> str:
    rel = course_dir.relative_to(TPM_ROOT).as_posix()
    digest = hashlib.sha1(rel.encode("utf-8")).hexdigest()[:6]
    return f"{slugify(rel, 54)}-{digest}"


def iter_course_dirs() -> list[Path]:
    dirs: list[Path] = []
    for root in COURSE_ROOTS:
        if not root.exists():
            continue
        for child in sorted(path for path in root.iterdir() if path.is_dir()):
            if child.name.startswith("_") or child.name in SKIP_COURSE_NAMES:
                continue
            if any(path.is_file() for path in child.rglob("*.md")):
                dirs.append(child)
    return dirs


def note_priority(path: Path, course_dir: Path) -> tuple[int, str]:
    rel = path.relative_to(course_dir)
    first = rel.parts[0] if rel.parts else ""
    return (SECTION_FOLDER_PRIORITY.get(first, 9), rel.as_posix().lower())


def is_exportable_note(path: Path, course_dir: Path) -> bool:
    try:
        rel = path.relative_to(course_dir)
    except ValueError:
        return False
    if any(part in SKIP_NOTE_PARTS or part.startswith(".") for part in rel.parts):
        return False
    if path.name.startswith("."):
        return False
    return True


def build_vault_course_document(course_dir: Path, max_sections: int = 96) -> dict[str, Any]:
    all_notes = sorted(
        (path for path in course_dir.rglob("*.md") if is_exportable_note(path, course_dir)),
        key=lambda path: note_priority(path, course_dir),
    )
    notes = [path for path in all_notes if is_learning_note(path, course_dir)]
    intro_path = next(
        (
            path
            for path in all_notes
            if path.parent.name == "Навигация" and ("Карта курса" in path.name or "Обзор" in path.name)
        ),
        next((path for path in all_notes if "Карта курса" in path.name or "Обзор" in path.name), all_notes[0] if all_notes else None),
    )
    intro = read_text(intro_path) if intro_path else ""
    sections: list[dict[str, Any]] = []
    for path in notes[:max_sections]:
        raw = strip_frontmatter(read_text(path)).strip()
        body = normalize_web_markdown(raw, strip_title=True)[:24_000]
        if len(clean_inline(body)) < 80:
            continue
        number = len(sections) + 1
        sections.append(
            {
                "id": f"s{number}",
                "number": number,
                "title": section_title_from_note(path, course_dir, raw),
                "summary": excerpt(body),
                "subsections": [
                    clean_heading_text(match.group(1).strip())
                    for line in body.splitlines()
                    if (match := re.match(r"^#{3,5}\s+(.+?)\s*$", line))
                ][:24],
                "markdown": body,
                "plain": clean_inline(body)[:12_000],
            }
        )
    if not sections:
        return parse_markdown_document("")
    return {
        "title": course_dir.name,
        "intro": normalize_web_markdown(intro, strip_title=True)[:18_000],
        "intro_plain": clean_inline(normalize_web_markdown(intro, strip_title=True))[:6_000],
        "sections": sections,
        "section_count": len(sections),
    }


def discovered_disciplines() -> list[dict[str, str]]:
    known_dirs = {value for value in DISCIPLINE_SOURCE_DIRS.values()}
    result: list[dict[str, str]] = []
    for index, course_dir in enumerate(iter_course_dirs()):
        rel = course_dir.relative_to(TPM_ROOT).as_posix()
        if rel in known_dirs:
            continue
        result.append(
            {
                "slug": course_slug(course_dir),
                "short": course_short(course_dir.name),
                "title": course_dir.name,
                "description": course_description(course_dir),
                "base_glob": "",
                "rag_glob": "",
                "color": COURSE_COLORS[index % len(COURSE_COLORS)],
                "course_dir": rel,
            }
        )
    return result


def discipline_for_card(path: Path) -> str | None:
    text = str(path)
    stem = path.stem.lower()
    if "Архитектура предприятия" in text:
        return "sap"
    if "Модели управления цифровым продуктом" in text:
        return "mucp"
    if "Цифровые бизнес-модели" in text:
        return "cbm"
    if "Лидерство в корпоративной среде" in text:
        return "leadership"
    if "Low Code" in text or "low code" in stem or "low-code" in stem:
        return "lowcode"
    if "Основы разработки ПО" in text:
        return "dev"
    if "Продуктовая аналитика/90 Сервисные материалы/95 Flashcards" in text:
        return "mucp"
    return None


def card_kind(path: Path) -> str:
    name = path.name.lower()
    if "экзамен" in name or "test bank" in name or "вопрос" in name:
        return "exam"
    return "term"


def clean_card_answer(value: str, max_len: int = 700) -> str:
    text = normalize_web_markdown(value, strip_title=False)
    text = re.sub(r"\s*source:\s+.*$", "", text, flags=re.I | re.M)
    text = clean_inline(text)
    if len(text) > max_len:
        return text[: max_len - 1].rstrip() + "…"
    return text


QUESTION_START_RE = re.compile(r"^(что|как|почему|чем|когда|зачем|какой|какая|какие|сколько|где)\b", re.I)


def should_keep_card(term: str, answer: str) -> bool:
    term = clean_inline(term)
    answer = clean_card_answer(answer)
    bad_terms = {
        "что считает",
        "ошибка",
        "пример",
        "вывод",
        "итог",
        "задание",
        "задача",
        "контекст",
        "дедлайн",
        "переменные",
        "ориентир",
        "слабая",
        "сильная",
        "низкая",
        "высокая",
        "важно",
        "акцент",
        "частая ошибка",
        "практическое продолжение главы",
        "главный тезис",
        "ключевая идея",
        "основная логика",
    }
    if len(term) < 3 or len(term) > 140:
        return False
    if term.lower().strip(" ?.!:;") in bad_terms:
        return False
    if len(answer) < 12:
        return False
    if re.search(r"\b(дедлайн|срок сдачи|generated-by|source)\b", term, flags=re.I):
        return False
    if re.search(r"\b(raw text|закрытые primary sources|исходных capture notes)\b", answer, flags=re.I):
        return False
    if re.fullmatch(r"[●➔•\-\s]+.*", term):
        return False
    return True


def default_card_question(card: dict[str, Any]) -> str:
    explicit = clean_inline(str(card.get("question") or ""))
    if explicit:
        return explicit if explicit.endswith("?") else explicit
    term = clean_heading_text(str(card.get("term") or "")).strip()
    topic = clean_heading_text(str(card.get("section_title") or card.get("topic") or "теме"))
    if not term:
        return "Выберите правильный ответ"
    if term.endswith("?"):
        return term
    if QUESTION_START_RE.match(term):
        return f"{term}?"
    if re.fullmatch(r"[A-ZА-ЯЁ0-9][A-Za-zА-Яа-яЁё0-9+./-]{1,24}", term):
        return f"Что такое {term}?"
    if len(term.split()) <= 2:
        return f"Что означает «{term}» в теме «{topic}»?"
    return f"Как объяснить «{term}» в теме «{topic}»?"


def course_dir_for_item(item: dict[str, str]) -> Path:
    return TPM_ROOT / item.get("course_dir", DISCIPLINE_SOURCE_DIRS.get(item["slug"], ""))


def export_cards_for_disciplines(discipline_items: list[dict[str, str]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {item["slug"]: [] for item in discipline_items}
    card_paths = sorted(path for path in TPM_ROOT.rglob("95*.md") if path.is_file())
    for path in card_paths:
        slug = discipline_for_card(path)
        if not slug or slug not in grouped:
            continue
        for card in pa.parse_flashcard_cards(path):
            if should_keep_card(str(card.get("term", "")), str(card.get("answer", ""))):
                grouped[slug].append({**card, "kind": card_kind(path), "source_path": str(path.relative_to(VAULT_ROOT))})

    for item in discipline_items:
        slug = item["slug"]
        course_dir = course_dir_for_item(item)
        if not course_dir.exists():
            continue
        term_notes = sorted(
            path
            for path in course_dir.rglob("*.md")
            if path.is_file() and path.parent.name == "Повторение" and "Термины" in path.stem
        )
        for path in term_notes:
            for card in pa.parse_flashcard_cards(path):
                if should_keep_card(str(card.get("term", "")), str(card.get("answer", ""))):
                    grouped[slug].append(
                        {
                            **card,
                            "kind": "term",
                            "subject": item["title"],
                            "topic": path.stem.replace("Термины - ", "").strip() or item["title"],
                            "source_path": str(path.relative_to(VAULT_ROOT)),
                        }
                    )
    return grouped


def first_sentence(text: str, max_len: int = 420) -> str:
    plain = clean_inline(text)
    parts = re.split(r"(?<=[.!?])\s+", plain)
    value = " ".join(part for part in parts[:2] if part).strip() or plain
    if len(value) > max_len:
        value = value[: max_len - 1].rstrip() + "…"
    return value


def card_from_section(
    slug: str,
    item_title: str,
    section: dict[str, Any],
    term: str,
    answer: str,
    *,
    kind: str = "term",
    question: str = "",
) -> dict[str, Any] | None:
    term = clean_heading_text(term)
    answer = clean_card_answer(answer)
    if not should_keep_card(term, answer):
        return None
    section_title = str(section.get("title") or "Тема")
    return {
        "term": term,
        "answer": answer,
        "source": f"{slug}:{section.get('id', '')}:{term}",
        "source_link": "",
        "source_path": "",
        "subject": item_title,
        "topic": section_title,
        "section_id": section.get("id", ""),
        "section_title": section_title,
        "kind": kind,
        "question": question or f"Что означает «{term}» в теме «{section_title}»?",
    }


def definition_cards_from_section(slug: str, item_title: str, section: dict[str, Any], limit: int = 2) -> list[dict[str, Any]]:
    cards: list[dict[str, Any]] = []
    for line in str(section.get("markdown") or "").splitlines():
        stripped = line.strip()
        if "|" in stripped:
            continue
        candidates = [
            re.match(r"^-\s+\*\*([^:*]{3,90}):\*\*\s+(.+)$", stripped),
            re.match(r"^\*\*([^*]{3,90})\*\*\s+[—-]\s+(.+)$", stripped),
            re.match(r"^([A-ZА-ЯЁ][^:.\n]{3,90})\s+[—-]\s+(.{24,})$", stripped),
        ]
        match = next((candidate for candidate in candidates if candidate), None)
        if not match:
            continue
        card = card_from_section(slug, item_title, section, match.group(1), match.group(2))
        if card:
            cards.append(card)
        if len(cards) >= limit:
            break
    return cards


def generated_section_cards(slug: str, item_title: str, document: dict[str, Any], existing_count: int) -> list[dict[str, Any]]:
    sections = document.get("sections") or []
    if not sections:
        return []
    target_count = min(220, max(18, len(sections) * 2))
    needed = max(0, target_count - existing_count)
    if needed <= 0:
        return []
    cards: list[dict[str, Any]] = []
    for section in sections:
        cards.extend(definition_cards_from_section(slug, item_title, section, limit=2))
        if len(cards) >= needed:
            break
        summary = first_sentence(str(section.get("summary") or section.get("plain") or ""))
        if re.search(r"\b(raw text|capture notes|primary sources|локальная сводка)\b", summary, flags=re.I):
            continue
        term = str(section.get("title") or "Тема")
        if re.search(r"\b(автопрактика|домашние задания|чеклист освоения)\b", term, flags=re.I):
            continue
        card = card_from_section(
            slug,
            item_title,
            section,
            term,
            summary,
            kind="exam",
            question=f"Какой главный смысл раздела «{term}»?",
        )
        if card:
            cards.append(card)
        if len(cards) >= needed:
            break
    return cards[:needed]


def match_text(value: str) -> str:
    return re.sub(r"\s+", " ", clean_inline(value).lower()).strip()


def attach_section_links(cards: list[dict[str, Any]], document: dict[str, Any]) -> list[dict[str, Any]]:
    sections = document.get("sections") or []
    section_payload = [
        {
            "id": section.get("id", ""),
            "title": str(section.get("title") or ""),
            "haystack": match_text(f"{section.get('title', '')} {section.get('summary', '')} {section.get('plain', '')[:6000]}"),
        }
        for section in sections
    ]
    def fallback_section(card: dict[str, Any]) -> dict[str, str] | None:
        if not section_payload:
            return None
        topic = match_text(str(card.get("topic") or ""))
        kind = str(card.get("kind") or "")
        if "термин" in topic or "глоссар" in topic or kind == "term":
            match = next((section for section in section_payload if re.search(r"глоссар|термин|справочник", section["title"], re.I)), None)
            if match:
                return match
        if "экзам" in topic or "вопрос" in topic or kind == "exam":
            match = next((section for section in section_payload if re.search(r"экзам|вопрос|шпаргал|контроль", section["title"], re.I)), None)
            if match:
                return match
        return section_payload[0]

    for card in cards:
        if card.get("section_id") or not section_payload:
            continue
        term = match_text(str(card.get("term") or ""))
        topic = match_text(str(card.get("topic") or ""))
        best: tuple[int, dict[str, str] | None] = (0, None)
        for section in section_payload:
            score = 0
            if term and term in section["haystack"]:
                score += 60
            topic_words = [word for word in re.findall(r"[a-zа-яё0-9]{4,}", topic, flags=re.I) if len(word) > 3]
            if topic_words:
                score += sum(8 for word in topic_words[:6] if word in section["haystack"])
            if score > best[0]:
                best = (score, section)
        if best[1] and best[0] >= 16:
            card["section_id"] = best[1]["id"]
            card["section_title"] = best[1]["title"]
        else:
            fallback = fallback_section(card)
            if fallback:
                card["section_id"] = fallback["id"]
                card["section_title"] = fallback["title"]
    return cards


def fallback_distractors(target: str) -> list[str]:
    if pa.is_review_acronym(target):
        if re.search(r"[А-ЯЁ]", target):
            return ["ОС", "СУБД", "ИПР", "ЦА", "ДЗ", "ИИ"]
        return ["API", "SQL", "CRM", "SLA", "ETL", "KPI", "MVP", "LTV"]
    if re.search(r"[А-Яа-яЁё]", target):
        return ["метрика", "гипотеза", "сегмент", "ценность", "модель", "процесс", "риск", "контроль"]
    return ["metric", "hypothesis", "segment", "workflow", "model", "risk", "value", "control"]


BAD_DISTRACTOR_WORDS = {
    "это",
    "этот",
    "эта",
    "эти",
    "из-за",
    "когда",
    "почему",
    "какой",
    "какая",
    "какие",
    "сколько",
}


def ensure_four_choices(choices: list[dict[str, str]], target: str, seed: str, answer: str = "") -> list[dict[str, str]]:
    normalized_target = pa.normalize_review_token(target).lower()
    answer_tokens = [pa.normalize_review_token(token).lower() for token in pa.review_tokens(answer)]
    leading_answer_token = answer_tokens[0] if answer_tokens else ""
    filter_leading_answer_token = bool(leading_answer_token and re.search(r"[а-яё]", leading_answer_token, re.I))
    deduped: list[dict[str, str]] = []
    seen: set[str] = set()
    for choice in choices:
        answer = str(choice.get("answer") or "").strip()
        key = pa.normalize_review_token(answer).lower()
        if not answer or key in seen:
            continue
        if choice.get("correct") != "true" and key in BAD_DISTRACTOR_WORDS:
            continue
        if choice.get("correct") != "true" and filter_leading_answer_token and key == leading_answer_token:
            continue
        deduped.append({"answer": answer, "correct": str(choice.get("correct") == "true").lower()})
        seen.add(key)
    if not any(choice["correct"] == "true" for choice in deduped):
        deduped.append({"answer": target, "correct": "true"})
        seen.add(normalized_target)
    for option in fallback_distractors(target):
        key = pa.normalize_review_token(option).lower()
        if key == normalized_target or key in seen:
            continue
        deduped.append({"answer": option, "correct": "false"})
        seen.add(key)
        if len(deduped) >= 4:
            break
    deduped = deduped[:4]
    deduped.sort(key=lambda choice: hashlib.sha1(f"{seed}|{choice['answer']}".encode("utf-8")).hexdigest())
    return [
        {"label": label, "answer": choice["answer"], "correct": choice["correct"]}
        for label, choice in zip(["А", "Б", "В", "Г"], deduped)
    ]


def finalize_cards(slug: str, cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cleaned: list[dict[str, Any]] = []
    seen: set[str] = set()
    for card in cards:
        term = clean_heading_text(str(card.get("term") or ""))
        answer = clean_card_answer(str(card.get("answer") or ""))
        if not should_keep_card(term, answer):
            continue
        key = hashlib.sha1(
            f"{slug}|{card.get('source') or card.get('source_path') or card.get('section_id')}|{term}|{answer}".encode("utf-8")
        ).hexdigest()
        if key in seen:
            continue
        seen.add(key)
        cleaned.append({**card, "term": term, "answer": answer, "_key": key})

    cleaned.sort(key=lambda card: card["_key"])
    exported_cards: list[dict[str, Any]] = []
    for index, card in enumerate(cleaned):
        target = pa.choose_cloze_target(card)
        cloze = pa.cloze_text(str(card.get("answer") or ""), target)
        choices = ensure_four_choices(
            pa.build_review_choices(cleaned, index, f"web-{slug}", target),
            target,
            f"web-{slug}|{index}",
            str(card.get("answer") or ""),
        )
        exported_cards.append(
            {
                "id": card["_key"][:12],
                "discipline": slug,
                "kind": card.get("kind", "term"),
                "subject": card.get("subject", ""),
                "topic": card.get("topic", ""),
                "term": card.get("term", ""),
                "question": default_card_question(card),
                "answer": card.get("answer", ""),
                "source": "",
                "source_path": "",
                "section_id": card.get("section_id", ""),
                "section_title": card.get("section_title", ""),
                "cloze_target": target,
                "cloze": cloze,
                "choices": choices,
            }
        )
    return exported_cards


def build_content(output_root: Path) -> dict[str, Any]:
    discipline_items = [*DISCIPLINES, *discovered_disciplines()]
    cards_by_slug = export_cards_for_disciplines(discipline_items)
    disciplines: list[dict[str, Any]] = []
    for item in discipline_items:
        base_path = newest_source(item["base_glob"])
        rag_path = newest_source(item["rag_glob"])
        course_dir = course_dir_for_item(item)
        if base_path:
            document = parse_markdown_document(read_text(base_path))
            source_kind = "ucp-source-snapshot"
        elif course_dir.exists():
            document = build_vault_course_document(course_dir)
            source_kind = "vault-course-folder"
        else:
            document = parse_markdown_document("")
            source_kind = "empty"
        raw_cards = [*cards_by_slug.get(item["slug"], [])]
        raw_cards = attach_section_links(raw_cards, document)
        linked_count = sum(1 for card in raw_cards if card.get("section_id"))
        raw_cards.extend(generated_section_cards(item["slug"], item["title"], document, linked_count))
        raw_cards = attach_section_links(raw_cards, document)
        cards = finalize_cards(item["slug"], raw_cards)
        disciplines.append(
            {
                **item,
                "source_path": str(base_path.relative_to(VAULT_ROOT)) if base_path else "",
                "source_snapshot": base_path.parent.name if base_path else "",
                "source_kind": source_kind,
                "course_dir": str(course_dir.relative_to(VAULT_ROOT)) if course_dir.exists() else "",
                "rag_path": str(rag_path.relative_to(VAULT_ROOT)) if rag_path else "",
                "downloads": {"base": "", "rag": ""},
                "document": document,
                "cards": cards,
                "stats": {
                    "sections": document["section_count"],
                    "cards": len(cards),
                    "exam_cards": sum(1 for card in cards if card.get("kind") == "exam"),
                    "term_cards": sum(1 for card in cards if card.get("kind") == "term"),
                },
            }
        )
    return {
        "generated_at": now_local().isoformat(timespec="seconds"),
        "title": "База знаний UCP · Obsidian WebApp",
        "mode": "read-only",
        "source": "Obsidian vault + local UCP source snapshots",
        "disciplines": disciplines,
    }


INDEX_HTML = """<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="color-scheme" content="light">
  <meta name="robots" content="noindex, nofollow">
  <title>База знаний UCP · Obsidian</title>
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%23221d18'/%3E%3Cpath d='M16 18h32v28H16z' fill='%23f4efe4'/%3E%3Cpath d='M21 24h22M21 31h18M21 38h12' stroke='%238f4d28' stroke-width='4' stroke-linecap='round'/%3E%3C/svg%3E">
  <link rel="stylesheet" href="assets/app.css">
  <script src="https://telegram.org/js/telegram-web-app.js"></script>
</head>
<body>
  <div id="app" class="app-shell">
    <div class="loading">Загружаю базу знаний…</div>
  </div>
  <script src="assets/app.js" type="module"></script>
</body>
</html>
"""


APP_CSS = r"""
:root {
  --ink: #171410;
  --ink-soft: #3a3229;
  --muted: #756b5d;
  --paper: #f4ead7;
  --paper-2: #fff8ea;
  --sand: #e4d5bd;
  --line: rgba(32, 25, 17, .12);
  --line-strong: rgba(32, 25, 17, .22);
  --coal: #171410;
  --coal-2: #241c15;
  --cream: #fff7e7;
  --accent: #a24f2a;
  --accent-soft: rgba(162, 79, 42, .14);
  --green: #2e806f;
  --red: #a6463c;
  --amber: #c68631;
  --shadow: 0 28px 90px rgba(37, 28, 18, .16);
  --tight-shadow: 0 12px 32px rgba(37, 28, 18, .11);
  font-family: "Avenir Next", "IBM Plex Sans", "PT Sans", sans-serif;
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  min-height: 100svh;
  color: var(--ink);
  background:
    radial-gradient(circle at 6% -6%, rgba(175, 83, 38, .28), transparent 31rem),
    radial-gradient(circle at 98% 0%, rgba(33, 95, 96, .18), transparent 29rem),
    linear-gradient(110deg, #f8efe0 0%, #e8d8c0 52%, #f7ecdb 100%);
}
body::before {
  content: "";
  position: fixed;
  inset: 0;
  pointer-events: none;
  opacity: .38;
  background-image:
    linear-gradient(rgba(34, 27, 19, .045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(34, 27, 19, .038) 1px, transparent 1px);
  background-size: 32px 32px;
  mask-image: linear-gradient(to bottom, black, transparent 74%);
}

a { color: inherit; }
button, input { font: inherit; }
button { border: 0; }
.app-shell { min-height: 100svh; }
.loading {
  display: grid;
  min-height: 100svh;
  place-items: center;
  color: var(--muted);
  letter-spacing: .02em;
}

.layout {
  position: relative;
  display: grid;
  grid-template-columns: 332px minmax(0, 1fr);
  min-height: 100svh;
}
.layout::after {
  content: "";
  position: fixed;
  inset: auto 2.6vw 2.4vw auto;
  width: min(33vw, 440px);
  height: min(33vw, 440px);
  pointer-events: none;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(162, 79, 42, .12), transparent 68%);
  filter: blur(4px);
}

.rail {
  position: sticky;
  top: 0;
  z-index: 12;
  align-self: start;
  height: 100svh;
  padding: 20px;
  color: rgba(255, 247, 231, .86);
  background:
    linear-gradient(180deg, rgba(23, 20, 16, .98), rgba(36, 28, 21, .96)),
    radial-gradient(circle at 20% 0%, rgba(172, 91, 48, .28), transparent 22rem);
  border-right: 1px solid rgba(255, 247, 231, .09);
  overflow-y: auto;
  box-shadow: 16px 0 52px rgba(38, 28, 18, .16);
}
.rail::-webkit-scrollbar { width: 10px; }
.rail::-webkit-scrollbar-thumb { background: rgba(255, 247, 231, .14); border-radius: 999px; }

.brand {
  display: grid;
  gap: 12px;
  margin-bottom: 20px;
}
.eyebrow {
  color: var(--accent);
  font-size: 11px;
  font-weight: 900;
  letter-spacing: .18em;
  text-transform: uppercase;
}
.rail .eyebrow { color: #d9935b; }
.brand h1 {
  margin: 0;
  max-width: 9ch;
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(40px, 5vw, 62px);
  line-height: .86;
  letter-spacing: -.075em;
}
.readonly {
  display: inline-flex;
  width: fit-content;
  align-items: center;
  gap: 8px;
  padding: 8px 11px;
  border: 1px solid rgba(255, 247, 231, .13);
  border-radius: 999px;
  color: rgba(255, 247, 231, .66);
  background: rgba(255, 247, 231, .06);
  font-size: 12px;
}
.readonly::before {
  content: "";
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #60c5a7;
  box-shadow: 0 0 0 4px rgba(96, 197, 167, .12);
}

.global-search {
  position: relative;
  display: block;
  margin: 16px 0 18px;
}
.global-search input {
  width: 100%;
  min-height: 50px;
  padding: 0 14px 0 42px;
  border: 1px solid rgba(255, 247, 231, .12);
  border-radius: 17px;
  outline: 0;
  color: var(--cream);
  background: rgba(255, 247, 231, .07);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, .04);
}
.global-search input::placeholder { color: rgba(255, 247, 231, .42); }
.global-search span {
  position: absolute;
  left: 15px;
  top: 50%;
  transform: translateY(-50%);
  color: rgba(255, 247, 231, .56);
}

.discipline-list {
  display: grid;
  gap: 7px;
  margin-top: 10px;
}
.discipline-tab {
  width: 100%;
  display: grid;
  grid-template-columns: 42px 1fr auto;
  gap: 11px;
  align-items: center;
  min-height: 58px;
  padding: 9px;
  border-radius: 18px;
  color: rgba(255, 247, 231, .72);
  background: transparent;
  cursor: pointer;
  text-align: left;
  transition: transform .18s ease, background .18s ease, color .18s ease;
}
.discipline-tab:hover { transform: translateX(3px); background: rgba(255, 247, 231, .07); color: var(--cream); }
.discipline-tab.active {
  color: var(--coal);
  background: var(--cream);
  box-shadow: 0 16px 42px rgba(0, 0, 0, .24);
}
.discipline-mark {
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border-radius: 14px;
  color: white;
  font-size: 12px;
  font-weight: 950;
  letter-spacing: -.02em;
}
.discipline-title {
  display: block;
  font-size: 13px;
  font-weight: 800;
  line-height: 1.12;
}
.discipline-meta {
  display: block;
  margin-top: 4px;
  color: currentColor;
  opacity: .58;
  font-size: 11px;
}
.count-pill {
  min-width: 28px;
  padding: 5px 8px;
  border-radius: 999px;
  text-align: center;
  color: currentColor;
  background: rgba(255, 255, 255, .13);
  font-size: 11px;
}
.discipline-tab.active .count-pill { background: rgba(23, 20, 16, .08); }

.main {
  position: relative;
  min-width: 0;
  padding: 26px clamp(18px, 4vw, 56px) 74px;
}
.muted { color: var(--muted); }
.section-head {
  display: flex;
  justify-content: space-between;
  gap: 18px;
  align-items: end;
  margin: 34px 0 15px;
}
.section-head h3 {
  margin: 0;
  font-size: clamp(24px, 3vw, 34px);
  line-height: 1;
  letter-spacing: -.055em;
}

.hero {
  position: relative;
  overflow: hidden;
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(300px, .82fr);
  gap: clamp(24px, 4vw, 50px);
  align-items: stretch;
  min-height: 430px;
  padding: clamp(26px, 5vw, 62px);
  border-radius: 38px;
  color: var(--cream);
  background:
    linear-gradient(132deg, rgba(23, 20, 16, .98), rgba(45, 34, 25, .92) 56%, rgba(103, 51, 28, .88)),
    radial-gradient(circle at 78% 14%, rgba(233, 151, 82, .35), transparent 31rem);
  box-shadow: var(--shadow);
  animation: enter .42s ease both;
}
.hero::before {
  content: "";
  position: absolute;
  inset: 24px;
  border: 1px solid rgba(255, 247, 231, .10);
  border-radius: 30px;
  pointer-events: none;
}
.hero::after {
  content: "COCKPIT";
  position: absolute;
  right: -18px;
  bottom: -28px;
  color: rgba(255, 247, 231, .055);
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(82px, 13vw, 190px);
  letter-spacing: -.08em;
  line-height: .75;
}
.hero-copy,
.hero-panel {
  position: relative;
  z-index: 1;
}
.hero-copy {
  display: grid;
  align-content: end;
  gap: 18px;
}
.hero h2 {
  margin: 0;
  max-width: 10ch;
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(60px, 9vw, 124px);
  line-height: .82;
  letter-spacing: -.085em;
}
.hero p {
  max-width: 680px;
  margin: 0;
  color: rgba(255, 247, 231, .76);
  font-size: clamp(16px, 1.8vw, 20px);
  line-height: 1.48;
}
.hero-panel {
  display: grid;
  gap: 14px;
  align-content: space-between;
  padding: 18px;
  border: 1px solid rgba(255, 247, 231, .14);
  border-radius: 28px;
  background: rgba(255, 247, 231, .07);
  backdrop-filter: blur(18px);
}
.stat-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}
.stat {
  padding: 14px;
  border-radius: 18px;
  background: rgba(255, 247, 231, .08);
}
.stat strong {
  display: block;
  font-size: 30px;
  line-height: .95;
  letter-spacing: -.055em;
}
.stat span {
  display: block;
  margin-top: 7px;
  color: rgba(255, 247, 231, .66);
  font-size: 11px;
}
.signal-stack { display: grid; gap: 9px; }
.signal {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 11px 12px;
  border: 1px solid rgba(255, 247, 231, .12);
  border-radius: 16px;
  color: rgba(255, 247, 231, .76);
  background: rgba(255, 247, 231, .055);
  font-size: 13px;
}
.signal strong { color: var(--cream); }

.focus-strip {
  display: grid;
  grid-template-columns: 1.1fr .9fr;
  gap: 14px;
  margin-top: 16px;
}
.focus-panel,
.course-lane,
.search-results,
.empty {
  border: 1px solid var(--line);
  border-radius: 28px;
  background: rgba(255, 248, 234, .66);
  box-shadow: var(--tight-shadow);
}
.focus-panel {
  padding: 22px;
  display: grid;
  gap: 14px;
}
.focus-panel h3,
.course-lane h3 {
  margin: 0;
  font-size: 24px;
  letter-spacing: -.045em;
}
.focus-list { display: grid; gap: 8px; }
.focus-item {
  display: grid;
  grid-template-columns: 42px 1fr auto;
  align-items: center;
  gap: 12px;
  padding: 10px;
  border-radius: 16px;
  background: rgba(255, 255, 255, .35);
  cursor: pointer;
}
.focus-item:hover { background: rgba(255, 255, 255, .56); }
.focus-index {
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  border-radius: 13px;
  color: white;
  font-weight: 900;
  background: var(--accent);
}
.focus-item strong { display: block; line-height: 1.1; }
.focus-item span { color: var(--muted); font-size: 12px; }

.course-lane {
  padding: 22px;
  margin-top: 16px;
}
.lane-head {
  display: flex;
  justify-content: space-between;
  gap: 18px;
  align-items: end;
  margin-bottom: 14px;
}
.card-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}
.course-card {
  position: relative;
  overflow: hidden;
  min-height: 260px;
  display: grid;
  align-content: space-between;
  gap: 18px;
  padding: 22px;
  border: 1px solid var(--line);
  border-radius: 26px;
  background:
    linear-gradient(180deg, rgba(255, 248, 234, .94), rgba(245, 235, 216, .76)),
    radial-gradient(circle at 90% 0%, var(--accent-soft), transparent 15rem);
  cursor: pointer;
  box-shadow: 0 10px 32px rgba(39, 31, 22, .08);
  transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease;
}
.course-card::after {
  content: "";
  position: absolute;
  left: 22px;
  right: 22px;
  bottom: 18px;
  height: 5px;
  border-radius: 999px;
  background: linear-gradient(90deg, var(--accent), rgba(162, 79, 42, .14));
  opacity: .58;
}
.course-card:hover {
  transform: translateY(-5px);
  border-color: rgba(32, 25, 17, .26);
  box-shadow: var(--shadow);
}
.course-top {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
}
.course-code {
  display: inline-grid;
  place-items: center;
  min-width: 58px;
  height: 42px;
  padding: 0 10px;
  border-radius: 15px;
  color: #fff;
  font-weight: 950;
  letter-spacing: -.03em;
}
.course-card h4 {
  margin: 20px 0 0;
  max-width: 17ch;
  font-family: Georgia, "Times New Roman", serif;
  font-size: 27px;
  line-height: .98;
  letter-spacing: -.055em;
}
.course-card p {
  margin: 12px 0 0;
  color: var(--muted);
  line-height: 1.42;
}
.course-bottom,
.course-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.mini-pill {
  display: inline-flex;
  align-items: center;
  min-height: 30px;
  padding: 6px 10px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--muted);
  font-size: 12px;
  background: rgba(255, 250, 240, .68);
}

.discipline-view { animation: enter .34s ease both; }
@keyframes enter {
  from { opacity: 0; transform: translateY(12px); }
  to { opacity: 1; transform: translateY(0); }
}
.course-hero {
  position: relative;
  overflow: hidden;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 24px;
  padding: clamp(26px, 4vw, 46px);
  border-radius: 34px;
  color: var(--cream);
  background:
    linear-gradient(120deg, rgba(23, 20, 16, .98), rgba(38, 29, 22, .93)),
    radial-gradient(circle at 86% 0%, var(--accent), transparent 21rem);
  box-shadow: var(--shadow);
}
.course-hero::after {
  content: "";
  position: absolute;
  inset: 18px;
  pointer-events: none;
  border: 1px solid rgba(255, 247, 231, .10);
  border-radius: 26px;
}
.course-hero > * { position: relative; z-index: 1; }
.course-hero h2 {
  margin: 0;
  max-width: 14ch;
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(44px, 7vw, 86px);
  line-height: .88;
  letter-spacing: -.08em;
}
.course-hero p {
  max-width: 760px;
  margin: 14px 0 0;
  color: rgba(255, 247, 231, .74);
  font-size: 17px;
  line-height: 1.48;
}
.course-score {
  min-width: 210px;
  align-self: stretch;
  display: grid;
  align-content: center;
  gap: 12px;
  padding: 18px;
  border: 1px solid rgba(255, 247, 231, .12);
  border-radius: 24px;
  background: rgba(255, 247, 231, .07);
}
.score-number {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 58px;
  line-height: .86;
  letter-spacing: -.07em;
}
.score-caption { color: rgba(255, 247, 231, .64); font-size: 12px; }

.action-link, .tab-button, .primary-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 42px;
  padding: 0 15px;
  border-radius: 999px;
  border: 1px solid var(--line);
  color: var(--ink);
  background: rgba(255, 250, 240, .78);
  text-decoration: none;
  cursor: pointer;
  transition: transform .16s ease, background .16s ease;
}
.action-link:hover,
.tab-button:hover,
.primary-button:hover { transform: translateY(-1px); }
.primary-button {
  border-color: transparent;
  color: var(--cream);
  background: var(--coal);
}
.course-hero .action-link,
.course-hero .primary-button,
.course-hero .mini-pill {
  border-color: rgba(255, 247, 231, .14);
  color: var(--cream);
  background: rgba(255, 247, 231, .08);
}
.tabs {
  position: sticky;
  top: 0;
  z-index: 8;
  display: flex;
  gap: 9px;
  padding: 16px 0;
  background: linear-gradient(to bottom, rgba(244, 234, 215, .96), rgba(244, 234, 215, .70));
  backdrop-filter: blur(18px);
}
.tab-button.active {
  color: var(--cream);
  background: var(--coal);
}

.read-layout {
  display: grid;
  grid-template-columns: 284px minmax(0, 1fr);
  gap: 24px;
  align-items: start;
}
.toc {
  position: sticky;
  top: 78px;
  max-height: calc(100svh - 98px);
  overflow-y: auto;
  display: grid;
  gap: 7px;
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 24px;
  background: rgba(255, 248, 234, .68);
  box-shadow: var(--tight-shadow);
}
.toc a {
  display: grid;
  grid-template-columns: 28px 1fr;
  gap: 9px;
  padding: 8px;
  border-radius: 14px;
  color: var(--muted);
  text-decoration: none;
  font-size: 13px;
  line-height: 1.2;
}
.toc a:hover { background: rgba(23, 20, 16, .06); color: var(--ink); }
.toc-num {
  display: grid;
  place-items: center;
  width: 25px;
  height: 25px;
  border-radius: 9px;
  color: #fff;
  background: var(--accent);
  font-size: 11px;
  font-weight: 900;
}

.section-card {
  margin-bottom: 14px;
  border: 1px solid var(--line);
  border-radius: 28px;
  background: rgba(255, 248, 234, .74);
  overflow: clip;
  box-shadow: 0 10px 30px rgba(39, 31, 22, .06);
}
.section-card[open] { background: rgba(255, 250, 240, .88); }
.section-card > summary {
  display: grid;
  grid-template-columns: 46px 1fr auto;
  gap: 14px;
  align-items: center;
  padding: 18px;
  cursor: pointer;
  list-style: none;
}
.section-card > summary::-webkit-details-marker { display: none; }
.section-card h3 {
  margin: 0;
  font-size: 22px;
  letter-spacing: -.04em;
}
.section-card .summary {
  margin-top: 4px;
  color: var(--muted);
  font-size: 14px;
  line-height: 1.35;
}
.section-body {
  padding: 0 24px 26px 78px;
  color: #272016;
  line-height: 1.66;
}
.section-body h3, .section-body h4 { margin: 1.2em 0 .45em; line-height: 1.15; letter-spacing: -.025em; }
.section-body p { margin: .72em 0; }
.section-body ul, .section-body ol { padding-left: 1.25em; }
.section-body li { margin: .36em 0; }
.section-body blockquote {
  margin: 1em 0;
  padding: .8em 1em;
  border-left: 4px solid var(--accent);
  border-radius: 14px;
  background: var(--accent-soft);
}
.section-body table {
  width: 100%;
  border-collapse: collapse;
  margin: 1em 0;
  overflow: hidden;
  border-radius: 14px;
}
.section-body th, .section-body td {
  padding: 9px 10px;
  border: 1px solid var(--line);
  vertical-align: top;
}
.section-body code {
  padding: .16em .38em;
  border-radius: 8px;
  background: rgba(23, 20, 16, .08);
}

.review-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 300px;
  gap: 18px;
}
.review-card,
.side-panel {
  border: 1px solid var(--line);
  border-radius: 30px;
  background: rgba(255, 248, 234, .78);
  box-shadow: var(--tight-shadow);
}
.review-card {
  min-height: 540px;
  padding: clamp(22px, 4vw, 40px);
  display: grid;
  align-content: start;
  gap: 18px;
}
.review-card h3 {
  margin: 0;
  max-width: 16ch;
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(38px, 6vw, 68px);
  line-height: .9;
  letter-spacing: -.08em;
}
.card-source {
  color: var(--muted);
  line-height: 1.45;
}
.cloze {
  padding: 22px;
  border-radius: 22px;
  color: var(--cream);
  background:
    linear-gradient(120deg, var(--coal), var(--coal-2)),
    radial-gradient(circle at 90% 0%, var(--accent), transparent 14rem);
  font-size: clamp(18px, 3vw, 26px);
  line-height: 1.36;
}
.choice-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}
.choice {
  min-height: 58px;
  padding: 12px 14px;
  border: 1px solid var(--line);
  border-radius: 18px;
  text-align: left;
  color: var(--ink);
  background: rgba(255, 250, 240, .86);
  cursor: pointer;
}
.choice.correct { border-color: rgba(46, 128, 111, .48); background: rgba(46, 128, 111, .15); }
.choice.wrong { border-color: rgba(166, 70, 60, .45); background: rgba(166, 70, 60, .12); }
.answer-panel {
  display: none;
  padding: 16px;
  border: 1px solid var(--line);
  border-radius: 18px;
  background: rgba(255, 250, 240, .82);
}
.answer-panel.visible { display: block; }
.answer-panel strong { display: block; margin-bottom: 8px; }
.side-panel {
  padding: 18px;
  display: grid;
  gap: 14px;
  align-content: start;
}
.progress-bar {
  height: 10px;
  border-radius: 999px;
  background: rgba(23, 20, 16, .1);
  overflow: hidden;
}
.progress-bar span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--green), #8fcfb4);
}

.search-results {
  display: grid;
  gap: 10px;
  padding: 14px;
}
.search-hit {
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 18px;
  background: rgba(255, 250, 240, .72);
  cursor: pointer;
}
.search-hit:hover { background: rgba(255, 250, 240, .96); }
.search-hit strong { display: block; margin-bottom: 4px; }
.empty {
  padding: 24px;
  border-style: dashed;
  color: var(--muted);
}

@media (max-width: 1100px) {
  .card-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .focus-strip { grid-template-columns: 1fr; }
}

@media (max-width: 980px) {
  .layout { grid-template-columns: 1fr; }
  .rail {
    position: sticky;
    top: 0;
    height: auto;
    max-height: 58svh;
    padding: 14px;
  }
  .brand { grid-template-columns: 1fr auto; align-items: center; margin-bottom: 10px; }
  .brand h1 { font-size: 32px; max-width: 12ch; }
  .readonly { align-self: start; }
  .global-search { margin: 10px 0; }
  .discipline-list {
    grid-auto-flow: column;
    grid-auto-columns: 238px;
    overflow-x: auto;
    padding-bottom: 4px;
  }
  .main { padding: 18px 14px 50px; }
  .hero,
  .course-hero {
    grid-template-columns: 1fr;
    min-height: 0;
    border-radius: 28px;
  }
  .read-layout,
  .review-grid { grid-template-columns: 1fr; }
  .toc {
    position: static;
    max-height: none;
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .section-body { padding: 0 18px 20px; }
}

@media (max-width: 620px) {
  .hero h2,
  .course-hero h2 { font-size: 50px; }
  .hero { padding: 24px; }
  .stat-grid,
  .choice-grid,
  .toc,
  .card-grid { grid-template-columns: 1fr; }
  .section-card > summary { grid-template-columns: 36px 1fr; }
  .section-card > summary .mini-pill { display: none; }
  .course-score { min-width: 0; }
}

/* Atlas UI v3: learning cockpit with persistent section control. */
:root {
  --atlas-bg: #e7eadf;
  --atlas-paper: #fffcef;
  --atlas-paper-2: #eef1e4;
  --atlas-ink: #10120f;
  --atlas-muted: #5f665b;
  --atlas-line: rgba(16, 18, 15, .14);
  --atlas-line-strong: rgba(16, 18, 15, .30);
  --atlas-black: #090b09;
  --atlas-green: #c8ff4c;
  --atlas-blue: #2448ff;
  --atlas-orange: #d96d22;
  --atlas-shadow: 0 24px 90px rgba(16, 18, 15, .16);
  --atlas-tight: 0 12px 34px rgba(16, 18, 15, .10);
  font-family: "Avenir Next", "IBM Plex Sans", "PT Sans", sans-serif;
}

body {
  color: var(--atlas-ink);
  background:
    linear-gradient(90deg, rgba(16, 18, 15, .040) 1px, transparent 1px),
    linear-gradient(rgba(16, 18, 15, .040) 1px, transparent 1px),
    radial-gradient(circle at 0% 0%, rgba(36, 72, 255, .16), transparent 34rem),
    radial-gradient(circle at 100% 8%, rgba(200, 255, 76, .28), transparent 36rem),
    linear-gradient(135deg, #f8f3e3 0%, var(--atlas-bg) 44%, #dde5d8 100%);
  background-size: 34px 34px, 34px 34px, auto, auto, auto;
}

body::before {
  opacity: .24;
  background-image: radial-gradient(rgba(17, 21, 17, .22) 1px, transparent 1px);
  background-size: 18px 18px;
  mask-image: linear-gradient(to bottom, black 0%, transparent 70%);
}

.atlas-shell {
  position: relative;
  width: min(1600px, 100%);
  min-height: 100svh;
  margin: 0 auto;
  padding: 18px clamp(12px, 2vw, 26px) 58px;
}

.atlas-shell::before {
  content: "";
  position: fixed;
  inset: 0 auto 0 0;
  z-index: -1;
  width: min(36vw, 520px);
  background:
    radial-gradient(circle at 44% 14%, rgba(200, 255, 76, .22), transparent 18rem),
    linear-gradient(180deg, rgba(9, 11, 9, .94), rgba(9, 11, 9, .76));
  clip-path: polygon(0 0, 100% 0, 68% 100%, 0 100%);
}

.command-bar {
  position: sticky;
  top: 12px;
  z-index: 40;
  display: grid;
  grid-template-columns: 260px minmax(260px, 1fr) auto;
  gap: 10px;
  align-items: stretch;
  padding: 9px;
  border: 1px solid rgba(255, 255, 255, .14);
  border-radius: 28px;
  color: #f7f8ef;
  background: rgba(11, 14, 12, .92);
  box-shadow: var(--atlas-shadow);
  backdrop-filter: blur(22px);
}

.brand-lockup,
.dock-pill,
.source-tile,
.priority-row,
.course-row {
  border: 0;
  cursor: pointer;
  text-align: left;
}

.brand-lockup {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
  padding: 8px 10px;
  border-radius: 20px;
  color: inherit;
  background: rgba(255, 255, 255, .05);
}

.brand-sigil {
  display: grid;
  place-items: center;
  width: 46px;
  height: 46px;
  border-radius: 16px;
  color: #0b0e0c;
  background: var(--atlas-green);
  font-size: 24px;
  font-weight: 950;
  letter-spacing: -.1em;
}

.brand-lockup strong,
.dock-pill strong,
.course-row strong,
.priority-row strong {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-lockup small,
.dock-pill small,
.priority-row small {
  display: block;
  color: rgba(247, 248, 239, .58);
  font-size: 11px;
}

.command-search {
  position: relative;
  display: block;
}

.command-search span {
  position: absolute;
  left: 18px;
  top: 50%;
  transform: translateY(-50%);
  color: rgba(247, 248, 239, .48);
  font-size: 10px;
  font-weight: 900;
  letter-spacing: .16em;
  text-transform: uppercase;
}

.command-search input {
  width: 100%;
  height: 100%;
  min-height: 62px;
  padding: 0 18px 0 84px;
  border: 1px solid rgba(255, 255, 255, .12);
  border-radius: 20px;
  outline: 0;
  color: #f7f8ef;
  background: rgba(255, 255, 255, .06);
}

.command-search input::placeholder { color: rgba(247, 248, 239, .40); }

.command-stats {
  display: grid;
  grid-auto-flow: column;
  gap: 8px;
  align-items: stretch;
}

.command-stats span {
  display: grid;
  align-content: center;
  min-width: 88px;
  padding: 8px 12px;
  border-radius: 18px;
  color: rgba(247, 248, 239, .62);
  background: rgba(255, 255, 255, .06);
  font-size: 11px;
}

.command-stats strong {
  color: #f7f8ef;
  font-size: 18px;
  line-height: 1;
}

.course-dock {
  display: grid;
  grid-auto-flow: column;
  grid-auto-columns: minmax(190px, 240px);
  gap: 8px;
  margin: 14px 0 12px;
  padding-bottom: 6px;
  overflow-x: auto;
  scrollbar-width: thin;
}

.dock-pill {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 8px;
  align-items: center;
  min-height: 58px;
  padding: 9px 11px;
  border: 1px solid var(--atlas-line);
  border-radius: 18px;
  color: var(--atlas-ink);
  background: rgba(251, 251, 242, .74);
  box-shadow: 0 6px 18px rgba(15, 22, 17, .05);
  transition: transform .18s ease, background .18s ease, border-color .18s ease;
}

.dock-pill:hover {
  transform: translateY(-2px);
  background: #fffef6;
  border-color: var(--atlas-line-strong);
}

.dock-pill.active {
  color: #f8fbf1;
  background: linear-gradient(135deg, var(--atlas-black), #1b221c);
}

.section-jump {
  position: sticky;
  top: 94px;
  z-index: 36;
  display: flex;
  gap: 8px;
  align-items: center;
  width: fit-content;
  max-width: 100%;
  margin: 0 0 18px;
  padding: 7px;
  border: 1px solid rgba(255, 255, 255, .18);
  border-radius: 999px;
  color: #f7f8ef;
  background: rgba(9, 11, 9, .88);
  box-shadow: 0 16px 46px rgba(16, 18, 15, .14);
  backdrop-filter: blur(20px);
  overflow-x: auto;
  scrollbar-width: none;
}

.section-jump::-webkit-scrollbar { display: none; }

.section-jump::before {
  content: "jump";
  padding: 0 8px 0 10px;
  color: rgba(247, 248, 239, .46);
  font-size: 10px;
  font-weight: 950;
  letter-spacing: .16em;
  text-transform: uppercase;
}

.jump-link {
  flex: 0 0 auto;
  min-height: 34px;
  padding: 0 13px;
  border: 1px solid transparent;
  border-radius: 999px;
  color: rgba(247, 248, 239, .72);
  background: rgba(255, 255, 255, .05);
  cursor: pointer;
  font-size: 12px;
  font-weight: 900;
  transition: transform .16s ease, color .16s ease, background .16s ease;
}

.jump-link:hover {
  transform: translateY(-1px);
  color: #0b0e0c;
  background: var(--atlas-green);
}

#dashboard,
#learning-os,
#operations,
#mastery,
#courses,
#overview,
#playbook,
#schedule,
#project,
#material {
  scroll-margin-top: 144px;
}

.lesson-card {
  scroll-margin-top: 160px;
}

.dock-pill i {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 36px;
  height: 26px;
  padding: 0 8px;
  border-radius: 999px;
  color: var(--atlas-ink);
  background: #eef1e8;
  font-size: 10px;
  font-style: normal;
  font-weight: 900;
}

.workspace {
  display: grid;
  gap: 20px;
  animation: atlasEnter .36s ease both;
}

@keyframes atlasEnter {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.kicker {
  color: var(--atlas-blue);
  font-size: 11px;
  font-weight: 950;
  letter-spacing: .18em;
  text-transform: uppercase;
}

.atlas-landing {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(310px, 420px);
  gap: 16px;
  min-height: 410px;
}

.landing-copy,
.landing-console,
.mission-board,
.priority-panel,
.provider-lane,
.search-board,
.studio-masthead,
.lesson-card,
.reader-brief,
.trainer-card,
.trainer-side,
.export-card {
  border: 1px solid var(--atlas-line);
  border-radius: 34px;
  background: rgba(251, 251, 242, .80);
  box-shadow: var(--atlas-tight);
  backdrop-filter: blur(18px);
}

.landing-copy {
  position: relative;
  overflow: hidden;
  display: grid;
  align-content: end;
  padding: clamp(28px, 5vw, 64px);
  color: #f7f8ef;
  background:
    radial-gradient(circle at 86% 18%, rgba(183, 255, 60, .42), transparent 16rem),
    linear-gradient(135deg, #0b0e0c 0%, #17231d 58%, #253629 100%);
}

.landing-copy::after {
  content: "ATLAS";
  position: absolute;
  right: -22px;
  bottom: -24px;
  color: rgba(255, 255, 255, .055);
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(92px, 16vw, 220px);
  line-height: .72;
  letter-spacing: -.11em;
}

.landing-copy .kicker { color: var(--atlas-green); }

.landing-copy h1,
.studio-copy h1 {
  margin: 10px 0 0;
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(74px, 12vw, 148px);
  line-height: .78;
  letter-spacing: -.105em;
}

.landing-copy p,
.studio-copy p {
  max-width: 740px;
  margin: 20px 0 0;
  color: rgba(247, 248, 239, .72);
  font-size: clamp(17px, 2vw, 22px);
  line-height: 1.42;
}

.landing-console {
  display: grid;
  align-content: stretch;
  gap: 12px;
  padding: 18px;
  background:
    linear-gradient(180deg, rgba(251, 251, 242, .88), rgba(238, 241, 232, .72)),
    radial-gradient(circle at 100% 0%, rgba(45, 97, 255, .16), transparent 16rem);
}

.console-line {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  align-items: end;
  padding: 18px;
  border: 1px solid var(--atlas-line);
  border-radius: 24px;
  background: rgba(255, 255, 255, .54);
}

.console-line span {
  color: var(--atlas-muted);
  font-size: 11px;
  font-weight: 900;
  letter-spacing: .12em;
  text-transform: uppercase;
}

.console-line strong {
  font-size: 26px;
  line-height: .95;
  letter-spacing: -.055em;
}

.primary-button,
.action-link,
.tab-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 46px;
  padding: 0 18px;
  border: 1px solid var(--atlas-line);
  border-radius: 999px;
  color: var(--atlas-ink);
  background: rgba(255, 255, 255, .76);
  text-decoration: none;
  cursor: pointer;
  transition: transform .16s ease, background .16s ease, color .16s ease;
}

.primary-button {
  border-color: transparent;
  color: #0b0e0c;
  background: var(--atlas-green);
  font-weight: 900;
}

.primary-button:hover,
.action-link:hover,
.tab-button:hover { transform: translateY(-1px); }

.atlas-grid {
  display: grid;
  grid-template-columns: minmax(300px, .72fr) minmax(0, 1.28fr);
  gap: 16px;
}

.mission-board,
.priority-panel {
  padding: 24px;
}

.mission-board h2,
.priority-panel h2,
.lane-title h2,
.search-board h2 {
  margin: 6px 0 0;
  font-size: clamp(28px, 4vw, 48px);
  line-height: .9;
  letter-spacing: -.07em;
}

.mission-board p {
  color: var(--atlas-muted);
  line-height: 1.55;
}

.source-stack,
.priority-list,
.course-table {
  display: grid;
  gap: 10px;
}

.source-tile {
  width: 100%;
  display: grid;
  gap: 4px;
  padding: 16px;
  border: 1px solid var(--atlas-line);
  border-radius: 22px;
  color: var(--atlas-ink);
  background: rgba(255, 255, 255, .58);
}

.source-tile strong { font-size: 22px; letter-spacing: -.04em; }
.source-tile span { color: var(--atlas-muted); }

.panel-head,
.lane-title {
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: 18px;
  margin-bottom: 16px;
}

.status-chip,
.mini-pill {
  display: inline-flex;
  align-items: center;
  width: fit-content;
  min-height: 30px;
  padding: 6px 11px;
  border: 1px solid var(--atlas-line);
  border-radius: 999px;
  color: var(--atlas-muted);
  background: rgba(255, 255, 255, .60);
  font-size: 12px;
  font-weight: 800;
}

.priority-row,
.course-row {
  position: relative;
  overflow: hidden;
  display: grid;
  align-items: center;
  gap: 14px;
  border: 1px solid var(--atlas-line);
  background: rgba(255, 255, 255, .58);
  transition: transform .18s ease, border-color .18s ease, background .18s ease;
}

.priority-row {
  grid-template-columns: 38px minmax(0, 1fr) 112px;
  min-height: 58px;
  padding: 10px 12px;
  border-radius: 18px;
}

.priority-row:hover,
.course-row:hover {
  transform: translateY(-2px);
  border-color: var(--atlas-line-strong);
  background: #fffef6;
}

.row-rank {
  display: grid;
  place-items: center;
  border-radius: 12px;
  color: #0b0e0c;
  background: var(--accent, var(--atlas-green));
  font-weight: 950;
}

.row-rank {
  width: 34px;
  height: 34px;
  font-size: 12px;
}

.row-meter {
  display: block;
  height: 9px;
  border-radius: 999px;
  background: rgba(17, 21, 17, .10);
  overflow: hidden;
}

.row-meter i {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--accent, var(--atlas-blue)), var(--atlas-green));
}

.course-matrix {
  display: grid;
  gap: 16px;
}

.provider-lane {
  padding: 20px;
}

.course-row {
  grid-template-columns: minmax(220px, 1fr) 64px 72px minmax(120px, .34fr) 112px;
  min-height: 68px;
  padding: 11px 12px;
  border-radius: 18px;
}

.course-row-main p {
  display: -webkit-box;
  margin: 5px 0 0;
  overflow: hidden;
  color: var(--atlas-muted);
  font-size: 13px;
  line-height: 1.32;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.row-stat {
  display: grid;
  justify-items: start;
  font-size: 21px;
  font-weight: 950;
  line-height: .95;
  letter-spacing: -.06em;
}

.row-stat small {
  margin-top: 5px;
  color: var(--atlas-muted);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0;
}

.row-readiness {
  color: var(--atlas-muted);
  font-size: 12px;
  font-weight: 900;
}

.search-board {
  padding: 24px;
}

.search-results {
  display: grid;
  gap: 10px;
}

.search-hit {
  padding: 16px;
  border: 1px solid var(--atlas-line);
  border-radius: 20px;
  background: rgba(255, 255, 255, .60);
  cursor: pointer;
}

.search-hit:hover { background: #fffef6; }

.course-studio {
  display: grid;
  gap: 16px;
}

.studio-masthead {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(230px, .42fr) minmax(220px, 300px);
  gap: 16px;
  align-items: stretch;
  padding: 20px;
  color: #f7f8ef;
  background:
    radial-gradient(circle at 78% 0%, color-mix(in srgb, var(--accent) 50%, transparent), transparent 20rem),
    linear-gradient(135deg, #0b0e0c, #182119 66%, #243427);
}

.studio-masthead > *,
.course-cover-panel,
.studio-inspector,
.course-control-strip,
.control-tile,
.course-playbook.syllabus-board,
.syllabus-summary,
.syllabus-list,
.syllabus-unit,
.learner-dashboard > *,
.planner-card,
.path-card,
.compliance-card,
.bank-toolbar,
.bank-controls,
.problem-bank,
.practice-panel {
  min-width: 0;
}

.studio-copy {
  display: grid;
  align-content: end;
  min-width: 0;
  padding: 12px 0;
}

.studio-copy .kicker { color: var(--atlas-green); }
.studio-copy h1 {
  max-width: 22ch;
  font-size: clamp(34px, 4.4vw, 58px);
  line-height: .92;
  letter-spacing: -.068em;
  overflow-wrap: break-word;
  text-wrap: balance;
}
.studio-copy p { max-width: 860px; font-size: 16px; }

.quick-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
  margin-top: 16px;
}

.studio-masthead .action-link,
.studio-masthead .status-chip {
  color: #f7f8ef;
  border-color: rgba(247, 248, 239, .18);
  background: rgba(247, 248, 239, .08);
}

.studio-inspector {
  display: grid;
  gap: 10px;
  align-content: center;
  padding: 16px;
  border: 1px solid rgba(247, 248, 239, .14);
  border-radius: 28px;
  background: rgba(247, 248, 239, .07);
}

.studio-inspector div {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  align-items: baseline;
  padding: 10px 0;
  border-bottom: 1px solid rgba(247, 248, 239, .10);
}

.studio-inspector strong {
  font-size: 30px;
  line-height: .9;
  letter-spacing: -.07em;
}

.studio-inspector span {
  color: rgba(247, 248, 239, .62);
  font-size: 12px;
}

.course-cover-panel {
  position: relative;
  overflow: hidden;
  display: grid;
  align-content: space-between;
  gap: 14px;
  min-height: 236px;
  padding: 16px;
  border: 1px solid rgba(247, 248, 239, .14);
  border-radius: 28px;
  background:
    linear-gradient(160deg, rgba(247, 248, 239, .12), rgba(247, 248, 239, .04)),
    radial-gradient(circle at 92% 8%, color-mix(in srgb, var(--accent) 38%, transparent), transparent 13rem);
}

.course-cover-panel::after {
  content: "";
  position: absolute;
  inset: auto -18% -22% 26%;
  height: 62%;
  border-radius: 50%;
  background: color-mix(in srgb, var(--accent) 36%, transparent);
  filter: blur(28px);
}

.cover-topline,
.cover-bottomline {
  position: relative;
  z-index: 1;
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
  color: rgba(247, 248, 239, .68);
  font-size: 11px;
  font-weight: 900;
  letter-spacing: .12em;
  text-transform: uppercase;
}

.cover-syllabus {
  position: relative;
  z-index: 1;
  display: grid;
  gap: 8px;
}

.cover-unit {
  display: grid;
  grid-template-columns: 30px minmax(0, 1fr);
  gap: 9px;
  align-items: center;
  min-height: 42px;
  padding: 7px;
  border: 1px solid rgba(247, 248, 239, .12);
  border-radius: 15px;
  background: rgba(11, 14, 12, .28);
}

.cover-unit i {
  display: grid;
  place-items: center;
  width: 30px;
  height: 30px;
  border-radius: 11px;
  color: #0b0e0c;
  background: var(--atlas-green);
  font-size: 10px;
  font-style: normal;
  font-weight: 950;
}

.cover-unit span {
  overflow: hidden;
  color: rgba(247, 248, 239, .86);
  font-size: 12px;
  font-weight: 900;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.course-control-strip {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
}

.control-tile {
  display: grid;
  gap: 8px;
  min-height: 104px;
  padding: 16px;
  border: 1px solid var(--atlas-line);
  border-radius: 24px;
  background: rgba(251, 251, 242, .82);
  box-shadow: var(--atlas-tight);
}

.control-tile span {
  color: var(--atlas-muted);
  font-size: 10px;
  font-weight: 950;
  letter-spacing: .14em;
  text-transform: uppercase;
}

.control-tile strong {
  font-size: clamp(22px, 3vw, 34px);
  line-height: .9;
  letter-spacing: -.06em;
}

.control-tile small {
  color: var(--atlas-muted);
  line-height: 1.25;
}

.control-tile.accent {
  color: #0b0e0c;
  background: var(--atlas-green);
}

.control-tile.accent span,
.control-tile.accent small {
  color: rgba(11, 14, 12, .68);
}

.mode-switch {
  position: static;
  z-index: 30;
  display: flex;
  gap: 8px;
  padding: 8px;
  border: 1px solid var(--atlas-line);
  border-radius: 999px;
  width: fit-content;
  background: rgba(251, 251, 242, .82);
  box-shadow: var(--atlas-tight);
  backdrop-filter: blur(18px);
}

.tab-button.active {
  color: #0b0e0c;
  background: var(--atlas-green);
  border-color: transparent;
}

.reader-grid {
  display: grid;
  grid-template-columns: minmax(220px, 280px) minmax(0, 1fr) minmax(230px, 300px);
  gap: 16px;
  align-items: start;
}

.reader-grid.brief-hidden {
  grid-template-columns: minmax(220px, 280px) minmax(0, 1fr);
}

.lesson-rail,
.reader-brief {
  position: sticky;
  top: 168px;
  max-height: calc(100svh - 188px);
  overflow: auto;
}

.lesson-rail {
  display: grid;
  gap: 7px;
  padding: 10px;
  border: 1px solid var(--atlas-line);
  border-radius: 28px;
  background: rgba(11, 14, 12, .92);
  box-shadow: var(--atlas-shadow);
}

.rail-label {
  padding: 10px 10px 4px;
  color: rgba(247, 248, 239, .48);
  font-size: 10px;
  font-weight: 950;
  letter-spacing: .18em;
  text-transform: uppercase;
}

.lesson-rail a {
  display: grid;
  grid-template-columns: 30px minmax(0, 1fr);
  gap: 9px;
  align-items: center;
  min-height: 42px;
  padding: 8px;
  border-radius: 16px;
  color: rgba(247, 248, 239, .70);
  text-decoration: none;
  font-size: 12px;
  line-height: 1.2;
}

.lesson-rail a:hover {
  color: #f7f8ef;
  background: rgba(247, 248, 239, .08);
}

.toc-num {
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  border-radius: 10px;
  color: #0b0e0c;
  background: var(--accent, var(--atlas-green));
  font-size: 11px;
  font-weight: 950;
}

.lesson-stack {
  display: grid;
  gap: 12px;
}

.lesson-card {
  overflow: clip;
}

.lesson-card > summary {
  display: grid;
  grid-template-columns: 42px minmax(0, 1fr) auto;
  gap: 14px;
  align-items: center;
  padding: 18px;
  cursor: pointer;
  list-style: none;
}

.lesson-card > summary::-webkit-details-marker { display: none; }

.lesson-card h3 {
  margin: 0;
  font-size: clamp(21px, 3vw, 34px);
  line-height: .95;
  letter-spacing: -.055em;
}

.lesson-card .summary {
  margin-top: 6px;
  color: var(--atlas-muted);
  line-height: 1.35;
}

.section-body {
  padding: 0 clamp(18px, 3vw, 34px) 28px 74px;
  color: #1f251f;
  line-height: 1.68;
}

.section-body h3,
.section-body h4 {
  margin: 1.25em 0 .45em;
  line-height: 1.08;
  letter-spacing: -.04em;
}

.section-body blockquote {
  border-left: 5px solid var(--accent, var(--atlas-green));
  background: color-mix(in srgb, var(--accent) 13%, white);
}

.reader-brief {
  padding: 20px;
}

.brief-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: start;
}

.brief-toggle,
.brief-restore {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 34px;
  padding: 0 12px;
  border: 1px solid var(--atlas-line);
  border-radius: 999px;
  color: var(--atlas-muted);
  background: rgba(255, 255, 255, .66);
  cursor: pointer;
  font-size: 11px;
  font-weight: 900;
  transition: transform .16s ease, color .16s ease, background .16s ease;
}

.brief-toggle:hover,
.brief-restore:hover {
  transform: translateY(-1px);
  color: #0b0e0c;
  background: var(--atlas-green);
}

.brief-restore {
  justify-self: end;
  margin-bottom: 2px;
}

.reader-brief h3 {
  margin: 7px 0 0;
  font-size: 34px;
  line-height: .95;
  letter-spacing: -.06em;
}

.reader-brief p {
  color: var(--atlas-muted);
  line-height: 1.52;
}

.brief-metrics {
  display: grid;
  gap: 8px;
}

.brief-metrics span {
  padding: 12px;
  border-radius: 18px;
  background: rgba(17, 21, 17, .06);
  font-weight: 900;
}

.trainer-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(260px, 340px);
  gap: 16px;
  align-items: start;
}

.bank-view {
  display: grid;
  gap: 14px;
  scroll-margin-top: 160px;
}

.bank-toolbar {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: center;
  padding: 18px;
  border: 1px solid var(--atlas-line);
  border-radius: 28px;
  background: rgba(251, 251, 242, .82);
  box-shadow: var(--atlas-tight);
}

.bank-heading {
  display: flex;
  flex-wrap: wrap;
  align-items: end;
  gap: 12px;
}

.bank-toolbar h2 {
  margin: 0;
  font-size: clamp(34px, 5vw, 62px);
  line-height: .86;
  letter-spacing: -.075em;
}

.bank-count {
  display: grid;
  place-items: center;
  min-width: 58px;
  min-height: 48px;
  padding: 8px 12px;
  border-radius: 18px;
  color: #f7f8ef;
  background: #0b0e0c;
  line-height: 1;
}

.bank-count strong {
  font-size: 30px;
  font-weight: 950;
  letter-spacing: -.07em;
}

.bank-controls {
  display: grid;
  gap: 8px;
  justify-items: end;
}

.segmented-control {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 6px;
}

.segmented-control button {
  min-height: 34px;
  padding: 0 12px;
  border: 1px solid var(--atlas-line);
  border-radius: 999px;
  color: var(--atlas-muted);
  background: rgba(255, 255, 255, .66);
  cursor: pointer;
  font-size: 11px;
  font-weight: 900;
}

.segmented-control button.active {
  color: #0b0e0c;
  border-color: transparent;
  background: var(--atlas-green);
}

.bank-grid {
  display: grid;
  grid-template-columns: minmax(360px, .92fr) minmax(0, 1.08fr);
  gap: 16px;
  align-items: start;
}

.problem-bank,
.practice-panel {
  border: 1px solid var(--atlas-line);
  border-radius: 28px;
  background: rgba(251, 251, 242, .82);
  box-shadow: var(--atlas-tight);
}

.problem-bank {
  display: grid;
  gap: 6px;
  max-height: calc(100svh - 188px);
  padding: 10px;
  overflow: auto;
}

.problem-bank-head,
.problem-row {
  display: grid;
  grid-template-columns: 42px minmax(0, 1fr) 78px 86px;
  gap: 10px;
  align-items: center;
}

.problem-bank-head {
  position: sticky;
  top: 0;
  z-index: 2;
  min-height: 36px;
  padding: 0 10px;
  color: var(--atlas-muted);
  background: rgba(251, 251, 242, .94);
  font-size: 10px;
  font-weight: 950;
  letter-spacing: .13em;
  text-transform: uppercase;
}

.problem-row {
  min-height: 58px;
  padding: 9px 10px;
  border: 1px solid transparent;
  border-radius: 17px;
  color: var(--atlas-ink);
  background: rgba(255, 255, 255, .56);
  cursor: pointer;
  text-align: left;
}

.problem-row:hover,
.problem-row.active {
  border-color: var(--atlas-line-strong);
  background: #fffef6;
}

.problem-row.active {
  box-shadow: inset 4px 0 0 var(--accent, var(--atlas-green));
}

.problem-row span,
.problem-row i,
.problem-row em {
  color: var(--atlas-muted);
  font-size: 12px;
  font-style: normal;
  font-weight: 850;
}

.problem-row strong {
  overflow: hidden;
  line-height: 1.08;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.problem-row small {
  grid-column: 2 / -1;
  overflow: hidden;
  color: var(--atlas-muted);
  font-size: 11px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.problem-row em,
.difficulty-pill {
  justify-self: start;
  padding: 5px 8px;
  border-radius: 999px;
  font-size: 11px;
  font-style: normal;
  font-weight: 950;
}

.difficulty-easy { color: #245126; background: rgba(183, 255, 60, .28); }
.difficulty-medium { color: #805012; background: rgba(255, 183, 77, .24); }
.difficulty-hard { color: #7c261d; background: rgba(255, 122, 26, .20); }

.practice-panel {
  position: sticky;
  top: 168px;
  display: grid;
  gap: 16px;
  padding: clamp(20px, 3vw, 34px);
}

.practice-head {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: start;
}

.practice-panel h3 {
  margin: 8px 0 0;
  max-width: 30ch;
  font-size: clamp(28px, 3.4vw, 44px);
  line-height: .96;
  letter-spacing: -.065em;
}

.task-meta {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
}

.task-meta span {
  display: grid;
  gap: 5px;
  min-height: 68px;
  padding: 11px 12px;
  border-radius: 17px;
  color: var(--atlas-ink);
  background: rgba(17, 21, 17, .055);
  line-height: 1.22;
}

.task-meta strong {
  color: var(--atlas-muted);
  font-size: 10px;
  font-weight: 950;
  letter-spacing: .12em;
  text-transform: uppercase;
}

.bank-progress {
  display: grid;
  gap: 7px;
}

.bank-progress span {
  color: var(--atlas-muted);
  font-size: 12px;
  font-weight: 850;
}

.trainer-card {
  min-height: 560px;
  padding: clamp(24px, 4vw, 46px);
}

.trainer-card h3 {
  margin: 8px 0 0;
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(48px, 7vw, 92px);
  line-height: .82;
  letter-spacing: -.1em;
}

.card-source {
  margin-top: 14px;
  color: var(--atlas-muted);
  line-height: 1.45;
}

.cloze {
  margin-top: 20px;
  color: #f7f8ef;
  background:
    radial-gradient(circle at 90% 0%, color-mix(in srgb, var(--accent) 36%, transparent), transparent 16rem),
    linear-gradient(135deg, #0b0e0c, #1d271f);
}

.choice-grid {
  margin-top: 16px;
}

.choice {
  border-color: var(--atlas-line);
  background: rgba(255, 255, 255, .68);
}

.trainer-side {
  position: sticky;
  top: 168px;
  display: grid;
  gap: 16px;
  padding: 20px;
}

.progress-bar {
  background: rgba(17, 21, 17, .10);
}

.progress-bar span {
  background: linear-gradient(90deg, var(--accent, var(--atlas-blue)), var(--atlas-green));
}

.export-lab {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.export-card {
  display: grid;
  align-content: space-between;
  gap: 28px;
  min-height: 300px;
  padding: 24px;
}

.export-mark {
  display: grid;
  place-items: center;
  width: fit-content;
  min-width: 70px;
  height: 52px;
  padding: 0 16px;
  border-radius: 18px;
  color: #0b0e0c;
  background: var(--accent, var(--atlas-green));
  font-weight: 950;
}

.export-card h4 {
  margin: 20px 0 0;
  font-size: 34px;
  line-height: .92;
  letter-spacing: -.07em;
}

.export-card p {
  color: var(--atlas-muted);
  line-height: 1.45;
}

.learning-os,
.learner-dashboard {
  display: grid;
  grid-template-columns: minmax(260px, .9fr) minmax(0, 1.25fr) minmax(240px, .75fr);
  gap: 16px;
  align-items: stretch;
}

.today-panel,
.path-panel,
.recall-panel {
  border: 1px solid var(--atlas-line);
  border-radius: 32px;
  background: rgba(251, 251, 242, .82);
  box-shadow: var(--atlas-tight);
  padding: 22px;
  overflow: hidden;
}

.today-panel h2,
.path-panel h2 {
  margin: 8px 0 16px;
  font-size: clamp(28px, 4vw, 44px);
  line-height: .9;
  letter-spacing: -.07em;
}

.assignment-list {
  display: grid;
  gap: 9px;
}

.assignment-row {
  display: grid;
  grid-template-columns: 42px minmax(0, 1fr);
  gap: 10px 12px;
  align-items: center;
  padding: 12px;
  border: 1px solid var(--atlas-line);
  border-radius: 20px;
  color: var(--atlas-ink);
  background: rgba(255, 255, 255, .62);
}

.assignment-row span {
  grid-row: span 2;
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  border-radius: 14px;
  color: #0b0e0c;
  background: var(--accent, var(--atlas-green));
  font-weight: 950;
}

.assignment-row strong {
  line-height: 1.05;
}

.assignment-row small {
  color: var(--atlas-muted);
  line-height: 1.25;
}

.skill-road {
  position: relative;
  display: grid;
  gap: 8px;
  min-height: 0;
  padding: 4px 0;
}

.skill-road::before {
  display: none;
}

.skill-node {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 10px;
  align-items: center;
  min-height: 44px;
  padding: 8px 10px;
  border: 1px solid var(--atlas-line);
  border-radius: 16px;
  color: var(--atlas-ink);
  background: #f7f8ef;
  box-shadow: 0 6px 18px rgba(15, 22, 17, .07);
}

.skill-node.unlocked {
  background: var(--accent, var(--atlas-green));
}

.skill-node span {
  max-width: none;
  overflow: hidden;
  text-overflow: ellipsis;
  font-size: 12px;
  font-weight: 950;
  white-space: nowrap;
}

.skill-node strong {
  font-size: 13px;
}

.recall-panel {
  color: #f7f8ef;
  background:
    radial-gradient(circle at 82% 8%, rgba(183, 255, 60, .26), transparent 14rem),
    linear-gradient(135deg, #0b0e0c, #1a241d);
}

.recall-panel h2 {
  margin: 10px 0 0;
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(64px, 10vw, 118px);
  line-height: .78;
  letter-spacing: -.1em;
}

.recall-panel p {
  color: rgba(247, 248, 239, .68);
  line-height: 1.45;
}

.recall-modes {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.recall-modes span {
  padding: 8px 10px;
  border: 1px solid rgba(247, 248, 239, .14);
  border-radius: 999px;
  color: rgba(247, 248, 239, .74);
  background: rgba(247, 248, 239, .07);
  font-size: 12px;
  font-weight: 800;
}

.learner-dashboard {
  grid-template-columns: minmax(260px, .86fr) minmax(360px, 1.25fr) minmax(260px, .86fr);
}

.planner-card,
.path-card,
.compliance-card {
  position: relative;
  overflow: hidden;
  border: 1px solid var(--atlas-line);
  border-radius: 32px;
  background: rgba(251, 251, 242, .82);
  box-shadow: var(--atlas-tight);
  padding: 22px;
}

.planner-card {
  color: #f7f8ef;
  background:
    radial-gradient(circle at 88% 0%, rgba(183, 255, 60, .24), transparent 14rem),
    linear-gradient(135deg, #0b0e0c, #1b251e);
}

.planner-card .kicker,
.planner-card h2,
.planner-card strong {
  color: #f7f8ef;
}

.planner-card h2,
.path-card h2,
.compliance-card h2 {
  margin: 8px 0 16px;
  font-size: clamp(30px, 4vw, 48px);
  line-height: .88;
  letter-spacing: -.075em;
}

.planner-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 9px;
}

.planner-metric {
  display: grid;
  gap: 5px;
  min-height: 86px;
  padding: 12px;
  border: 1px solid rgba(247, 248, 239, .12);
  border-radius: 18px;
  background: rgba(247, 248, 239, .07);
}

.planner-metric span {
  color: rgba(247, 248, 239, .52);
  font-size: 10px;
  font-weight: 950;
  letter-spacing: .14em;
  text-transform: uppercase;
}

.planner-metric strong {
  font-size: 26px;
  line-height: .95;
  letter-spacing: -.055em;
}

.path-thread {
  position: relative;
  display: grid;
  gap: 10px;
}

.path-thread::before {
  content: "";
  position: absolute;
  left: 20px;
  top: 18px;
  bottom: 18px;
  width: 2px;
  background: linear-gradient(var(--atlas-green), rgba(17, 21, 17, .12));
}

.path-step {
  position: relative;
  display: grid;
  grid-template-columns: 42px minmax(0, 1fr) auto;
  gap: 12px;
  align-items: center;
  min-height: 62px;
  padding: 10px 12px 10px 8px;
  border: 1px solid var(--atlas-line);
  border-radius: 20px;
  color: var(--atlas-ink);
  background: rgba(255, 255, 255, .62);
}

.path-step i {
  z-index: 1;
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border-radius: 15px;
  color: #0b0e0c;
  background: var(--accent, var(--atlas-green));
  font-size: 11px;
  font-style: normal;
  font-weight: 950;
}

.path-step strong {
  display: block;
  line-height: 1.05;
}

.path-step small {
  color: var(--atlas-muted);
}

.path-step em {
  padding: 6px 9px;
  border-radius: 999px;
  color: #0b0e0c;
  background: var(--atlas-green);
  font-size: 11px;
  font-style: normal;
  font-weight: 950;
}

.compliance-list {
  display: grid;
  gap: 9px;
}

.compliance-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 12px;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid var(--atlas-line);
}

.compliance-row:last-child { border-bottom: 0; }

.compliance-row strong {
  display: block;
  line-height: 1.05;
}

.compliance-row span {
  color: var(--atlas-muted);
  font-size: 12px;
}

.compliance-row i {
  font-style: normal;
  font-weight: 950;
}

.course-playbook {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
}

.course-playbook.syllabus-board {
  grid-template-columns: minmax(260px, .72fr) minmax(0, 1.28fr);
  align-items: stretch;
}

.syllabus-summary,
.syllabus-list {
  border: 1px solid var(--atlas-line);
  border-radius: 28px;
  background: rgba(251, 251, 242, .82);
  box-shadow: var(--atlas-tight);
  padding: 22px;
}

.syllabus-summary {
  display: grid;
  align-content: space-between;
  gap: 18px;
  color: #f7f8ef;
  background:
    radial-gradient(circle at 84% 4%, color-mix(in srgb, var(--accent) 42%, transparent), transparent 14rem),
    linear-gradient(135deg, #0b0e0c, #1a241d);
}

.syllabus-summary h2 {
  margin: 8px 0 0;
  font-size: clamp(30px, 4.2vw, 50px);
  line-height: .88;
  letter-spacing: -.075em;
}

.syllabus-summary p {
  color: rgba(247, 248, 239, .68);
  line-height: 1.45;
}

.syllabus-metrics {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
}

.syllabus-metrics span {
  display: grid;
  gap: 4px;
  padding: 11px;
  border-radius: 16px;
  background: rgba(247, 248, 239, .08);
  color: rgba(247, 248, 239, .64);
  font-size: 11px;
}

.syllabus-metrics strong {
  color: #f7f8ef;
  font-size: 22px;
  line-height: .95;
}

.syllabus-list {
  display: grid;
  gap: 9px;
}

.syllabus-unit {
  display: grid;
  grid-template-columns: 46px minmax(0, 1fr) auto;
  gap: 12px;
  align-items: center;
  min-height: 66px;
  padding: 10px;
  border: 1px solid var(--atlas-line);
  border-radius: 20px;
  color: var(--atlas-ink);
  background: rgba(255, 255, 255, .58);
  text-decoration: none;
}

.syllabus-unit:hover { background: #fffef6; }

.syllabus-unit > span {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border-radius: 15px;
  color: #0b0e0c;
  background: var(--accent, var(--atlas-green));
  font-size: 12px;
  font-weight: 950;
}

.syllabus-unit strong {
  display: block;
  line-height: 1.08;
}

.syllabus-unit small {
  color: var(--atlas-muted);
}

.syllabus-unit em {
  justify-self: end;
  padding: 7px 10px;
  border-radius: 999px;
  color: var(--atlas-muted);
  background: rgba(17, 21, 17, .06);
  font-size: 11px;
  font-style: normal;
  font-weight: 900;
}

.course-playbook article {
  display: grid;
  gap: 8px;
  padding: 16px;
  border: 1px solid var(--atlas-line);
  border-radius: 24px;
  background: rgba(251, 251, 242, .78);
  box-shadow: var(--atlas-tight);
}

.course-playbook span {
  color: var(--atlas-blue);
  font-size: 11px;
  font-weight: 950;
  letter-spacing: .14em;
}

.course-playbook strong {
  font-size: 22px;
  line-height: .95;
  letter-spacing: -.045em;
}

.course-playbook small {
  color: var(--atlas-muted);
  line-height: 1.32;
}

.lesson-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 8px;
}

.lesson-meta span {
  padding: 4px 8px;
  border-radius: 999px;
  color: var(--atlas-muted);
  background: rgba(17, 21, 17, .06);
  font-size: 11px;
  font-weight: 850;
}

.brief-plan,
.memory-board {
  display: grid;
  gap: 8px;
  margin-top: 14px;
}

.brief-plan strong {
  letter-spacing: -.03em;
}

.brief-plan span,
.memory-board span {
  padding: 10px 12px;
  border-radius: 16px;
  color: var(--atlas-muted);
  background: rgba(17, 21, 17, .06);
  font-size: 13px;
}

.grade-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
}

.grade-grid button {
  min-height: 50px;
  border: 1px solid var(--atlas-line);
  border-radius: 18px;
  color: var(--atlas-ink);
  background: rgba(255, 255, 255, .70);
  cursor: pointer;
  font-weight: 900;
}

.grade-grid button:nth-child(1) { background: rgba(255, 122, 26, .16); }
.grade-grid button:nth-child(3) { background: rgba(183, 255, 60, .22); }
.grade-grid button:nth-child(4) { background: rgba(45, 97, 255, .14); }

.mastery-studio {
  display: grid;
  grid-template-columns: minmax(360px, 1.15fr) minmax(280px, .85fr) minmax(280px, .85fr);
  gap: 16px;
}

.mastery-map,
.project-board,
.guide-board,
.course-project-lab {
  border: 1px solid var(--atlas-line);
  border-radius: 32px;
  background: rgba(251, 251, 242, .82);
  box-shadow: var(--atlas-tight);
  padding: 22px;
  overflow: hidden;
}

.mastery-map h2,
.project-board h2,
.guide-board h2,
.course-project-lab h2 {
  margin: 8px 0 16px;
  font-size: clamp(28px, 4vw, 44px);
  line-height: .9;
  letter-spacing: -.07em;
}

.mastery-lanes,
.project-prompts,
.guide-list,
.deliverable-list {
  display: grid;
  gap: 9px;
}

.mastery-lane {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(120px, .42fr) minmax(96px, .34fr);
  gap: 10px;
  align-items: center;
  min-height: 52px;
  padding: 10px 12px;
  border: 1px solid var(--atlas-line);
  border-radius: 16px;
  color: var(--atlas-ink);
  background: rgba(255, 255, 255, .60);
  text-align: left;
}

.mastery-lane span {
  overflow: hidden;
  color: var(--atlas-muted);
  font-size: 12px;
  font-weight: 850;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.mastery-lane strong {
  overflow: hidden;
  line-height: 1.05;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.mastery-lane i {
  display: block;
  height: 10px;
  border-radius: 999px;
  background: rgba(17, 21, 17, .10);
  overflow: hidden;
}

.mastery-lane b {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--accent, var(--atlas-blue)), var(--atlas-green));
}

.project-board {
  color: #f7f8ef;
  background:
    radial-gradient(circle at 82% 8%, rgba(45, 97, 255, .24), transparent 16rem),
    linear-gradient(135deg, #0b0e0c, #1b241d);
}

.project-board .kicker { color: var(--atlas-green); }

.project-board p,
.guide-board p,
.course-project-lab p {
  color: var(--atlas-muted);
  line-height: 1.48;
}

.project-board p { color: rgba(247, 248, 239, .68); }

.project-prompts button,
.guide-list button {
  display: grid;
  gap: 5px;
  padding: 12px;
  border: 1px solid var(--atlas-line);
  border-radius: 18px;
  color: var(--atlas-ink);
  background: rgba(255, 255, 255, .62);
  text-align: left;
}

.project-prompts button {
  border-color: rgba(247, 248, 239, .14);
  color: #f7f8ef;
  background: rgba(247, 248, 239, .08);
}

.project-prompts strong {
  color: var(--accent, var(--atlas-green));
  font-size: 13px;
}

.project-prompts span,
.guide-list span {
  color: inherit;
  opacity: .72;
  line-height: 1.28;
}

.guide-board {
  background:
    radial-gradient(circle at 100% 0%, rgba(183, 255, 60, .18), transparent 15rem),
    rgba(251, 251, 242, .82);
}

.course-project-lab {
  display: grid;
  grid-template-columns: minmax(240px, .68fr) minmax(0, 1fr) minmax(220px, .52fr);
  gap: 16px;
  align-items: start;
}

.project-brief {
  min-height: 100%;
}

.deliverable-row {
  display: grid;
  grid-template-columns: 42px minmax(0, 1fr);
  gap: 4px 12px;
  align-items: center;
  min-height: 64px;
  padding: 10px;
  border: 1px solid var(--atlas-line);
  border-radius: 18px;
  color: var(--atlas-ink);
  background: rgba(255, 255, 255, .60);
  text-decoration: none;
}

.deliverable-row span {
  grid-row: span 2;
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  border-radius: 14px;
  color: #0b0e0c;
  background: var(--accent, var(--atlas-green));
  font-weight: 950;
}

.deliverable-row strong {
  line-height: 1.08;
}

.deliverable-row small {
  color: var(--atlas-muted);
}

.study-guide-card {
  min-height: 100%;
  padding: 18px;
  border-radius: 24px;
  color: #f7f8ef;
  background: linear-gradient(135deg, #0b0e0c, #1b241d);
}

.study-guide-card .kicker { color: var(--atlas-green); }

.study-guide-card h3 {
  margin: 8px 0 10px;
  font-size: 32px;
  line-height: .9;
  letter-spacing: -.06em;
}

.study-guide-card p {
  color: rgba(247, 248, 239, .68);
}

.operations-board {
  display: grid;
  grid-template-columns: minmax(340px, 1fr) minmax(380px, 1.12fr) minmax(300px, .86fr);
  gap: 16px;
  align-items: stretch;
}

.schedule-board,
.matrix-board,
.cover-board,
.course-timeline {
  border: 1px solid var(--atlas-line);
  border-radius: 32px;
  background: rgba(251, 251, 242, .82);
  box-shadow: var(--atlas-tight);
  padding: 22px;
  overflow: hidden;
}

.schedule-board h2,
.matrix-board h2,
.cover-board h2,
.course-timeline h2 {
  margin: 8px 0 16px;
  font-size: clamp(28px, 4vw, 44px);
  line-height: .9;
  letter-spacing: -.07em;
}

.deadline-list,
.training-matrix,
.timeline-list {
  display: grid;
  gap: 8px;
}

.deadline-row {
  display: grid;
  grid-template-columns: 76px minmax(0, 1fr) 48px;
  gap: 6px 12px;
  align-items: center;
  min-height: 68px;
  padding: 11px;
  border: 1px solid var(--atlas-line);
  border-radius: 20px;
  color: var(--atlas-ink);
  background: rgba(255, 255, 255, .62);
  text-align: left;
}

.deadline-row span {
  grid-row: span 2;
  display: grid;
  place-items: center;
  height: 44px;
  border-radius: 15px;
  color: #0b0e0c;
  background: var(--accent, var(--atlas-green));
  font-size: 12px;
  font-weight: 950;
}

.deadline-row strong,
.matrix-row strong {
  line-height: 1.08;
}

.deadline-row small {
  color: var(--atlas-muted);
  line-height: 1.24;
}

.deadline-row i {
  grid-row: span 2;
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  color: var(--atlas-muted);
  background: rgba(17, 21, 17, .06);
  font-size: 12px;
  font-style: normal;
  font-weight: 950;
}

.matrix-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 132px 84px;
  gap: 10px;
  align-items: center;
  min-height: 46px;
  padding: 9px 11px;
  border: 1px solid var(--atlas-line);
  border-radius: 15px;
  color: var(--atlas-ink);
  background: rgba(255, 255, 255, .58);
  text-align: left;
}

.matrix-row i,
.matrix-row em {
  justify-self: start;
  color: var(--atlas-muted);
  font-size: 12px;
  font-style: normal;
  font-weight: 850;
}

.matrix-row em {
  padding: 5px 8px;
  border-radius: 999px;
  background: rgba(17, 21, 17, .06);
}

.cover-board {
  color: #f7f8ef;
  background:
    radial-gradient(circle at 100% 0%, rgba(183, 255, 60, .22), transparent 18rem),
    linear-gradient(135deg, #0b0e0c, #1b241d);
}

.cover-board .kicker { color: var(--atlas-green); }

.cover-stack {
  position: relative;
  display: grid;
  gap: 8px;
  min-height: 0;
  margin-top: 8px;
}

.cover-card {
  min-height: 92px;
  display: grid;
  align-content: end;
  gap: 5px;
  padding: 14px;
  border: 1px solid rgba(247, 248, 239, .14);
  border-radius: 20px;
  color: #f7f8ef;
  background:
    radial-gradient(circle at 88% 10%, color-mix(in srgb, var(--accent) 52%, transparent), transparent 12rem),
    linear-gradient(135deg, rgba(247, 248, 239, .10), rgba(247, 248, 239, .03));
  box-shadow: 0 18px 48px rgba(0, 0, 0, .26);
  text-align: left;
  transform-origin: center bottom;
}

.cover-card span {
  color: var(--atlas-green);
  font-size: 10px;
  font-weight: 950;
  letter-spacing: .18em;
  text-transform: uppercase;
}

.cover-card strong {
  max-width: none;
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(22px, 2.7vw, 32px);
  line-height: .92;
  letter-spacing: -.06em;
}

.cover-card small {
  color: rgba(247, 248, 239, .65);
}

.cover-1 { min-height: 104px; }
.cover-2,
.cover-3 {
  min-height: 86px;
  opacity: .86;
}
.cover-2 strong,
.cover-3 strong { font-size: clamp(20px, 2.2vw, 28px); }

.course-timeline {
  display: grid;
  grid-template-columns: minmax(250px, .62fr) minmax(0, 1fr);
  gap: 18px;
  align-items: start;
}

.course-timeline p {
  margin: 0;
  color: var(--atlas-muted);
  line-height: 1.48;
}

.timeline-row {
  display: grid;
  grid-template-columns: 28px minmax(0, 1fr);
  gap: 4px 10px;
  align-items: center;
  min-height: 58px;
  padding: 10px;
  border: 1px solid var(--atlas-line);
  border-radius: 18px;
  color: var(--atlas-ink);
  background: rgba(255, 255, 255, .58);
  text-decoration: none;
}

.completion-dot {
  grid-row: span 2;
  width: 22px;
  height: 22px;
  border: 2px solid rgba(17, 21, 17, .20);
  border-radius: 50%;
  background: rgba(255, 255, 255, .60);
}

.completion-dot.done {
  border-color: transparent;
  background: var(--atlas-green);
  box-shadow: inset 0 0 0 5px #0b0e0c;
}

.timeline-row strong {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.timeline-row small {
  color: var(--atlas-muted);
}

@media (max-width: 1180px) {
  .command-bar { grid-template-columns: 220px 1fr; }
  .command-stats { display: none; }
  .section-jump { top: 88px; }
  .atlas-grid,
  .learner-dashboard,
  .learning-os,
  .mastery-studio,
  .operations-board,
  .bank-grid,
  .course-timeline,
  .course-project-lab,
  .course-control-strip,
  .course-playbook.syllabus-board,
  .reader-grid,
  .studio-masthead,
  .trainer-grid { grid-template-columns: 1fr; }
  .lesson-rail,
  .reader-brief,
  .trainer-side { position: static; max-height: none; }
  .lesson-rail {
    grid-auto-flow: column;
    grid-auto-columns: minmax(190px, 250px);
    overflow-x: auto;
  }
  .course-row {
    grid-template-columns: minmax(0, 1fr) 72px 80px;
  }
  .course-row .row-readiness,
  .course-row .row-meter { display: none; }
  .bank-toolbar {
    display: grid;
    align-items: start;
  }
  .bank-controls { justify-items: start; }
  .practice-panel { position: static; }
}

@media (max-width: 760px) {
  .atlas-shell { padding: 10px 10px 42px; }
  .atlas-shell::before { width: 76vw; opacity: .18; }
  .command-bar {
    position: static;
    grid-template-columns: 1fr;
    border-radius: 24px;
  }
  .brand-lockup { min-height: 58px; }
  .command-search input { min-height: 56px; }
  .course-dock { grid-auto-columns: 220px; }
  .section-jump {
    position: static;
    width: 100%;
    border-radius: 22px;
  }
  .section-jump::before { display: none; }
  .jump-link {
    flex: 1 0 auto;
    min-width: 112px;
  }
  .atlas-landing,
  .course-playbook,
  .course-control-strip,
  .export-lab { grid-template-columns: 1fr; }
  .syllabus-metrics { grid-template-columns: 1fr; }
  .syllabus-unit { grid-template-columns: 40px minmax(0, 1fr); }
  .syllabus-unit em { grid-column: 2; justify-self: start; }
  .matrix-row { grid-template-columns: minmax(0, 1fr); }
  .matrix-row i,
  .matrix-row em { grid-column: 1; }
  .landing-copy,
  .landing-console,
  .mission-board,
  .priority-panel,
  .provider-lane,
  .studio-masthead,
  .lesson-card,
  .trainer-card,
  .trainer-side,
  .reader-brief,
  .export-card {
    border-radius: 26px;
  }
  .landing-copy { min-height: 360px; padding: 28px; }
  .landing-copy h1,
  .studio-copy h1 { font-size: 56px; }
  .priority-row {
    grid-template-columns: 46px minmax(0, 1fr);
  }
  .priority-row .row-meter { grid-column: 1 / -1; width: 100%; }
  .course-row {
    grid-template-columns: minmax(0, 1fr);
  }
  .course-row .row-stat,
  .course-row .row-readiness,
  .course-row .row-meter { display: none; }
  .mode-switch {
    position: static;
    width: 100%;
  }
  .mode-switch .tab-button { flex: 1; }
  .lesson-card > summary {
    grid-template-columns: 36px minmax(0, 1fr);
  }
  .lesson-card > summary .status-chip { display: none; }
  .section-body { padding: 0 18px 22px; }
  .task-meta { grid-template-columns: 1fr; }
  .problem-bank-head { display: none; }
  .studio-copy h1 {
    max-width: 100%;
    overflow-wrap: anywhere;
  }
  .course-cover-panel,
  .studio-inspector,
  .course-control-strip,
  .course-playbook.syllabus-board,
  .bank-toolbar,
  .bank-grid {
    width: 100%;
    max-width: 100%;
  }
  .cover-unit span,
  .syllabus-unit strong,
  .path-step strong,
  .problem-row strong,
  .problem-row small {
    overflow-wrap: anywhere;
    white-space: normal;
  }
  .problem-row {
    grid-template-columns: 34px minmax(0, 1fr);
  }
  .problem-row i,
  .problem-row em,
  .problem-row small { grid-column: 2; }
  .choice-grid { grid-template-columns: 1fr; }
}
"""


APP_JS = r"""
const app = document.querySelector("#app");
const tg = window.Telegram?.WebApp;
if (tg) {
  tg.ready();
  tg.expand();
  document.documentElement.classList.add("telegram-webapp");
}

const state = {
  data: null,
  discipline: null,
  tab: "home",
  query: "",
  cardIndex: 0,
  answered: null,
  showAnswer: false,
  cardKind: "all",
  cardSort: "topic",
  briefHidden: localStorage.getItem("ucp-miniapp-reader-brief") === "hidden",
};

const progressKey = (slug) => `ucp-miniapp-progress:${slug}`;

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function inlineMd(value) {
  let text = escapeHtml(value);
  text = text.replace(/\[\[([^\]|]+)\|([^\]]+)\]\]/g, "$2");
  text = text.replace(/\[\[([^\]]+)\]\]/g, "$1");
  text = text.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  text = text.replace(/`([^`]+)`/g, "<code>$1</code>");
  text = text.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noreferrer">$1</a>');
  return text;
}

function stripPlantUmlBlocks(markdown) {
  return String(markdown || "")
    .replace(/```(?:plantuml|puml)\s*[\s\S]*?```/gi, "")
    .replace(/@startuml[\s\S]*?@enduml/gi, "");
}

function renderMarkdown(markdown) {
  const lines = stripPlantUmlBlocks(markdown).split(/\r?\n/);
  const out = [];
  let list = null;
  let table = [];

  const closeList = () => {
    if (list) {
      out.push(`</${list}>`);
      list = null;
    }
  };
  const closeTable = () => {
    if (!table.length) return;
    const rows = table.filter((row) => !/^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$/.test(row));
    if (rows.length) {
      out.push("<table>");
      rows.forEach((row, idx) => {
        const cells = row.replace(/^\||\|$/g, "").split("|").map((cell) => cell.trim());
        const tag = idx === 0 ? "th" : "td";
        out.push(`<tr>${cells.map((cell) => `<${tag}>${inlineMd(cell)}</${tag}>`).join("")}</tr>`);
      });
      out.push("</table>");
    }
    table = [];
  };

  for (const raw of lines) {
    const line = raw.trimEnd();
    if (/^\s*\|.+\|\s*$/.test(line)) {
      closeList();
      table.push(line);
      continue;
    }
    closeTable();
    if (!line.trim()) {
      closeList();
      continue;
    }
    const heading = line.match(/^(#{3,5})\s+(.+)$/);
    if (heading) {
      closeList();
      const level = Math.min(4, heading[1].length);
      out.push(`<h${level}>${inlineMd(heading[2])}</h${level}>`);
      continue;
    }
    if (/^>\s?/.test(line)) {
      closeList();
      out.push(`<blockquote>${inlineMd(line.replace(/^>\s?/, ""))}</blockquote>`);
      continue;
    }
    const unordered = line.match(/^\s*[-*]\s+(.+)$/);
    if (unordered) {
      if (list !== "ul") {
        closeList();
        out.push("<ul>");
        list = "ul";
      }
      out.push(`<li>${inlineMd(unordered[1])}</li>`);
      continue;
    }
    const ordered = line.match(/^\s*\d+\.\s+(.+)$/);
    if (ordered) {
      if (list !== "ol") {
        closeList();
        out.push("<ol>");
        list = "ol";
      }
      out.push(`<li>${inlineMd(ordered[1])}</li>`);
      continue;
    }
    closeList();
    out.push(`<p>${inlineMd(line)}</p>`);
  }
  closeList();
  closeTable();
  return out.join("\n");
}

function setHash(slug, tab = "read") {
  if (!slug) {
    history.replaceState(null, "", "#/");
    return;
  }
  history.replaceState(null, "", `#/d/${slug}/${tab}`);
}

function resetScroll() {
  requestAnimationFrame(() => window.scrollTo(0, 0));
}

function parseHash() {
  const parts = location.hash.replace(/^#\/?/, "").split("/").filter(Boolean);
  if (parts[0] === "d") {
    state.discipline = parts[1] || state.data.disciplines[0].slug;
    state.tab = parts[2] || "read";
  } else {
    state.discipline = null;
    state.tab = "home";
  }
}

function stats() {
  const disciplines = state.data.disciplines;
  return {
    disciplines: disciplines.length,
    sections: disciplines.reduce((sum, item) => sum + item.stats.sections, 0),
    cards: disciplines.reduce((sum, item) => sum + item.stats.cards, 0),
  };
}

function currentDiscipline() {
  return state.data.disciplines.find((item) => item.slug === state.discipline) || state.data.disciplines[0];
}

function providerOf(item) {
  const path = item.course_dir || item.source_path || "";
  if (path.includes("/Бауманка/")) return "Бауманка";
  if (path.includes("/ВШЭ/")) return "ВШЭ";
  return "UCP";
}

function pluralRu(count, one, few, many) {
  const value = Math.abs(Number(count) || 0) % 100;
  const last = value % 10;
  if (value > 10 && value < 20) return many;
  if (last > 1 && last < 5) return few;
  if (last === 1) return one;
  return many;
}

function groupedDisciplines() {
  const groups = new Map();
  for (const item of state.data.disciplines) {
    const provider = providerOf(item);
    if (!groups.has(provider)) groups.set(provider, []);
    groups.get(provider).push(item);
  }
  return [...groups.entries()].map(([provider, items]) => ({ provider, items }));
}

function courseReadiness(item) {
  const cards = item.stats.cards || 0;
  const sections = item.stats.sections || 0;
  if (cards > 0 && sections >= 12) return "ready";
  if (sections >= 8) return "read";
  return "draft";
}

function readinessText(item) {
  const value = courseReadiness(item);
  if (value === "ready") return "готово к повторению";
  if (value === "read") return "нужно добить вопросы";
  return "сырой контур";
}

function coveragePercent(item) {
  const sectionWeight = Math.min(52, (item.stats.sections || 0) * 4);
  const cardWeight = Math.min(48, (item.stats.cards || 0) * 0.8);
  return Math.max(6, Math.min(100, Math.round(sectionWeight + cardWeight)));
}

function providerStats(provider, items) {
  return {
    provider,
    courses: items.length,
    sections: items.reduce((sum, item) => sum + item.stats.sections, 0),
    cards: items.reduce((sum, item) => sum + item.stats.cards, 0),
  };
}

function nextActionLabel(item) {
  if ((item.stats.cards || 0) > 0) return "Повторить вопросы";
  if ((item.stats.sections || 0) >= 8) return "Собрать чеклист";
  return "Разобрать raw notes";
}

function reviewLoadLabel(item) {
  const cards = item.stats.cards || 0;
  if (cards >= 200) return "heavy review";
  if (cards >= 50) return "active recall";
  return "read track";
}

function lessonKind(section) {
  const hay = `${section.title} ${section.summary || ""}`.toLowerCase();
  if (/тест|экзам|вопрос|quiz|qa|q&a/.test(hay)) return "quiz";
  if (/практи|задач|кейс|домаш|дз|project/.test(hay)) return "practice";
  if (/глоссар|справочник|формул|метрик/.test(hay)) return "reference";
  return "lesson";
}

function lessonStatus(index) {
  if (index < 2) return "core";
  if (index < 5) return "next";
  return "queue";
}

function lessonEta(section) {
  const chars = String(section.plain || section.markdown || "").length;
  return Math.max(6, Math.min(45, Math.round(chars / 900) * 6 || 8));
}

function scheduleWindow(index) {
  if (index === 0) return "Сегодня";
  if (index === 1) return "Завтра";
  return `Sprint +${index + 1}`;
}

function complianceState(item) {
  if ((item.stats.cards || 0) > 0 && (item.stats.sections || 0) >= 12) return "cert-ready";
  if ((item.stats.sections || 0) >= 8) return "in-progress";
  return "intake";
}

function complianceText(item) {
  const state = complianceState(item);
  if (state === "cert-ready") return "готов к зачёту";
  if (state === "in-progress") return "нужно добить recall";
  return "нужен intake";
}

function masteryBand(item) {
  const pct = coveragePercent(item);
  if (pct >= 90) return "mastery";
  if (pct >= 55) return "progress";
  return "draft";
}

function practiceSignal(item) {
  const title = item.title.toLowerCase();
  if (/аналит|данн|data|метрик/.test(title)) return "метрики + разбор кейса";
  if (/разработ|low|архитект/.test(title)) return "схема + прототип";
  if (/лидер|команд/.test(title)) return "ситуационный разбор";
  return "проектный артефакт";
}

function studyGuideMode(item) {
  if ((item.stats.cards || 0) > 0) return "банк + quiz";
  if ((item.stats.sections || 0) > 20) return "summary + mind map";
  return "study guide";
}

function streakDays(item) {
  return Math.max(2, Math.min(14, Math.round(coveragePercent(item) / 9)));
}

function pacingLabel(item) {
  if ((item.stats.cards || 0) > 0) return "практика";
  if ((item.stats.sections || 0) >= 12) return "самостоятельно";
  return "intake";
}

function moduleState(index) {
  if (index < 2) return "готов";
  if (index < 5) return "следующий";
  return "очередь";
}

function unitLabel(section, index) {
  const kind = lessonKind(section);
  if (kind === "quiz") return "контроль";
  if (kind === "practice") return "практика";
  if (kind === "reference") return "справочник";
  return index < 2 ? "core" : "lesson";
}

function quickNavItems() {
  if (state.discipline) {
    if (state.tab === "bank" || state.tab === "cards") {
      return [];
    }
    return [
      ["overview", "Overview"],
      ["playbook", "Playbook"],
      ["schedule", "Schedule"],
      ["project", "Project"],
      ["material", "Material"],
    ];
  }
  return [
    ["dashboard", "Dashboard"],
    ["learning-os", "Learning OS"],
    ["operations", "Ops"],
    ["mastery", "Mastery"],
    ["courses", "Courses"],
  ];
}

function shell(inner) {
  const disciplines = state.data.disciplines;
  const total = stats();
  const jumpItems = quickNavItems();
  app.innerHTML = `
    <div class="atlas-shell">
      <header class="command-bar">
        <button class="brand-lockup" data-home aria-label="Главная">
          <span class="brand-sigil">U</span>
          <span>
            <strong>UCP Atlas</strong>
            <small>Obsidian learning webapp</small>
          </span>
        </button>
        <label class="command-search">
          <span>search</span>
          <input id="globalSearch" value="${escapeHtml(state.query)}" placeholder="Искать тему, метрику, практику, экзамен…" autocomplete="off">
        </label>
        <div class="command-stats" aria-label="Сводка базы">
          <span><strong>${total.disciplines}</strong> дисциплин</span>
          <span><strong>${total.sections}</strong> разделов</span>
          <span><strong>${total.cards}</strong> вопросов</span>
        </div>
      </header>
      <nav class="course-dock" aria-label="Все дисциплины">
          ${disciplines.map((item) => `
            <button class="dock-pill ${item.slug === state.discipline ? "active" : ""}" data-open="${item.slug}" style="--accent:${item.color}">
              <span>
                <strong>${escapeHtml(item.title)}</strong>
                <small>${escapeHtml(providerOf(item))} · ${item.stats.sections} тем · ${item.stats.cards} вопросов</small>
              </span>
              <i>${coveragePercent(item)}%</i>
            </button>
          `).join("")}
      </nav>
      ${jumpItems.length ? `<nav class="section-jump" aria-label="Быстрая навигация по экрану">
        ${jumpItems.map(([id, label]) => `<button class="jump-link" type="button" data-jump="${id}">${escapeHtml(label)}</button>`).join("")}
      </nav>` : ""}
      <main class="workspace">${inner}</main>
    </div>
  `;
  bindShell();
}

function bindShell() {
  document.querySelector("[data-home]")?.addEventListener("click", () => {
    state.discipline = null;
    state.tab = "home";
    state.query = "";
    state.answered = null;
    state.showAnswer = false;
    setHash();
    render();
    resetScroll();
  });
  document.querySelectorAll("[data-open]").forEach((button) => {
    button.addEventListener("click", () => {
      state.discipline = button.dataset.open;
      state.tab = "read";
      state.query = "";
      state.cardIndex = Number(localStorage.getItem(progressKey(state.discipline)) || 0);
      state.answered = null;
      state.showAnswer = false;
      setHash(state.discipline, "read");
      render();
      resetScroll();
    });
  });
  document.querySelectorAll("[data-jump]").forEach((button) => {
    button.addEventListener("click", () => {
      const target = document.getElementById(button.dataset.jump);
      if (!target) return;
      target.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });
  const input = document.querySelector("#globalSearch");
  input?.addEventListener("input", (event) => {
    state.query = event.target.value;
    render();
  });
}

function renderHome() {
  const total = stats();
  const sorted = [...state.data.disciplines].sort((a, b) => (b.stats.cards + b.stats.sections) - (a.stats.cards + a.stats.sections));
  const focus = sorted.slice(0, 5);
  const groups = groupedDisciplines();
  const sourceStats = groups.map((group) => providerStats(group.provider, group.items));
  shell(`
    <section class="atlas-landing" id="dashboard">
      <div class="landing-copy">
        <div class="kicker">Read-only snapshot · HSE · BMSTU · UCP</div>
        <h1>Учебный атлас</h1>
        <p>Навигационный слой по дисциплинам: темы, практические вопросы и готовность к повторению видны без поиска по папкам.</p>
      </div>
      <aside class="landing-console">
        <div class="console-line"><span>inventory</span><strong>${total.disciplines} courses</strong></div>
        <div class="console-line"><span>content graph</span><strong>${total.sections} sections</strong></div>
        <div class="console-line"><span>практика</span><strong>${total.cards} вопросов</strong></div>
        <button class="primary-button" data-open="${state.data.disciplines[0].slug}">Открыть первый курс</button>
      </aside>
    </section>
    ${state.query ? renderSearchResults() : `
      <section class="atlas-grid">
        <aside class="mission-board">
          <div class="kicker">Операционный срез</div>
          <h2>Что заполнено и где тонко</h2>
          <p>Курсы без банка вопросов остаются в read-контуре. Следующий слой: чеклисты, практикум и экзаменационные вопросы.</p>
          <div class="source-stack">
            ${sourceStats.map((group) => `
              <button class="source-tile">
                <strong>${escapeHtml(group.provider)}</strong>
                <span>${group.courses} курсов · ${group.sections} тем · ${group.cards} вопросов</span>
              </button>
            `).join("")}
          </div>
        </aside>
        <section class="priority-panel">
          <div class="panel-head">
            <div>
              <div class="kicker">Приоритет входа</div>
              <h2>Самые плотные дисциплины</h2>
            </div>
            <span class="status-chip">${focus.length} в фокусе</span>
          </div>
          <div class="priority-list">
            ${focus.map((item, idx) => `
              <article class="priority-row" data-open="${item.slug}" style="--accent:${item.color}">
                <span class="row-rank">${String(idx + 1).padStart(2, "0")}</span>
                <div>
                  <strong>${escapeHtml(item.title)}</strong>
                  <small>${escapeHtml(providerOf(item))} · ${escapeHtml(readinessText(item))}</small>
                </div>
                <span class="row-meter"><i style="width:${coveragePercent(item)}%"></i></span>
              </article>
            `).join("")}
          </div>
        </section>
      </section>
      <section class="learner-dashboard" id="learning-os">
        <article class="planner-card">
          <div>
            <div class="kicker">Учебный dashboard</div>
            <h2>Сегодня</h2>
          </div>
          <div class="planner-grid">
            <div class="planner-metric"><span>Фокус</span><strong>${focus.length}</strong><small>курсов в работе</small></div>
            <div class="planner-metric"><span>Streak</span><strong>${Math.max(...focus.map(streakDays))}d</strong><small>ежедневный темп</small></div>
            <div class="planner-metric"><span>Recall</span><strong>${total.cards}</strong><small>вопросов</small></div>
            <div class="planner-metric"><span>Deadline</span><strong>48h</strong><small>следующий слот</small></div>
          </div>
        </article>
        <article class="path-card">
          <div class="panel-head">
            <div>
              <div class="kicker">Маршрут</div>
              <h2>Следующий правильный шаг</h2>
            </div>
            <span class="status-chip">path + review</span>
          </div>
          <div class="path-thread">
            ${focus.slice(0, 5).map((item, idx) => `
              <button class="path-step" data-open="${item.slug}" style="--accent:${item.color}">
                <i>${String(idx + 1).padStart(2, "0")}</i>
                <span>
                  <strong>${escapeHtml(item.title)}</strong>
                  <small>${escapeHtml(nextActionLabel(item))} · ${escapeHtml(pacingLabel(item))}</small>
                </span>
                <em>${coveragePercent(item)}%</em>
              </button>
            `).join("")}
          </div>
        </article>
        <article class="compliance-card">
          <div class="kicker">Контроль</div>
          <h2>Статусы</h2>
          <div class="compliance-list">
            ${sourceStats.map((group) => `
              <div class="compliance-row">
                <span>
                  <strong>${escapeHtml(group.provider)}</strong>
                  <span>${group.courses} курсов · ${group.sections} тем</span>
                </span>
                <i>${group.cards}</i>
              </div>
            `).join("")}
          </div>
        </article>
      </section>
      <section class="operations-board" id="operations">
        <article class="schedule-board">
          <div class="panel-head">
            <div>
              <div class="kicker">Schedule</div>
              <h2>План прохождения</h2>
            </div>
            <span class="status-chip">self-paced</span>
          </div>
          <div class="deadline-list">
            ${focus.slice(0, 5).map((item, idx) => `
              <button class="deadline-row" data-open="${item.slug}" style="--accent:${item.color}">
                <span>${escapeHtml(scheduleWindow(idx))}</span>
                <strong>${escapeHtml(nextActionLabel(item))}</strong>
                <small>${escapeHtml(item.title)}</small>
                <i>${coveragePercent(item)}%</i>
              </button>
            `).join("")}
          </div>
        </article>
        <article class="matrix-board">
          <div class="panel-head">
            <div>
              <div class="kicker">Training matrix</div>
              <h2>Статусы дисциплин</h2>
            </div>
            <span class="status-chip">compliance</span>
          </div>
          <div class="training-matrix">
            ${sorted.slice(0, 8).map((item) => `
              <button class="matrix-row" data-open="${item.slug}" style="--accent:${item.color}">
                <strong>${escapeHtml(item.title)}</strong>
                <i>${escapeHtml(complianceText(item))}</i>
                <em>${escapeHtml(masteryBand(item))}</em>
              </button>
            `).join("")}
          </div>
        </article>
        <article class="cover-board">
          <div class="kicker">Course covers</div>
          <h2>Обложки дисциплин</h2>
          <div class="cover-stack">
            ${sorted.slice(0, 3).map((item, idx) => `
              <button class="cover-card cover-${idx + 1}" data-open="${item.slug}" style="--accent:${item.color}">
                <span>${escapeHtml(providerOf(item))}</span>
                <strong>${escapeHtml(item.title)}</strong>
                <small>${item.stats.sections} модулей · ${item.stats.cards} вопросов</small>
              </button>
            `).join("")}
          </div>
        </article>
      </section>
      <section class="mastery-studio" id="mastery">
        <article class="mastery-map">
          <div class="panel-head">
            <div>
              <div class="kicker">Mastery map</div>
              <h2>Навыки, а не папки</h2>
            </div>
            <span class="status-chip">practice-first</span>
          </div>
          <div class="mastery-lanes">
            ${sorted.slice(0, 6).map((item) => `
              <button class="mastery-lane" data-open="${item.slug}" style="--accent:${item.color}">
                <strong>${escapeHtml(item.title)}</strong>
                <span>${escapeHtml(practiceSignal(item))}</span>
                <i><b style="width:${coveragePercent(item)}%"></b></i>
              </button>
            `).join("")}
          </div>
        </article>
        <article class="project-board">
          <div class="kicker">Project lab</div>
          <h2>Практика</h2>
          <p>Каждая дисциплина должна заканчиваться артефактом: таблицей метрик, картой решения, UX-разбором, API-схемой или управленческим кейсом.</p>
          <div class="project-prompts">
            ${focus.slice(0, 3).map((item) => `
              <button data-open="${item.slug}" style="--accent:${item.color}">
                <strong>${escapeHtml(item.title)}</strong>
                <span>${escapeHtml(practiceSignal(item))}</span>
              </button>
            `).join("")}
          </div>
        </article>
        <article class="guide-board">
          <div class="kicker">AI study guide</div>
          <h2>Notebook mode</h2>
          <p>Для каждого курса виден следующий формат переработки: summary, mind map, quiz или банк вопросов.</p>
          <div class="guide-list">
            ${focus.slice(0, 4).map((item) => `
              <button data-open="${item.slug}">
                <strong>${escapeHtml(studyGuideMode(item))}</strong>
                <span>${escapeHtml(item.title)}</span>
              </button>
            `).join("")}
          </div>
        </article>
      </section>
      <section class="course-matrix" id="courses">
        ${groups.map((group) => `
          <div class="provider-lane">
            <div class="lane-title">
            <div>
                <div class="kicker">${escapeHtml(group.provider)}</div>
                <h2>${group.provider === "Бауманка" ? "Инженерный трек" : group.provider === "ВШЭ" ? "Университетские дисциплины" : "Кураторские базы"}</h2>
            </div>
              <span class="status-chip">${group.items.length} курсов</span>
          </div>
            <div class="course-table">
              ${group.items.map(renderCourseCard).join("")}
            </div>
          </div>
        `).join("")}
      </section>
    `}
  `);
}

function renderCourseCard(item) {
  return `
    <article class="course-row" data-open="${item.slug}" style="--accent:${item.color}">
      <div class="course-row-main">
        <strong>${escapeHtml(item.title)}</strong>
        <p>${escapeHtml(item.description)}</p>
      </div>
      <span class="row-stat">${item.stats.sections}<small>тем</small></span>
      <span class="row-stat">${item.stats.cards}<small>вопросы</small></span>
      <span class="row-readiness">${escapeHtml(readinessText(item))}</span>
      <span class="row-meter"><i style="width:${coveragePercent(item)}%"></i></span>
    </article>
  `;
}

function renderSearchResults() {
  const q = state.query.trim().toLowerCase();
  if (!q) return "";
  const hits = [];
  for (const discipline of state.data.disciplines) {
    for (const section of discipline.document.sections) {
      const hay = `${discipline.title} ${section.title} ${section.plain}`.toLowerCase();
      if (hay.includes(q)) hits.push({ discipline, section, type: "раздел" });
      if (hits.length >= 24) break;
    }
    for (const card of discipline.cards) {
      const hay = `${card.term} ${card.answer} ${card.topic}`.toLowerCase();
      if (hay.includes(q)) hits.push({ discipline, card, type: "вопрос" });
      if (hits.length >= 24) break;
    }
    if (hits.length >= 24) break;
  }
  return `
    <section class="search-board">
      <div class="panel-head">
      <div>
          <div class="kicker">Глобальный поиск</div>
          <h2>Поиск по базе</h2>
        <div class="muted">Найдено: ${hits.length}. Нажми результат, чтобы открыть дисциплину.</div>
      </div>
      </div>
      <div class="search-results">
      ${hits.length ? hits.map((hit) => `
        <article class="search-hit" data-open="${hit.discipline.slug}">
          <strong>${escapeHtml(hit.discipline.short)} · ${escapeHtml(hit.type)}</strong>
          <div>${escapeHtml(hit.section?.title || hit.card?.term || "")}</div>
          <div class="muted">${escapeHtml(hit.section?.summary || hit.card?.topic || "")}</div>
        </article>
      `).join("") : `<div class="empty">Ничего не найдено. Попробуй другое слово.</div>`}
      </div>
    </section>
  `;
}

function renderDiscipline() {
  const item = currentDiscipline();
  const tab = state.tab === "cards" ? "bank" : state.tab === "export" ? "read" : state.tab;
  state.tab = tab;
  const coverUnits = item.document.sections.slice(0, 4);
  const nextSection = item.document.sections.find((section, idx) => idx >= 2 && lessonKind(section) !== "reference") || item.document.sections[0];
  const inner = `
    <section class="course-studio" style="--accent:${item.color}">
      <div class="studio-masthead" id="overview">
        <div class="studio-copy">
          <div class="kicker">${escapeHtml(providerOf(item))}</div>
          <h1>${escapeHtml(item.title)}</h1>
          <p>${escapeHtml(item.description)}</p>
          <div class="quick-actions">
            <span class="status-chip">${escapeHtml(readinessText(item))}</span>
            <span class="status-chip">${item.stats.sections} тем · ${item.stats.cards} задач</span>
          </div>
        </div>
        <aside class="course-cover-panel" aria-label="Course cover">
          <div class="cover-topline"><span>${escapeHtml(providerOf(item))}</span><span>${escapeHtml(pacingLabel(item))}</span></div>
          <div class="cover-syllabus">
            ${coverUnits.map((section, idx) => `
              <span class="cover-unit">
                <i>${String(idx + 1).padStart(2, "0")}</i>
                <span>${escapeHtml(section.title)}</span>
              </span>
            `).join("")}
          </div>
          <div class="cover-bottomline"><span>${item.stats.sections} модулей</span><span>${item.stats.cards} вопросов</span></div>
        </aside>
        <aside class="studio-inspector">
          <div><strong>${item.stats.sections}</strong><span>темы</span></div>
          <div><strong>${item.stats.cards}</strong><span>вопросов</span></div>
          <div><strong>${coveragePercent(item)}%</strong><span>плотность</span></div>
          <span class="row-meter"><i style="width:${coveragePercent(item)}%"></i></span>
        </aside>
      </div>
      <div class="course-control-strip">
        <div class="control-tile accent">
          <span>Далее</span>
          <strong>${escapeHtml(nextActionLabel(item))}</strong>
          <small>${escapeHtml(nextSection?.title || "Открыть материал")}</small>
        </div>
        <div class="control-tile">
          <span>План</span>
          <strong>${escapeHtml(scheduleWindow(0))}</strong>
          <small>${escapeHtml(pacingLabel(item))} · серия ${streakDays(item)} дней</small>
        </div>
        <div class="control-tile">
          <span>Повтор</span>
          <strong>${item.stats.cards}</strong>
        </div>
        <div class="control-tile">
          <span>Статус</span>
          <strong>${coveragePercent(item)}%</strong>
          <small>${escapeHtml(complianceText(item))}</small>
        </div>
      </div>
      <div class="mode-switch">
        <button class="tab-button ${tab === "read" ? "active" : ""}" data-tab="read">Материал</button>
        <button class="tab-button ${tab === "bank" ? "active" : ""}" data-tab="bank">Банк</button>
      </div>
      ${tab === "read" ? `${renderCoursePlaybook(item)}${renderCourseTimeline(item)}${renderCourseProjectLab(item)}` : ""}
      ${tab === "bank" ? renderBank(item) : renderRead(item)}
    </section>
  `;
  shell(inner);
  document.querySelectorAll("[data-tab]").forEach((button) => {
    button.addEventListener("click", () => {
      state.tab = button.dataset.tab;
      setHash(state.discipline, state.tab);
      render();
      resetScroll();
    });
  });
  bindToc();
  bindCards(item);
}

function renderCoursePlaybook(item) {
  const units = item.document.sections.slice(0, 6);
  return `
    <section class="course-playbook syllabus-board" id="playbook">
      <article class="syllabus-summary">
        <div>
          <div class="kicker">Syllabus</div>
          <h2>Карта курса</h2>
          <p>Модули идут как LMS-outline: сначала ориентация, затем core-темы, практика и повторение.</p>
        </div>
        <div class="syllabus-metrics">
          <span><strong>${item.stats.sections}</strong>модулей</span>
          <span><strong>${item.stats.cards}</strong>вопросов</span>
          <span><strong>${coveragePercent(item)}%</strong>готовность</span>
        </div>
      </article>
      <div class="syllabus-list">
        ${units.map((section, idx) => `
          <a href="#/d/${item.slug}/read" data-section="${section.id}" class="syllabus-unit">
            <span>${String(idx + 1).padStart(2, "0")}</span>
            <div>
              <strong>${escapeHtml(section.title)}</strong>
              <small>${escapeHtml(unitLabel(section, idx))} · ${lessonEta(section)} мин · ${escapeHtml(moduleState(idx))}</small>
            </div>
            <em>${escapeHtml(lessonKind(section))}</em>
          </a>
        `).join("")}
      </div>
    </section>
  `;
}

function renderCourseTimeline(item) {
  const modules = item.document.sections.slice(0, 6);
  return `
    <section class="course-timeline" id="schedule">
      <div>
        <div class="kicker">Course schedule</div>
        <h2>Модули, условия, контроль</h2>
        <p>Линейный outline как в LMS: чтение, практика, тесты и completion-статусы видны до входа в длинный материал.</p>
      </div>
      <div class="timeline-list">
        ${modules.map((section, idx) => `
          <a href="#/d/${item.slug}/read" data-section="${section.id}" class="timeline-row">
            <span class="completion-dot ${idx < 2 ? "done" : ""}"></span>
            <strong>${escapeHtml(section.title)}</strong>
            <small>${escapeHtml(lessonKind(section))} · ${lessonEta(section)} мин · ${escapeHtml(scheduleWindow(idx))}</small>
          </a>
        `).join("")}
      </div>
    </section>
  `;
}

function renderCourseProjectLab(item) {
  const projectSections = item.document.sections
    .filter((section) => ["practice", "quiz", "reference"].includes(lessonKind(section)))
    .slice(0, 4);
  const selected = projectSections.length ? projectSections : item.document.sections.slice(0, 4);
  return `
    <section class="course-project-lab" id="project">
      <article class="project-brief">
        <div class="kicker">Class project</div>
        <h2>${escapeHtml(practiceSignal(item))}</h2>
        <p>Собери один проверяемый результат по курсу: не пересказ, а артефакт, который можно положить в портфолио или использовать на экзамене.</p>
      </article>
      <div class="deliverable-list">
        ${selected.map((section, idx) => `
          <a href="#/d/${item.slug}/read" data-section="${section.id}" class="deliverable-row">
            <span>${String(idx + 1).padStart(2, "0")}</span>
            <strong>${escapeHtml(section.title)}</strong>
            <small>${escapeHtml(lessonKind(section))} · ${lessonEta(section)} мин</small>
          </a>
        `).join("")}
      </div>
      <aside class="study-guide-card">
        <div class="kicker">Guide output</div>
        <h3>${escapeHtml(studyGuideMode(item))}</h3>
        <p>Сначала выдели тезисы и слабые места, потом переходи к quiz и банку вопросов.</p>
      </aside>
    </section>
  `;
}

function renderRead(item) {
  const sections = state.query.trim()
    ? item.document.sections.filter((section) => `${section.title} ${section.plain}`.toLowerCase().includes(state.query.trim().toLowerCase()))
    : item.document.sections;
  const briefHidden = state.briefHidden;
  return `
    <div class="reader-grid ${briefHidden ? "brief-hidden" : ""}" id="material">
      <aside class="lesson-rail">
        <div class="rail-label">Темы курса</div>
        ${item.document.sections.map((section) => `
          <a href="#/d/${item.slug}/read" data-section="${section.id}">
            <span class="toc-num" style="background:${item.color}">${section.number}</span>
            <span>${escapeHtml(section.title)}</span>
          </a>
        `).join("")}
      </aside>
      <main class="lesson-stack">
        ${briefHidden ? `<button class="brief-restore" type="button" data-brief-toggle="show">Показать brief</button>` : ""}
        ${item.document.intro ? `<details class="lesson-card" open><summary><span class="toc-num">0</span><span><h3>Контекст курса</h3><div class="summary">Вводный блок из markdown-экспорта.</div></span><span class="status-chip">intro</span></summary><div class="section-body">${renderMarkdown(item.document.intro)}</div></details>` : ""}
        ${sections.map((section, idx) => `
          <details class="lesson-card" id="${section.id}" ${idx < 4 ? "open" : ""}>
            <summary>
              <span class="toc-num" style="background:${item.color}">${section.number}</span>
              <span>
                <h3>${escapeHtml(section.title)}</h3>
                <div class="lesson-meta">
                  <span>${escapeHtml(lessonKind(section))}</span>
                  <span>${escapeHtml(lessonStatus(idx))}</span>
                  <span>${lessonEta(section)} мин</span>
                </div>
                <div class="summary">${escapeHtml(section.summary)}</div>
              </span>
              <span class="status-chip">${section.subsections.length} подпунктов</span>
            </summary>
            <div class="section-body">${renderMarkdown(section.markdown)}</div>
          </details>
        `).join("") || `<div class="empty">По этому запросу разделов нет.</div>`}
      </main>
      ${briefHidden ? "" : `
        <aside class="reader-brief">
          <div class="brief-head">
            <div>
              <div class="kicker">Brief</div>
              <h3>Как читать</h3>
            </div>
            <button class="brief-toggle" type="button" data-brief-toggle="hide">Скрыть</button>
          </div>
        <p>Иди сверху вниз по темам, затем переходи в банк задач. Если вопросов нет, значит курс пока находится на стадии raw/read-контура.</p>
          <div class="brief-metrics">
            <span>${item.stats.sections} тем</span>
            <span>${item.stats.term_cards} терминов</span>
            <span>${item.stats.exam_cards} exam</span>
          </div>
          <div class="brief-plan">
            <strong>Порядок работы</strong>
            <span>1. Прочитать core-модули</span>
            <span>2. Закрыть practice/quiz</span>
            <span>3. Перейти в банк задач</span>
          </div>
        </aside>
      `}
    </div>
  `;
}

function bindToc() {
  document.querySelectorAll("[data-brief-toggle]").forEach((button) => {
    button.addEventListener("click", () => {
      const scrollTop = window.scrollY;
      state.briefHidden = button.dataset.briefToggle === "hide";
      localStorage.setItem("ucp-miniapp-reader-brief", state.briefHidden ? "hidden" : "visible");
      render();
      requestAnimationFrame(() => window.scrollTo(0, scrollTop));
    });
  });
  document.querySelectorAll("[data-section]").forEach((link) => {
    link.addEventListener("click", (event) => {
      event.preventDefault();
      const target = document.getElementById(link.dataset.section);
      if (!target) return;
      target.open = true;
      target.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });
}

function cardKindLabel(card) {
  if (card.kind === "term") return "Термин";
  if (card.kind === "exam") return "Экзамен";
  return "Задача";
}

function cardDifficulty(card) {
  if (card.kind === "term") return "Easy";
  if ((card.answer || "").length > 900) return "Hard";
  return "Medium";
}

function difficultyLabel(level) {
  if (level === "Easy") return "Легко";
  if (level === "Medium") return "Средне";
  if (level === "Hard") return "Сложно";
  return level;
}

function cardSourceLabel(card) {
  return card.topic || "Без раздела";
}

function cardSectionLabel(card) {
  return String(card.topic || cardSourceLabel(card) || "Без раздела")
    .replace(/^95\s+(Экзамен|Термины)\s*[-–]\s*/i, "")
    .replace(/\s+UCP\s+test\s+bank$/i, "")
    .trim() || "Без раздела";
}

function cardQuestion(card) {
  const term = String(card.term || "").trim();
  if (!term) return "Какой ответ нужно выбрать?";
  if (/[?？]$/.test(term)) return term;
  if (card.kind === "term") return `Какое ключевое слово пропущено в определении понятия «${term}»?`;
  return `Какой термин или фрагмент пропущен в вопросе «${term}»?`;
}

function cardsFor(item) {
  let cards = item.cards || [];
  if (state.cardKind !== "all") cards = cards.filter((card) => card.kind === state.cardKind);
  cards = [...cards];
  if (state.cardSort === "title") {
    cards.sort((a, b) => (a.term || "").localeCompare(b.term || "", "ru"));
  } else if (state.cardSort === "difficulty") {
    const rank = { Hard: 0, Medium: 1, Easy: 2 };
    cards.sort((a, b) => (rank[cardDifficulty(a)] ?? 9) - (rank[cardDifficulty(b)] ?? 9) || (a.term || "").localeCompare(b.term || "", "ru"));
  } else if (state.cardSort === "kind") {
    cards.sort((a, b) => (a.kind || "").localeCompare(b.kind || "", "ru") || (a.topic || "").localeCompare(b.topic || "", "ru"));
  } else {
    cards.sort((a, b) => (a.topic || a.source_path || "").localeCompare(b.topic || b.source_path || "", "ru") || (a.term || "").localeCompare(b.term || "", "ru"));
  }
  return cards;
}

function renderBankControls() {
  return `
    <div class="bank-controls" aria-label="Фильтры банка">
      <div class="segmented-control">
        <button class="${state.cardKind === "all" ? "active" : ""}" data-card-kind="all">Все</button>
        <button class="${state.cardKind === "term" ? "active" : ""}" data-card-kind="term">Термины</button>
        <button class="${state.cardKind === "exam" ? "active" : ""}" data-card-kind="exam">Экзамен</button>
      </div>
      <div class="segmented-control">
        <button class="${state.cardSort === "topic" ? "active" : ""}" data-card-sort="topic">Тема</button>
        <button class="${state.cardSort === "title" ? "active" : ""}" data-card-sort="title">Вопрос</button>
        <button class="${state.cardSort === "difficulty" ? "active" : ""}" data-card-sort="difficulty">Сложность</button>
        <button class="${state.cardSort === "kind" ? "active" : ""}" data-card-sort="kind">Тип</button>
      </div>
    </div>
  `;
}

function renderBank(item) {
  const cards = cardsFor(item);
  const totalCards = (item.cards || []).length;
  const index = Math.max(0, Math.min(state.cardIndex, cards.length - 1));
  const card = cards[index];
  if (!card) return `
    <section class="bank-view" id="bank">
      <div class="bank-toolbar">
        <div class="bank-heading">
          <h2>Банк задач</h2>
          <div class="bank-count" aria-label="0 задач"><strong>0</strong></div>
        </div>
        ${renderBankControls()}
      </div>
      <div class="empty">${totalCards ? "В выбранном фильтре нет задач." : "Для этой дисциплины пока нет вопросов."}</div>
    </section>
  `;
  const pct = Math.round(((index + 1) / cards.length) * 100);
  return `
    <section class="bank-view" id="bank">
      <div class="bank-toolbar">
        <div class="bank-heading">
          <h2>Банк задач</h2>
          <div class="bank-count" aria-label="${cards.length} ${escapeHtml(pluralRu(cards.length, "задача", "задачи", "задач"))}">
            <strong>${cards.length}</strong>
          </div>
        </div>
        ${renderBankControls()}
      </div>
      <div class="bank-grid">
        <aside class="problem-bank" aria-label="Список задач">
          <div class="problem-bank-head">
            <span>#</span>
            <span>Вопрос</span>
            <span>Тип</span>
            <span>Сложность</span>
          </div>
          ${cards.map((problem, idx) => `
            <button class="problem-row ${idx === index ? "active" : ""}" data-card-index="${idx}">
              <span>${String(idx + 1).padStart(2, "0")}</span>
              <strong>${escapeHtml(cardQuestion(problem))}</strong>
              <i>${escapeHtml(cardKindLabel(problem))}</i>
              <em class="difficulty-${cardDifficulty(problem).toLowerCase()}">${escapeHtml(difficultyLabel(cardDifficulty(problem)))}</em>
              <small>${escapeHtml(cardSectionLabel(problem))}</small>
            </button>
          `).join("")}
        </aside>
        <article class="practice-panel">
          <div class="practice-head">
            <div>
              <div class="kicker">Задание ${index + 1} / ${cards.length}</div>
              <h3>${escapeHtml(cardQuestion(card))}</h3>
            </div>
            <span class="difficulty-pill difficulty-${cardDifficulty(card).toLowerCase()}">${escapeHtml(difficultyLabel(cardDifficulty(card)))}</span>
          </div>
          <div class="task-meta">
            <span><strong>Раздел / тема</strong>${escapeHtml(cardSectionLabel(card))}</span>
            <span><strong>Тип</strong>${escapeHtml(cardKindLabel(card))}</span>
            <span><strong>${card.kind === "term" ? "Понятие" : "Вопрос"}</strong>${escapeHtml(card.term || "по формулировке")}</span>
          </div>
          <div class="cloze">${inlineMd(card.cloze)}</div>
          <div class="choice-grid">
            ${(card.choices || []).map((choice) => `
              <button class="choice ${state.answered === choice.label ? (choice.correct === "true" ? "correct" : "wrong") : ""}" data-answer="${choice.label}">
                <strong>${choice.label}.</strong> ${escapeHtml(choice.answer)}
              </button>
            `).join("")}
          </div>
          <div class="answer-panel ${(state.showAnswer || state.answered) ? "visible" : ""}">
            <strong>Правильный ответ: ${escapeHtml(card.cloze_target)}</strong>
            <div>${inlineMd(card.answer)}</div>
          </div>
          <div class="bank-progress">
            <div class="progress-bar"><span style="width:${pct}%"></span></div>
            <span>${index + 1} / ${cards.length}</span>
          </div>
          <div class="grade-grid" aria-label="Оценка ответа">
            <button data-grade="again">Снова</button>
            <button data-grade="hard">Сложно</button>
            <button data-grade="good">Норм</button>
            <button data-grade="easy">Легко</button>
          </div>
          <div class="quick-actions">
            <button class="primary-button" data-next-card>Следующая</button>
            <button class="action-link" data-show-answer>Показать ответ</button>
            <button class="action-link" data-reset-cards>Сначала</button>
          </div>
        </article>
      </div>
    </section>
  `;
}

function bindCards(item) {
  if (state.tab !== "bank") return;
  document.querySelectorAll("[data-card-index]").forEach((button) => {
    button.addEventListener("click", () => {
      state.cardIndex = Number(button.dataset.cardIndex || 0);
      state.answered = null;
      state.showAnswer = false;
      localStorage.setItem(progressKey(item.slug), String(state.cardIndex));
      render();
    });
  });
  document.querySelectorAll("[data-answer]").forEach((button) => {
    button.addEventListener("click", () => {
      state.answered = button.dataset.answer;
      state.showAnswer = true;
      render();
    });
  });
  document.querySelector("[data-show-answer]")?.addEventListener("click", () => {
    state.showAnswer = true;
    render();
  });
  document.querySelector("[data-next-card]")?.addEventListener("click", () => {
    const cards = cardsFor(item);
    state.cardIndex = cards.length ? (state.cardIndex + 1) % cards.length : 0;
    state.answered = null;
    state.showAnswer = false;
    localStorage.setItem(progressKey(item.slug), String(state.cardIndex));
    render();
  });
  document.querySelectorAll("[data-grade]").forEach((button) => {
    button.addEventListener("click", () => {
      const cards = cardsFor(item);
      state.cardIndex = cards.length ? (state.cardIndex + 1) % cards.length : 0;
      state.answered = null;
      state.showAnswer = false;
      localStorage.setItem(progressKey(item.slug), String(state.cardIndex));
      render();
    });
  });
  document.querySelector("[data-reset-cards]")?.addEventListener("click", () => {
    state.cardIndex = 0;
    state.answered = null;
    state.showAnswer = false;
    localStorage.setItem(progressKey(item.slug), "0");
    render();
  });
  document.querySelectorAll("[data-card-kind]").forEach((button) => {
    button.addEventListener("click", () => {
      state.cardKind = button.dataset.cardKind;
      state.cardIndex = 0;
      state.answered = null;
      state.showAnswer = false;
      render();
    });
  });
  document.querySelectorAll("[data-card-sort]").forEach((button) => {
    button.addEventListener("click", () => {
      state.cardSort = button.dataset.cardSort;
      state.cardIndex = 0;
      state.answered = null;
      state.showAnswer = false;
      render();
    });
  });
}

function render() {
  if (!state.data) return;
  if (state.query.trim()) {
    renderHome();
    return;
  }
  if (!state.discipline || state.tab === "home") {
    renderHome();
  } else {
    renderDiscipline();
  }
}

async function boot() {
  const response = await fetch("data/content.json", { cache: "no-store" });
  state.data = await response.json();
  parseHash();
  if (state.discipline) {
    state.cardIndex = Number(localStorage.getItem(progressKey(state.discipline)) || 0);
  }
  render();
  window.addEventListener("hashchange", () => {
    parseHash();
    render();
  });
}

boot().catch((error) => {
  app.innerHTML = `<div class="loading">Не удалось загрузить webapp: ${escapeHtml(error.message)}</div>`;
});
"""


README = """# UCP Telegram WebApp

Статический read-only webapp для открытия базы знаний UCP из Telegram.

## Обновить экспорт

```bash
python3 Scripts/automation/ucp_webapp_export.py --output Scripts/webapp/ucp-miniapp
```

## Локальная проверка

```bash
python3 -m http.server 4173 --directory Scripts/webapp/ucp-miniapp
open http://127.0.0.1:4173
```

## Telegram

Telegram WebApp-кнопка требует публичный `https://` URL. После деплоя укажите его в `Scripts/automation/.env`:

```env
UCP_WEBAPP_URL=https://your-domain.example
```

После этого меню повторения сможет показывать кнопку открытия webapp.

## Безопасность

Этот слой только читает статический экспорт. Он не имеет API для записи в Obsidian. Если публикуете в интернет, защищайте доступ на уровне хостинга/reverse proxy; клиентская парольная форма не считается настоящей защитой.
"""


VERCEL_JSON = {
    "cleanUrls": True,
    "trailingSlash": False,
    "headers": [
        {
            "source": "/(.*)",
            "headers": [
                {"key": "X-Robots-Tag", "value": "noindex, nofollow"},
                {"key": "Cache-Control", "value": "public, max-age=0, must-revalidate"},
            ],
        }
    ],
}


def write_static_app(output_root: Path, content: dict[str, Any]) -> dict[str, Any]:
    output_root.mkdir(parents=True, exist_ok=True)
    if (output_root / "downloads").exists():
        shutil.rmtree(output_root / "downloads")
    (output_root / "assets").mkdir(parents=True, exist_ok=True)
    (output_root / "data").mkdir(parents=True, exist_ok=True)
    preserve_or_seed_asset(output_root / "index.html", Path("index.html"), INDEX_HTML)
    preserve_or_seed_asset(output_root / "assets" / "app.css", Path("assets/app.css"), APP_CSS)
    preserve_or_seed_asset(output_root / "assets" / "app.js", Path("assets/app.js"), APP_JS)
    write_json(output_root / "data" / "content.json", content)
    json.loads((output_root / "data" / "content.json").read_text(encoding="utf-8"))
    write_text_atomic(output_root / "README.md", README)
    write_json(output_root / "vercel.json", VERCEL_JSON)
    report = {
        "generated_at": content["generated_at"],
        "output_root": str(output_root),
        "disciplines": len(content["disciplines"]),
        "sections": sum(item["stats"]["sections"] for item in content["disciplines"]),
        "cards": sum(item["stats"]["cards"] for item in content["disciplines"]),
        "downloads": sum(1 for item in content["disciplines"] for value in item["downloads"].values() if value),
    }
    write_json(output_root / "build-report.json", report)
    return report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Export UCP Obsidian notes into a read-only Telegram WebApp.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_ROOT)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    output_root = args.output.expanduser().resolve()
    content = build_content(output_root)
    report = write_static_app(output_root, content)
    json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
