#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
VAULT_ROOT = SCRIPT_DIR.parents[1]
DOMAIN_ROOT = VAULT_ROOT / "Технический продакт-менеджмент" / "Продуктовая аналитика и бизнес-анализ"
CAPTURE_ROOT = DOMAIN_ROOT / "09 Capture Drafts"
DISCIPLINE_ROOT = DOMAIN_ROOT / "10 Дисциплины"

GENERATED_MARKER = "<!-- generated-by: lecture_material_normalizer.py -->"

COURSE_ALIASES = {
    "UX/UI аналитика цифровых продуктов": "UX-UI аналитика цифровых продуктов",
    "UX-UI аналитика цифровых продуктов": "UX-UI аналитика цифровых продуктов",
    "Лидерство в корпоративной среде": "Лидерство в корпоративной среде",
    "Наука о данных для бизнеса": "Наука о данных для бизнеса",
    "Модели управления цифровым продуктом": "Модели управления цифровым продуктом",
    "Основы проведения продуктовых исследований": "Основы проведения продуктовых исследований",
    "Управление распределенными командами": "Управление распределенными командами",
    "Управление портфелем проектов": "Управление портфелем проектов",
    "Продуктовая аналитика": "Продуктовая аналитика",
    "Цифровые бизнес-модели": "Цифровые бизнес-модели",
    "Маркетинг и запуск цифровых продуктов": "Маркетинг и запуск цифровых продуктов",
    "Инновационное лидерство": "Инновационное лидерство",
    "Техноброкер": "Техноброкер",
}

COURSE_PREFIX = {
    "UX-UI аналитика цифровых продуктов": "78",
    "Лидерство в корпоративной среде": "79",
    "Наука о данных для бизнеса": "80",
    "Модели управления цифровым продуктом": "81",
    "Основы проведения продуктовых исследований": "82",
    "Управление распределенными командами": "83",
    "Управление портфелем проектов": "77",
    "Продуктовая аналитика": "70",
    "Цифровые бизнес-модели": "84",
    "Маркетинг и запуск цифровых продуктов": "85",
    "Инновационное лидерство": "86",
    "Техноброкер": "87",
}

STOPWORDS = {
    "для",
    "или",
    "как",
    "что",
    "это",
    "при",
    "над",
    "под",
    "если",
    "когда",
    "после",
    "перед",
    "через",
    "также",
    "может",
    "нужно",
    "можно",
    "будет",
    "быть",
    "есть",
    "они",
    "она",
    "оно",
    "его",
    "для",
    "the",
    "and",
    "with",
    "from",
    "https",
    "http",
    "какие",
    "какой",
    "какая",
}

PLACEHOLDER_RE = re.compile(
    r"(Автоматический sync создал только карточку источника|Для полного raw text нужен доступный артефакт)",
    re.I,
)

BAD_HEADING_RE = re.compile(
    r"(тайминг|содержание|^план$|^ссылки$|высшая школа|группа курса|заходякин|владимир|сертификац|тест по теме|"
    r"^лекция\s+\d+$|^занятие\s+#?\d+$|^\d{1,2}:\d{2}|перерыв|резерв)",
    re.I,
)

BAD_TERM_RE = re.compile(
    r"^(doi|url|email|received|revised|accepted|corresponding author|management institute\. isbn|isbn|year|type|"
    r"пример|вопрос|таблица\s+\d+|данные|на картинке|обратите внимание|плюсы|минусы|эффект|охват|результат|"
    r"тест по теме|настояшие шумы|настоящие шумы)$",
    re.I,
)


@dataclass
class RawMaterial:
    path: Path
    rel_path: str
    title: str
    course: str
    discipline: str
    status: str
    platform: str
    artifact_path: str
    source_item_id: str
    raw_text: str
    raw_chars: int
    fingerprint: str


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def strip_wrapping_quotes(value: str) -> str:
    value = value.strip()
    if value.startswith('"') and value.endswith('"'):
        value = value[1:-1]
    return value.replace('\\"', '"').strip()


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    result: dict[str, str] = {}
    for line in parts[1].splitlines():
        match = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if not match:
            continue
        key, value = match.groups()
        result[key] = strip_wrapping_quotes(value)
    return result


def raw_text_from_note(text: str) -> str:
    match = re.search(r"(?ms)^# Raw Text\s*\n(.+)$", text)
    if not match:
        return ""
    raw = match.group(1)
    raw = re.split(r"(?m)^# (?:Humanized|Авторазбор|Summary|Интеграция)\b", raw, maxsplit=1)[0]
    return raw.strip()


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def canonical_course(raw_course: str, title: str = "") -> str | None:
    haystack = f"{raw_course} {title}".replace("\\", "")
    for alias, folder in COURSE_ALIASES.items():
        if alias in haystack:
            return folder
    return None


def safe_title(value: str, fallback: str = "material") -> str:
    value = normalize_space(value)
    value = re.sub(r"\s+-\s+raw capture$", "", value, flags=re.I)
    value = re.sub(r"^Материал\s+-\s+", "", value, flags=re.I)
    return value or fallback


def fingerprint_text(raw_text: str) -> str:
    compact = re.sub(r"\W+", "", raw_text.lower())
    return hashlib.sha1(compact.encode("utf-8")).hexdigest()[:16]


def wikilink(path: Path, label: str | None = None) -> str:
    rel = path.relative_to(VAULT_ROOT).with_suffix("").as_posix()
    label = label or path.stem
    return f"[[{rel}|{label}]]"


def load_material(path: Path) -> RawMaterial | None:
    text = path.read_text(encoding="utf-8", errors="ignore")
    fm = parse_frontmatter(text)
    raw_text = raw_text_from_note(text)
    title = safe_title(fm.get("title", path.stem), path.stem)
    course = fm.get("course", "")
    discipline = canonical_course(course, title)
    if not discipline:
        return None
    status = fm.get("transcript_status", fm.get("status", ""))
    if PLACEHOLDER_RE.search(raw_text):
        raw_text = ""
    if not raw_text:
        raw_text = ""
    rel_path = path.relative_to(VAULT_ROOT).as_posix()
    fingerprint = fingerprint_text(raw_text or title)
    return RawMaterial(
        path=path,
        rel_path=rel_path,
        title=title,
        course=course,
        discipline=discipline,
        status=status,
        platform=fm.get("platform", ""),
        artifact_path=fm.get("artifact_path", ""),
        source_item_id=fm.get("source_item_id", ""),
        raw_text=raw_text,
        raw_chars=len(raw_text),
        fingerprint=fingerprint,
    )


def iter_capture_notes(paths: list[Path] | None = None) -> list[RawMaterial]:
    candidates = paths or sorted(CAPTURE_ROOT.glob("**/*.md"))
    materials: list[RawMaterial] = []
    for path in candidates:
        if not path.exists() or path.suffix.lower() != ".md":
            continue
        if "material raw" not in path.name.lower():
            continue
        material = load_material(path)
        if material:
            materials.append(material)
    return materials


def split_sentences(raw_text: str) -> list[str]:
    text = raw_text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    chunks: list[str] = []
    for line in text.splitlines():
        line = normalize_space(line)
        if not line or is_noise_line(line):
            continue
        parts = re.split(r"(?<=[.!?])\s+(?=[А-ЯA-ZЁ])", line)
        for part in parts:
            part = normalize_space(part)
            if 18 <= len(part) <= 260 and not is_noise_line(part):
                chunks.append(part)
    return chunks


def is_noise_line(line: str) -> bool:
    low = line.lower()
    if low.startswith(("http://", "https://", "source ref:", "artifact path:")):
        return True
    if "jwt" in low or "/proxy/" in low:
        return True
    if re.fullmatch(r"[\d\s:./\\-]+", line):
        return True
    if len(line) < 3:
        return True
    return False


def extract_headings(raw_text: str, limit: int = 18) -> list[str]:
    headings: list[str] = []
    seen: set[str] = set()
    for line in raw_text.splitlines():
        line = normalize_space(line.strip(" -•\t"))
        if is_noise_line(line):
            continue
        if BAD_HEADING_RE.search(line):
            continue
        looks_like_heading = (
            len(line) <= 95
            and not line.endswith((".", ",", ";"))
            and not re.search(r"[=]{1,}|https?://", line)
            and (
                re.search(r"\b(тема|занятие|семинар|лекция|модуль|этап|метод|анализ|модель|практика|задание|кейс)\b", line, re.I)
                or line[:1].isupper()
            )
        )
        key = line.lower()
        if looks_like_heading and key not in seen:
            headings.append(line)
            seen.add(key)
        if len(headings) >= limit:
            break
    return headings


def extract_terms(raw_text: str, limit: int = 24) -> list[tuple[str, str]]:
    terms: list[tuple[str, str]] = []
    seen: set[str] = set()
    patterns = [
        re.compile(r"^\s*([А-ЯЁA-Z][^:—-]{2,80})\s+[—-]\s+(.{12,220})$"),
        re.compile(r"^\s*([А-ЯЁA-Z][^:]{2,80})\s*:\s+(.{12,220})$"),
        re.compile(r"^\s*([А-ЯЁA-Z][^\.]{2,80})\s+—?\s*это\s+(.{12,220})$", re.I),
    ]
    for line in raw_text.splitlines():
        line = normalize_space(line.strip(" -•\t"))
        if is_noise_line(line):
            continue
        for pattern in patterns:
            match = pattern.match(line)
            if not match:
                continue
            term = normalize_space(match.group(1)).strip(" .")
            definition = normalize_space(match.group(2)).strip()
            term_key = term.lower()
            if len(term) > 80 or term.lower() in seen:
                continue
            if BAD_TERM_RE.match(term_key):
                continue
            if re.search(r"\b(isbn|doi|copyright|researchgate|harvard business review)\b", definition, re.I):
                continue
            if len(definition) < 18 or re.fullmatch(r"[\d\s.,:%-]+", definition):
                continue
            if len(term.split()) > 8:
                continue
            seen.add(term_key)
            terms.append((term, definition))
            break
        if len(terms) >= limit:
            break
    return terms


def extract_formulas(raw_text: str, limit: int = 12) -> list[str]:
    formulas: list[str] = []
    seen: set[str] = set()
    for line in raw_text.splitlines():
        line = normalize_space(line)
        if is_noise_line(line):
            continue
        if re.search(r"(=|≈|≤|≥|%|Σ|sum|avg|mean|median|std|var|p-value|r\^2|roi|npv|irr)", line, re.I):
            key = line.lower()
            if key not in seen and 4 <= len(line) <= 180:
                formulas.append(line)
                seen.add(key)
        if len(formulas) >= limit:
            break
    return formulas


def extract_tasks(raw_text: str, limit: int = 16) -> list[str]:
    tasks: list[str] = []
    seen: set[str] = set()
    for sentence in split_sentences(raw_text):
        if re.search(
            r"\b(задани[ея]|практик[аи]|кейс|рассчитайте|рассчитать|постройте|построить|определите|определить|сравните|выберите|обоснуйте|сформулируйте|проверьте)\b",
            sentence,
            re.I,
        ):
            key = sentence.lower()
            if key not in seen:
                tasks.append(sentence)
                seen.add(key)
        if len(tasks) >= limit:
            break
    return tasks


def extract_questions(raw_text: str, limit: int = 16) -> list[str]:
    questions: list[str] = []
    seen: set[str] = set()
    for sentence in split_sentences(raw_text):
        if sentence.endswith("?"):
            key = sentence.lower()
            if key not in seen and len(sentence) <= 180:
                questions.append(sentence)
                seen.add(key)
        if len(questions) >= limit:
            break
    return questions


def keyword_counter(materials: list[RawMaterial], limit: int = 24) -> list[tuple[str, int]]:
    counter: Counter[str] = Counter()
    for material in materials:
        text = material.raw_text.lower()
        for token in re.findall(r"[а-яёa-z][а-яёa-z-]{4,}", text):
            if token in STOPWORDS:
                continue
            if token.endswith(("ого", "ему", "ыми", "ями", "ами")) and len(token) > 7:
                token = token[:-3]
            counter[token] += 1
    return counter.most_common(limit)


def unique_by_fingerprint(materials: list[RawMaterial]) -> tuple[list[RawMaterial], dict[str, list[RawMaterial]]]:
    grouped: dict[str, list[RawMaterial]] = defaultdict(list)
    for material in materials:
        grouped[material.fingerprint].append(material)
    unique = [items[0] for _, items in sorted(grouped.items(), key=lambda pair: pair[1][0].title.lower())]
    duplicates = {key: items for key, items in grouped.items() if len(items) > 1}
    return unique, duplicates


def render_frontmatter(title: str, kind: str, discipline: str, source_count: int, generated_at: str) -> str:
    return "\n".join(
        [
            "---",
            f'title: "{title}"',
            f'kind: "{kind}"',
            'status: "draft"',
            'generated_by: "lecture_material_normalizer.py"',
            f'generated_at: "{generated_at}"',
            f'domain: "Продуктовая аналитика и бизнес-анализ"',
            f'course: "{discipline}"',
            f"source_count: {source_count}",
            "tags:",
            '  - "technical-product-management"',
            '  - "lecture-capture"',
            '  - "generated"',
            "---",
            "",
        ]
    )


def concept_note_path(discipline: str) -> Path:
    prefix = COURSE_PREFIX.get(discipline, "89")
    return DISCIPLINE_ROOT / discipline / "01 Концепты" / f"{prefix}.A Авторазбор iSpring материалов.md"


def practice_note_path(discipline: str) -> Path:
    prefix = COURSE_PREFIX.get(discipline, "89")
    return DISCIPLINE_ROOT / discipline / "02 Практика" / f"{prefix}.P Автопрактика iSpring материалов.md"


def cards_note_path(discipline: str) -> Path:
    return DISCIPLINE_ROOT / discipline / "03 Повторение" / "96 Карточки iSpring материалов.md"


def kanban_note_path(discipline: str) -> Path:
    return DISCIPLINE_ROOT / discipline / "00 Навигация" / "99 Kanban - iSpring materials.md"


def render_concept_note(discipline: str, materials: list[RawMaterial], duplicates: dict[str, list[RawMaterial]], generated_at: str) -> str:
    unique = materials
    keywords = keyword_counter(unique)
    lines = [
        render_frontmatter(f"Авторазбор iSpring материалов - {discipline}", "concept-synthesis", discipline, len(unique), generated_at),
        GENERATED_MARKER,
        "",
        f"# Авторазбор iSpring материалов - {discipline}",
        "",
        "> [!summary]",
        f"> Локальная сводка по `{len(unique)}` уникальным материалам. Raw text остается в исходных capture notes; сюда не переносятся закрытые proxy/auth URL.",
        "",
        "## Карта тем",
    ]
    if keywords:
        lines.extend([f"- `{word}` - встречается {count} раз(а)" for word, count in keywords[:18]])
    else:
        lines.append("- Недостаточно raw text для частотной карты.")

    lines.extend(["", "## Материалы и человеческая сводка"])
    for material in unique:
        headings = extract_headings(material.raw_text, limit=8)
        terms = extract_terms(material.raw_text, limit=8)
        formulas = extract_formulas(material.raw_text, limit=5)
        sentences = split_sentences(material.raw_text)[:5]
        lines.extend(
            [
                "",
                f"### {material.title}",
                f"- source: {wikilink(material.path, 'raw note')}",
                f"- status: `{material.status or 'unknown'}`, raw chars: `{material.raw_chars}`",
            ]
        )
        if headings:
            lines.append("- ключевые темы: " + "; ".join(headings[:6]))
        if sentences:
            lines.append("- смысл: " + " ".join(sentences[:3]))
        if terms:
            lines.append("- термины: " + "; ".join(term for term, _ in terms[:6]))
        if formulas:
            lines.append("- формулы/метрики: " + "; ".join(formulas[:4]))

    if duplicates:
        lines.extend(["", "## Повторы и дубли"])
        for items in duplicates.values():
            primary = items[0]
            linked = ", ".join(wikilink(item.path, item.path.stem[:42]) for item in items[1:4])
            lines.append(f"- `{primary.title}` повторяется еще {len(items) - 1} раз(а): {linked}")

    lines.extend(
        [
            "",
            "## Что осталось разобрать глубже",
            "- Видео и внешние ссылки без raw text нужно отправлять в STT/video extractor.",
            "- PDF с `needs_pdf_ocr` требуют OCR, а не обычного `pdftotext`.",
            "- Этот файл является deterministic layer: он дает обзор, но не заменяет ручные canonical notes по ключевым темам.",
            "",
        ]
    )
    return "\n".join(lines)


def render_practice_note(discipline: str, materials: list[RawMaterial], generated_at: str) -> str:
    extracted_tasks: list[str] = []
    for material in materials:
        for task in extract_tasks(material.raw_text, limit=6):
            extracted_tasks.append(f"- {task}  \n  source: {wikilink(material.path, material.title[:56])}")
    if not extracted_tasks:
        for material in materials[:10]:
            headings = extract_headings(material.raw_text, limit=3)
            for heading in headings[:2]:
                extracted_tasks.append(
                    f"- Объяснить на своем проекте: `{heading}`.  \n  source: {wikilink(material.path, material.title[:56])}"
                )

    lines = [
        render_frontmatter(f"Автопрактика iSpring материалов - {discipline}", "practice-bank", discipline, len(materials), generated_at),
        GENERATED_MARKER,
        "",
        f"# Автопрактика iSpring материалов - {discipline}",
        "",
        "## Чеклист освоения",
        "- [ ] Назвать основные темы каждого загруженного материала без подсказки.",
        "- [ ] Привязать 3-5 идей курса к своему продукту, команде или проектному портфелю.",
        "- [ ] Отделить определения от практических решений: что является понятием, что является действием.",
        "- [ ] Выписать спорные места, где нужна лекция/семинар или пример преподавателя.",
        "- [ ] Закрыть материалы без raw text через STT/OCR очередь.",
        "",
        "## Задачи и кейсы",
    ]
    lines.extend(extracted_tasks[:60] or ["- Пока нет извлеченных задач: нужен более глубокий ручной разбор raw text."])
    lines.extend(
        [
            "",
            "## Шаблон разбора нового материала",
            "1. Что является центральным понятием?",
            "2. Какой управленческий или аналитический выбор должен делать студент?",
            "3. Какие данные нужны для применения?",
            "4. Где типичная ошибка на экзамене или в проекте?",
            "5. Какой короткий пример можно привести из цифрового продукта?",
            "",
        ]
    )
    return "\n".join(lines)


def render_cards_note(discipline: str, materials: list[RawMaterial], generated_at: str) -> str:
    cards: list[str] = []
    seen: set[str] = set()
    for material in materials:
        for term, definition in extract_terms(material.raw_text, limit=10):
            key = term.lower()
            if key in seen:
                continue
            seen.add(key)
            cards.append(f"- Q: Что означает `{term}`?  \n  A: {definition}  \n  source: {wikilink(material.path, material.title[:48])}")
        for heading in extract_headings(material.raw_text, limit=5):
            key = f"h:{heading.lower()}"
            if key in seen:
                continue
            seen.add(key)
            cards.append(f"- Q: Как объяснить тему `{heading}` на простом примере?  \n  A: Дай определение, назови управленческое решение и приведи пример из продукта/проекта.  \n  source: {wikilink(material.path, material.title[:48])}")
        for question in extract_questions(material.raw_text, limit=3):
            key = f"q:{question.lower()}"
            if key in seen:
                continue
            seen.add(key)
            cards.append(f"- Q: {question}  \n  A: Ответить по raw note и добавить пример.  \n  source: {wikilink(material.path, material.title[:48])}")
        if len(cards) >= 80:
            break

    lines = [
        render_frontmatter(f"Карточки iSpring материалов - {discipline}", "flashcards", discipline, len(materials), generated_at),
        GENERATED_MARKER,
        "",
        f"# Карточки iSpring материалов - {discipline}",
        "",
        "> [!summary]",
        "> Карточки сгенерированы локально из raw text. Это первый слой повторения: после ручной проверки слабые карточки нужно переписать в точные exam-style вопросы.",
        "",
        "## Карточки",
    ]
    lines.extend(cards[:80] or ["- Q: Что нужно сделать дальше?  \n  A: Получить raw text через STT/OCR и перегенерировать карточки."])
    lines.extend(["", "## Правило ревизии", "- [ ] Удалить карточки, которые спрашивают слишком общо.", "- [ ] Добавить конкретные числа, формулы и критерии из преподавательских материалов.", ""])
    return "\n".join(lines)


def render_kanban_note(discipline: str, all_materials: list[RawMaterial], unique: list[RawMaterial], duplicates: dict[str, list[RawMaterial]], generated_at: str) -> str:
    with_text = [m for m in all_materials if m.raw_text]
    no_text = [m for m in all_materials if not m.raw_text]
    ocr = [m for m in all_materials if "ocr" in (m.status or "").lower()]
    media = [
        m
        for m in all_materials
        if re.search(r"(mp4|video|kinescope|mts|webinar|видео|записи|запись)", f"{m.title} {m.artifact_path}", re.I)
        or (m.status or "").lower() == "metadata_only"
    ]
    lines = [
        render_frontmatter(f"Kanban iSpring materials - {discipline}", "kanban", discipline, len(all_materials), generated_at),
        GENERATED_MARKER,
        "",
        f"# Kanban - iSpring materials - {discipline}",
        "",
        "## Метрики",
        f"- всего raw notes: `{len(all_materials)}`",
        f"- уникальных по raw fingerprint: `{len(unique)}`",
        f"- с raw text: `{len(with_text)}`",
        f"- без raw text: `{len(no_text)}`",
        f"- вероятный OCR хвост: `{len(ocr)}`",
        f"- вероятный video/STT хвост: `{len(media)}`",
        "",
        "## Synthesized",
    ]
    for material in unique[:80]:
        lines.append(f"- [x] {wikilink(material.path, material.title[:76])} - `{material.status or 'unknown'}`")
    lines.extend(["", "## Needs OCR/STT"])
    tail = []
    seen_tail_paths: set[Path] = set()
    for material in [*ocr, *media, *no_text]:
        if material.path in seen_tail_paths:
            continue
        tail.append(material)
        seen_tail_paths.add(material.path)
    if tail:
        for material in tail[:80]:
            lines.append(f"- [ ] {wikilink(material.path, material.title[:76])} - `{material.status or 'unknown'}`")
    else:
        lines.append("- [x] Нет явного OCR/STT хвоста по текущим raw notes.")
    lines.extend(["", "## Duplicates"])
    if duplicates:
        for items in duplicates.values():
            lines.append(f"- [ ] `{items[0].title}`: {len(items)} copies, оставить один canonical разбор.")
    else:
        lines.append("- [x] Явных дублей по raw fingerprint нет.")
    lines.append("")
    return "\n".join(lines)


def ensure_course_dirs(discipline: str) -> None:
    for subdir in ("00 Навигация", "01 Концепты", "02 Практика", "03 Повторение"):
        (DISCIPLINE_ROOT / discipline / subdir).mkdir(parents=True, exist_ok=True)


def write_text(path: Path, text: str, dry_run: bool) -> bool:
    if path.exists():
        current = path.read_text(encoding="utf-8", errors="ignore")
        if current == text:
            return False
    if not dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return True


def normalize_courses(materials: list[RawMaterial], dry_run: bool = False) -> dict[str, Any]:
    by_course: dict[str, list[RawMaterial]] = defaultdict(list)
    for material in materials:
        by_course[material.discipline].append(material)

    changed: list[str] = []
    summary: dict[str, Any] = {
        "generated_at": utc_now(),
        "dry_run": dry_run,
        "courses": {},
        "changed": changed,
    }

    for discipline, course_materials in sorted(by_course.items()):
        ensure_course_dirs(discipline)
        text_materials = [material for material in course_materials if material.raw_text]
        unique, duplicates = unique_by_fingerprint(text_materials)
        max_mtime = max((material.path.stat().st_mtime for material in course_materials), default=0)
        generated_at = datetime.fromtimestamp(max_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if max_mtime else utc_now()
        outputs = {
            "concept": (concept_note_path(discipline), render_concept_note(discipline, unique, duplicates, generated_at)),
            "practice": (practice_note_path(discipline), render_practice_note(discipline, unique, generated_at)),
            "cards": (cards_note_path(discipline), render_cards_note(discipline, unique, generated_at)),
            "kanban": (kanban_note_path(discipline), render_kanban_note(discipline, course_materials, unique, duplicates, generated_at)),
        }
        course_changed: list[str] = []
        for name, (path, text) in outputs.items():
            if write_text(path, text, dry_run):
                changed.append(path.relative_to(VAULT_ROOT).as_posix())
                course_changed.append(name)
        summary["courses"][discipline] = {
            "raw_notes": len(course_materials),
            "unique": len(unique),
            "duplicates": sum(len(items) - 1 for items in duplicates.values()),
            "with_text": sum(1 for item in course_materials if item.raw_text),
            "changed": course_changed,
        }
    return summary


def task_raw_note_path(task_file: Path) -> Path | None:
    payload = json.loads(task_file.read_text(encoding="utf-8"))
    raw_note = payload.get("payload", {}).get("raw_note_path")
    if not raw_note:
        return None
    path = VAULT_ROOT / raw_note
    return path if path.exists() else None


def main() -> int:
    parser = argparse.ArgumentParser(description="Build deterministic humanized course layers from raw lecture notes.")
    parser.add_argument("--all", action="store_true", help="Process all material raw notes under Capture Drafts.")
    parser.add_argument("--course", action="append", default=[], help="Process one canonical course/discipline folder.")
    parser.add_argument("--raw-note", action="append", default=[], help="Process the course that owns this raw note.")
    parser.add_argument("--task-file", action="append", default=[], help="Process the course referenced by a queue task.")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    explicit_paths: list[Path] = []
    for raw_note in args.raw_note:
        explicit_paths.append((VAULT_ROOT / raw_note).resolve() if not Path(raw_note).is_absolute() else Path(raw_note))
    for task_file in args.task_file:
        path = task_raw_note_path(Path(task_file))
        if path:
            explicit_paths.append(path)

    if args.all or args.course:
        materials = iter_capture_notes()
    elif explicit_paths:
        seed_materials = iter_capture_notes(explicit_paths)
        seed_courses = {material.discipline for material in seed_materials}
        materials = [material for material in iter_capture_notes() if material.discipline in seed_courses]
    else:
        materials = iter_capture_notes()

    if args.course:
        wanted = {canonical_course(course, course) or course for course in args.course}
        materials = [material for material in materials if material.discipline in wanted]

    summary = normalize_courses(materials, dry_run=args.dry_run)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
