#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import signal
import socket
import subprocess
import sys
import tempfile
import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer


SCRIPT_DIR = Path(__file__).resolve().parent
VAULT_ROOT = Path(os.getenv("OBSIDIAN_VAULT", str(SCRIPT_DIR.parents[1]))).resolve()
QUEUE_ROOT = Path(os.getenv("AUTOMATION_QUEUE_ROOT", str(VAULT_ROOT / "automation"))).resolve()
CODEX_BIN = os.getenv("CODEX_BIN", "/Applications/Codex.app/Contents/Resources/codex")
CODEX_MODEL = os.getenv("CODEX_MODEL", "gpt-5.4")
CODEX_SANDBOX = os.getenv("AUTOMATION_CODEX_SANDBOX", "workspace-write")
CODEX_WORKDIR_OVERRIDE = os.getenv("AUTOMATION_CODEX_WORKDIR", "").strip()
CODEX_TIMEOUT_SECONDS = int(os.getenv("AUTOMATION_CODEX_TIMEOUT_SECONDS", "1800"))
RECONCILE_INTERVAL_SECONDS = int(os.getenv("AUTOMATION_RECONCILE_INTERVAL_SECONDS", "30"))
LOG_LEVEL = os.getenv("AUTOMATION_LOG_LEVEL", "INFO").upper()
HOSTNAME = socket.gethostname()

INBOX_DIR = QUEUE_ROOT / "inbox"
PROCESSING_DIR = QUEUE_ROOT / "processing"
DONE_DIR = QUEUE_ROOT / "done"
FAILED_DIR = QUEUE_ROOT / "failed"
RESULTS_DIR = QUEUE_ROOT / "results"
STATE_DIR = QUEUE_ROOT / "state"
LOCKS_DIR = QUEUE_ROOT / "locks"
LOGS_DIR = QUEUE_ROOT / "logs"
PERSONAL_AUTOPILOT_BIN = SCRIPT_DIR / "personal_autopilot.py"
TELEGRAM_CONTROL_PLANE_BIN = SCRIPT_DIR / "telegram_control_plane.py"
LECTURE_MATERIAL_NORMALIZER_BIN = SCRIPT_DIR / "lecture_material_normalizer.py"
LECTURE_SYNC_LOCAL_NORMALIZER = os.getenv("LECTURE_SYNC_LOCAL_NORMALIZER", "1").strip().lower() not in {"0", "false", "no"}

PRODUCT_ANALYTICS_CAPTURE = "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/09 Capture Drafts"
DISCIPLINE_TOPIC_ROUTES: dict[str, dict[str, str]] = {
    "Продуктовая аналитика": {
        "discipline": "Продуктовая аналитика",
        "domain": "Продуктовая аналитика и бизнес-анализ",
        "capture_folder": PRODUCT_ANALYTICS_CAPTURE,
    },
    "МУЦП и Avito": {
        "discipline": "Модели управления цифровым продуктом",
        "domain": "Продуктовая аналитика и бизнес-анализ",
        "capture_folder": PRODUCT_ANALYTICS_CAPTURE,
    },
    "Цифровые бизнес-модели": {
        "discipline": "Цифровые бизнес-модели",
        "domain": "Продуктовая аналитика и бизнес-анализ",
        "capture_folder": PRODUCT_ANALYTICS_CAPTURE,
    },
    "Лидерство": {
        "discipline": "Лидерство в корпоративной среде",
        "domain": "Продуктовая аналитика и бизнес-анализ",
        "capture_folder": PRODUCT_ANALYTICS_CAPTURE,
    },
    "Техноброкер": {
        "discipline": "Техноброкер",
        "domain": "Продуктовая аналитика и бизнес-анализ",
        "capture_folder": PRODUCT_ANALYTICS_CAPTURE,
    },
    "Задания и дедлайны": {
        "discipline": "Задания и дедлайны",
        "domain": "cross-domain",
        "capture_folder": "Технический продакт-менеджмент/90 Сервисные материалы/13 Личный автопилот - Actions/Inbox",
    },
}
DISCIPLINE_THREAD_NAMES = {
    "17": "Продуктовая аналитика",
    "18": "МУЦП и Avito",
    "20": "Цифровые бизнес-модели",
    "22": "Лидерство",
    "26": "Техноброкер",
    "27": "Задания и дедлайны",
}

TASK_FILE_RE = re.compile(r"^task-(?P<task_id>.+)\.json$")
DEFAULT_CODEX_WORKDIR = Path.home() / ".codex" / "workspace_aliases" / "obsidian_vault"
CODEX_WORKDIR = VAULT_ROOT


class TaskValidationError(RuntimeError):
    pass


@dataclass
class TaskEnvelope:
    task_id: str
    safe_task_id: str
    created_at: str
    source: str
    task_type: str
    payload: dict[str, Any]
    prompt: str
    path: Path
    raw: dict[str, Any]


@dataclass
class CodexRunResult:
    command: list[str]
    exit_code: int
    final_message: str
    stdout: str
    stderr: str
    started_at: str
    finished_at: str


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def configure_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL, logging.INFO),
        format="%(asctime)s %(levelname)s %(message)s",
    )


def ensure_directories() -> None:
    for path in (
        QUEUE_ROOT,
        INBOX_DIR,
        PROCESSING_DIR,
        DONE_DIR,
        FAILED_DIR,
        RESULTS_DIR,
        STATE_DIR,
        LOCKS_DIR,
        LOGS_DIR,
    ):
        path.mkdir(parents=True, exist_ok=True)


def resolve_codex_workdir() -> Path:
    if CODEX_WORKDIR_OVERRIDE:
        candidate = Path(CODEX_WORKDIR_OVERRIDE).expanduser()
        if candidate.exists():
            return candidate.resolve()
        logging.warning(
            "AUTOMATION_CODEX_WORKDIR does not exist: %s. Falling back to auto-generated alias.",
            candidate,
        )

    alias = DEFAULT_CODEX_WORKDIR
    alias.parent.mkdir(parents=True, exist_ok=True)

    if alias.is_symlink():
        try:
            if alias.resolve() == VAULT_ROOT:
                return alias
        except FileNotFoundError:
            pass
        alias.unlink(missing_ok=True)
    elif alias.exists():
        logging.warning(
            "Codex alias path is occupied by a regular file or directory: %s. Using original vault path.",
            alias,
        )
        return VAULT_ROOT

    alias.symlink_to(VAULT_ROOT, target_is_directory=True)
    return alias


def safe_task_id(task_id: str) -> str:
    normalized = re.sub(r"[^A-Za-z0-9._-]+", "_", task_id).strip("._-")
    return normalized or "task"


def slugify(value: str, limit: int = 80) -> str:
    normalized = re.sub(r"[^\w\s-]+", " ", value.lower(), flags=re.UNICODE)
    normalized = re.sub(r"\s+", "-", normalized).strip("-_")
    return normalized[:limit].strip("-_") or "telegram-capture"


def yaml_quote(value: str) -> str:
    return json.dumps(str(value), ensure_ascii=False)


def task_filename(task: TaskEnvelope | str) -> str:
    value = task.safe_task_id if isinstance(task, TaskEnvelope) else safe_task_id(task)
    return f"task-{value}.json"


def task_lock_filename(task: TaskEnvelope | str) -> str:
    value = task.safe_task_id if isinstance(task, TaskEnvelope) else safe_task_id(task)
    return f"task-{value}.lock"


def state_path(task: TaskEnvelope | str) -> Path:
    return STATE_DIR / task_filename(task)


def result_path(task: TaskEnvelope | str) -> Path:
    return RESULTS_DIR / task_filename(task)


def lock_path(task: TaskEnvelope | str) -> Path:
    return LOCKS_DIR / task_lock_filename(task)


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temp_path = Path(handle.name)
    temp_path.replace(path)


def write_text_atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        handle.write(content)
        temp_path = Path(handle.name)
    temp_path.replace(path)


def process_exists(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def read_lock_metadata(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        return read_json(path)
    except Exception:
        logging.warning("Malformed lock file detected: %s", path)
        return {}


def break_stale_lock(path: Path) -> bool:
    metadata = read_lock_metadata(path)
    if metadata is None:
        return False

    pid = metadata.get("pid")
    host = metadata.get("host")
    if host and host != HOSTNAME:
        return False
    if isinstance(pid, int) and process_exists(pid):
        return False

    path.unlink(missing_ok=True)
    logging.warning("Removed stale lock: %s", path.name)
    return True


def acquire_lock(task: TaskEnvelope) -> bool:
    target = lock_path(task)
    for _ in range(2):
        try:
            fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            if not break_stale_lock(target):
                return False
            continue
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(
                {
                    "task_id": task.task_id,
                    "safe_task_id": task.safe_task_id,
                    "pid": os.getpid(),
                    "host": HOSTNAME,
                    "acquired_at": utc_now(),
                },
                handle,
                ensure_ascii=False,
                indent=2,
            )
            handle.write("\n")
        return True
    return False


def release_lock(task: TaskEnvelope) -> None:
    lock_path(task).unlink(missing_ok=True)


def load_state(task: TaskEnvelope | str) -> dict[str, Any] | None:
    path = state_path(task)
    if not path.exists():
        return None
    try:
        return read_json(path)
    except Exception as exc:
        logging.warning("Failed to read state %s: %s", path.name, exc)
        return None


def write_state(task: TaskEnvelope | str, status: str, **extra: Any) -> None:
    existing = load_state(task) or {}
    payload = {
        **existing,
        "task_id": task.task_id if isinstance(task, TaskEnvelope) else str(task),
        "status": status,
        **extra,
    }
    write_json_atomic(state_path(task), payload)


def load_task(path: Path) -> TaskEnvelope:
    if path.suffix != ".json":
        raise TaskValidationError("Only .json files are valid tasks.")

    try:
        payload = read_json(path)
    except json.JSONDecodeError as exc:
        raise TaskValidationError(f"Invalid JSON: {exc}") from exc

    if not isinstance(payload, dict):
        raise TaskValidationError("Task payload must be a JSON object.")

    task_id = str(payload.get("task_id", "")).strip()
    created_at = str(payload.get("created_at", "")).strip()
    source = str(payload.get("source", "")).strip()
    task_type = str(payload.get("type", "")).strip()
    task_payload = payload.get("payload")

    if not task_id:
        raise TaskValidationError("task_id is required.")
    if not created_at:
        raise TaskValidationError("created_at is required.")
    if not source:
        raise TaskValidationError("source is required.")
    if task_type != "codex_job":
        raise TaskValidationError(f"Unsupported task type: {task_type!r}")
    if not isinstance(task_payload, dict):
        raise TaskValidationError("payload must be an object.")

    prompt = str(task_payload.get("prompt", "")).strip()
    if not prompt:
        raise TaskValidationError("payload.prompt is required.")

    return TaskEnvelope(
        task_id=task_id,
        safe_task_id=safe_task_id(task_id),
        created_at=created_at,
        source=source,
        task_type=task_type,
        payload=task_payload,
        prompt=prompt,
        path=path,
        raw=payload,
    )


def archive_duplicate(path: Path, task: TaskEnvelope, final_status: str) -> None:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    target_dir = DONE_DIR if final_status == "done" else FAILED_DIR
    target = target_dir / f"task-{task.safe_task_id}.duplicate-{timestamp}.json"
    path.replace(target)
    logging.info("Archived duplicate task %s -> %s", path.name, target.name)


def archive_invalid_task(path: Path, reason: str) -> None:
    stem = safe_task_id(path.stem)
    target = FAILED_DIR / f"task-{stem}.json"
    if target.exists():
        target = FAILED_DIR / f"task-{stem}.{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
    path.replace(target)
    write_json_atomic(
        STATE_DIR / f"task-{stem}.json",
        {
            "task_id": stem,
            "status": "failed",
            "started_at": utc_now(),
            "finished_at": utc_now(),
            "error": reason,
            "task_file": target.relative_to(QUEUE_ROOT).as_posix(),
        },
    )
    logging.error("Moved invalid task %s to failed: %s", path.name, reason)


def extract_autopilot_command(prompt: str) -> str | None:
    command_re = re.compile(r"^/(start|done|block|snooze|drop)\s+ap-[A-Za-z0-9]+\s*$")
    lines = [line.strip() for line in prompt.splitlines() if line.strip()]
    for idx, line in enumerate(lines):
        if line == "raw_text:" and idx + 1 < len(lines):
            candidate = lines[idx + 1]
            if command_re.match(candidate):
                return candidate
        if command_re.match(line):
            return line
    return None


def extract_autopilot_callback(prompt: str) -> str | None:
    callback_re = re.compile(r"^(?:/callback\s+)?(ap:(?:start|done|block|snooze|drop|open):ap-[A-Za-z0-9]+|rv:(?:settings|start:[A-Za-z0-9_-]+:(?:5|10|20)|ans:rv-[A-Za-z0-9]+:\d+:[АБВГ]|show:rv-[A-Za-z0-9]+:\d+|miss:rv-[A-Za-z0-9]+:\d+|later:rv-[A-Za-z0-9]+:\d+))$")
    lines = [line.strip() for line in prompt.splitlines() if line.strip()]
    for idx, line in enumerate(lines):
        if line == "raw_text:" and idx + 1 < len(lines):
            candidate = lines[idx + 1]
            match = callback_re.match(candidate)
            if match:
                return match.group(1)
        match = callback_re.match(line)
        if match:
            return match.group(1)
    return None


def extract_telegram_control_command(prompt: str) -> str | None:
    command_re = re.compile(r"^/(scopes|digest\s+[A-Za-z0-9._-]+|search\s+[A-Za-z0-9._-]+\s+.+|capture\s+[A-Za-z0-9._-]+\s+\S+)\s*$", re.I)
    lines = [line.strip() for line in prompt.splitlines() if line.strip()]
    for idx, line in enumerate(lines):
        if line == "raw_text:" and idx + 1 < len(lines):
            candidate = lines[idx + 1]
            if command_re.match(candidate):
                return candidate
        if command_re.match(line):
            return line
    return None


def extract_telegram_meta(task: TaskEnvelope) -> dict[str, str]:
    payload_meta = task.payload.get("telegram_meta") if isinstance(task.payload, dict) else {}
    result = {
        "chat_id": "",
        "chat_type": "",
        "message_id": "",
        "message_thread_id": "",
        "reply_to_message_id": "",
        "callback_query_id": "",
        "topic_name": "",
        "discipline": "",
        "domain": "",
        "capture_mode": "",
    }
    if isinstance(payload_meta, dict):
        for key in result:
            result[key] = str(payload_meta.get(key, "") or "")
        if any(result.values()):
            return result
    for line in task.prompt.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if key == "telegram_chat_id":
            result["chat_id"] = value
        elif key == "telegram_chat_type":
            result["chat_type"] = value
        elif key == "telegram_message_id":
            result["message_id"] = value
        elif key == "telegram_message_thread_id":
            result["message_thread_id"] = value
        elif key == "telegram_reply_to_message_id":
            result["reply_to_message_id"] = value
        elif key == "telegram_callback_query_id":
            result["callback_query_id"] = value
        elif key == "telegram_topic_name":
            result["topic_name"] = value
        elif key == "telegram_discipline":
            result["discipline"] = value
        elif key == "telegram_domain":
            result["domain"] = value
        elif key == "telegram_capture_mode":
            result["capture_mode"] = value
    return result


def extract_raw_text(prompt: str) -> str:
    lines = prompt.splitlines()
    for idx, line in enumerate(lines):
        if line.strip() == "raw_text:" and idx + 1 < len(lines):
            return "\n".join(lines[idx + 1 :]).strip()
    return ""


def telegram_topic_route(meta: dict[str, str]) -> dict[str, str] | None:
    topic_name = meta.get("topic_name", "").strip()
    if topic_name in DISCIPLINE_TOPIC_ROUTES:
        return {"topic_name": topic_name, **DISCIPLINE_TOPIC_ROUTES[topic_name]}
    thread_name = DISCIPLINE_THREAD_NAMES.get(str(meta.get("message_thread_id", "")).strip())
    if thread_name:
        return {"topic_name": thread_name, **DISCIPLINE_TOPIC_ROUTES[thread_name]}
    return None


def is_telegram_discipline_capture(task: TaskEnvelope) -> bool:
    if task.source != "n8n":
        return False
    meta = extract_telegram_meta(task)
    if meta.get("capture_mode") != "discipline_capture":
        return False
    raw_text = extract_raw_text(task.prompt)
    if not raw_text or raw_text.startswith("/"):
        return False
    return telegram_topic_route(meta) is not None


def telegram_message_link(meta: dict[str, str]) -> str:
    chat_id = meta.get("chat_id", "").strip()
    message_id = meta.get("message_id", "").strip()
    if chat_id.startswith("-100") and message_id:
        return f"https://t.me/c/{chat_id[4:]}/{message_id}"
    return ""


def run_telegram_discipline_capture(task: TaskEnvelope) -> CodexRunResult:
    started_at = utc_now()
    meta = extract_telegram_meta(task)
    route = telegram_topic_route(meta)
    raw_text = extract_raw_text(task.prompt)
    if route is None:
        raise RuntimeError("No discipline route for Telegram message.")
    now = datetime.now()
    capture_root = VAULT_ROOT / route["capture_folder"] / now.strftime("%Y") / now.strftime("%m")
    slug = slugify(raw_text, 56)
    filename = f"{now.strftime('%Y-%m-%d')} - telegram - {slug} - {task.safe_task_id[:12]}.md"
    note_path = capture_root / filename
    source_url = telegram_message_link(meta)
    frontmatter = [
        "---",
        f"title: {yaml_quote('Telegram - ' + route['discipline'] + ' - raw capture')}",
        'kind: "capture"',
        'status: "raw"',
        "processed: false",
        'capture_source: "telegram"',
        'capture_stage: "raw"',
        'platform: "telegram"',
        f"course: {yaml_quote(route['discipline'])}",
        f"domain_candidate: {yaml_quote(route['domain'])}",
        f"telegram_chat_id: {yaml_quote(meta.get('chat_id', ''))}",
        f"telegram_message_thread_id: {yaml_quote(meta.get('message_thread_id', ''))}",
        f"telegram_topic_name: {yaml_quote(route['topic_name'])}",
        f"telegram_message_id: {yaml_quote(meta.get('message_id', ''))}",
        f"source_url: {yaml_quote(source_url)}",
        "tags:",
        '  - "telegram"',
        '  - "capture"',
        '  - "discipline-capture"',
        "---",
        "",
    ]
    body = [
        f"# Telegram capture — {route['discipline']}",
        "",
        "# Контекст",
        f"- тема Telegram: `{route['topic_name']}`",
        f"- дисциплина: {route['discipline']}",
        f"- домен: {route['domain']}",
        f"- source: {source_url or '-'}",
        "",
        "# Быстрые сигналы",
        "- [ ] разобрать и привязать к теме дисциплины",
        "- [ ] выделить термины / вопросы / задания, если они есть",
        "",
        "# Raw Text",
        raw_text or "-",
        "",
    ]
    write_text_atomic(note_path, "\n".join(frontmatter + body))
    relative = note_path.relative_to(VAULT_ROOT).as_posix()
    reply_text = "\n".join(
        [
            "Сохранено в Obsidian.",
            f"Тема: {route['topic_name']}",
            f"Дисциплина: {route['discipline']}",
            f"Файл: {relative}",
        ]
    )
    payload = {
        "status": "ok",
        "reply_text": reply_text,
        "note_path": str(note_path),
        "topic_name": route["topic_name"],
        "discipline": route["discipline"],
    }
    return CodexRunResult(
        command=["local-telegram-discipline-capture"],
        exit_code=0,
        final_message=json.dumps(payload, ensure_ascii=False, indent=2),
        stdout=json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        stderr="",
        started_at=started_at,
        finished_at=utc_now(),
    )


def allowed_command_chat_id() -> str:
    return (
        os.getenv("AUTOPILOT_TELEGRAM_FORUM_CHAT_ID", "").strip()
        or os.getenv("AUTOPILOT_TELEGRAM_CHAT_ID", "").strip()
        or os.getenv("TELEGRAM_ALLOWED_USER_ID", "").strip()
    )


def command_from_allowed_chat(task: TaskEnvelope) -> bool:
    allowed_chat = allowed_command_chat_id()
    if not allowed_chat:
        return True
    meta = extract_telegram_meta(task)
    return meta.get("chat_id", "") == allowed_chat


def run_autopilot_command(task: TaskEnvelope, command_text: str) -> CodexRunResult:
    started_at = utc_now()
    cmd = [
        sys.executable,
        str(PERSONAL_AUTOPILOT_BIN),
        "handle-command",
        command_text,
    ]
    result = subprocess.run(
        cmd,
        cwd=CODEX_WORKDIR,
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    final_message = result.stdout.strip()
    return CodexRunResult(
        command=cmd,
        exit_code=result.returncode,
        final_message=final_message,
        stdout=result.stdout,
        stderr=result.stderr,
        started_at=started_at,
        finished_at=utc_now(),
    )


def run_autopilot_callback(task: TaskEnvelope, callback_data: str) -> CodexRunResult:
    started_at = utc_now()
    cmd = [
        sys.executable,
        str(PERSONAL_AUTOPILOT_BIN),
        "handle-callback",
        callback_data,
    ]
    result = subprocess.run(
        cmd,
        cwd=CODEX_WORKDIR,
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    final_message = result.stdout.strip()
    return CodexRunResult(
        command=cmd,
        exit_code=result.returncode,
        final_message=final_message,
        stdout=result.stdout,
        stderr=result.stderr,
        started_at=started_at,
        finished_at=utc_now(),
    )


def run_telegram_control_command(task: TaskEnvelope, command_text: str) -> CodexRunResult:
    started_at = utc_now()
    cmd = [
        sys.executable,
        str(TELEGRAM_CONTROL_PLANE_BIN),
        "handle-command",
        command_text,
    ]
    result = subprocess.run(
        cmd,
        cwd=CODEX_WORKDIR,
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    final_message = result.stdout.strip()
    return CodexRunResult(
        command=cmd,
        exit_code=result.returncode,
        final_message=final_message,
        stdout=result.stdout,
        stderr=result.stderr,
        started_at=started_at,
        finished_at=utc_now(),
    )


def is_lecture_sync_task(task: TaskEnvelope) -> bool:
    return (
        LECTURE_SYNC_LOCAL_NORMALIZER
        and task.source == "lecture-sync"
        and bool(task.payload.get("raw_note_path"))
        and LECTURE_MATERIAL_NORMALIZER_BIN.exists()
    )


def run_lecture_material_normalizer(task: TaskEnvelope) -> CodexRunResult:
    started_at = utc_now()
    cmd = [
        sys.executable,
        str(LECTURE_MATERIAL_NORMALIZER_BIN),
        "--task-file",
        str(task.path),
    ]
    result = subprocess.run(
        cmd,
        cwd=CODEX_WORKDIR,
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    final_message = result.stdout.strip()
    return CodexRunResult(
        command=cmd,
        exit_code=result.returncode,
        final_message=final_message,
        stdout=result.stdout,
        stderr=result.stderr,
        started_at=started_at,
        finished_at=utc_now(),
    )


def reply_text_from_result(result: CodexRunResult) -> str:
    try:
        payload = json.loads(result.final_message or "{}")
    except json.JSONDecodeError:
        payload = {}
    if isinstance(payload, dict):
        if payload.get("reply_text"):
            return str(payload["reply_text"])
        if payload.get("task_id") and payload.get("status"):
            return f"{payload['task_id']} -> {payload['status']}"
        if payload.get("error") and payload.get("message"):
            return f"{payload['error']}: {payload['message']}"
    if result.exit_code == 0 and result.final_message:
        return result.final_message[:1200]
    if result.stderr.strip():
        return f"command failed: {result.stderr.strip()[:800]}"
    return "command finished"


def reply_via_telegram(meta: dict[str, str], text: str) -> None:
    chat_id = meta.get("chat_id", "").strip()
    if not chat_id or not text.strip():
        return
    cmd = [
        sys.executable,
        str(TELEGRAM_CONTROL_PLANE_BIN),
        "reply",
        "--chat-id",
        chat_id,
        "--text",
        text,
    ]
    if meta.get("message_id"):
        cmd.extend(["--reply-to-message-id", meta["message_id"]])
    if meta.get("message_thread_id"):
        cmd.extend(["--message-thread-id", meta["message_thread_id"]])
    subprocess.run(cmd, cwd=CODEX_WORKDIR, capture_output=True, text=True, timeout=120, check=False)


def answer_callback_via_telegram(meta: dict[str, str], text: str) -> None:
    callback_query_id = meta.get("callback_query_id", "").strip()
    if not callback_query_id:
        return
    cmd = [
        sys.executable,
        str(TELEGRAM_CONTROL_PLANE_BIN),
        "answer-callback",
        "--callback-query-id",
        callback_query_id,
        "--text",
        text[:180],
    ]
    subprocess.run(cmd, cwd=CODEX_WORKDIR, capture_output=True, text=True, timeout=120, check=False)


def run_codex(task: TaskEnvelope) -> CodexRunResult:
    started_at = utc_now()
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as handle:
        output_path = Path(handle.name)

    cmd = [
        CODEX_BIN,
        "exec",
        "--model",
        CODEX_MODEL,
        "--sandbox",
        CODEX_SANDBOX,
        "--cd",
        str(CODEX_WORKDIR),
        "--skip-git-repo-check",
        "--ephemeral",
        "--color",
        "never",
        "--output-last-message",
        str(output_path),
        task.prompt,
    ]

    try:
        result = subprocess.run(
            cmd,
            cwd=CODEX_WORKDIR,
            capture_output=True,
            text=True,
            timeout=CODEX_TIMEOUT_SECONDS,
            check=False,
        )
        final_message = output_path.read_text(encoding="utf-8").strip() if output_path.exists() else ""
        return CodexRunResult(
            command=cmd,
            exit_code=result.returncode,
            final_message=final_message,
            stdout=result.stdout,
            stderr=result.stderr,
            started_at=started_at,
            finished_at=utc_now(),
        )
    finally:
        output_path.unlink(missing_ok=True)


def write_result(task: TaskEnvelope, result: CodexRunResult, status: str, error: str | None = None) -> Path:
    payload = {
        "task_id": task.task_id,
        "status": status,
        "source": task.source,
        "type": task.task_type,
        "started_at": result.started_at,
        "finished_at": result.finished_at,
        "command": result.command,
        "exit_code": result.exit_code,
        "final_message": result.final_message,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }
    if error:
        payload["error"] = error

    target = result_path(task)
    write_json_atomic(target, payload)
    return target


def find_existing_task_file(target_dir: Path, task: TaskEnvelope | str) -> Path | None:
    canonical = target_dir / task_filename(task)
    if canonical.exists():
        return canonical

    value = task.safe_task_id if isinstance(task, TaskEnvelope) else safe_task_id(task)
    matches = sorted(target_dir.glob(f"task-{value}*.json"))
    return matches[0] if matches else None


def move_task_file(path: Path, target_dir: Path, task: TaskEnvelope) -> Path:
    if not path.exists():
        existing = find_existing_task_file(target_dir, task)
        if existing is not None:
            return existing
        raise FileNotFoundError(path)

    target = target_dir / path.name
    if target.exists():
        target = target_dir / f"task-{task.safe_task_id}.{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
    path.replace(target)
    return target


def process_task_file(path: Path) -> None:
    try:
        task = load_task(path)
    except TaskValidationError as exc:
        archive_invalid_task(path, str(exc))
        return

    existing_state = load_state(task)
    if existing_state and existing_state.get("status") == "done":
        archive_duplicate(path, task, "done")
        return
    if existing_state and existing_state.get("status") == "failed" and not is_lecture_sync_task(task):
        archive_duplicate(path, task, "failed")
        return
    if existing_state and existing_state.get("status") == "failed" and is_lecture_sync_task(task):
        logging.info("Retrying failed lecture-sync task %s via local normalizer.", task.task_id)

    if not acquire_lock(task):
        logging.info("Task %s is already locked; skipping.", task.task_id)
        return

    started_at = utc_now()
    processing_path = path
    try:
        write_state(
            task,
            "processing",
            started_at=started_at,
            queue_file=path.relative_to(QUEUE_ROOT).as_posix(),
        )
        processing_path = move_task_file(path, PROCESSING_DIR, task)
        task = TaskEnvelope(**{**task.__dict__, "path": processing_path})

        autopilot_callback = extract_autopilot_callback(task.prompt) if command_from_allowed_chat(task) else None
        autopilot_command = extract_autopilot_command(task.prompt) if command_from_allowed_chat(task) else None
        telegram_control_command = extract_telegram_control_command(task.prompt) if command_from_allowed_chat(task) else None
        if autopilot_callback:
            result = run_autopilot_callback(task, autopilot_callback)
            meta = extract_telegram_meta(task)
            reply_text = reply_text_from_result(result)
            answer_callback_via_telegram(meta, reply_text)
            reply_via_telegram(meta, reply_text)
        elif autopilot_command:
            result = run_autopilot_command(task, autopilot_command)
            reply_via_telegram(extract_telegram_meta(task), reply_text_from_result(result))
        elif telegram_control_command:
            result = run_telegram_control_command(task, telegram_control_command)
            reply_via_telegram(extract_telegram_meta(task), reply_text_from_result(result))
        elif is_telegram_discipline_capture(task):
            result = run_telegram_discipline_capture(task)
            reply_via_telegram(extract_telegram_meta(task), reply_text_from_result(result))
        elif is_lecture_sync_task(task):
            result = run_lecture_material_normalizer(task)
        else:
            result = run_codex(task)
        result_file = write_result(
            task,
            result,
            status="done" if result.exit_code == 0 else "failed",
            error=None if result.exit_code == 0 else "Codex exited with non-zero status.",
        )

        if result.exit_code == 0:
            final_path = move_task_file(processing_path, DONE_DIR, task)
            write_state(
                task,
                "done",
                started_at=started_at,
                finished_at=result.finished_at,
                result_file=result_file.relative_to(QUEUE_ROOT).as_posix(),
                task_file=final_path.relative_to(QUEUE_ROOT).as_posix(),
            )
            logging.info("Task %s completed.", task.task_id)
        else:
            final_path = move_task_file(processing_path, FAILED_DIR, task)
            write_state(
                task,
                "failed",
                started_at=started_at,
                finished_at=result.finished_at,
                result_file=result_file.relative_to(QUEUE_ROOT).as_posix(),
                task_file=final_path.relative_to(QUEUE_ROOT).as_posix(),
                error="Codex exited with non-zero status.",
            )
            logging.error("Task %s failed with exit code %s.", task.task_id, result.exit_code)
    except Exception as exc:
        finished_at = utc_now()
        failure_result = CodexRunResult(
            command=[],
            exit_code=1,
            final_message="",
            stdout="",
            stderr=str(exc),
            started_at=started_at,
            finished_at=finished_at,
        )
        result_file = write_result(task, failure_result, status="failed", error=str(exc))
        if processing_path.exists():
            final_path = move_task_file(processing_path, FAILED_DIR, task)
        else:
            final_path = FAILED_DIR / task_filename(task)
        write_state(
            task,
            "failed",
            started_at=started_at,
            finished_at=finished_at,
            result_file=result_file.relative_to(QUEUE_ROOT).as_posix(),
            task_file=final_path.relative_to(QUEUE_ROOT).as_posix(),
            error=str(exc),
        )
        logging.exception("Task %s failed with exception.", task.task_id)
    finally:
        release_lock(task)


def recover_processing_tasks() -> None:
    for path in sorted(PROCESSING_DIR.glob("*.json")):
        try:
            task = load_task(path)
        except TaskValidationError as exc:
            archive_invalid_task(path, f"Invalid processing task: {exc}")
            continue

        existing_state = load_state(task)
        if existing_state and existing_state.get("status") in {"done", "failed"}:
            target_dir = DONE_DIR if existing_state["status"] == "done" else FAILED_DIR
            final_path = move_task_file(path, target_dir, task)
            logging.info("Recovered already finalized task %s -> %s", task.task_id, final_path.name)
            continue

        current_lock = lock_path(task)
        if current_lock.exists() and not break_stale_lock(current_lock):
            logging.info("Processing task %s still has an active lock; leaving it in place.", task.task_id)
            continue

        requeued = move_task_file(path, INBOX_DIR, task)
        write_state(
            task,
            "new",
            requeued_at=utc_now(),
            queue_file=requeued.relative_to(QUEUE_ROOT).as_posix(),
        )
        logging.warning("Requeued stale processing task %s", task.task_id)


def reconcile_inbox() -> None:
    recover_processing_tasks()
    for path in sorted(INBOX_DIR.glob("*.json")):
        process_task_file(path)


class InboxEventHandler(FileSystemEventHandler):
    def __init__(self, wake: threading.Event) -> None:
        super().__init__()
        self.wake = wake

    def on_any_event(self, event: FileSystemEvent) -> None:
        if event.is_directory:
            return
        candidates = [getattr(event, "src_path", ""), getattr(event, "dest_path", "")]
        for candidate in candidates:
            if candidate and (candidate.endswith(".json") or candidate.endswith(".tmp")):
                self.wake.set()
                return


class QueueWorker:
    def __init__(self) -> None:
        self.stop_event = threading.Event()
        self.wake_event = threading.Event()
        self.observer: Observer | None = None

    def stop(self, signum: int | None = None, frame: Any | None = None) -> None:
        logging.info("Stopping automation queue worker.")
        self.stop_event.set()
        self.wake_event.set()
        if self.observer is not None:
            self.observer.stop()

    def run_once(self) -> None:
        ensure_directories()
        reconcile_inbox()

    def run_forever(self) -> None:
        ensure_directories()
        reconcile_inbox()
        self.observer = Observer()
        self.observer.schedule(InboxEventHandler(self.wake_event), str(INBOX_DIR), recursive=False)
        self.observer.start()
        logging.info(
            "Watching queue inbox: %s (reconcile interval: %ss)",
            INBOX_DIR,
            RECONCILE_INTERVAL_SECONDS,
        )
        while not self.stop_event.is_set():
            self.wake_event.wait(timeout=RECONCILE_INTERVAL_SECONDS)
            triggered = self.wake_event.is_set()
            self.wake_event.clear()
            if self.stop_event.is_set():
                break
            try:
                if not triggered:
                    logging.debug("Running periodic reconcile.")
                reconcile_inbox()
            except Exception:
                logging.exception("Reconcile failed.")
        if self.observer is not None:
            self.observer.join(timeout=5)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Event-driven automation queue worker for Codex.app.")
    parser.add_argument("--once", action="store_true", help="Run startup reconcile once and exit.")
    return parser.parse_args()


def main() -> int:
    global CODEX_WORKDIR
    configure_logging()
    args = parse_args()
    ensure_directories()
    CODEX_WORKDIR = resolve_codex_workdir()
    logging.info("Codex workdir: %s -> %s", CODEX_WORKDIR, VAULT_ROOT)

    worker = QueueWorker()
    signal.signal(signal.SIGINT, worker.stop)
    signal.signal(signal.SIGTERM, worker.stop)

    if args.once:
        worker.run_once()
        return 0

    worker.run_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
