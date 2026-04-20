#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

import requests
import yaml


SCRIPT_DIR = Path(__file__).resolve().parent
VAULT_ROOT = Path(os.getenv("OBSIDIAN_VAULT", SCRIPT_DIR.parents[1])).resolve()
CODEX_BIN = os.getenv("CODEX_BIN", "/Applications/Codex.app/Contents/Resources/codex")
CODEX_MODEL = os.getenv("CODEX_MODEL", "gpt-5.4")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3-coder:30b")
OLLAMA_ENDPOINT = os.getenv("OLLAMA_ENDPOINT", "http://127.0.0.1:11434/api/chat")
USE_OLLAMA_FALLBACK = os.getenv("CAPTURE_USE_OLLAMA_FALLBACK", "false").lower() == "true"
GIT_REMOTE = os.getenv("CAPTURE_GIT_REMOTE", "origin")
GIT_BRANCH = os.getenv("CAPTURE_GIT_BRANCH", "main")
LOG_LEVEL = os.getenv("CAPTURE_LOG_LEVEL", "INFO").upper()

INBOX_ROOT = VAULT_ROOT / "Технический продакт-менеджмент" / "Inbox" / "Telegram"
ATTACHMENTS_ROOT = VAULT_ROOT / "Технический продакт-менеджмент" / "Inbox" / "_attachments" / "telegram"

DOMAIN_DRAFTS = {
    "Продуктовая аналитика и бизнес-анализ": VAULT_ROOT
    / "Технический продакт-менеджмент"
    / "Продуктовая аналитика и бизнес-анализ"
    / "09 Capture Drafts",
    "Инженерная база и основы разработки ПО": VAULT_ROOT
    / "Технический продакт-менеджмент"
    / "Инженерная база и основы разработки ПО"
    / "07 Capture Drafts",
    "Машинное обучение и Data Science": VAULT_ROOT
    / "Технический продакт-менеджмент"
    / "Машинное обучение и Data Science"
    / "07 Capture Drafts",
    "Архитектура предприятия": VAULT_ROOT
    / "Технический продакт-менеджмент"
    / "Архитектура предприятия"
    / "06 Capture Drafts",
}

MANAGED_PATHS = [
    INBOX_ROOT,
    ATTACHMENTS_ROOT,
    *DOMAIN_DRAFTS.values(),
]

ENRICH_SCHEMA = SCRIPT_DIR / "schemas" / "enrich.schema.json"
FILE_SCHEMA = SCRIPT_DIR / "schemas" / "file.schema.json"

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n?(.*)$", re.DOTALL)
TOKEN_RE = re.compile(r"[\w-]{4,}", re.UNICODE)

_NOTE_INDEX: list[tuple[Path, set[str], str]] | None = None


@dataclass
class Note:
    path: Path
    frontmatter: dict[str, Any]
    body: str

    @property
    def relpath(self) -> str:
        return self.path.relative_to(VAULT_ROOT).as_posix()


def configure_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL, logging.INFO),
        format="%(asctime)s %(levelname)s %(message)s",
    )


def run_cmd(cmd: list[str], check: bool = True, capture_output: bool = True) -> subprocess.CompletedProcess:
    logging.debug("Running command: %s", " ".join(cmd))
    return subprocess.run(
        cmd,
        cwd=VAULT_ROOT,
        check=check,
        capture_output=capture_output,
        text=True,
    )


def load_note(path: Path) -> Note:
    raw = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(raw)
    if match:
        frontmatter = yaml.safe_load(match.group(1)) or {}
        body = match.group(2)
    else:
        frontmatter = {}
        body = raw
    return Note(path=path, frontmatter=frontmatter, body=body)


def ordered_frontmatter(frontmatter: dict[str, Any]) -> dict[str, Any]:
    preferred_order = [
        "title",
        "date_created",
        "kind",
        "source_url",
        "source_author",
        "domain",
        "status",
        "processed",
        "capture_source",
        "capture_type",
        "capture_stage",
        "telegram_scope",
        "telegram_message_id",
        "telegram_chat_id",
        "attachment_path",
        "domain_candidate",
        "filing_recommendation",
        "review_required",
        "filed_note",
        "tags",
    ]
    ordered: dict[str, Any] = {}
    for key in preferred_order:
        if key in frontmatter:
            ordered[key] = frontmatter[key]
    for key, value in frontmatter.items():
        if key not in ordered:
            ordered[key] = value
    return ordered


def write_note(note: Note) -> None:
    note.frontmatter = ordered_frontmatter(note.frontmatter)
    frontmatter_text = yaml.safe_dump(
        note.frontmatter,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    ).strip()
    payload = f"---\n{frontmatter_text}\n---\n{note.body.lstrip()}"
    note.path.parent.mkdir(parents=True, exist_ok=True)
    note.path.write_text(payload, encoding="utf-8")


def tokenize(text: str) -> set[str]:
    return {token.lower() for token in TOKEN_RE.findall(text) if len(token) >= 4}


def build_note_index() -> list[tuple[Path, set[str], str]]:
    global _NOTE_INDEX
    if _NOTE_INDEX is not None:
        return _NOTE_INDEX

    index: list[tuple[Path, set[str], str]] = []
    root = VAULT_ROOT / "Технический продакт-менеджмент"
    if not root.exists():
        _NOTE_INDEX = []
        return _NOTE_INDEX

    for path in root.rglob("*.md"):
        if path.name == "README.md" and "Inbox/Telegram" in path.as_posix():
            continue
        rel = path.relative_to(VAULT_ROOT).as_posix()
        if rel.startswith("Технический продакт-менеджмент/Inbox/Telegram/"):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        preview = "\n".join(text.splitlines()[:20])
        tokens = tokenize(path.stem + " " + preview)
        index.append((path, tokens, path.stem))

    _NOTE_INDEX = index
    return _NOTE_INDEX


def list_capture_notes() -> list[Path]:
    if not INBOX_ROOT.exists():
        return []
    return sorted(
        path
        for path in INBOX_ROOT.rglob("*.md")
        if path.name != "README.md"
    )


def suggest_candidate_links(note: Note, limit: int = 12) -> list[str]:
    tokens = tokenize(" ".join([
        str(note.frontmatter.get("title", "")),
        extract_section(note.body, "Raw Payload"),
        extract_section(note.body, "Transcript"),
        extract_section(note.body, "Structured Summary"),
    ]))
    if not tokens:
        return []

    scored: list[tuple[int, Path, str]] = []
    for path, path_tokens, stem in build_note_index():
        if path == note.path:
            continue
        overlap = len(tokens & path_tokens)
        if overlap <= 0:
            continue
        scored.append((overlap, path, stem))

    scored.sort(key=lambda item: (-item[0], item[1].as_posix()))
    candidates = []
    for _, path, stem in scored[:limit]:
        rel = path.relative_to(VAULT_ROOT).as_posix()
        candidates.append(f"[[{rel}|{stem}]]")
    return candidates


def extract_section(body: str, title: str) -> str:
    pattern = re.compile(rf"^## {re.escape(title)}\s*\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
    match = pattern.search(body)
    return match.group(1).strip() if match else ""


def upsert_section(body: str, title: str, content: str) -> str:
    block = f"## {title}\n{content.strip()}\n"
    pattern = re.compile(rf"^## {re.escape(title)}\s*\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
    if pattern.search(body):
        body = pattern.sub(block + "\n", body, count=1)
    else:
        if body and not body.endswith("\n"):
            body += "\n"
        body += ("\n" if body else "") + block + "\n"
    return body


def slugify(value: str) -> str:
    value = re.sub(r"[^\w\s-]", "", value, flags=re.UNICODE).strip().lower()
    value = re.sub(r"[-\s]+", "-", value)
    return value[:80] or "capture"


def merge_tags(existing: Iterable[str], new_tags: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for tag in [*existing, *new_tags]:
        if not tag:
            continue
        normalized = str(tag).strip()
        if normalized not in seen:
            seen.add(normalized)
            result.append(normalized)
    return result


def list_to_bullets(items: Iterable[str], fallback: str = "-") -> str:
    values = [str(item).strip() for item in items if str(item).strip()]
    if not values:
        return fallback
    return "\n".join(f"- {item}" for item in values)


def git_dirty_paths() -> list[str]:
    result = run_cmd(["git", "status", "--porcelain"], check=False)
    paths: list[str] = []
    for line in result.stdout.splitlines():
        if not line:
            continue
        path = line[3:]
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        paths.append(path)
    return paths


def is_managed_git_path(relpath: str) -> bool:
    rel = relpath.replace("\\", "/")
    for managed in MANAGED_PATHS:
        prefix = managed.relative_to(VAULT_ROOT).as_posix()
        if rel == prefix or rel.startswith(prefix + "/"):
            return True
    return False


def can_sync_git() -> bool:
    dirty = git_dirty_paths()
    unmanaged = [path for path in dirty if not is_managed_git_path(path)]
    if unmanaged:
        logging.warning(
            "Skipping git pull/push because repository is dirty outside capture scope: %s",
            ", ".join(unmanaged[:8]),
        )
        return False
    return True


def git_pull_if_safe() -> bool:
    if not can_sync_git():
        return False
    try:
        run_cmd(["git", "pull", "--rebase", GIT_REMOTE, GIT_BRANCH])
        return True
    except subprocess.CalledProcessError as exc:
        logging.warning("git pull failed: %s", exc.stderr.strip() or exc.stdout.strip())
        return False


def git_commit_paths(paths: list[Path], message: str) -> bool:
    if not paths:
        return False
    relpaths = sorted({path.relative_to(VAULT_ROOT).as_posix() for path in paths})
    run_cmd(["git", "add", "--", *relpaths])
    diff = run_cmd(["git", "diff", "--cached", "--name-only"], check=False)
    if not diff.stdout.strip():
        return False
    run_cmd(["git", "commit", "-m", message])
    if can_sync_git():
        try:
            run_cmd(["git", "push", GIT_REMOTE, GIT_BRANCH])
        except subprocess.CalledProcessError as exc:
            logging.warning("git push failed: %s", exc.stderr.strip() or exc.stdout.strip())
    return True


def run_codex_json(prompt: str, schema_path: Path) -> dict[str, Any]:
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as handle:
        output_path = Path(handle.name)
    cmd = [
        CODEX_BIN,
        "exec",
        "--model",
        CODEX_MODEL,
        "--sandbox",
        "read-only",
        "--ephemeral",
        "--color",
        "never",
        "--cd",
        str(VAULT_ROOT),
        "--skip-git-repo-check",
        "--output-schema",
        str(schema_path),
        "--output-last-message",
        str(output_path),
        prompt,
    ]
    try:
        result = run_cmd(cmd, check=True)
        logging.debug("Codex output: %s", result.stdout.strip())
        payload = output_path.read_text(encoding="utf-8").strip()
        payload = payload.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        return json.loads(payload)
    finally:
        output_path.unlink(missing_ok=True)


def run_ollama_json(prompt: str, schema_path: Path) -> dict[str, Any]:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    response = requests.post(
        OLLAMA_ENDPOINT,
        json={
            "model": OLLAMA_MODEL,
            "stream": False,
            "format": schema,
            "options": {
                "temperature": 0.2
            },
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        },
        timeout=300,
    )
    response.raise_for_status()
    payload = response.json().get("message", {}).get("content", "").strip()
    payload = payload.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(payload)


def generate_structured_json(prompt: str, schema_path: Path) -> dict[str, Any]:
    try:
        return run_codex_json(prompt, schema_path)
    except Exception as exc:  # pragma: no cover - local model/runtime dependent
        if not USE_OLLAMA_FALLBACK:
            raise
        logging.warning("Codex direct failed; falling back to optional Ollama JSON mode: %s", exc)
        return run_ollama_json(prompt, schema_path)


def mark_failed(note: Note, reason: str) -> None:
    note.frontmatter["capture_stage"] = "failed"
    note.frontmatter["processed"] = False
    note.body = upsert_section(note.body, "Filing Actions", list_to_bullets([
        f"Worker failed: {reason}",
        "Исправить причину и вернуть note в capture_stage: raw или enriched.",
    ]))
    write_note(note)


def maybe_transcribe_voice(note: Note) -> tuple[bool, str]:
    if note.frontmatter.get("capture_type") != "voice":
        return True, ""

    existing = extract_section(note.body, "Transcript")
    if existing and existing != "-":
        return True, existing

    attachment = str(note.frontmatter.get("attachment_path", "")).strip()
    if not attachment:
        return False, "Voice note has no attachment_path."

    attachment_path = VAULT_ROOT / attachment
    if not attachment_path.exists():
        return False, f"Voice attachment is missing: {attachment}"

    try:
        result = run_cmd(
            [os.getenv("PYTHON_BIN", "python3"), str(SCRIPT_DIR / "stt_runner.py"), str(attachment_path)]
        )
    except subprocess.CalledProcessError as exc:
        return False, exc.stderr.strip() or exc.stdout.strip() or "Voice transcription failed."

    transcript = result.stdout.strip()
    if not transcript:
        return False, "Voice transcription returned an empty transcript."

    note.body = upsert_section(note.body, "Transcript", transcript)
    return True, transcript


def build_enrich_prompt(note: Note) -> str:
    candidate_links = suggest_candidate_links(note)
    raw_payload = extract_section(note.body, "Raw Payload") or "-"
    transcript = extract_section(note.body, "Transcript") or "-"
    return f"""
Ты работаешь внутри Obsidian vault технического продакт-менеджера.
Ниже уже дано содержимое capture-note. Не нужно читать файлы с диска и не нужно вызывать инструменты.

Твоя задача:
1. Выделить суть capture-заметки.
2. Подобрать теги для этого vault.
3. Выбрать один `domain_candidate` строго из допустимых значений.
4. Решить, можно ли безопасно auto-file, или нужен review.
5. Выбрать `suggested_links` только из списка candidate_links.

Правила:
- Не выдумывай источники и ссылки.
- Не создавай новые файлы.
- Работай кратко, но профессионально.
- `suggested_links` должны быть подмножеством candidate_links.
- Если заметка бытовая и не годится в домен без ручной проверки, ставь `filing_recommendation = needs_review`.

capture_note_path: {note.relpath}
capture_type: {note.frontmatter.get("capture_type", "text")}
source_url: {note.frontmatter.get("source_url", "")}

raw_payload:
{raw_payload}

transcript:
{transcript}

candidate_links:
{json.dumps(candidate_links, ensure_ascii=False)}
""".strip()


def build_file_prompt(note: Note) -> str:
    drafts_description = "\n".join(
        f"- {domain}: {path.relative_to(VAULT_ROOT).as_posix()}"
        for domain, path in DOMAIN_DRAFTS.items()
    )
    summary = extract_section(note.body, "Structured Summary") or "-"
    suggested_links = extract_section(note.body, "Suggested Links") or "-"
    return f"""
Ты работаешь внутри Obsidian vault технического продакт-менеджера.
Ниже уже дано содержимое enriched capture-note. Не нужно читать файлы с диска и не нужно вызывать инструменты.

Безопасные draft-папки:
{drafts_description}

Твоя задача:
1. Оценить, можно ли auto-file эту заметку.
2. Если да — подготовить draft-содержимое: summary, extracted_facts, applied_interpretation, related_links, recall_prompts, backlog_ideas.
3. Если нет — вернуть `action = needs_review` и кратко объяснить причину в `review_reason`.

Правила:
- Не изменяй существующие canonical notes.
- Не выдумывай ссылки и факты.
- Не создавай новые файлы сам, только верни структурированный JSON.
- related_links должны опираться на suggested_links или на уже присутствующие в note wikilinks.
- Если заметка многодоменная, бытовая, неструктурная или слишком неясная — используй `needs_review`.

capture_note_path: {note.relpath}
domain_candidate: {note.frontmatter.get("domain_candidate", "")}
filing_recommendation: {note.frontmatter.get("filing_recommendation", "")}

structured_summary:
{summary}

suggested_links:
{suggested_links}
""".strip()


def enrich_note(note: Note) -> tuple[bool, list[Path]]:
    if note.frontmatter.get("capture_stage") != "raw" or note.frontmatter.get("processed") is True:
        return False, []

    if note.frontmatter.get("capture_type") == "voice":
        ok, response = maybe_transcribe_voice(note)
        if not ok:
            logging.warning("Voice note %s remains raw: %s", note.relpath, response)
            return False, []

    payload = generate_structured_json(build_enrich_prompt(note), ENRICH_SCHEMA)

    note.frontmatter["title"] = payload["title"]
    note.frontmatter["domain_candidate"] = payload["domain_candidate"]
    note.frontmatter["filing_recommendation"] = payload["filing_recommendation"]
    note.frontmatter["capture_stage"] = "enriched"
    note.frontmatter["source_author"] = "Telegram"
    note.frontmatter["status"] = "inbox"
    note.frontmatter["processed"] = False
    note.frontmatter["tags"] = merge_tags(note.frontmatter.get("tags", []), payload["tags"])

    note.body = upsert_section(note.body, "Structured Summary", payload["summary"])
    note.body = upsert_section(note.body, "Suggested Links", list_to_bullets(payload["suggested_links"]))
    filing_items = payload["backlog_ideas"] or ["Проверить note и решить, нужен ли filing вручную."]
    note.body = upsert_section(note.body, "Filing Actions", list_to_bullets(filing_items))

    interpretation = payload["applied_interpretation"] or "-"
    note.body = upsert_section(note.body, "Source", list_to_bullets([
        f"capture_source: {note.frontmatter.get('capture_source', 'telegram')}",
        f"capture_type: {note.frontmatter.get('capture_type', 'text')}",
    ]))
    note.body = upsert_section(note.body, "Raw Payload", extract_section(note.body, "Raw Payload") or "-")
    note.body = upsert_section(note.body, "Structured Summary", f"{payload['summary']}\n\n### Applied Interpretation for TPM\n{interpretation}")

    write_note(note)
    logging.info("Enriched %s", note.relpath)
    return True, [note.path]


def build_draft_frontmatter(note: Note, payload: dict[str, Any], domain: str, rel_source: str) -> dict[str, Any]:
    tags = merge_tags(["capture", "draft"], note.frontmatter.get("tags", []))
    return {
        "title": payload["title"],
        "kind": "capture-draft",
        "domain": domain,
        "status": "draft",
        "source_origin": "telegram-capture",
        "source_note": f"[[{rel_source}]]",
        "related": payload["related_links"],
        "tags": tags,
    }


def build_draft_body(note: Note, payload: dict[str, Any]) -> str:
    sections = [
        f"# {payload['title']}",
        "",
        "> [!summary]",
        f"> {payload['summary']}",
        "",
        "## Extracted Facts",
        list_to_bullets(payload["extracted_facts"]),
        "",
        "## Applied Interpretation for TPM",
        payload["applied_interpretation"] or "-",
        "",
        "## Recall Prompts",
        list_to_bullets(payload["recall_prompts"]),
        "",
        "## Backlog Ideas",
        list_to_bullets(payload["backlog_ideas"]),
        "",
        "## Source",
        f"- [[{note.relpath}]]",
        "",
        "## Related",
        list_to_bullets(payload["related_links"]),
    ]
    return "\n".join(sections).rstrip() + "\n"


def file_note(note: Note) -> tuple[bool, list[Path]]:
    if note.frontmatter.get("capture_stage") != "enriched" or note.frontmatter.get("processed") is True:
        return False, []

    if note.frontmatter.get("filing_recommendation") == "needs_review":
        note.frontmatter["review_required"] = True
        write_note(note)
        logging.info("Marked %s for review", note.relpath)
        return True, [note.path]

    payload = generate_structured_json(build_file_prompt(note), FILE_SCHEMA)
    if payload["action"] != "auto_file":
        note.frontmatter["review_required"] = True
        write_note(note)
        logging.info("Codex requested review for %s: %s", note.relpath, payload["review_reason"])
        return True, [note.path]

    domain = str(note.frontmatter.get("domain_candidate", "")).strip()
    target_dir = DOMAIN_DRAFTS.get(domain)
    if target_dir is None:
        note.frontmatter["review_required"] = True
        note.frontmatter["capture_stage"] = "enriched"
        write_note(note)
        logging.warning("No draft directory mapped for %s", domain)
        return True, [note.path]

    timestamp = datetime.now().strftime("%Y-%m-%d %H%M%S")
    filename = f"{timestamp} - capture draft - {slugify(payload['title'])}.md"
    draft_path = target_dir / filename
    draft_note = Note(
        path=draft_path,
        frontmatter=build_draft_frontmatter(note, payload, domain, note.relpath),
        body=build_draft_body(note, payload),
    )
    write_note(draft_note)

    note.frontmatter["processed"] = True
    note.frontmatter["capture_stage"] = "filed"
    note.frontmatter["filed_note"] = f"[[{draft_path.relative_to(VAULT_ROOT).as_posix()}]]"
    note.frontmatter["review_required"] = False
    note.body = upsert_section(note.body, "Filing Actions", list_to_bullets([
        f"Создан draft: [[{draft_path.relative_to(VAULT_ROOT).as_posix()}]]",
    ]))
    write_note(note)
    logging.info("Filed %s into %s", note.relpath, draft_path.relative_to(VAULT_ROOT).as_posix())
    return True, [note.path, draft_note.path]


def resolve_target_note(note_arg: str) -> Path:
    candidate = Path(note_arg).expanduser()
    tried: list[Path] = []

    if candidate.is_absolute():
        candidate = candidate.resolve()
        tried.append(candidate)
        if candidate.exists():
            return candidate
    else:
        for base in (VAULT_ROOT, INBOX_ROOT):
            resolved = (base / candidate).resolve()
            tried.append(resolved)
            if resolved.exists():
                return resolved

    attempted = ", ".join(str(path) for path in tried)
    raise FileNotFoundError(f"Capture note not found. Tried: {attempted}")


def process_notes(mode: str, target_note: Path | None = None) -> tuple[list[Path], list[Path]]:
    enriched_paths: list[Path] = []
    filed_paths: list[Path] = []
    paths = [target_note] if target_note is not None else list_capture_notes()
    for path in paths:
        if path is None:
            continue
        note = load_note(path)
        if note.frontmatter.get("capture_source") != "telegram":
            logging.info("Skipping %s because capture_source is not telegram.", note.relpath)
            continue

        try:
            if mode in {"all", "enrich"}:
                changed, paths = enrich_note(note)
                if changed:
                    enriched_paths.extend(paths)
        except Exception as exc:  # pragma: no cover - depends on local codex runtime
            logging.exception("Failed to enrich %s", note.relpath)
            note = load_note(path)
            mark_failed(note, str(exc))
            enriched_paths.append(path)
            continue

        try:
            if mode in {"all", "file"}:
                note = load_note(path)
                changed, paths = file_note(note)
                if changed:
                    filed_paths.extend(paths)
        except Exception as exc:  # pragma: no cover - depends on local codex runtime
            logging.exception("Failed to file %s", note.relpath)
            note = load_note(path)
            mark_failed(note, str(exc))
            filed_paths.append(path)
    return enriched_paths, filed_paths


def main() -> int:
    configure_logging()
    parser = argparse.ArgumentParser(description="Local Codex worker for Telegram capture notes.")
    parser.add_argument("--mode", choices=["all", "enrich", "file"], default="all")
    parser.add_argument("--skip-git", action="store_true")
    parser.add_argument("--note", help="Absolute or vault-relative path to a single capture note.")
    args = parser.parse_args()

    git_ready = False
    if not args.skip_git:
        git_ready = git_pull_if_safe()

    target_note = resolve_target_note(args.note) if args.note else None
    enriched_paths, filed_paths = process_notes(args.mode, target_note=target_note)

    if args.skip_git:
        return 0

    if enriched_paths:
        git_commit_paths(enriched_paths, f"capture(enrich): {len(enriched_paths)} file(s)")
    if filed_paths:
        git_commit_paths(filed_paths, f"capture(file): {len(filed_paths)} file(s)")

    if not git_ready and not (enriched_paths or filed_paths):
        logging.info("Worker finished without git sync; no new capture files were processed.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
