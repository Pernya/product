#!/usr/bin/env python3

from __future__ import annotations

import argparse
from datetime import datetime
import re
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BACKUPS_DIR = ROOT / "Scripts/study/article_enrichment_queue/backups"

TARGET_RE = re.compile(r"^TARGET_PATH:\s*(.+?)\s*$", re.M)
FENCED_BLOCK_RE = re.compile(r"```(?:markdown|md)?\n(.*?)```", re.S)


def extract_payload(text: str) -> tuple[Path, str]:
    target_match = TARGET_RE.search(text)
    if not target_match:
        raise ValueError("TARGET_PATH header not found")

    target = Path(target_match.group(1).strip())
    block_match = FENCED_BLOCK_RE.search(text)
    if block_match:
        payload = block_match.group(1).strip()
    else:
        payload = text[target_match.end() :].strip()

    if not payload.startswith("---"):
        raise ValueError("Imported payload must start with frontmatter")

    return target, payload + "\n"


def ensure_within_root(path: Path) -> None:
    try:
        path.relative_to(ROOT)
    except ValueError as error:
        raise ValueError(f"Refusing to write outside vault root: {path}") from error


def backup_target(target_path: Path) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    relative = target_path.relative_to(ROOT)
    backup_name = f"{target_path.stem}.{timestamp}.bak{target_path.suffix}"
    backup_path = BACKUPS_DIR / relative.parent / backup_name
    backup_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(target_path, backup_path)
    return backup_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Import improved note markdown exported from ChatGPT.")
    parser.add_argument("response_file", help="Path to saved ChatGPT response file.")
    parser.add_argument("--dry-run", action="store_true", help="Validate only, do not write changes.")
    args = parser.parse_args()

    response_path = Path(args.response_file)
    if not response_path.is_absolute():
        response_path = ROOT / response_path
    response_path = response_path.resolve()

    text = response_path.read_text(encoding="utf-8")
    target_path, payload = extract_payload(text)

    if not target_path.is_absolute():
        target_path = (ROOT / target_path).resolve()

    if not target_path.exists():
        raise FileNotFoundError(target_path)
    ensure_within_root(target_path)

    if args.dry_run:
        print(f"validated {response_path.relative_to(ROOT)} -> {target_path.relative_to(ROOT)}")
        return

    backup_path = backup_target(target_path)
    target_path.write_text(payload, encoding="utf-8")
    print(
        "imported "
        f"{response_path.relative_to(ROOT)} -> {target_path.relative_to(ROOT)} "
        f"(backup: {backup_path.relative_to(ROOT)})"
    )


if __name__ == "__main__":
    main()
