#!/usr/bin/env python3
"""Normalize visible study names after the vault rebuild.

The previous rebuild moved content into the right discipline roots. This pass
removes non-semantic numbering from visible notes/folders, keeps raw/service
runtime paths stable, and rewrites vault links after each rename.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path


VAULT = Path(__file__).resolve().parents[2]
TPM = VAULT / "Технический продакт-менеджмент"
HSE = TPM / "ВШЭ"
BMSTU = TPM / "Бауманка"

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

SKIP_REWRITE_PARTS = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    ".playwright-cli",
    ".smart-env",
    "node_modules",
}

SKIP_REWRITE_PREFIXES = (
    "automation/results/",
    "automation/failed/",
    "automation/done/",
    "automation/processing/",
    "automation/quarantine/",
    "automation/personal_autopilot/outbox/",
    "Scripts/study/output/",
    "Scripts/study/article_enrichment_queue/",
    "output/",
)

RUNTIME_DIR_MARKERS = {
    "Inbox",
    "Output Workbench",
    "_assets",
    "_bases",
    "_source",
    "_templates",
    "90 Сервисные материалы",
    "Capture Drafts",
    "06 Capture Drafts",
    "07 Capture Drafts",
    "09 Capture Drafts",
}

DISCIPLINE_ALIASES = {
    "Архитектор данных": [
        "Машинное обучение и Data Science",
        "ML",
        "BMSTU",
    ],
    "Архитектура предприятия": [
        "САП",
        "Архитектура предприятия",
        "ВШЭ - Архитектура предприятия",
    ],
    "Основы разработки ПО": [
        "Разработка ПО",
        "Основы разработки ПО",
        "Основы разработки программного обеспечения",
        "Инженерная база и основы разработки ПО",
    ],
    "Продуктовая аналитика": [
        "Продуктовая аналитика",
        "Product Analytics",
        "HSE - Продуктовая аналитика",
        "ВШЭ - Продуктовая аналитика",
    ],
    "Модели управления цифровым продуктом": [
        "МУЦП",
        "Модели управления цифровым продуктом",
    ],
    "Цифровые бизнес-модели": [
        "ЦБМ",
        "Цифровые бизнес-модели",
        "ВШЭ - Цифровые бизнес-модели",
    ],
    "Лидерство в корпоративной среде": [
        "Leadership",
        "Лидерство",
        "Лидерство в корпоративной среде",
    ],
}


class Normalizer:
    def __init__(self, *, dry_run: bool) -> None:
        self.dry_run = dry_run
        self.path_map: dict[str, str] = {}
        self.operations: list[str] = []
        self.moved_files = 0
        self.merged_files = 0
        self.moved_dirs = 0
        self.rewritten_files = 0

    def rel(self, path: Path) -> str:
        absolute = path if path.is_absolute() else VAULT / path
        return absolute.relative_to(VAULT).as_posix()

    def log(self, line: str) -> None:
        self.operations.append(line)

    def map_path(self, src: Path, dst: Path) -> None:
        try:
            self.path_map[self.rel(src)] = self.rel(dst)
        except ValueError:
            return

    def unique_path(self, path: Path) -> Path:
        index = 2
        candidate = path.with_name(f"{path.stem} - дубль {index}{path.suffix}")
        while candidate.exists():
            index += 1
            candidate = path.with_name(f"{path.stem} - дубль {index}{path.suffix}")
        return candidate

    def merge_markdown(self, src: Path, dst: Path) -> None:
        self.map_path(src, dst)
        self.log(f"MERGE {self.rel(src)} -> {self.rel(dst)}")
        self.merged_files += 1
        if self.dry_run:
            return
        dst_text = dst.read_text(encoding="utf-8")
        src_text = src.read_text(encoding="utf-8")
        marker = f"## Слитый материал из {src.stem}"
        if marker not in dst_text:
            dst.write_text(
                dst_text.rstrip()
                + "\n\n---\n\n"
                + marker
                + "\n\n"
                + src_text.strip()
                + "\n",
                encoding="utf-8",
            )
        src.unlink()

    def move_file(self, src: Path, dst: Path) -> None:
        if src == dst:
            return
        self.map_path(src, dst)
        if dst.exists():
            if src.suffix.lower() == ".md" and dst.suffix.lower() == ".md":
                self.merge_markdown(src, dst)
                return
            dst = self.unique_path(dst)
            self.map_path(src, dst)
        self.log(f"MOVE {self.rel(src)} -> {self.rel(dst)}")
        self.moved_files += 1
        if not self.dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))

    def move_dir_contents(self, src: Path, dst: Path) -> None:
        if not src.exists():
            return
        self.map_path(src, dst)
        if not self.dry_run:
            dst.mkdir(parents=True, exist_ok=True)
        for child in sorted(src.iterdir(), key=lambda item: item.name.lower()):
            target = dst / child.name
            if child.is_dir():
                self.move_dir_contents(child, target)
                if not self.dry_run and child.exists() and not any(child.iterdir()):
                    child.rmdir()
            else:
                self.move_file(child, target)
        if not self.dry_run and src.exists() and not any(src.iterdir()):
            src.rmdir()

    def move_dir(self, src: Path, dst: Path) -> None:
        if src == dst or not src.exists():
            return
        self.map_path(src, dst)
        if dst.exists():
            self.log(f"MERGE-DIR {self.rel(src)} -> {self.rel(dst)}")
            self.move_dir_contents(src, dst)
            return
        self.log(f"MOVE-DIR {self.rel(src)} -> {self.rel(dst)}")
        self.moved_dirs += 1
        if not self.dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))

    def is_runtime_path(self, path: Path) -> bool:
        return any(part in RUNTIME_DIR_MARKERS for part in path.parts)

    def cleanup_old_empty_roots(self) -> None:
        old_product = TPM / "Продуктовая аналитика и бизнес-анализ"
        if old_product.exists():
            self.move_dir_contents(old_product, HSE / "Продуктовая аналитика")

        old_disciplines = HSE / "Продуктовая аналитика" / "10 Дисциплины"
        if old_disciplines.exists():
            for child in sorted(old_disciplines.iterdir(), key=lambda item: item.name.lower()):
                if child.name == ".DS_Store":
                    self.log(f"DELETE {self.rel(child)}")
                    if not self.dry_run:
                        child.unlink()
                elif child.is_dir():
                    self.move_dir_contents(child, HSE / child.name)
            if not self.dry_run and old_disciplines.exists() and not any(old_disciplines.iterdir()):
                old_disciplines.rmdir()

    def folder_target_name(self, path: Path) -> str:
        name = path.name
        if name in RUNTIME_DIR_MARKERS or name.startswith("_"):
            return name
        if path == TPM or path in {HSE, BMSTU}:
            return name

        exact = {
            "00 Навигация": "Навигация",
            "01 Темы": "Темы",
            "01 Концепты": "Темы",
            "02 Задания и кейсы": "Задания и кейсы",
            "02 Практика": "Задания и кейсы",
            "03 Повторение": "Повторение",
            "04 Источники": "Источники",
            "04 Экзамен": "Экзамен",
            "02 Справочник": "Справочник",
            "01 Foundations": "Основы",
            "01 Основы разработки ПО": "Основы разработки",
            "06 Практика и экзамен": "Практика и экзамен",
            "06 Практика и повторение": "Практика и повторение",
        }
        if name in exact:
            return exact[name]

        cleaned = re.sub(r"^\d{2}\s+", "", name).strip()
        return cleaned or name

    def rename_visible_folders(self) -> None:
        folders = [path for path in TPM.rglob("*") if path.is_dir()]
        folders.sort(key=lambda path: len(path.parts), reverse=True)
        for folder in folders:
            if not folder.exists() or self.is_runtime_path(folder):
                continue
            new_name = self.folder_target_name(folder)
            if new_name != folder.name:
                self.move_dir(folder, folder.with_name(new_name))

    def detect_discipline(self, path: Path) -> str | None:
        parts = path.parts
        for root in ("ВШЭ", "Бауманка"):
            if root in parts:
                index = parts.index(root)
                if len(parts) > index + 1:
                    return parts[index + 1]
        return None

    def strip_discipline_aliases(self, stem: str, discipline: str | None) -> str:
        aliases = list(DISCIPLINE_ALIASES.get(discipline or "", []))
        if discipline:
            aliases.append(discipline)
        aliases.extend(["HSE", "ВШЭ"])

        result = stem
        for alias in sorted(set(aliases), key=len, reverse=True):
            escaped = re.escape(alias)
            result = re.sub(rf"^{escaped}\s*[:\-–—]\s*", "", result, flags=re.IGNORECASE)
            result = re.sub(rf"\s*[:\-–—]\s*{escaped}$", "", result, flags=re.IGNORECASE)
        return result.strip() or stem

    def clean_stem(self, path: Path) -> str:
        stem = path.stem.strip()
        discipline = self.detect_discipline(path)
        parent_names = set(path.parts)

        stem = re.sub(r"^\d{1,2}(?:\.\d+)*(?:\.[A-Z]\d*)?\s+", "", stem).strip()
        stem = re.sub(r"^\d{1,2}\s+", "", stem).strip()

        replacements = [
            (r"^Учебный cockpit$", "Учебный обзор"),
            (r"^Мастер-дашборд$", "Главный обзор"),
            (r"^Учебный Roadmap \(Kanban\)$", "Учебный план"),
            (r"^Мой рабочий процесс \(Workflow\)$", "Рабочий процесс"),
            (r"^Журнал \(Daily Notes\)$", "Журнал"),
            (r"^Product Analytics Overview$", "Обзор продуктовой аналитики"),
            (r"^Product analytics assignment board - HSE, UCP, МУЦП$", "Доска заданий"),
            (r"^Канонический маршрут - продуктовая аналитика, бизнес-анализ и МУЦП$", "Канонический маршрут"),
            (r"^Обзор - решения, метрики, эксперименты, HSE-UCP$", "Обзор - решения, метрики, эксперименты"),
            (r"^Source intake - HSE iSpring$", "Источник - HSE iSpring"),
            (r"^Kanban - материалы iSpring$", "Доска материалов iSpring"),
            (r"^Карта темы \(Auto-MOC\)$", "Карта темы"),
        ]
        for pattern, replacement in replacements:
            stem = re.sub(pattern, replacement, stem, flags=re.IGNORECASE)

        cockpit_match = re.match(r"^(?:.+?\s+)?(?:cockpit|кокпит)\s*-\s*(.+)$", stem, flags=re.IGNORECASE)
        if cockpit_match:
            tail = cockpit_match.group(1).strip()
            stem = f"Обзор - {tail}" if tail else "Обзор"

        if "Навигация" in parent_names:
            stem = re.sub(r"^Карта темы$", "Карта курса", stem)
            stem = re.sub(r"^Router\s*-\s*", "Правила структуры - ", stem, flags=re.IGNORECASE)

        if "Повторение" in parent_names:
            stem = re.sub(r"^Экзаменационный банк$", "Банк экзаменационных вопросов", stem)

        stem = self.strip_discipline_aliases(stem, discipline)
        stem = re.sub(r"\s{2,}", " ", stem).strip(" -–—")
        if stem and stem[0].islower():
            stem = stem[0].upper() + stem[1:]
        return stem or path.stem

    def rename_visible_files(self) -> None:
        files = [path for path in TPM.rglob("*.md") if path.is_file()]
        files.sort(key=lambda path: self.rel(path).lower())
        for file_path in files:
            if not file_path.exists() or self.is_runtime_path(file_path):
                continue
            new_stem = self.clean_stem(file_path)
            if new_stem and new_stem != file_path.stem:
                self.move_file(file_path, file_path.with_name(new_stem + file_path.suffix))

    def rewrite_links(self) -> None:
        if not self.path_map:
            return

        replacements: list[tuple[str, str]] = []
        for old, new in sorted(self.path_map.items(), key=lambda pair: len(pair[0]), reverse=True):
            replacements.append((old, new))
            if old.endswith(".md") and new.endswith(".md"):
                replacements.append((old[:-3], new[:-3]))

        for path in sorted(VAULT.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            rel = self.rel(path)
            if any(part in SKIP_REWRITE_PARTS for part in path.parts):
                continue
            if any(rel.startswith(prefix) for prefix in SKIP_REWRITE_PREFIXES):
                continue

            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue

            updated = text
            for old, new in replacements:
                updated = updated.replace(old, new)
            if updated != text:
                self.log(f"REWRITE {rel}")
                self.rewritten_files += 1
                if not self.dry_run:
                    path.write_text(updated, encoding="utf-8")

    def write_report(self) -> None:
        report_dir = VAULT / "Scripts" / "automation" / "reports"
        report = {
            "dry_run": self.dry_run,
            "operations": len(self.operations),
            "moved_dirs": self.moved_dirs,
            "moved_files": self.moved_files,
            "merged_files": self.merged_files,
            "rewritten_files": self.rewritten_files,
            "path_mappings": len(self.path_map),
            "sample_operations": self.operations[:300],
        }
        if not self.dry_run:
            report_dir.mkdir(parents=True, exist_ok=True)
            (report_dir / "normalize_visible_study_names.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        print(json.dumps(report, ensure_ascii=False, indent=2))

    def run(self) -> None:
        self.cleanup_old_empty_roots()
        self.rename_visible_folders()
        self.rename_visible_files()
        self.rewrite_links()
        self.write_report()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Apply changes instead of dry-run.")
    args = parser.parse_args()
    Normalizer(dry_run=not args.apply).run()


if __name__ == "__main__":
    main()
