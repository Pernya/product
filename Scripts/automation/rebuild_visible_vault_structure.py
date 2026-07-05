#!/usr/bin/env python3
"""Rebuild the visible study layer of the TPM vault.

This script is intentionally local-first and idempotent enough for repeated
cleanup runs. It moves visible study material into HSE/BMSTU course roots,
merges UCP material into the matching discipline folders, normalizes noisy
file names, and rewrites old path links in vault text files.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


VAULT = Path(__file__).resolve().parents[2]
TPM = VAULT / "Технический продакт-менеджмент"
HSE = TPM / "ВШЭ"
BMSTU = TPM / "Бауманка"
SERVICE_ARCHIVE = TPM / "90 Сервисные материалы" / "99 Архив" / "2026-07-05 UCP legacy navigation"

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


@dataclass(frozen=True)
class Move:
    src: Path
    dst: Path
    reason: str


class Migrator:
    def __init__(self, *, dry_run: bool) -> None:
        self.dry_run = dry_run
        self.path_map: dict[str, str] = {}
        self.operations: list[str] = []
        self.merged_files = 0
        self.moved_files = 0
        self.renamed_files = 0
        self.rewritten_files = 0

    def rel(self, path: Path) -> str:
        absolute = path if path.is_absolute() else VAULT / path
        return absolute.relative_to(VAULT).as_posix()

    def record_mapping(self, src: Path, dst: Path) -> None:
        try:
            self.path_map[self.rel(src)] = self.rel(dst)
        except ValueError:
            return

    def log(self, message: str) -> None:
        self.operations.append(message)

    def ensure_dir(self, path: Path) -> None:
        if not self.dry_run:
            path.mkdir(parents=True, exist_ok=True)

    def merge_markdown_file(self, src: Path, dst: Path) -> None:
        self.record_mapping(src, dst)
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
        self.ensure_dir(dst.parent)
        self.record_mapping(src, dst)
        if dst.exists():
            if src.suffix.lower() == ".md" and dst.suffix.lower() == ".md":
                self.merge_markdown_file(src, dst)
                return
            dst = self.unique_path(dst)
            self.record_mapping(src, dst)
        self.log(f"MOVE {self.rel(src)} -> {self.rel(dst)}")
        self.moved_files += 1
        if not self.dry_run:
            shutil.move(str(src), str(dst))

    def move_dir_contents(self, src: Path, dst: Path) -> None:
        if not src.exists():
            return
        self.ensure_dir(dst)
        self.record_mapping(src, dst)
        for child in sorted(src.iterdir(), key=lambda p: p.name.lower()):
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
        if not src.exists():
            return
        self.record_mapping(src, dst)
        if dst.exists():
            self.log(f"MERGE-DIR {self.rel(src)} -> {self.rel(dst)}")
            self.move_dir_contents(src, dst)
            return
        self.log(f"MOVE-DIR {self.rel(src)} -> {self.rel(dst)}")
        if not self.dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))

    def unique_path(self, path: Path) -> Path:
        stem = path.stem
        suffix = path.suffix
        parent = path.parent
        index = 2
        candidate = parent / f"{stem} - дубль {index}{suffix}"
        while candidate.exists():
            index += 1
            candidate = parent / f"{stem} - дубль {index}{suffix}"
        return candidate

    def initial_domain_moves(self) -> None:
        moves = [
            Move(TPM / "Архитектура предприятия", HSE / "Архитектура предприятия", "HSE discipline"),
            Move(TPM / "Инженерная база и основы разработки ПО", HSE / "Основы разработки ПО", "HSE discipline"),
            Move(TPM / "Машинное обучение и Data Science", BMSTU / "Архитектор данных", "BMSTU discipline"),
            Move(TPM / "Продуктовая аналитика и бизнес-анализ", HSE / "Продуктовая аналитика", "HSE discipline"),
        ]
        for move in moves:
            self.move_dir(move.src, move.dst)

    def flatten_hse_product_disciplines(self) -> None:
        old_disciplines_root = HSE / "Продуктовая аналитика" / "10 Дисциплины"
        if not old_disciplines_root.exists():
            return

        nav = old_disciplines_root / "00 Навигация"
        if nav.exists():
            target_nav = HSE / "00 Навигация"
            self.move_dir_contents(nav, target_nav)

        for discipline in sorted(old_disciplines_root.iterdir(), key=lambda p: p.name.lower()):
            if not discipline.is_dir():
                continue
            if discipline.name == "00 Навигация":
                continue
            target = HSE / discipline.name
            if discipline.name == "Продуктовая аналитика":
                target = HSE / "Продуктовая аналитика"
            self.move_dir_contents(discipline, target)

        if not self.dry_run and old_disciplines_root.exists() and not any(old_disciplines_root.iterdir()):
            old_disciplines_root.rmdir()

    def merge_ucp(self) -> None:
        ucp_root = TPM / "10 Учебные дисциплины UCP"
        if not ucp_root.exists():
            return

        mapping = {
            "Лидерство в корпоративной среде": HSE / "Лидерство в корпоративной среде",
            "МУЦП": HSE / "Модели управления цифровым продуктом",
            "ЦБМ": HSE / "Цифровые бизнес-модели",
            "САП": HSE / "Архитектура предприятия",
            "Разработка ПО": HSE / "Основы разработки ПО",
            "Low Code": HSE / "Основы разработки ПО" / "08 Low-code, automation и AI-инструменты",
        }

        global_nav = ucp_root / "00 Навигация"
        if global_nav.exists():
            self.move_dir_contents(global_nav, SERVICE_ARCHIVE)

        for name, target in mapping.items():
            source = ucp_root / name
            if source.exists():
                self.move_dir_contents(source, target)

        if not self.dry_run and ucp_root.exists() and not any(ucp_root.iterdir()):
            ucp_root.rmdir()

    def normalize_hse_subfolders(self) -> None:
        for discipline_dir in sorted(HSE.iterdir()) if HSE.exists() else []:
            if not discipline_dir.is_dir():
                continue
            renames = {
                "01 Концепты": "01 Темы",
                "02 Практика": "02 Задания и кейсы",
            }
            for old_name, new_name in renames.items():
                old = discipline_dir / old_name
                new = discipline_dir / new_name
                if old.exists():
                    self.move_dir_contents(old, new)

    def clean_name_for_folder(self, path: Path) -> str:
        name = path.name
        if path.suffix.lower() != ".md":
            return name

        parent_parts = set(path.parts)
        discipline = self.detect_discipline(path)
        aliases = self.aliases_for(discipline)
        stem = path.stem
        suffix = path.suffix

        # Role names should not repeat the discipline name inside its own folder.
        role_patterns = [
            (r"^00\s+.+?\s+cockpit\s*-\s*(.+)$", r"00 Cockpit - \1"),
            (r"^00\s+.+?\s+кокпит\s*-\s*(.+)$", r"00 Cockpit - \1"),
            (r"^00\s+База знаний UCP\s*-\s*(.+)$", r"00 База знаний - \1"),
            (r"^.+?\s+-\s+карта курса и экзаменационный маршрут$", r"01 Карта курса и экзаменационный маршрут"),
            (r"^.+?\s+-\s+карта курса.*$", r"00 Карта курса"),
            (r"^\d+\s+ВШЭ\s*-\s+.+$", r"00 Карта курса"),
            (r"^99\s+Kanban\s+-\s+iSpring materials$", r"99 Kanban - материалы iSpring"),
        ]
        for pattern, repl in role_patterns:
            if re.match(pattern, stem, flags=re.I):
                stem = re.sub(pattern, repl, stem, flags=re.I)
                break

        if "03 Повторение" in parent_parts or "Повторение" in parent_parts:
            stem = re.sub(r"^95\s+Термины\s+-\s+.+$", "95 Термины", stem)
            stem = re.sub(r"^96\s+Карточки\s+iSpring\s+материалов$", "96 Карточки iSpring", stem)
            stem = re.sub(r"^96\s+.+?\s+-\s+экзаменационный банк.*$", "96 Экзаменационный банк", stem)
            stem = re.sub(r"^96\s+.+?\s+-\s+шпаргалка перед экзаменом$", "96 Шпаргалка перед экзаменом", stem)
            stem = re.sub(r"^97\s+.+?\s+-\s+банк экзаменационных вопросов$", "97 Банк экзаменационных вопросов", stem)

        if "04 Экзамен" in parent_parts or "Экзамен" in parent_parts:
            stem = re.sub(r"^Банк кейсов.+?-\s+лидерство$", "97 Банк кейсов и каверзных вопросов", stem)
            stem = re.sub(r"^Формат экзамена.+?-\s+лидерство$", "98 Формат экзамена и исследовательской работы", stem)

        if stem == "База знаний МУЦП":
            stem = "База знаний"

        for alias in aliases:
            escaped = re.escape(alias)
            stem = re.sub(rf"^(\d+(?:\.\d+|\.A|\.P)?)\s+{escaped}\s*[-–:]\s*", r"\1 ", stem, flags=re.I)
            stem = re.sub(rf"^{escaped}\s*[-–:]\s*", "", stem, flags=re.I)
            stem = re.sub(rf"\s+-\s+{escaped}$", "", stem, flags=re.I)

        stem = re.sub(r"\s{2,}", " ", stem).strip()
        stem = stem[:1].upper() + stem[1:] if stem else path.stem
        return stem + suffix

    def detect_discipline(self, path: Path) -> str:
        try:
            rel_parts = path.resolve().relative_to(HSE).parts
            if rel_parts:
                if rel_parts[0] == "00 Навигация":
                    return "ВШЭ"
                if rel_parts[0] == "Основы разработки ПО" and "08 Low-code, automation и AI-инструменты" in rel_parts:
                    return "Low Code"
                return rel_parts[0]
        except ValueError:
            pass
        try:
            rel_parts = path.resolve().relative_to(BMSTU).parts
            if rel_parts:
                return rel_parts[0]
        except ValueError:
            pass
        return ""

    def aliases_for(self, discipline: str) -> list[str]:
        aliases = {
            "Модели управления цифровым продуктом": [
                "МУЦП",
                "Модели управления цифровым продуктом",
                "Модели управления ЦП",
                "Digital product management models",
            ],
            "Цифровые бизнес-модели": ["ЦБМ", "Цифровые бизнес-модели", "Digital business models"],
            "Лидерство в корпоративной среде": [
                "Лидерство в корпоративной среде",
                "Corporate leadership",
                "Leadership",
            ],
            "Инновационное лидерство": ["Инновационное лидерство", "Innovation leadership"],
            "Маркетинг и запуск цифровых продуктов": [
                "Маркетинг и запуск цифровых продуктов",
                "GTM operating system",
            ],
            "Техноброкер": ["Техноброкер"],
            "Продуктовая аналитика": ["Продуктовая аналитика", "Product analytics", "HSE"],
            "UX-UI аналитика цифровых продуктов": [
                "UX-UI аналитика цифровых продуктов",
                "UX UI analytics",
            ],
            "Наука о данных для бизнеса": ["Наука о данных для бизнеса", "DS для бизнеса"],
            "Управление портфелем проектов": ["Управление портфелем проектов"],
            "Управление распределенными командами": [
                "Управление распределенными командами",
                "Distributed teams",
            ],
            "Основы проведения продуктовых исследований": [
                "Основы проведения продуктовых исследований",
                "Основы продуктовых исследований",
                "Research design",
            ],
            "Основы разработки ПО": [
                "Разработка ПО",
                "Основы разработки ПО",
                "Основы разработки программного обеспечения",
            ],
            "Архитектура предприятия": ["САП", "Архитектура предприятия"],
            "Low Code": ["Low Code", "Low-code"],
            "Архитектор данных": ["Бауманка", "Архитектор данных", "Data Architect Pro"],
        }
        return aliases.get(discipline, [discipline] if discipline else [])

    def normalize_file_names(self) -> None:
        roots = [HSE, BMSTU]
        for root in roots:
            if not root.exists():
                continue
            for path in sorted(root.rglob("*.md"), key=lambda p: len(p.parts), reverse=True):
                new_name = self.clean_name_for_folder(path)
                if new_name == path.name:
                    continue
                target = path.with_name(new_name)
                if target == path:
                    continue
                self.move_file(path, target)
                self.renamed_files += 1

    def text_files(self) -> Iterable[Path]:
        for path in VAULT.rglob("*"):
            if not path.is_file():
                continue
            if any(part in SKIP_REWRITE_PARTS for part in path.parts):
                continue
            rel = self.rel(path)
            if any(rel.startswith(prefix) for prefix in SKIP_REWRITE_PREFIXES):
                continue
            if any(part.endswith("Capture Drafts") for part in path.parts):
                continue
            if "/_source/" in rel or "/_assets/" in rel:
                continue
            if path.suffix.lower() in TEXT_SUFFIXES:
                yield path

    def rewrite_links(self) -> None:
        replacements = self.sorted_replacements()
        if not replacements:
            return
        for path in self.text_files():
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            original = text
            for old, new in replacements:
                text = text.replace(old, new)
            if text != original:
                self.log(f"REWRITE {self.rel(path)}")
                self.rewritten_files += 1
                if not self.dry_run:
                    path.write_text(text, encoding="utf-8")

    def sorted_replacements(self) -> list[tuple[str, str]]:
        items = sorted(self.path_map.items(), key=lambda item: len(item[0]), reverse=True)
        replacements: list[tuple[str, str]] = []
        seen: set[tuple[str, str]] = set()
        for old, new in items:
            if old == new:
                continue
            variants = [
                (old, new),
                (old.removesuffix(".md"), new.removesuffix(".md")),
            ]
            for item in variants:
                if item not in seen:
                    seen.add(item)
                    replacements.append(item)
        return replacements

    def remove_empty_dirs(self) -> None:
        for root in [TPM / "10 Учебные дисциплины UCP", HSE / "Продуктовая аналитика" / "10 Дисциплины"]:
            if root.exists():
                for path in sorted(root.rglob("*"), key=lambda p: len(p.parts), reverse=True):
                    if path.is_dir() and not any(path.iterdir()):
                        self.log(f"RMDIR {self.rel(path)}")
                        if not self.dry_run:
                            path.rmdir()
                if root.exists() and root.is_dir() and not any(root.iterdir()):
                    self.log(f"RMDIR {self.rel(root)}")
                    if not self.dry_run:
                        root.rmdir()

    def run(self) -> None:
        self.initial_domain_moves()
        self.flatten_hse_product_disciplines()
        self.merge_ucp()
        self.normalize_hse_subfolders()
        self.normalize_file_names()
        self.rewrite_links()
        self.remove_empty_dirs()

    def print_summary(self, *, limit: int = 220) -> None:
        mode = "DRY-RUN" if self.dry_run else "LIVE"
        print(f"{mode} visible vault rebuild")
        print(f"operations: {len(self.operations)}")
        print(f"moved_files: {self.moved_files}")
        print(f"merged_files: {self.merged_files}")
        print(f"renamed_files: {self.renamed_files}")
        print(f"rewritten_files: {self.rewritten_files}")
        print(f"path_mappings: {len(self.path_map)}")
        print("")
        for item in self.operations[:limit]:
            print(item)
        if len(self.operations) > limit:
            print(f"... {len(self.operations) - limit} more operations")


def main() -> int:
    parser = argparse.ArgumentParser(description="Rebuild visible HSE/BMSTU study structure.")
    parser.add_argument("--apply", action="store_true", help="Apply changes. Default is dry-run.")
    parser.add_argument("--limit", type=int, default=220, help="How many operations to print.")
    args = parser.parse_args()

    migrator = Migrator(dry_run=not args.apply)
    migrator.run()
    migrator.print_summary(limit=args.limit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
