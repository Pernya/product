#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
VAULT_ROOT = SCRIPT_DIR.parents[1].resolve()
DEFAULT_QUARANTINE_ROOT = VAULT_ROOT / "automation" / "quarantine" / "lecture-maintenance"
TECH_PRODUCT_ROOT = VAULT_ROOT / "Технический продакт-менеджмент"

NOISE_FILENAME_RE = re.compile(
    r"(ведомост|здесь-будет-отображаться|здесь будет отображаться|пуд)",
    re.IGNORECASE,
)
DATE_RE = re.compile(r"\b(20\d{2})-(\d{2})-(\d{2})\b")


@dataclass
class Action:
    action: str
    source: Path
    target: Path | None
    reason: str

    def to_json(self) -> dict[str, str]:
        return {
            "action": self.action,
            "source": rel(self.source),
            "target": rel(self.target) if self.target else "",
            "reason": self.reason,
        }


def rel(path: Path | None) -> str:
    if path is None:
        return ""
    try:
        return path.resolve().relative_to(VAULT_ROOT).as_posix()
    except Exception:
        return str(path)


def utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def is_lecture_pipeline_note(path: Path, text: str | None = None) -> bool:
    if path.suffix.lower() not in {".md", ".bak"}:
        return False
    payload = text if text is not None else read_text(path)
    return any(
        marker in payload
        for marker in (
            'capture_source: "lecture-sync"',
            "capture_source: lecture-sync",
            'capture_source: "lecture-pipeline-pro"',
            "capture_source: lecture-pipeline-pro",
        )
    )


def frontmatter_value(text: str, key: str) -> str:
    pattern = re.compile(rf"^{re.escape(key)}:\s*[\"']?([^\"'\n]+)[\"']?\s*$", re.MULTILINE)
    match = pattern.search(text)
    return match.group(1).strip() if match else ""


def quarantine_target(path: Path, quarantine_root: Path) -> Path:
    try:
        relative = path.resolve().relative_to(VAULT_ROOT)
    except Exception:
        relative = Path(path.name)
    return quarantine_root / relative


def discover_noise_actions(quarantine_root: Path) -> list[Action]:
    actions: list[Action] = []
    for path in TECH_PRODUCT_ROOT.rglob("*"):
        if not path.is_file():
            continue
        if not NOISE_FILENAME_RE.search(path.name):
            continue
        try:
            text = read_text(path)
        except Exception:
            continue
        if not is_lecture_pipeline_note(path, text):
            continue
        actions.append(
            Action(
                action="quarantine",
                source=path,
                target=quarantine_target(path, quarantine_root),
                reason="lecture-sync service/noise note",
            )
        )
    return actions


def discover_legacy_date_actions(quarantine_root: Path) -> list[Action]:
    actions: list[Action] = []
    for path in TECH_PRODUCT_ROOT.rglob("*2036*.md"):
        if not path.is_file():
            continue
        try:
            text = read_text(path)
        except Exception:
            continue
        if not is_lecture_pipeline_note(path, text):
            continue
        lecture_date = frontmatter_value(text, "lecture_date")
        if not DATE_RE.fullmatch(lecture_date):
            continue
        corrected_date = f"2026-{lecture_date[5:]}" if lecture_date.startswith("2036-") else lecture_date
        if not corrected_date.startswith("2026-"):
            continue
        corrected_parts = list(path.parts)
        corrected_parts = [corrected_date[:4] if part == "2036" else part for part in corrected_parts]
        corrected_parts = [corrected_date[5:7] if index > 0 and corrected_parts[index - 1] == corrected_date[:4] and part == "02" else part for index, part in enumerate(corrected_parts)]
        corrected_name = path.name.replace("2036-", f"{corrected_date[:4]}-", 1)
        corrected_path = Path(*corrected_parts[:-1]) / corrected_name
        if corrected_path.exists():
            reason = "legacy 2036 duplicate; corrected target already exists"
            target = quarantine_target(path, quarantine_root)
            action = "quarantine"
        else:
            reason = "legacy 2036 date corrected from note frontmatter"
            target = corrected_path
            action = "move"
        actions.append(Action(action=action, source=path, target=target, reason=reason))
    return actions


def apply_action(action: Action) -> None:
    if action.target is None:
        return
    action.target.parent.mkdir(parents=True, exist_ok=True)
    if action.target.exists():
        if action.target.read_bytes() == action.source.read_bytes():
            action.source.unlink()
            return
        suffix = action.target.suffix
        stem = action.target.name[: -len(suffix)] if suffix else action.target.name
        action.target = action.target.with_name(f"{stem} - duplicate-{utc_stamp()}{suffix}")
    shutil.move(str(action.source), str(action.target))
    if action.action == "move" and "legacy 2036 date corrected" in action.reason and action.target.suffix.lower() == ".md":
        text = read_text(action.target)
        action.target.write_text(text.replace("2036-", "2026-"), encoding="utf-8")


def write_manifest(path: Path, actions: list[Action], applied: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "applied": applied,
        "actions_total": len(actions),
        "actions": [action.to_json() for action in actions],
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Maintain lecture-sync generated notes and stale artifacts.")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--manifest", default="")
    args = parser.parse_args()

    run_root = DEFAULT_QUARANTINE_ROOT / utc_stamp()
    actions = discover_noise_actions(run_root) + discover_legacy_date_actions(run_root)
    manifest_path = Path(args.manifest).expanduser().resolve() if args.manifest else run_root / "manifest.json"

    if args.apply:
        for action in actions:
            apply_action(action)
    write_manifest(manifest_path, actions, args.apply)

    print(f"actions={len(actions)} applied={args.apply}")
    print(f"manifest={manifest_path}")
    for action in actions[:40]:
        print(f"{action.action}: {rel(action.source)} -> {rel(action.target)} [{action.reason}]")
    if len(actions) > 40:
        print(f"... {len(actions) - 40} more")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
