#!/usr/bin/env python3
"""Repair stale links left after the visible study tree rename."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


VAULT = Path(__file__).resolve().parents[2]

TEXT_SUFFIXES = {
    ".md",
    ".base",
    ".json",
    ".toml",
    ".py",
    ".js",
    ".css",
    ".html",
    ".txt",
    ".yaml",
    ".yml",
}

SKIP_PARTS = {
    ".git",
    ".obsidian",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".playwright-cli",
    ".smart-env",
    "node_modules",
}

SKIP_PREFIXES = (
    "Технический продакт-менеджмент/90 Сервисные материалы/",
    "Технический продакт-менеджмент/90 Сервисные материалы/99 Архив/",
    "Технический продакт-менеджмент/_source/",
    "Технический продакт-менеджмент/Inbox/",
)

RUNTIME_PARTS = {
    "90 Сервисные материалы",
    "Capture Drafts",
    "06 Capture Drafts",
    "07 Capture Drafts",
    "09 Capture Drafts",
    "_assets",
    "_bases",
    "_source",
    "_templates",
    "Inbox",
}

EXTRA_FILES = [
    "Home.md",
    "MOC.md",
    "Scripts/automation/lecture_sources.toml",
    "Scripts/automation/personal_autopilot.py",
    "Scripts/automation/codex_queue_worker.py",
    "Scripts/automation/ucp_webapp_export.py",
    "Scripts/study/generate_term_flashcards_pro.py",
    "Scripts/study/ispring_scorm_kinescope_extract.py",
    "Scripts/study/lecture_pipeline_batch_config.json",
    "Scripts/study/sync_review_status.py",
    "Scripts/study/sync_review_status_pro.py",
    "Scripts/webapp/ucp-miniapp/data/content.json",
]

COURSES = [
    "UX-UI аналитика цифровых продуктов",
    "Инновационное лидерство",
    "Лидерство в корпоративной среде",
    "Маркетинг и запуск цифровых продуктов",
    "Модели управления цифровым продуктом",
    "Наука о данных для бизнеса",
    "Основы проведения продуктовых исследований",
    "Продуктовая аналитика",
    "Техноброкер",
    "Управление портфелем проектов",
    "Управление распределенными командами",
    "Цифровые бизнес-модели",
]

OLD_PRODUCT_DISCIPLINES = (
    "Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины"
)
HSE_ROOT = "Технический продакт-менеджмент/ВШЭ"


def rewrite_text(text: str) -> str:
    updated = text

    updated = updated.replace(
        f"{OLD_PRODUCT_DISCIPLINES}/00 Навигация/74 Траектория магистратуры ВШЭ - карта дисциплин и связей",
        f"{HSE_ROOT}/Навигация/Траектория магистратуры ВШЭ - карта дисциплин и связей",
    )
    updated = updated.replace(
        f"{OLD_PRODUCT_DISCIPLINES}/00 Навигация/83 Индекс практики и домашних заданий ВШЭ",
        f"{HSE_ROOT}/Навигация/Индекс практики и домашних заданий ВШЭ",
    )

    folder_map = {
        "00 Навигация": "Навигация",
        "01 Темы": "Темы",
        "01 Концепты": "Темы",
        "02 Практика": "Задания и кейсы",
        "02 Задания и кейсы": "Задания и кейсы",
        "03 Повторение": "Повторение",
        "04 Источники": "Источники",
        "04 Экзамен": "Экзамен",
        "02 Справочник": "Справочник",
    }
    for course in COURSES:
        target_course = "Продуктовая аналитика" if course == "Продуктовая аналитика" else course
        for old_folder, new_folder in folder_map.items():
            updated = updated.replace(
                f"{OLD_PRODUCT_DISCIPLINES}/{course}/{old_folder}/",
                f"{HSE_ROOT}/{target_course}/{new_folder}/",
            )

    direct_replacements = {
        "Технический продакт-менеджмент/Архитектура предприятия/": "Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/",
        "Технический продакт-менеджмент/Инженерная база и основы разработки ПО/": "Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/",
        "Технический продакт-менеджмент/Машинное обучение и Data Science/": "Технический продакт-менеджмент/Бауманка/Архитектор данных/",
        "Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/": "Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/",
        "/00 Навигация/": "/Навигация/",
        "/01 Темы/": "/Темы/",
        "/01 Концепты/": "/Темы/",
        "/02 Практика/": "/Задания и кейсы/",
        "/02 Задания и кейсы/": "/Задания и кейсы/",
        "/03 Повторение/": "/Повторение/",
        "/04 Источники/": "/Источники/",
        "/04 Экзамен/": "/Экзамен/",
        "/02 Справочник/": "/Справочник/",
        "/01 Основы разработки ПО/": "/Основы разработки/",
        "/01 Foundations/": "/Основы/",
        "/02 Data Layer/": "/Data Layer/",
        "/03 Classical ML/": "/Classical ML/",
        "/04 Deep Learning/": "/Deep Learning/",
        "/05 MLOps/": "/MLOps/",
        "/06 Практика и экзамен/": "/Практика и экзамен/",
        "/06 Практика и повторение/": "/Практика и повторение/",
        "/00 Карта темы (Auto-MOC)": "/Карта курса",
        "/00 Карта темы": "/Карта курса",
        "/00 Карта курса": "/Карта курса",
        "/01 Карта курса и экзаменационный маршрут": "/Карта курса и экзаменационный маршрут",
        "/99 Kanban - материалы iSpring": "/Доска материалов iSpring",
        "/00 Source intake - HSE iSpring": "/Источник - HSE iSpring",
        "/00 Product analytics cockpit - решения, метрики, эксперименты, HSE-UCP": "/Обзор - решения, метрики, эксперименты, HSE-UCP",
        "/04 Product analytics assignment board - HSE, UCP, МУЦП": "/Product analytics assignment board - HSE, UCP, МУЦП",
        "/02 Канонический маршрут - продуктовая аналитика, бизнес-анализ и МУЦП": "/Канонический маршрут - продуктовая аналитика, бизнес-анализ и МУЦП",
        "/03 Router - слои, дубли и правила пересборки": "/Правила структуры - слои, дубли и правила пересборки",
    }
    for old, new in direct_replacements.items():
        updated = updated.replace(old, new)

    updated = re.sub(
        r"/00\s+(?:[^/\]\|]*?\s+)?(?:Cockpit|cockpit|кокпит)\s*-\s*([^/\]\|#]+)",
        lambda match: "/Обзор - " + match.group(1).strip(),
        updated,
    )
    updated = re.sub(
        r"/00\s+(?:МУЦП|Low Code)\s+cockpit\s*-\s*([^/\]\|#]+)",
        lambda match: "/Обзор - " + match.group(1).strip(),
        updated,
        flags=re.IGNORECASE,
    )
    updated = re.sub(r"/9[5-9]\s+Термины(?:\s*-\s*[^/\]\|#]+)?", "/Термины", updated)
    updated = updated.replace("/96 Карточки iSpring", "/Карточки iSpring")
    updated = updated.replace("/96 Экзаменационный банк", "/Банк экзаменационных вопросов")
    updated = updated.replace("/97 Банк экзаменационных вопросов", "/Банк экзаменационных вопросов")
    updated = updated.replace("/97 Банк кейсов и каверзных вопросов", "/Банк кейсов и каверзных вопросов")
    updated = updated.replace("/98 Формат экзамена и исследовательской работы", "/Формат экзамена и исследовательской работы")

    updated = re.sub(r"/\d{2}\.P\d*\s+", "/", updated)
    updated = re.sub(r"/\d{2}\.A\s+", "/", updated)
    updated = re.sub(r"/\d{2}\.\d+\s+", "/", updated)

    # Remove old course-code prefixes from linked file basenames only.
    updated = re.sub(
        r"/(?:7[0-9]|8[0-9]|9[0-9])\s+(?=[^/\]\|#]+(?:\]\]|\||#))",
        "/",
        updated,
    )

    display_replacements = {
        "|00 САП cockpit - экзамен, практика, повторение": "|САП - обзор, экзамен, практика, повторение",
        "|00 Разработка ПО cockpit - экзамен, практика, повторение": "|Разработка ПО - обзор, экзамен, практика, повторение",
        "|00 МУЦП cockpit - экзамен, практика, повторение": "|МУЦП - обзор, экзамен, практика, повторение",
        "|00 ЦБМ cockpit - экзамен, практика, повторение": "|ЦБМ - обзор, экзамен, практика, повторение",
        "|00 Leadership cockpit - экзамен, практика, повторение": "|Лидерство - обзор, экзамен, практика, повторение",
        "|САП cockpit": "|САП - обзор",
        "|Разработка ПО cockpit": "|Разработка ПО - обзор",
        "|МУЦП cockpit": "|МУЦП - обзор",
        "|ЦБМ cockpit": "|ЦБМ - обзор",
        "|Leadership cockpit": "|Лидерство - обзор",
        "|Product analytics cockpit": "|Обзор продуктовой аналитики",
    }
    for old, new in display_replacements.items():
        updated = updated.replace(old, new)

    return updated


def should_skip(path: Path) -> bool:
    rel = path.relative_to(VAULT).as_posix()
    if any(part in SKIP_PARTS for part in path.parts) or any(rel.startswith(prefix) for prefix in SKIP_PREFIXES):
        return True
    if rel.startswith("Технический продакт-менеджмент/") and any(part in RUNTIME_PARTS for part in path.parts):
        return True
    return False


def iter_target_files() -> list[Path]:
    files: set[Path] = set()
    for rel in EXTRA_FILES:
        path = VAULT / rel
        if path.exists():
            files.add(path)
    study_root = VAULT / "Технический продакт-менеджмент"
    if study_root.exists():
        for path in study_root.rglob("*"):
            if path.is_file():
                files.add(path)
    return sorted(files)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    changed: list[str] = []
    for path in iter_target_files():
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES or should_skip(path):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        updated = rewrite_text(text)
        if updated != text:
            changed.append(path.relative_to(VAULT).as_posix())
            if args.apply:
                path.write_text(updated, encoding="utf-8")

    print(json.dumps({"dry_run": not args.apply, "changed": changed, "changed_count": len(changed)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
