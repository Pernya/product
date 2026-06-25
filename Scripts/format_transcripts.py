#!/usr/bin/env python3
"""
format_transcripts.py
Приводит секцию `# Raw Text` в capture-draft файлах к читаемому виду.

Что делает:
1. Убирает одиночные номера слайдов на отдельных строках (2, 3, 4…)
2. Убирает повторяющиеся колонтитулы (название курса, институт)
3. Склеивает одиночные `•` со следующей строкой → `- текст`
4. Нормализует `• текст` → `- текст`
5. Склеивает разорванные строки внутри нумерованных списков
6. Склеивает разорванные буллеты (строка буллета + продолжение)
7. Форматирует смысловые заголовки как `### Заголовок`
8. Убирает лишние пустые строки
9. Обновляет frontmatter: processed=true, status→formatted

Запуск:
    python3 Scripts/format_transcripts.py                # все файлы
    python3 Scripts/format_transcripts.py --dry-run      # без записи
    python3 Scripts/format_transcripts.py --file path    # один файл
"""

import re
import sys
import shutil
import argparse
from pathlib import Path

VAULT = Path("/Users/sanalpernyaev/Documents/Обсидиан/Обсидиан")

# ─── Колонтитулы, которые PDF рассыпает как отдельные строки ─────────────────
FOOTER_EXACT = {
    "Цифровая экономика",
    "ШИиП НИУ ВШЭ",
    "НИУ ВШЭ",
    "Москва",
    "ТГ-группа",
    "Скоро начнем!",
    "alodyshkin@hse.ru",
}

FOOTER_RE_LIST = [
    re.compile(r"^Москва,?\s*\d{4}$"),
    re.compile(r"^\d{1,2}\s*СЕМЕСТР\s*$"),
    re.compile(r"^Курс:\s*.+$"),
    re.compile(r"^20\d{2}\s*$"),           # одинокий год: 2026
    re.compile(r"^\d{4}-\d{4}\s*уч\.гг\.$"),  # "2025-2026 уч.гг."
    re.compile(r"^Техноброкер:\s*стартап и инвестиции$"),
    re.compile(r"^Школа инноватики и предпринимательства ВШЭ$"),
]

SLIDE_NUM_RE = re.compile(r"^\d{1,2}$")  # одиночный номер 1–99


def is_footer(line: str) -> bool:
    s = line.strip()
    if not s:
        return False
    if SLIDE_NUM_RE.match(s):
        return True
    if s in FOOTER_EXACT:
        return True
    for pat in FOOTER_RE_LIST:
        if pat.match(s):
            return True
    return False


def looks_like_heading(s: str) -> bool:
    """Строка похожа на заголовок слайда (а не на предложение или список)."""
    if not s:
        return False
    if len(s) > 100:
        return False
    if s.startswith(("-", "#", "http", "•", "●")):
        return False
    if s[0].isdigit() and "." in s[:3]:
        return False  # нумерованный пункт
    # не заканчивается на знак конца предложения (кроме :)
    if s[-1] in ".!?,;":
        return False
    words = s.split()
    if len(words) > 10:
        return False
    # Начинается с заглавной
    if not s[0].isupper() and not s[0].isdigit():
        return False
    return True


def join_numbered_items(lines: list[str]) -> list[str]:
    """
    Склеивает нумерованные пункты разорванные PDF-экстрактором:
    "1. network effects усиливают лидера 2. ликвидность"
    → несколько отдельных строк
    Также разбивает склеенные нумерованные пункты обратно на строки.
    """
    result = []
    for line in lines:
        stripped = line.strip()
        # Если в строке есть шаблон " N. " — это склеенные нумерованные пункты
        parts = re.split(r"(?<!\d)(?=\d+\.\s)", stripped)
        if len(parts) > 1:
            for part in parts:
                p = part.strip()
                if p:
                    result.append(p)
        else:
            result.append(line)
    return result


TIMESTAMP_RE = re.compile(r"^\[\d{2}:\d{2}\]")  # [MM:SS] или [HH:MM:SS]


def is_audio_transcript(raw: str) -> bool:
    """Определяет тип текста: audio-транскрипт (с таймстампами) или PDF-слайды."""
    lines = raw.splitlines()[:10]
    return any(TIMESTAMP_RE.match(l.strip()) for l in lines)


def fix_number_line_continuations(lines: list) -> list:
    """
    Склеивает строки, где число оказалось на отдельной строке из-за PDF-переноса.
    Пример: "давайте до 18.\n10. Вот," → "давайте до 18.10. Вот,"
    Признак: предыдущая строка заканчивается на число + точку, текущая — число + точка + текст.
    """
    result = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if (
            i > 0
            and s
            and re.match(r"^\d+\b", s)
            and result
            and re.search(r"\d+\.$", result[-1].strip())
        ):
            result[-1] = result[-1].rstrip() + s
            i += 1
            continue
        result.append(lines[i])
        i += 1
    return result


def clean_audio_transcript(raw: str) -> str:
    """Лёгкая обработка audio-транскрипта с таймстампами — не ломаем структуру."""
    lines = raw.splitlines()

    # Убрать повторяющиеся строки "Я не попал." (артефакт плохого Whisper)
    cleaned = []
    prev = ""
    for line in lines:
        s = line.strip()
        # Убираем серии повторений одной и той же короткой фразы
        if s == prev and s and len(s) < 30:
            continue
        cleaned.append(line)
        prev = s
    lines = cleaned

    # Склейка числовых продолжений
    lines = fix_number_line_continuations(lines)

    # Убрать тройные+ пустые строки
    result = []
    prev_empty = False
    for line in lines:
        if not line.strip():
            if not prev_empty:
                result.append("")
            prev_empty = True
        else:
            result.append(line)
            prev_empty = False

    text = "\n".join(result)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def clean_raw_text(raw: str, course_name: str = "") -> str:
    """
    Полная очистка и форматирование raw-текста из PDF-презентации.
    Для audio-транскриптов применяет облегчённую обработку.
    """
    # Детектируем тип и выбираем стратегию
    if is_audio_transcript(raw):
        return clean_audio_transcript(raw)

    lines = raw.splitlines()

    # ── Шаг 1: убрать колонтитулы и номера слайдов ─────────────────────────
    lines = [l for l in lines if not is_footer(l)]

    # Также убрать строку с названием курса если она известна
    if course_name:
        lines = [l for l in lines if l.strip() != course_name.strip()]

    # ── Шаг 2: склейка одиноких `•` и `●` с последующей строкой ────────────
    merged = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s in ("•", "●") and i + 1 < len(lines):
            next_s = lines[i + 1].strip()
            if next_s and next_s not in ("•", "●"):
                merged.append("- " + next_s)
                i += 2
                continue
        merged.append(lines[i])
        i += 1
    lines = merged

    # ── Шаг 3: нормализация буллетов в начале строки ────────────────────────
    normalized = []
    for line in lines:
        s = line.strip()
        # • текст или ● текст
        m = re.match(r"^[•●]\s+(.+)$", s)
        if m:
            normalized.append("- " + m.group(1))
        elif s in ("•", "●"):
            pass  # одиночный без следующей строки — удаляем
        else:
            normalized.append(line)
    lines = normalized

    # ── Шаг 4: склейка разорванных строк буллетов ───────────────────────────
    # Если строка начинается с "- " и следующая не пустая, не список, не заголовок
    # и начинается со строчной — это продолжение буллета
    merged = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if (
            s.startswith("- ")
            and not s.endswith((".", "!", "?", ":", ";"))
            and i + 1 < len(lines)
        ):
            next_s = lines[i + 1].strip()
            if (
                next_s
                and not next_s.startswith(("-", "#", "•", "●"))
                and not next_s[0].isupper()
                and not re.match(r"^\d+[\.\)]", next_s)
            ):
                merged.append("- " + s[2:] + " " + next_s)
                i += 2
                continue
        merged.append(lines[i])
        i += 1
    lines = merged

    # ── Шаг 5: склейка разорванных обычных строк (не буллетов) ─────────────
    merged = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if (
            s
            and not s.startswith(("-", "#", "http"))
            and not re.match(r"^\d+[\.\)]", s)
            and not s.endswith((".", "!", "?", ":", ";", ","))
            and i + 1 < len(lines)
        ):
            next_s = lines[i + 1].strip()
            # Склеиваем если следующая начинается со строчной (продолжение фразы)
            if (
                next_s
                and not next_s.startswith(("-", "#", "•", "●"))
                and not re.match(r"^\d+[\.\)]", next_s)
                and next_s
                and next_s[0].islower()
            ):
                merged.append(s + " " + next_s)
                i += 2
                continue
        merged.append(lines[i])
        i += 1
    lines = merged

    # ── Шаг 6: разбить склеенные нумерованные пункты ────────────────────────
    lines = join_numbered_items(lines)

    # ── Шаг 7: удалить дублирующиеся последовательные пустые строки ─────────
    cleaned = []
    prev_empty = False
    for line in lines:
        if not line.strip():
            if not prev_empty:
                cleaned.append("")
            prev_empty = True
        else:
            cleaned.append(line)
            prev_empty = False
    lines = cleaned

    # ── Шаг 8: пометить заголовки ────────────────────────────────────────────
    # Признак заголовка: строка выглядит как heading + окружена пустыми/текстом
    # Не помечаем если уже начинается с #
    final = []
    for idx, line in enumerate(lines):
        s = line.strip()
        if s and not s.startswith("#") and looks_like_heading(s):
            # Проверяем: предыдущая строка пустая или начало текста
            prev = lines[idx - 1].strip() if idx > 0 else ""
            # next_ = lines[idx + 1].strip() if idx + 1 < len(lines) else ""
            if not prev or not prev.startswith("-"):
                final.append("\n### " + s)
                continue
        final.append(line)
    lines = final

    # ── Финальная сборка и очистка ────────────────────────────────────────────
    text = "\n".join(lines)
    # Убираем 3+ пустых строк подряд
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Убираем пробелы в конце строк
    text = "\n".join(l.rstrip() for l in text.splitlines())
    return text.strip()


def extract_frontmatter_value(content: str, key: str) -> str:
    """Извлечь значение из YAML frontmatter."""
    m = re.search(rf"^{key}:\s*['\"]?(.+?)['\"]?\s*$", content, re.MULTILINE)
    return m.group(1).strip() if m else ""


def process_file(path: Path, dry_run: bool = False) -> bool:
    """
    Обрабатывает один файл. Возвращает True если файл изменён.
    """
    content = path.read_text(encoding="utf-8")

    # Ищем секцию Raw Text
    raw_match = re.search(r"\n# Raw Text\n(.*?)(?=\n# |\Z)", content, re.DOTALL)
    if not raw_match:
        return False

    raw_text = raw_match.group(1).strip()

    # Если текст пустой или содержит только "No text extracted" — пропускаем
    if not raw_text or "No text extracted" in raw_text:
        return False

    # Извлекаем название курса для удаления его из текста
    course_name = extract_frontmatter_value(content, "course")

    # Чистим и форматируем
    formatted = clean_raw_text(raw_text, course_name)

    if formatted.strip() == raw_text.strip():
        return False  # ничего не изменилось

    # Собираем новый контент
    new_section = "\n# Raw Text\n\n" + formatted + "\n"
    new_content = content[: raw_match.start()] + new_section + content[raw_match.end() :]

    # Обновляем frontmatter
    new_content = re.sub(
        r"^(processed:\s*)false", r"\1true", new_content, flags=re.MULTILINE
    )
    new_content = re.sub(
        r"^(status:\s*)raw", r"\1formatted", new_content, flags=re.MULTILINE
    )
    new_content = re.sub(
        r"^(transcript_status:\s*)extracted", r"\1formatted",
        new_content, flags=re.MULTILINE
    )

    if dry_run:
        print(f"\n{'='*60}")
        print(f"FILE: {path.name}")
        print(f"{'='*60}")
        preview_lines = formatted.splitlines()[:100]
        for line in preview_lines:
            print(f"  {line}")
        if len(formatted.splitlines()) > 100:
            print(f"  ... (ещё {len(formatted.splitlines()) - 100} строк)")
        return True

    # Backup (только если ещё нет)
    backup = path.with_suffix(".raw.bak")
    if not backup.exists():
        shutil.copy2(path, backup)

    path.write_text(new_content, encoding="utf-8")
    return True


def find_all_capture_files() -> list:
    """Находит все capture-draft файлы с transcript_status и Raw Text."""
    files = []
    for md in VAULT.rglob("*.md"):
        if ".raw.bak" in str(md):
            continue
        if "Scripts" in str(md):  # не трогаем файлы скриптов
            continue
        try:
            text = md.read_text(encoding="utf-8", errors="ignore")
            if "transcript_status:" in text and "# Raw Text" in text:
                files.append(md)
        except Exception:
            pass
    return sorted(files)


def main():
    parser = argparse.ArgumentParser(
        description="Format raw lecture transcripts in Obsidian vault"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Показать результат без записи в файл"
    )
    parser.add_argument("--file", type=str, help="Обработать только указанный файл")
    args = parser.parse_args()

    if args.file:
        files = [Path(args.file)]
    else:
        files = find_all_capture_files()

    print(f"Найдено файлов: {len(files)}")

    changed = 0
    skipped = 0

    for f in files:
        try:
            result = process_file(f, dry_run=args.dry_run)
            if result:
                changed += 1
                if not args.dry_run:
                    print(f"  ✅  {f.name}")
            else:
                skipped += 1
        except Exception as e:
            print(f"  ❌  {f.name}: {e}")
            import traceback; traceback.print_exc()

    print(f"\nИтого: изменено {changed}, пропущено {skipped}")
    if args.dry_run:
        print("(--dry-run: файлы НЕ изменены)")


if __name__ == "__main__":
    main()
