#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import requests
import yaml

try:
    from telegram_control_plane import bot_send_message as control_plane_send_message
    from telegram_control_plane import bot_send_reply as control_plane_send_reply
    from telegram_control_plane import load_json as control_plane_load_json
    from telegram_control_plane import SUMMARY_PATH as TELEGRAM_CONTROL_SUMMARY_PATH
except Exception:  # noqa: BLE001
    control_plane_send_message = None
    control_plane_send_reply = None
    control_plane_load_json = None
    TELEGRAM_CONTROL_SUMMARY_PATH = Path("/nonexistent")


SCRIPT_DIR = Path(__file__).resolve().parent
VAULT_ROOT = Path(os.getenv("OBSIDIAN_VAULT", str(SCRIPT_DIR.parents[1]))).resolve()
TPM_ROOT = VAULT_ROOT / "Технический продакт-менеджмент"
SERVICE_ROOT = TPM_ROOT / "90 Сервисные материалы"
DAILY_ROOT = VAULT_ROOT / "daily"
WEEKLY_ROOT = VAULT_ROOT / "weekly"

ROADMAP_NOTE = TPM_ROOT / "Учебный план.md"
HSE_BOARD_NOTE = SERVICE_ROOT / "11 HSE - Мои дисциплины и задания.md"
HSE_SYNC_SUMMARY = VAULT_ROOT / "Scripts" / "study" / "output" / "lecture_pipeline_pro_vault" / "manifests" / "hse_schedule_sync_summary.json"
HSE_SYNC_STATE = VAULT_ROOT / "Scripts" / "study" / "output" / "lecture_pipeline_pro_vault" / "manifests" / "hse_schedule_state.json"
HSE_BATCH_SUMMARY = VAULT_ROOT / "Scripts" / "study" / "output" / "lecture_pipeline_pro_vault" / "manifests" / "hse_vault_batch_summary.json"
AUTOMATION_QUEUE_ROOT = VAULT_ROOT / "automation"
LOCAL_STT_QUEUE_ROOT = VAULT_ROOT / "Scripts" / "study" / "output" / "lecture_pipeline_pro_vault" / "manifests" / "local_stt"
PRODUCT_ANALYTICS_ROOT = TPM_ROOT / "ВШЭ" / "Продуктовая аналитика"
OUTPUT_FACTORY_NOTE = PRODUCT_ANALYTICS_ROOT / "90 Сервисные материалы" / "19 Output artifact factory.md"

RUNTIME_ROOT = AUTOMATION_QUEUE_ROOT / "personal_autopilot"
STATE_ROOT = RUNTIME_ROOT / "state"
LOG_ROOT = RUNTIME_ROOT / "logs"
OUTBOX_ROOT = RUNTIME_ROOT / "outbox"
TELEGRAM_OUTBOX = OUTBOX_ROOT / "telegram"
CALENDAR_OUTBOX = OUTBOX_ROOT / "calendar"
HEALTH_ROOT = RUNTIME_ROOT / "health"

AUTOPILOT_NOTE = SERVICE_ROOT / "13 Личный автопилот - фокус, дедлайны и эскалации.md"
ACTIONS_ROOT = SERVICE_ROOT / "13 Личный автопилот - Actions"
QUEUE_HEALTH_NOTE = SERVICE_ROOT / "14 Очереди automation и STT - health.md"

REGISTRY_PATH = STATE_ROOT / "registry.json"
DISPATCH_STATE_PATH = STATE_ROOT / "dispatch_state.json"
RUN_SUMMARY_PATH = STATE_ROOT / "last_run.json"
CALENDAR_ICS_PATH = CALENDAR_OUTBOX / "personal_autopilot.ics"
COMMAND_LOG_PATH = LOG_ROOT / "telegram_commands.jsonl"
TELEGRAM_UPDATES_STATE_PATH = STATE_ROOT / "telegram_updates_state.json"
REVIEW_SESSIONS_ROOT = SERVICE_ROOT / "18 Telegram review sessions"
REVIEW_SESSIONS_STATE_PATH = STATE_ROOT / "review_sessions.json"
REVIEW_CARD_AUDIT_PATH = STATE_ROOT / "review_card_audit.json"

AUTOPILOT_START = "<!-- autopilot:start -->"
AUTOPILOT_END = "<!-- autopilot:end -->"
ACTION_BODY_START = "<!-- autopilot-body:start -->"
ACTION_BODY_END = "<!-- autopilot-body:end -->"
OUTPUT_WORKBENCH_START = "<!-- output-workbench:auto:start -->"
OUTPUT_WORKBENCH_END = "<!-- output-workbench:auto:end -->"

CALENDAR_LABEL = "Autopilot"
CALENDAR_TITLE_PREFIX = "[Autopilot]"
LAUNCHD_LABEL = "com.pernya.personal-autopilot"
TELEGRAM_CONTROL_LAUNCHD_LABEL = "com.pernya.telegram-control-plane"

LOCAL_TZ = ZoneInfo(os.getenv("AUTOPILOT_TIMEZONE", "Europe/Moscow"))
WIP_LIMIT = int(os.getenv("AUTOPILOT_WIP_LIMIT", "3"))

DISCIPLINE_REVIEW_SCOPES: dict[str, str] = {
    "pa": "Продуктовая аналитика",
    "mucp": "Модели управления цифровым продуктом",
    "dbm": "Цифровые бизнес-модели",
    "leadership": "Лидерство в корпоративной среде",
    "technobroker": "Техноброкер",
    "marketing": "Маркетинг и запуск цифровых продуктов",
    "innovation": "Инновационное лидерство",
    "research": "Основы проведения продуктовых исследований",
    "data-business": "Наука о данных для бизнеса",
    "ux-ui": "UX-UI аналитика цифровых продуктов",
    "portfolio": "Управление портфелем проектов",
    "teams": "Управление распределенными командами",
}
REVIEW_SCOPE_TITLES: dict[str, str] = {
    **DISCIPLINE_REVIEW_SCOPES,
    "product-base": "Общая база продукта",
    "all-product": "Все продуктовые дисциплины",
    "tpm": "Весь vault TPM",
}
REVIEW_OPTION_LABELS = ["А", "Б", "В", "Г"]
REVIEW_STOPWORDS = {
    "без",
    "более",
    "будет",
    "быть",
    "важно",
    "весь",
    "вместо",
    "время",
    "всего",
    "где",
    "для",
    "если",
    "есть",
    "или",
    "как",
    "когда",
    "которые",
    "который",
    "между",
    "можно",
    "нельзя",
    "один",
    "одна",
    "одно",
    "перед",
    "после",
    "потому",
    "при",
    "про",
    "свою",
    "себя",
    "так",
    "того",
    "только",
    "через",
    "что",
    "чтобы",
    "это",
    "этот",
    "this",
    "that",
    "with",
    "from",
    "into",
    "when",
    "where",
    "which",
    "what",
    "value",
    "user",
    "users",
}


@dataclass
class RoadmapItem:
    title: str
    wikilink: str
    column: str
    source_line: str
    priority: int


@dataclass
class SessionItem:
    when: datetime | None
    summary: str
    session_url: str


@dataclass
class AssignmentItem:
    discipline: str
    module: str
    domain: str
    tracking: str
    route_id: str
    canonical_focus: str
    next_action: str
    title: str
    task_type: str
    source_url: str
    decomposition: list[str] = field(default_factory=list)
    note_path: str = ""
    next_session: datetime | None = None
    next_session_url: str = ""


@dataclass
class DisciplineItem:
    name: str
    module: str = ""
    domain: str = ""
    tracking: str = ""
    route_id: str = ""
    canonical_focus: str = ""
    latest_state: str = ""
    next_action: str = ""
    sessions: list[SessionItem] = field(default_factory=list)
    assignments: list[AssignmentItem] = field(default_factory=list)


@dataclass
class Candidate:
    task_id: str
    title: str
    origin: str
    domain: str
    priority: int
    source_ref: str = ""
    source_url: str = ""
    hard_deadline: bool = False
    deadline_at: str = ""
    energy_mode: str = "routine"
    stall_profile: str = "start30"
    next_action: str = ""
    finish_checklist: list[str] = field(default_factory=list)
    context: list[str] = field(default_factory=list)
    note_path: str = ""
    route_id: str = ""
    task_type: str = ""
    workbench_note_path: str = ""


@dataclass
class QueueHealth:
    name: str
    counts: dict[str, int]
    launchd_status: str
    degraded: bool = False


def now_local() -> datetime:
    return datetime.now(LOCAL_TZ)


def iso_now() -> str:
    return now_local().isoformat(timespec="seconds")


def utc_timestamp(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def ensure_runtime_dirs() -> None:
    for path in (RUNTIME_ROOT, STATE_ROOT, LOG_ROOT, OUTBOX_ROOT, TELEGRAM_OUTBOX, CALENDAR_OUTBOX, HEALTH_ROOT, ACTIONS_ROOT, REVIEW_SESSIONS_ROOT):
        path.mkdir(parents=True, exist_ok=True)


def load_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip().strip("'").strip('"')
        values[key.strip()] = value
    return values


def load_env() -> dict[str, str]:
    values = dict(os.environ)
    for candidate in (SCRIPT_DIR / ".env", VAULT_ROOT / "Scripts" / "n8n" / ".env"):
        for key, value in load_env_file(candidate).items():
            values.setdefault(key, value)
    return values


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def split_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---\n"):
        return {}, text
    marker = "\n---\n"
    end = text.find(marker, 4)
    if end == -1:
        return {}, text
    frontmatter_text = text[4:end]
    body = text[end + len(marker) :]
    parsed = yaml.safe_load(frontmatter_text) or {}
    if not isinstance(parsed, dict):
        parsed = {}
    return parsed, body


def dump_frontmatter(data: dict[str, Any]) -> str:
    rendered = yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=100000).strip()
    return f"---\n{rendered}\n---\n"


def write_text_atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        handle.write(content)
        temp_path = Path(handle.name)
    temp_path.replace(path)


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default


def write_json(path: Path, payload: Any) -> None:
    write_text_atomic(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def safe_int(value: Any, default: int = 0) -> int:
    if value is None:
        return default
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        return value
    text = str(value).strip().lower()
    if not text:
        return default
    scale = {"low": 1, "medium": 3, "med": 3, "high": 5}
    if text in scale:
        return scale[text]
    try:
        return int(float(text))
    except ValueError:
        return default


def parse_local_datetime(value: Any) -> datetime | None:
    raw = str(value or "").strip()
    if not raw:
        return None
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
            return datetime.strptime(raw, "%Y-%m-%d").replace(tzinfo=LOCAL_TZ)
        parsed = datetime.fromisoformat(raw)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=LOCAL_TZ)
        return parsed.astimezone(LOCAL_TZ)
    except ValueError:
        return None


def action_age_days(value: Any) -> int | None:
    parsed = parse_local_datetime(value)
    if parsed is None:
        return None
    return (now_local().date() - parsed.date()).days


def score_open_action_priority(
    status: str,
    last_progress_at: str,
    deadline_at: str,
    hard_deadline: bool,
    date_created: str,
) -> tuple[int, bool, list[str]]:
    priority = 98 if status in {"committed", "in-progress"} else 45
    context: list[str] = []
    if last_progress_at:
        parsed_progress = parse_local_datetime(last_progress_at)
        if parsed_progress is not None:
            stale_hours = (now_local() - parsed_progress).total_seconds() / 3600
            if status in {"committed", "in-progress"} and stale_hours >= 21 * 24:
                priority = min(priority, 42)
                context.append(f"stale_progress_days: {stale_hours / 24:.1f}")
            elif stale_hours >= 24:
                priority += 4
                context.append(f"stale_hours: {stale_hours:.1f}")
    overdue_days = action_age_days(deadline_at)
    if hard_deadline and overdue_days is not None and overdue_days >= 14:
        priority = min(priority, 38)
        hard_deadline = False
        context.append(f"expired_deadline_days: {overdue_days}")
    created_age_days = action_age_days(date_created)
    if status in {"committed", "in-progress"} and not last_progress_at and created_age_days is not None and created_age_days >= 21:
        priority = min(priority, 42)
        context.append(f"stale_without_progress_days: {created_age_days}")
    return priority, hard_deadline, context


def slugify(value: str, limit: int = 80) -> str:
    normalized = re.sub(r"[^\w\s-]+", " ", value, flags=re.UNICODE)
    normalized = re.sub(r"\s+", "-", normalized, flags=re.UNICODE).strip("-_ ").lower()
    return normalized[:limit] or "task"


def make_task_id(*parts: str) -> str:
    seed = "|".join(part.strip() for part in parts if part.strip())
    digest = hashlib.sha1(seed.encode("utf-8")).hexdigest()[:12]
    return f"ap-{digest}"


def wikilink_title(wikilink: str) -> str:
    match = re.search(r"\[\[([^|\]]+)(?:\|([^]]+))?\]\]", wikilink)
    if not match:
        return wikilink.strip()
    target = match.group(1)
    alias = match.group(2)
    if alias:
        return alias.strip()
    return Path(target).name


def parse_wikilink_target(wikilink: str) -> str:
    match = re.search(r"\[\[([^|\]]+)", wikilink)
    return match.group(1).strip() if match else wikilink.strip()


def parse_roadmap_items(path: Path) -> list[RoadmapItem]:
    text = read_text(path)
    current_column = "backlog"
    items: list[RoadmapItem] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            if "In Progress" in stripped:
                current_column = "in-progress"
            elif "Review" in stripped:
                current_column = "review"
            elif "Done" in stripped:
                current_column = "done"
            else:
                current_column = "backlog"
            continue
        if current_column == "done":
            continue
        match = re.match(r"^- \[ \] (?P<link>\[\[[^\]]+\]\])(?:\s+#learning_task)?", stripped)
        if not match:
            continue
        link = match.group("link")
        priority = {"in-progress": 55, "review": 22, "backlog": 10}.get(current_column, 10)
        items.append(
            RoadmapItem(
                title=wikilink_title(link),
                wikilink=link,
                column=current_column,
                source_line=stripped,
                priority=priority,
            )
        )
    return items


def extract_markdown_link(value: str) -> tuple[str, str]:
    match = re.search(r"\[([^\]]+)\]\(([^)]+)\)", value)
    if not match:
        return value.strip(), ""
    return match.group(1).strip(), match.group(2).strip()


def parse_session_datetime(raw: str) -> datetime | None:
    raw = raw.strip()
    if not raw or raw == "-":
        return None
    try:
        return datetime.strptime(raw, "%Y-%m-%d %H:%M").replace(tzinfo=LOCAL_TZ)
    except ValueError:
        return None


def normalize_assignment_checklist(title: str, task_type: str, decomp: list[str]) -> list[str]:
    normalized = [item.strip() for item in decomp if item.strip()]
    if len(normalized) >= 3:
        return normalized[:4]
    defaults = {
        "homework": [
            "Снять условие и формат ответа.",
            "Сделать основную расчётную или аналитическую часть.",
            "Добавить интерпретацию и управленческий вывод.",
            "Проверить финальную структуру и явный ответ на задание.",
        ],
        "pdf": [
            "Разобрать постановку, ограничения и критерии.",
            "Сделать основной артефакт ответа.",
            "Проверить полноту аргументации и финальную упаковку.",
        ],
        "link": [
            "Открыть источник и снять критерии/формат.",
            "Собрать основной артефакт ответа.",
            "Проверить narrative, цифры и финальную подачу.",
        ],
    }
    base = defaults.get(task_type.lower(), defaults["link"])
    merged = normalized + [item for item in base if item not in normalized]
    return merged[:4]


def parse_hse_board(path: Path) -> list[DisciplineItem]:
    lines = read_text(path).splitlines()
    disciplines: list[DisciplineItem] = []
    current: DisciplineItem | None = None
    current_assignment: AssignmentItem | None = None
    section = ""
    table_mode = ""
    for line in lines:
        stripped = line.rstrip()
        if stripped.startswith("### "):
            if current is not None:
                disciplines.append(current)
            current = DisciplineItem(name=stripped[4:].strip())
            current_assignment = None
            section = ""
            table_mode = ""
            continue
        if current is None:
            continue
        if stripped.startswith("#### Ближайшие занятия"):
            section = "sessions"
            table_mode = "header"
            continue
        if stripped.startswith("#### Официальные задания"):
            section = "assignments"
            table_mode = ""
            current_assignment = None
            continue
        if stripped.startswith("- module: "):
            current.module = stripped.split(":", 1)[1].strip()
            continue
        if stripped.startswith("- domain: "):
            current.domain = stripped.split(":", 1)[1].strip()
            continue
        if stripped.startswith("- tracking: "):
            current.tracking = stripped.split(":", 1)[1].strip()
            continue
        if stripped.startswith("- route_id: "):
            current.route_id = stripped.split(":", 1)[1].strip().strip("`")
            continue
        if stripped.startswith("- canonical_focus: "):
            current.canonical_focus = stripped.split(":", 1)[1].strip()
            continue
        if stripped.startswith("- latest_state: "):
            current.latest_state = stripped.split(":", 1)[1].strip().strip("`")
            continue
        if stripped.startswith("- next_action: "):
            current.next_action = stripped.split(":", 1)[1].strip()
            continue
        if section == "sessions" and stripped.startswith("|"):
            cells = [cell.strip() for cell in stripped.split("|")[1:-1]]
            if cells and cells[0] == "---":
                table_mode = "rows"
                continue
            if cells and cells[0] == "when":
                table_mode = "separator"
                continue
            if len(cells) == 3 and table_mode in {"separator", "rows"}:
                _, session_url = extract_markdown_link(cells[2])
                current.sessions.append(SessionItem(when=parse_session_datetime(cells[0]), summary=cells[1], session_url=session_url))
            continue
        if section == "assignments":
            assign_match = re.match(r"^- `(?P<title>.+?)` \((?P<kind>[^)]+)\) - \[source\]\((?P<url>[^)]+)\)", stripped)
            if assign_match:
                current_assignment = AssignmentItem(
                    discipline=current.name,
                    module=current.module,
                    domain=current.domain,
                    tracking=current.tracking,
                    route_id=current.route_id,
                    canonical_focus=current.canonical_focus,
                    next_action=current.next_action,
                    title=assign_match.group("title").strip(),
                    task_type=assign_match.group("kind").strip(),
                    source_url=assign_match.group("url").strip(),
                )
                current.assignments.append(current_assignment)
                continue
            decomp_match = re.match(r"^\s{2}- (?P<step>.+)$", stripped)
            if current_assignment and decomp_match:
                current_assignment.decomposition.append(decomp_match.group("step").strip())
    if current is not None:
        disciplines.append(current)
    now = now_local()
    for discipline in disciplines:
        future_sessions = [session for session in discipline.sessions if session.when and session.when >= now]
        future_sessions.sort(key=lambda session: session.when or now)
        next_session = future_sessions[0] if future_sessions else None
        for assignment in discipline.assignments:
            assignment.next_session = next_session.when if next_session else None
            assignment.next_session_url = next_session.session_url if next_session else ""
    return disciplines


def load_hse_source_registry(path: Path) -> dict[str, str]:
    payload = load_json(path, {})
    registry: dict[str, str] = {}
    if not isinstance(payload, dict):
        return registry
    for item in payload.get("items", []):
        source = str(item.get("source", "")).strip()
        note_path = str(item.get("note_path", "")).strip()
        if source and note_path:
            registry[source] = note_path
    return registry


def classify_stall_profile(origin: str, title: str) -> str:
    lower = title.lower()
    if origin == "review":
        return "start30"
    if "задание" in lower or "аттестация" in lower or origin == "hse-assignment":
        return "false_finish90"
    if "контентный долг" in lower or "разобрать" in lower or origin == "roadmap":
        return "perfection80"
    return "start30"


def infer_energy_mode(origin: str, title: str) -> str:
    lower = title.lower()
    if origin == "review":
        return "routine"
    if "практикум" in lower or "статистик" in lower or "проект" in lower:
        return "deep"
    return "sprint"


def fallback_next_action(title: str, origin: str) -> str:
    if origin == "review":
        return "Открыть note и закрыть один короткий review pass без расширения scope."
    return f"Открыть исходник по задаче «{title}» и выписать один конкретный deliverable на сегодня."


def build_hse_candidates(disciplines: list[DisciplineItem], source_registry: dict[str, str]) -> list[Candidate]:
    candidates: list[Candidate] = []
    now = now_local()
    for discipline in disciplines:
        if discipline.assignments:
            for assignment in discipline.assignments:
                deadline = assignment.next_session
                deadline_at = deadline.isoformat(timespec="minutes") if deadline else ""
                days_left = 999
                if deadline:
                    days_left = max(0, (deadline.date() - now.date()).days)
                base_priority = 85
                if deadline and days_left <= 2:
                    base_priority = 96
                elif deadline and days_left <= 7:
                    base_priority = 91
                note_path = source_registry.get(assignment.source_url, "")
                checklist = normalize_assignment_checklist(assignment.title, assignment.task_type, assignment.decomposition)
                next_action = assignment.decomposition[0] if assignment.decomposition else assignment.next_action or fallback_next_action(assignment.title, "hse-assignment")
                context = [
                    f"discipline: {assignment.discipline}",
                    f"module: {assignment.module or '-'}",
                    f"tracking: {assignment.tracking}",
                ]
                if assignment.canonical_focus:
                    context.append(f"focus: {assignment.canonical_focus}")
                if note_path:
                    context.append(f"source_note: [[{note_path.replace(str(VAULT_ROOT) + '/', '')}|capture note]]")
                candidates.append(
                    Candidate(
                        task_id=make_task_id("hse-assignment", assignment.discipline, assignment.source_url or assignment.title),
                        title=f"HSE: {assignment.discipline} — {assignment.title}",
                        origin="hse-assignment",
                        domain=assignment.domain or "cross-domain",
                        priority=base_priority,
                        source_ref=assignment.canonical_focus,
                        source_url=assignment.source_url,
                        hard_deadline=bool(deadline),
                        deadline_at=deadline_at,
                        energy_mode=infer_energy_mode("hse-assignment", assignment.title),
                        stall_profile=classify_stall_profile("hse-assignment", assignment.title),
                        next_action=next_action,
                        finish_checklist=checklist,
                        context=context,
                        note_path=note_path,
                        route_id=assignment.route_id,
                        task_type=assignment.task_type,
                    )
                )
        elif discipline.tracking == "calendar-only":
            future_sessions = [session for session in discipline.sessions if session.when and session.when >= now]
            future_sessions.sort(key=lambda session: session.when or now)
            if not future_sessions:
                continue
            next_session = future_sessions[0]
            days_left = max(0, (next_session.when.date() - now.date()).days) if next_session.when else 999
            if days_left > 7:
                continue
            candidates.append(
                Candidate(
                    task_id=make_task_id("hse-calendar-only", discipline.name, discipline.route_id),
                    title=f"HSE: {discipline.name} — найти source и материал",
                    origin="hse-assignment",
                    domain=discipline.domain or "cross-domain",
                    priority=88 if days_left <= 2 else 72,
                    source_ref=discipline.canonical_focus,
                    source_url=next_session.session_url,
                    hard_deadline=True,
                    deadline_at=next_session.when.isoformat(timespec="minutes") if next_session.when else "",
                    energy_mode="sprint",
                    stall_profile="start30",
                    next_action="Открыть session page и вытащить course source или material artifact до ближайшего занятия.",
                    finish_checklist=[
                        "Проверить session page и ссылки на материалы.",
                        "Найти course page, attachment или прямой artifact.",
                        "Добавить найденный source в routing/config.",
                        "Проверить, что discipline вышла из calendar-only режима.",
                    ],
                    context=[
                        f"discipline: {discipline.name}",
                        f"tracking: {discipline.tracking}",
                        f"next_session: {next_session.when.isoformat(timespec='minutes') if next_session.when else '-'}",
                        f"session: {next_session.session_url or '-'}",
                    ],
                    route_id=discipline.route_id,
                    task_type="calendar-only",
                )
            )
    return candidates


def build_roadmap_candidates(roadmap: list[RoadmapItem]) -> list[Candidate]:
    candidates: list[Candidate] = []
    for item in roadmap:
        if item.column != "in-progress":
            continue
        target = parse_wikilink_target(item.wikilink)
        title = item.title
        checklist = [
            "Открыть note и снять, какой именно кусок остаётся незакрытым.",
            "Дописать один законченный смысловой блок, а не «почти всё».",
            "Проверить примеры, вопросы и явный next step.",
            "Вернуть note в roadmap с честным статусом.",
        ]
        candidates.append(
            Candidate(
                task_id=make_task_id("roadmap", target),
                title=f"Roadmap: {title}",
                origin="roadmap",
                domain="cross-domain",
                priority=item.priority,
                source_ref=item.wikilink,
                energy_mode=infer_energy_mode("roadmap", title),
                stall_profile=classify_stall_profile("roadmap", title),
                next_action=f"Открыть {item.wikilink} и дописать один конкретный блок вместо расширения scope.",
                finish_checklist=checklist,
                context=[f"roadmap_column: {item.column}", f"source: {item.wikilink}"],
                task_type="roadmap",
            )
        )
    return candidates


def review_due_from_frontmatter() -> list[Candidate]:
    candidates: list[Candidate] = []
    roots = [
        TPM_ROOT / "ВШЭ" / "Архитектура предприятия",
        TPM_ROOT / "Бауманка" / "Архитектор данных",
        TPM_ROOT / "ВШЭ" / "Продуктовая аналитика",
        TPM_ROOT / "ВШЭ" / "Основы разработки ПО",
    ]
    scored: list[tuple[int, Candidate]] = []
    for root in roots:
        if not root.exists():
            continue
        for path in root.rglob("*.md"):
            if "Capture Drafts" in path.parts or path.name.startswith("95 ") or path.name.startswith("99 "):
                continue
            frontmatter, _ = split_frontmatter(read_text(path))
            if not frontmatter:
                continue
            completion = str(frontmatter.get("completion_state_auto", "")).strip()
            if not completion or completion == "mastered":
                continue
            if not frontmatter.get("study_read"):
                continue
            review_interval = safe_int(frontmatter.get("review_interval_days"), 0)
            pm_value = safe_int(frontmatter.get("pm_value"), 0)
            title = str(frontmatter.get("title") or path.stem)
            wikiref = str(path.relative_to(VAULT_ROOT)).replace(".md", "")
            candidate = Candidate(
                task_id=make_task_id("review", wikiref),
                title=f"Review: {title}",
                origin="review",
                domain=str(frontmatter.get("domain") or "cross-domain"),
                priority=18 + min(review_interval, 7) + min(pm_value, 8),
                source_ref=f"[[{wikiref}|{title}]]",
                energy_mode="routine",
                stall_profile="start30",
                next_action=f"Открыть [[{wikiref}|{title}]] и сделать один реальный recall pass без чтения по диагонали.",
                finish_checklist=[
                    "Ответить на 3-5 вопросов или карточек по памяти.",
                    "Отметить пробелы, а не маскировать их перечитыванием.",
                    "Обновить review-status только если recall действительно был.",
                ],
                context=[f"review_interval_days: {review_interval}", f"completion_state_auto: {completion}"],
                task_type="review",
            )
            scored.append((candidate.priority, candidate))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [candidate for _, candidate in scored[:12]]


def vault_wikilink(path: Path, alias: str | None = None) -> str:
    try:
        rel = str(path.relative_to(VAULT_ROOT)).replace(".md", "")
    except ValueError:
        rel = str(path).replace(".md", "")
    return f"[[{rel}|{alias or path.stem}]]"


def output_workbench_root() -> Path:
    return PRODUCT_ANALYTICS_ROOT / "07 Практика" / "Output Workbench"


def output_workbench_index_path() -> Path:
    return output_workbench_root() / "00 Output Workbench - active drafts.md"


def output_workbench_path(task_id: str, key: str) -> Path:
    current = now_local()
    filename = f"{current.strftime('%Y-%m-%d')} - output - {slugify(key, 56)} - {task_id}.md"
    return output_workbench_root() / current.strftime("%Y") / current.strftime("%m") / filename


def resolve_output_workbench_path(task_id: str, key: str, registry: dict[str, Any]) -> Path:
    payload = registry.get("actions", {}).get(task_id, {})
    path_candidates = [str(payload.get("workbench_note_path", "")).strip()]
    action_path = str(payload.get("note_path", "")).strip()
    if action_path:
        frontmatter = load_action_frontmatter(Path(action_path))
        path_candidates.append(str(frontmatter.get("workbench_note_path", "")).strip())
    for value in path_candidates:
        if value:
            return Path(value)
    return output_workbench_path(task_id, key)


def candidate_workbench_link(candidate: Candidate, alias: str = "output draft") -> str:
    if not candidate.workbench_note_path:
        return ""
    return vault_wikilink(Path(candidate.workbench_note_path), alias)


def registry_action_terminal(task_id: str, registry: dict[str, Any]) -> bool:
    payload = registry.get("actions", {}).get(task_id, {})
    note_path = str(payload.get("note_path", "")).strip()
    if not note_path:
        return False
    frontmatter = load_action_frontmatter(Path(note_path))
    return str(frontmatter.get("status", "")).strip() in {"done", "dropped"}


def build_output_factory_candidates(registry: dict[str, Any]) -> list[Candidate]:
    if not OUTPUT_FACTORY_NOTE.exists():
        return []
    factory_link = vault_wikilink(OUTPUT_FACTORY_NOTE, "19 Output artifact factory")
    specs = [
        {
            "key": "metric-charter",
            "title": "Output: Product analytics — metric charter по текущему HSE assignment",
            "priority": 94,
            "energy_mode": "sprint",
            "template": "metric charter",
            "source": PRODUCT_ANALYTICS_ROOT / "Задания и кейсы" / "Практика и домашние задания - метрики, AB и решения.md",
            "source_alias": "Практика продуктовой аналитики",
            "next_action": "Открыть практику продуктовой аналитики и заполнить поля `Decision`, `OEC / primary metric`, `Guardrails` в metric charter.",
            "checklist": [
                "Есть product decision, а не пересказ задания.",
                "Есть primary metric, denominator, segment и observation window.",
                "Есть guardrails и decision rule.",
                "Результат можно перенести в homework/memo без устного контекста.",
            ],
        },
        {
            "key": "avito-decision-memo",
            "title": "Output: МУЦП / Avito — product decision memo",
            "priority": 92,
            "energy_mode": "deep",
            "template": "product decision memo",
            "source": TPM_ROOT / "ВШЭ" / "Модели управления цифровым продуктом" / "Задания и кейсы" / "Домашние задания и артефакты - Avito, discovery и product decisions.md",
            "source_alias": "Avito decision memo",
            "next_action": "Открыть задание Avito и сформулировать problem statement без готового решения внутри формулировки.",
            "checklist": [
                "Problem statement отделён от solution idea.",
                "Есть evidence из PDF/Excel/docx.",
                "Есть hypothesis, primary metric, guardrail и data sanity check.",
                "Есть решение: ship, test, iterate, reject или research-needed.",
            ],
        },
        {
            "key": "business-model-readout",
            "title": "Output: ЦБМ — business-model transformation readout",
            "priority": 90,
            "energy_mode": "deep",
            "template": "business-model readout",
            "source": TPM_ROOT / "ВШЭ" / "Цифровые бизнес-модели" / "Задания и кейсы" / "Проект и домашние задания - трансформация бизнес-модели.md",
            "source_alias": "Проект ЦБМ",
            "next_action": "Открыть проект ЦБМ и заполнить `Traditional model`, `Digital shift`, `Data loop` для одного кейса.",
            "checklist": [
                "Есть before -> after модель.",
                "Есть data feedback loop, а не только цифровой канал.",
                "Есть monetization logic и failure mode.",
                "Есть решение: scale, iterate, partner, kill или narrow segment.",
            ],
        },
        {
            "key": "leadership-case-answer",
            "title": "Output: Leadership — case answer по модели `model -> action -> metric`",
            "priority": 86,
            "energy_mode": "sprint",
            "template": "leadership case answer",
            "source": TPM_ROOT / "ВШЭ" / "Лидерство в корпоративной среде" / "Навигация" / "Обзор - экзамен, практика, повторение.md",
            "source_alias": "Обзор лидерства",
            "next_action": "Открыть обзор лидерства и решить один кейс в формате `symptom -> model -> intervention -> metric`.",
            "checklist": [
                "Назван leadership symptom.",
                "Выбрана модель курса и источник власти/влияния.",
                "Есть intervention на неделю и метрика улучшения.",
                "Weak question перенесён в review, если ответ был расплывчатым.",
            ],
        },
    ]
    candidates: list[Candidate] = []
    for spec in specs:
        task_id = make_task_id("output-factory", str(spec["key"]))
        if registry_action_terminal(task_id, registry):
            continue
        source_path = Path(spec["source"])
        source_link = vault_wikilink(source_path, str(spec["source_alias"]))
        workbench_path = resolve_output_workbench_path(task_id, str(spec["key"]), registry)
        workbench_link = vault_wikilink(workbench_path, "fillable output")
        candidates.append(
            Candidate(
                task_id=task_id,
                title=str(spec["title"]),
                origin="output-factory",
                domain="product-analytics",
                priority=int(spec["priority"]),
                source_ref=factory_link,
                hard_deadline=False,
                energy_mode=str(spec["energy_mode"]),
                stall_profile="false_finish90",
                next_action=str(spec["next_action"]),
                finish_checklist=[str(item) for item in spec["checklist"]],
                context=[
                    f"output_template: {spec['template']}",
                    f"factory: {factory_link}",
                    f"practice_note: {source_link}",
                    f"workbench_note: {workbench_link}",
                ],
                route_id="product-analytics-output-factory",
                task_type=str(spec["template"]),
                workbench_note_path=str(workbench_path),
            )
        )
    return candidates


def load_registry() -> dict[str, Any]:
    registry = load_json(REGISTRY_PATH, {})
    if not isinstance(registry, dict):
        registry = {}
    registry.setdefault("actions", {})
    registry.setdefault("history", {})
    return registry


def action_paths_from_registry(registry: dict[str, Any]) -> dict[str, Path]:
    paths: dict[str, Path] = {}
    for task_id, payload in registry.get("actions", {}).items():
        note_path = str(payload.get("note_path", "")).strip()
        if note_path:
            paths[task_id] = Path(note_path)
    return paths


def load_action_frontmatter(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    frontmatter, _ = split_frontmatter(read_text(path))
    return frontmatter


def open_action_candidates(registry: dict[str, Any]) -> list[Candidate]:
    candidates: list[Candidate] = []
    for task_id, payload in registry.get("actions", {}).items():
        path_value = str(payload.get("note_path", "")).strip()
        if not path_value:
            continue
        path = Path(path_value)
        frontmatter = load_action_frontmatter(path)
        if not frontmatter:
            continue
        status = str(frontmatter.get("status", "backlog")).strip()
        if status in {"done", "dropped"}:
            continue
        last_progress = str(frontmatter.get("last_progress_at", "")).strip()
        hard_deadline = bool(frontmatter.get("hard_deadline"))
        deadline_at = str(frontmatter.get("deadline_at") or "")
        priority, hard_deadline, priority_context = score_open_action_priority(
            status=status,
            last_progress_at=last_progress,
            deadline_at=deadline_at,
            hard_deadline=hard_deadline,
            date_created=str(frontmatter.get("date_created") or ""),
        )
        finish_checklist = frontmatter.get("finish_checklist") or []
        if not isinstance(finish_checklist, list):
            finish_checklist = []
        context = [f"existing_status: {status}"]
        context.extend(priority_context)
        candidates.append(
            Candidate(
                task_id=task_id,
                title=str(frontmatter.get("title") or path.stem),
                origin=str(frontmatter.get("origin") or "stale-carryover"),
                domain=str(frontmatter.get("domain") or "cross-domain"),
                priority=priority,
                source_ref=str(frontmatter.get("source_ref") or ""),
                source_url=str(frontmatter.get("source_url") or ""),
                hard_deadline=hard_deadline,
                deadline_at=deadline_at,
                energy_mode=str(frontmatter.get("energy_mode") or "routine"),
                stall_profile=str(frontmatter.get("stall_profile") or "start30"),
                next_action=str(frontmatter.get("next_action") or ""),
                finish_checklist=[str(item) for item in finish_checklist],
                context=context,
                note_path=str(path),
                route_id=str(frontmatter.get("route_id") or ""),
                task_type=str(frontmatter.get("task_type") or ""),
                workbench_note_path=str(frontmatter.get("workbench_note_path") or ""),
            )
        )
    return candidates


def merge_candidates(*candidate_lists: list[Candidate]) -> dict[str, Candidate]:
    merged: dict[str, Candidate] = {}
    for items in candidate_lists:
        for candidate in items:
            existing = merged.get(candidate.task_id)
            if existing is not None and existing.origin == "output-factory" and candidate.origin == "output-factory":
                merged[candidate.task_id] = candidate
                continue
            if existing is None or candidate.priority > existing.priority:
                merged[candidate.task_id] = candidate
    return merged


def select_committed(candidates: dict[str, Candidate]) -> tuple[list[Candidate], list[Candidate]]:
    ordered = sorted(candidates.values(), key=lambda candidate: (candidate.priority, candidate.hard_deadline, candidate.deadline_at), reverse=True)
    selected: list[Candidate] = []
    suppressed_reviews: list[Candidate] = []
    has_hard_deadline = any(candidate.hard_deadline for candidate in ordered if candidate.priority >= 70)
    for candidate in ordered:
        if len(selected) >= WIP_LIMIT:
            if candidate.origin == "review":
                suppressed_reviews.append(candidate)
            continue
        if has_hard_deadline and candidate.origin == "review":
            suppressed_reviews.append(candidate)
            continue
        if candidate.task_id in {task.task_id for task in selected}:
            continue
        selected.append(candidate)
    return selected[:WIP_LIMIT], suppressed_reviews[:10]


def ensure_action_path(task_id: str, registry: dict[str, Any], title: str) -> Path:
    stored = registry.get("actions", {}).get(task_id, {}).get("note_path")
    if stored:
        return Path(stored)
    stamp = now_local().strftime("%Y-%m-%d")
    year = now_local().strftime("%Y")
    month = now_local().strftime("%m")
    filename = f"{stamp} - action - {slugify(title, 56)} - {task_id}.md"
    return ACTIONS_ROOT / year / month / filename


def round_up_to_slot(value: datetime) -> datetime:
    minute = 30 if value.minute and value.minute > 0 else 0
    candidate = value.replace(second=0, microsecond=0)
    if candidate.minute == 0 and candidate.second == 0:
        return candidate
    if candidate.minute < 30:
        return candidate.replace(minute=30)
    return (candidate + timedelta(hours=1)).replace(minute=0)


def schedule_events(tasks: list[Candidate]) -> dict[str, dict[str, str]]:
    start = round_up_to_slot(now_local() + timedelta(minutes=15))
    if start.hour >= 21:
        tomorrow = (start + timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0)
        start = tomorrow
    result: dict[str, dict[str, str]] = {}
    current = start
    ordered = sorted(tasks, key=lambda task: (0 if task.hard_deadline else 1, task.priority * -1))
    for task in ordered:
        duration = 30 if task.energy_mode == "routine" else 45
        if task.energy_mode == "deep":
            duration = 60
        end = current + timedelta(minutes=duration)
        event_id = f"autopilot-{task.task_id}"
        result[task.task_id] = {
            "calendar_event_id": event_id,
            "title": f"{CALENDAR_TITLE_PREFIX} {task.title}",
            "start_at": current.isoformat(timespec="minutes"),
            "end_at": end.isoformat(timespec="minutes"),
        }
        current = end + timedelta(minutes=15)
    return result


def section_block(title: str, lines: list[str]) -> str:
    rendered = "\n".join(lines).rstrip()
    return f"## {title}\n{rendered}\n"


def output_workbench_rows(task_type: str) -> list[tuple[str, str]]:
    normalized = task_type.lower()
    templates: dict[str, list[tuple[str, str]]] = {
        "metric charter": [
            ("Decision", "Какое продуктовое решение этот charter должен поддержать?"),
            ("User / segment", "Для кого считаем метрику и где граница сегмента?"),
            ("OEC / primary metric", "Главная метрика успеха, формула, единица измерения."),
            ("Denominator", "Что считается базой: users, sessions, orders, accounts, listings."),
            ("Observation window", "Период наблюдения и лаг эффекта."),
            ("Input metrics", "2-4 управляемых драйвера primary metric."),
            ("Guardrails", "Что нельзя ухудшить при оптимизации primary metric."),
            ("Decision rule", "Какое действие принимаем при росте, падении или неопределённости."),
        ],
        "product decision memo": [
            ("Problem statement", "Проблема без подмешивания готового решения."),
            ("Audience / JTBD", "Кто испытывает проблему и какая работа должна быть сделана."),
            ("Evidence", "Факты из PDF, Excel, интервью, логов или задания."),
            ("Hypothesis", "Проверяемое утверждение о причине или рычаге."),
            ("Options", "2-3 альтернативы, включая ничего не делать."),
            ("Metrics", "Primary metric, guardrail, sanity check."),
            ("Decision", "Ship, test, iterate, reject или research-needed."),
            ("Next learning", "Что нужно узнать следующим самым дешёвым шагом."),
        ],
        "business-model readout": [
            ("Traditional model", "Как создаётся и захватывается ценность до цифровой трансформации."),
            ("Digital shift", "Что меняется в продукте, канале, данных, операциях или монетизации."),
            ("Data feedback loop", "Какие данные улучшают продукт и где замыкается петля."),
            ("Monetization logic", "Как именно появляется выручка или экономия."),
            ("Moat / defensibility", "Почему модель трудно скопировать."),
            ("Failure mode", "Где модель ломается: adoption, unit economics, regulation, ops."),
            ("Decision", "Scale, iterate, partner, kill или narrow segment."),
            ("Proof needed", "Какой артефакт доказывает, что модель работает."),
        ],
        "leadership case answer": [
            ("Symptom", "Что видно в кейсе: конфликт, сопротивление, низкое доверие, разрыв целей."),
            ("Model", "Какая модель лидерства объясняет ситуацию."),
            ("Power / influence source", "На чём держится влияние: роль, экспертиза, доверие, коалиция."),
            ("Intervention", "Одно действие лидера на неделю."),
            ("Risk", "Что может ухудшиться и как это отследить."),
            ("Metric", "Как понять, что вмешательство сработало."),
            ("Answer", "Короткий экзаменационный ответ в формате model -> action -> metric."),
        ],
    }
    return templates.get(
        normalized,
        [
            ("Decision", "Какой результат должен быть принят после этого артефакта."),
            ("Evidence", "Какие факты поддерживают вывод."),
            ("Output", "Что именно будет сдано или перенесено в основную note."),
            ("Next step", "Следующий проверяемый шаг."),
        ],
    )


def context_value(candidate: Candidate, key: str) -> str:
    prefix = f"{key}:"
    for item in candidate.context:
        if item.startswith(prefix):
            return item.split(":", 1)[1].strip()
    return ""


def render_output_workbench_body(candidate: Candidate, action_path: Path | None) -> str:
    source_action = vault_wikilink(action_path, "source action") if action_path else ""
    factory = context_value(candidate, "factory") or candidate.source_ref
    practice_note = context_value(candidate, "practice_note")
    rows = output_workbench_rows(candidate.task_type)
    checklist = candidate.finish_checklist or [
        "Артефакт отвечает на один decision question.",
        "Есть evidence и явный критерий принятия решения.",
        "Можно перенести результат в homework/memo без устного контекста.",
    ]
    table_lines = ["| Field | Draft |", "| --- | --- |"]
    for field, prompt in rows:
        table_lines.append(f"| {field} | {prompt} |")
    return "\n".join(
        [
            f"# {candidate.title}",
            "",
            "> [!summary]",
            "> Это рабочий лист результата. Его цель - не хранить конспект, а заставить закрыть внешний deliverable: решение, метрику, memo, readout или case answer.",
            "",
            OUTPUT_WORKBENCH_START,
            "",
            "## Source",
            f"- action: {source_action or '-'}",
            f"- factory: {factory or '-'}",
            f"- practice_note: {practice_note or '-'}",
            f"- task_id: `{candidate.task_id}`",
            "",
            "## Fill This First",
            "- Decision question:",
            "- Minimum acceptable output:",
            "- Where this will be submitted or reused:",
            "",
            "## Template",
            "\n".join(table_lines),
            "",
            "## Evidence",
            "- ",
            "",
            "## Draft Output",
            "- ",
            "",
            "## Finish Checklist",
            *[f"- [ ] {item}" for item in checklist],
            "",
            "## Decision / Next Action",
            "- Decision:",
            "- Next action:",
            "",
            OUTPUT_WORKBENCH_END,
            "",
        ]
    )


def ensure_output_workbench_note(candidate: Candidate, action_path: Path | None) -> Path | None:
    if candidate.origin != "output-factory" or not candidate.workbench_note_path:
        return None
    path = Path(candidate.workbench_note_path)
    if path.exists():
        return path
    frontmatter = {
        "title": candidate.title,
        "kind": "output",
        "status": "draft",
        "origin": "personal-autopilot",
        "output_type": candidate.task_type,
        "domain": candidate.domain,
        "source_action": vault_wikilink(action_path, "source action") if action_path else "",
        "source_ref": candidate.source_ref,
        "practice_note": context_value(candidate, "practice_note"),
        "task_id": candidate.task_id,
        "date_created": now_local().strftime("%Y-%m-%d"),
        "updated_at": iso_now(),
        "tags": ["technical-product-management", "product-analytics", "output", "autopilot"],
    }
    write_text_atomic(path, dump_frontmatter(frontmatter) + render_output_workbench_body(candidate, action_path))
    return path


def output_minimum_finish(task_type: str) -> str:
    normalized = task_type.lower()
    values = {
        "metric charter": "decision, OEC, denominator, guardrails, decision rule",
        "product decision memo": "problem statement, evidence, hypothesis, metrics, decision",
        "business-model readout": "before/after model, data loop, monetization, failure mode",
        "leadership case answer": "symptom, model, intervention, metric",
    }
    return values.get(normalized, "decision, evidence, output, next action")


def output_draft_alias(candidate: Candidate) -> str:
    normalized = candidate.task_type.lower()
    if normalized == "metric charter":
        return "Metric charter - HSE product analytics"
    if normalized == "product decision memo":
        return "Avito product decision memo"
    if normalized == "business-model readout":
        return "Business-model transformation readout"
    if normalized == "leadership case answer":
        return "Leadership case answer"
    return candidate.title


def output_draft_status(path: Path | None) -> str:
    if path is None or not path.exists():
        return "missing"
    frontmatter = load_action_frontmatter(path)
    return str(frontmatter.get("status") or "draft")


def markdown_section(text: str, heading: str) -> str:
    pattern = re.compile(rf"^## {re.escape(heading)}\s*$", re.M)
    match = pattern.search(text)
    if not match:
        return ""
    start = match.end()
    next_heading = re.search(r"^##\s+", text[start:], re.M)
    end = start + next_heading.start() if next_heading else len(text)
    return text[start:end].strip()


def meaningful_section_lines(section: str) -> list[str]:
    ignored = {"", "-", "- ", "- Decision:", "- Next action:", "Decision:", "Next action:"}
    lines: list[str] = []
    for raw_line in section.splitlines():
        line = raw_line.strip()
        if line in ignored:
            continue
        if re.fullmatch(r"- \[[ xX]\] .+", line):
            continue
        lines.append(line)
    return lines


def required_label_has_value(section: str, label: str) -> bool:
    pattern = re.compile(rf"^\s*-?\s*{re.escape(label)}:[ \t]*(?P<value>[^\n]*)$", re.I | re.M)
    match = pattern.search(section)
    if not match:
        return False
    value = match.group("value").strip()
    return bool(value and value not in {"-", "—", "...", "todo", "tbd"})


def workbench_finish_complete(path: Path) -> tuple[bool, list[str]]:
    if not path.exists():
        return False, ["workbench_missing"]
    text = read_text(path)
    checklist = markdown_section(text, "Finish Checklist")
    if not checklist:
        return False, ["finish_checklist_missing"]
    unchecked = re.findall(r"^- \[ \] .+$", checklist, flags=re.M)
    checked = re.findall(r"^- \[[xX]\] .+$", checklist, flags=re.M)
    issues: list[str] = []
    if unchecked:
        issues.append(f"unchecked_items: {len(unchecked)}")
    if not checked:
        issues.append("no_checked_items")
    draft_output = markdown_section(text, "Draft Output")
    if not meaningful_section_lines(draft_output):
        issues.append("draft_output_missing")
    decision_section = markdown_section(text, "Decision / Next Action")
    if not required_label_has_value(decision_section, "Decision"):
        issues.append("decision_missing")
    if not required_label_has_value(decision_section, "Next action"):
        issues.append("next_action_missing")
    return not issues, issues


def render_output_workbench_index(output_candidates: list[Candidate], action_paths: dict[str, Path], workbench_paths: dict[str, Path]) -> str:
    frontmatter = {
        "title": "00 Output Workbench - active drafts",
        "kind": "index",
        "domain": "product-analytics",
        "status": "active",
        "origin": "personal-autopilot",
        "updated_at": iso_now(),
        "tags": ["product-analytics", "output", "workbench", "autopilot"],
    }
    lines = [
        "# 00 Output Workbench - active drafts",
        "",
        "> [!summary]",
        "> Рабочий стол для заполняемых output-черновиков. Здесь не нужно читать весь раздел: открыть один draft, заполнить минимальный результат, закрыть finish checklist.",
        "",
        "## Active drafts",
        "",
        "| Priority | Draft | Action | Status | Minimum finish |",
        "|---|---|---|---|---|",
    ]
    active = sorted(output_candidates, key=lambda candidate: candidate.priority, reverse=True)
    if active:
        for idx, candidate in enumerate(active, 1):
            draft_path = workbench_paths.get(candidate.task_id) or (Path(candidate.workbench_note_path) if candidate.workbench_note_path else None)
            action_path = action_paths.get(candidate.task_id)
            draft_link = vault_wikilink(draft_path, output_draft_alias(candidate)) if draft_path else candidate.title
            action_link = vault_wikilink(action_path, "action") if action_path else "-"
            status = output_draft_status(draft_path)
            lines.append(f"| {idx} | {draft_link} | {action_link} | `{status}` | {output_minimum_finish(candidate.task_type)} |")
    else:
        lines.append("| - | no active output drafts | - | - | - |")
    lines.extend(
        [
            "",
            "## Operating rule",
            "",
            "- Не создавать новый draft, пока один из active drafts не заполнен хотя бы до `Decision / Next Action`.",
            "- Не переносить задачу в `done`, пока в draft не закрыт `Finish Checklist`.",
            "- `done` требует непустые `Draft Output`, `Decision` и `Next action`; одних галочек недостаточно.",
            "- Если не хватает данных, писать caveat в `Evidence`, а не уходить в бесконечный поиск источников.",
            "- Если draft полезен для сдачи, перенести итоговый кусок в соответствующую practice/homework note.",
            "",
            "## Links",
            "",
            f"- {vault_wikilink(OUTPUT_FACTORY_NOTE, '19 Output artifact factory')}",
            f"- {vault_wikilink(AUTOPILOT_NOTE, '13 Личный автопилот')}",
            f"- {vault_wikilink(DAILY_ROOT / (now_local().strftime('%Y-%m-%d') + '.md'), 'today')}",
            "",
        ]
    )
    return dump_frontmatter(frontmatter) + "\n".join(lines)


def build_action_body(candidate: Candidate) -> str:
    deadline = candidate.deadline_at or "-"
    context_lines = [f"- origin: {candidate.origin}", f"- domain: {candidate.domain}", f"- deadline_at: {deadline}", f"- hard_deadline: {'true' if candidate.hard_deadline else 'false'}"]
    if candidate.source_ref:
        context_lines.append(f"- source_ref: {candidate.source_ref}")
    if candidate.source_url:
        context_lines.append(f"- source_url: {candidate.source_url}")
    if candidate.note_path:
        rel = str(Path(candidate.note_path).relative_to(VAULT_ROOT))
        context_lines.append(f"- source_note: [[{rel.replace('.md', '')}|capture note]]")
    workbench_link = candidate_workbench_link(candidate)
    if workbench_link:
        context_lines.append(f"- output_note: {workbench_link}")
    for item in candidate.context:
        context_lines.append(f"- {item}")
    start_step = candidate.next_action or fallback_next_action(candidate.title, candidate.origin)
    if workbench_link:
        start_step = f"Открыть {workbench_link} и заполнить первый пустой блок; затем: {start_step}"
    ugly_finish = [
        "Не улучшать задачу и не расширять scope.",
        "Закрыть только минимальный deliverable на сегодня.",
        "Если застрял на качестве, сдавать черновой, но законченный результат.",
    ]
    checklist = candidate.finish_checklist or [
        "Есть один законченный артефакт, а не набор фрагментов.",
        "Есть явный вывод или ответ по задаче.",
        "Статус обновлён честно, без ложного done.",
    ]
    return "\n".join(
        [
            ACTION_BODY_START,
            f"# {candidate.title}",
            "",
            "> [!summary]",
            "> Автопилот ведёт эту задачу как жёсткий operational unit: старт короткий, финиш явный, расширение scope запрещено.",
            "",
            section_block("Контекст", context_lines).rstrip(),
            "",
            section_block("2-minute start", [f"- {start_step}"]).rstrip(),
            "",
            section_block("Ugly finish mode", [f"- {item}" for item in ugly_finish]).rstrip(),
            "",
            section_block("Finish checklist", [f"- [ ] {item}" for item in checklist]).rstrip(),
            "",
            section_block("Signals", [f"- stall_profile: {candidate.stall_profile}", f"- energy_mode: {candidate.energy_mode}"]).rstrip(),
            "",
            "## Manual log",
            "- ",
            ACTION_BODY_END,
            "",
        ]
    )


def build_action_frontmatter(candidate: Candidate, existing: dict[str, Any], status: str, event_meta: dict[str, str]) -> dict[str, Any]:
    frontmatter: dict[str, Any] = {
        "title": candidate.title,
        "kind": "action",
        "status": status,
        "origin": candidate.origin,
        "domain": candidate.domain,
        "deadline_at": candidate.deadline_at or "",
        "hard_deadline": bool(candidate.hard_deadline),
        "energy_mode": candidate.energy_mode,
        "stall_profile": candidate.stall_profile,
        "next_action": candidate.next_action or fallback_next_action(candidate.title, candidate.origin),
        "finish_checklist": candidate.finish_checklist,
        "last_progress_at": existing.get("last_progress_at") or "",
        "calendar_event_id": event_meta.get("calendar_event_id", existing.get("calendar_event_id", "")),
        "telegram_message_key": existing.get("telegram_message_key") or "",
        "source_ref": candidate.source_ref,
        "source_url": candidate.source_url,
        "route_id": candidate.route_id,
        "task_type": candidate.task_type,
        "workbench_note_path": candidate.workbench_note_path,
        "task_id": candidate.task_id,
        "updated_at": iso_now(),
        "date_created": existing.get("date_created") or now_local().strftime("%Y-%m-%d"),
        "tags": ["technical-product-management", "autopilot", "action"],
    }
    if not frontmatter["last_progress_at"] and status in {"in-progress", "committed"}:
        frontmatter["last_progress_at"] = ""
    return frontmatter


def write_action_note(candidate: Candidate, registry: dict[str, Any], event_meta: dict[str, str], selected_ids: set[str]) -> tuple[Path, str]:
    path = ensure_action_path(candidate.task_id, registry, candidate.title)
    existing_frontmatter = load_action_frontmatter(path)
    existing_text = read_text(path)
    _, existing_body = split_frontmatter(existing_text) if existing_text else ({}, "")
    current_status = str(existing_frontmatter.get("status", "backlog")).strip()
    status = "committed" if candidate.task_id in selected_ids else "backlog"
    if current_status == "blocked" and candidate.task_id in selected_ids:
        status = "blocked"
    if current_status == "in-progress" and candidate.task_id in selected_ids:
        status = "in-progress"
    if current_status in {"done", "dropped"}:
        status = current_status
    body = build_action_body(candidate)
    manual_tail = ""
    if ACTION_BODY_END in existing_body:
        manual_tail = existing_body.split(ACTION_BODY_END, 1)[1].lstrip("\n")
    if manual_tail:
        body = body.rstrip() + "\n" + manual_tail
    frontmatter = build_action_frontmatter(candidate, existing_frontmatter, status, event_meta)
    write_text_atomic(path, dump_frontmatter(frontmatter) + body)
    registry["actions"][candidate.task_id] = {
        "note_path": str(path),
        "title": candidate.title,
        "origin": candidate.origin,
        "workbench_note_path": candidate.workbench_note_path,
        "updated_at": iso_now(),
    }
    return path, status


def replace_marker_block(text: str, block: str) -> str:
    wrapped = f"{AUTOPILOT_START}\n{block.rstrip()}\n{AUTOPILOT_END}"
    if AUTOPILOT_START in text and AUTOPILOT_END in text:
        pattern = re.compile(re.escape(AUTOPILOT_START) + r".*?" + re.escape(AUTOPILOT_END), re.S)
        return pattern.sub(wrapped, text)
    lines = text.splitlines()
    insert_at = 0
    for idx, line in enumerate(lines):
        if line.startswith("# "):
            insert_at = idx + 1
            break
    updated = lines[:insert_at] + ["", wrapped, ""] + lines[insert_at:]
    return "\n".join(updated).rstrip() + "\n"


def ensure_daily_note(day: datetime) -> Path:
    path = DAILY_ROOT / f"{day.strftime('%Y-%m-%d')}.md"
    if path.exists():
        return path
    title = day.strftime("%Y-%m-%d")
    body = textwrap.dedent(
        f"""\
        ---
        title: "{title}"
        kind: "daily"
        domain: "cross-domain"
        status: "active"
        date_created: {title}
        tags:
          - technical-product-management
          - daily
        ---

        # {day.strftime('%Y-%m-%d, %A')}

        ## Today focus
        - Domain:
        - Main note:
        - Practice:

        ## Focus
        - 

        ## Experiments
        - 

        ## Decisions
        - 

        ## Notes
        - 

        ## Tasks
        - [ ] 
        """
    )
    write_text_atomic(path, body)
    return path


def ensure_weekly_note(day: datetime) -> Path:
    iso_year, iso_week, _ = day.isocalendar()
    title = f"{iso_year}-W{iso_week:02d}"
    path = WEEKLY_ROOT / f"{title}.md"
    if path.exists():
        return path
    body = textwrap.dedent(
        f"""\
        ---
        title: "{title}"
        kind: "review"
        domain: "cross-domain"
        status: "active"
        date_created: {day.strftime('%Y-%m-%d')}
        tags:
          - technical-product-management
          - weekly
          - review
        ---

        # {title}

        > [!summary]
        > Еженедельный обзор обучения и прогресса.

        ## Completed
        - 

        ## In Progress
        - 

        ## Stuck / unclear
        - 

        ## Move to review
        - 

        ## Next week focus
        - 

        ## Decisions
        - 
        """
    )
    write_text_atomic(path, body)
    return path


def build_daily_block(tasks: list[Candidate], stale: list[Candidate], suppressed: list[Candidate], phase: str) -> str:
    lines = ["## Autopilot", f"- last_run: {iso_now()}", f"- phase: {phase}", ""]
    lines.append("### Mandatory 3")
    for task in tasks:
        output_link = candidate_workbench_link(task)
        output_suffix = f" -> {output_link}" if output_link else ""
        lines.append(f"- [ ] {task.title}{output_suffix} -> {task.next_action}")
    lines.append("")
    lines.append("### 2-minute start")
    for task in tasks:
        output_link = candidate_workbench_link(task)
        prefix = f"{output_link}: " if output_link else ""
        lines.append(f"- {task.title}: {prefix}{task.next_action}")
    lines.append("")
    lines.append("### Finish protocol")
    lines.extend(
        [
            "- Не расширять scope.",
            "- Не объявлять done без закрытого checklist.",
            "- Если застрял на качестве, сдавать ugly-but-finished.",
            "- Каждый учебный task должен закончиться внешним output: memo, metric charter, experiment brief, tracking plan или case answer.",
        ]
    )
    if stale:
        lines.append("")
        lines.append("### Escalations if ignored")
        for task in stale[:3]:
            lines.append(f"- {task.title}: carry-over уже завис, нужно либо начать, либо честно перевести в backlog/blocked.")
    if suppressed:
        lines.append("")
        lines.append("### Review suppressed")
        for task in suppressed[:3]:
            lines.append(f"- {task.title}")
    return "\n".join(lines) + "\n"


def build_weekly_block(open_tasks: list[Candidate], stale: list[Candidate], done_count: int) -> str:
    def count_by_profile(items: list[Candidate], name: str) -> int:
        return sum(1 for item in items if item.stall_profile == name)

    lines = [
        "## Autopilot Patterns",
        f"- done_this_week: {done_count}",
        f"- open_now: {len(open_tasks)}",
        f"- stale_now: {len(stale)}",
        "",
        "### Где был риск срыва",
        f"- 30% / novelty drop: {count_by_profile(stale, 'start30')}",
        f"- 80% / perfection panic: {count_by_profile(stale, 'perfection80')}",
        f"- 85-90% / false finish: {count_by_profile(stale, 'false_finish90')}",
        "",
        "### Что автоматизировать ещё сильнее",
        "- Всё, что повторяется как fetch/разбор/source discovery, нужно переводить в capture-first pipeline.",
        "- Всё, что регулярно зависает на финише, нужно вести через action-note с checklist, а не через обычную note.",
    ]
    return "\n".join(lines) + "\n"


def queue_counts(root: Path, names: list[str]) -> dict[str, int]:
    result: dict[str, int] = {}
    for name in names:
        path = root / name
        result[name] = len(list(path.glob("*.json"))) if path.exists() else 0
    return result


def launchd_health(label: str) -> str:
    command = ["launchctl", "print", f"gui/{os.getuid()}/{label}"]
    result = subprocess.run(command, capture_output=True, text=True)
    return "running" if result.returncode == 0 else "missing"


def collect_queue_health() -> list[QueueHealth]:
    health = [
        QueueHealth(
            name="codex-automation-queue",
            counts=queue_counts(AUTOMATION_QUEUE_ROOT, ["inbox", "processing", "failed", "done"]),
            launchd_status=launchd_health("com.pernya.codex-automation-queue"),
        ),
        QueueHealth(
            name="local-stt",
            counts=queue_counts(LOCAL_STT_QUEUE_ROOT / "queue", ["inbox", "processing", "failed", "done"]),
            launchd_status=launchd_health("com.pernya.local-stt-request-consumer"),
        ),
        QueueHealth(
            name="personal-autopilot",
            counts=queue_counts(STATE_ROOT.parent, ["state"]),
            launchd_status=launchd_health(LAUNCHD_LABEL),
        ),
        QueueHealth(
            name="telegram-control-plane",
            counts=queue_counts(AUTOMATION_QUEUE_ROOT / "telegram_control_plane", ["state"]),
            launchd_status=launchd_health(TELEGRAM_CONTROL_LAUNCHD_LABEL),
        ),
    ]
    for item in health:
        item.degraded = item.launchd_status != "running" or any(value > 0 for key, value in item.counts.items() if key == "failed")
    return health


def send_telegram_message(env: dict[str, str], text: str, phase: str, dry_run: bool, reply_markup: dict[str, Any] | None = None, topic_name: str = "Autopilot") -> dict[str, Any]:
    TELEGRAM_OUTBOX.mkdir(parents=True, exist_ok=True)
    outbox_path = TELEGRAM_OUTBOX / f"{now_local().strftime('%Y-%m-%d')}-{slugify(topic_name, 24)}-{phase}.md"
    write_text_atomic(outbox_path, text.rstrip() + "\n")
    markup_path = TELEGRAM_OUTBOX / f"{now_local().strftime('%Y-%m-%d')}-{slugify(topic_name, 24)}-{phase}.reply_markup.json"
    if reply_markup:
        write_json(markup_path, reply_markup)
    token = env.get("TELEGRAM_BOT_TOKEN", "")
    chat_id = env.get("AUTOPILOT_TELEGRAM_FORUM_CHAT_ID") or env.get("AUTOPILOT_TELEGRAM_CHAT_ID") or env.get("TELEGRAM_ALLOWED_USER_ID", "")
    if not token or not chat_id:
        return {"status": "degraded", "reason": "missing-telegram-config", "outbox": str(outbox_path)}
    if dry_run:
        return {"status": "dry-run", "outbox": str(outbox_path), "reply_markup": str(markup_path) if reply_markup else "", "chat_id": chat_id}
    if control_plane_send_message is not None:
        result = control_plane_send_message(env, text, topic_name=topic_name, dry_run=dry_run, reply_markup=reply_markup)
        result["outbox"] = str(outbox_path)
        if reply_markup:
            result["reply_markup"] = str(markup_path)
        return result
    payload = {"chat_id": chat_id, "text": text, "disable_web_page_preview": "true"}
    if reply_markup:
        payload["reply_markup"] = json.dumps(reply_markup, ensure_ascii=False)
    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=payload,
        timeout=30,
    )
    payload = response.json() if response.headers.get("content-type", "").startswith("application/json") else {"ok": False, "status_code": response.status_code}
    status = "sent" if response.ok and payload.get("ok") else "degraded"
    return {"status": status, "outbox": str(outbox_path), "chat_id": chat_id, "response": payload}


def dispatch_phase(current: datetime) -> str:
    hour = current.hour
    if 7 <= hour <= 11:
        return "morning"
    if 12 <= hour <= 17:
        return "midday"
    return "evening"


def telegram_button(text: str, callback_data: str) -> dict[str, str]:
    return {"text": text, "callback_data": callback_data[:64]}


def configured_ucp_webapp_button() -> list[dict[str, Any]]:
    env = load_env()
    url = (env.get("UCP_WEBAPP_URL") or env.get("TELEGRAM_WEBAPP_URL") or "").strip()
    if not url:
        return []
    if env.get("UCP_WEBAPP_USE_WEB_APP_BUTTON", "").strip() == "1":
        return [{"text": "Открыть базу знаний", "web_app": {"url": url}}]
    return [{"text": "Открыть базу знаний", "url": url}]


def build_telegram_reply_markup(tasks: list[Candidate], suppressed: list[Candidate]) -> dict[str, Any]:
    rows: list[list[dict[str, str]]] = []
    for idx, task in enumerate(tasks[:3], 1):
        rows.append(
            [
                telegram_button(f"{idx} Начать", f"ap:start:{task.task_id}"),
                telegram_button("Открыть", f"ap:open:{task.task_id}"),
                telegram_button("Готово", f"ap:done:{task.task_id}"),
            ]
        )
        rows.append(
            [
                telegram_button("Отложить", f"ap:snooze:{task.task_id}"),
                telegram_button("Заблокировано", f"ap:block:{task.task_id}"),
            ]
        )
    return {"inline_keyboard": rows}


def telegram_topic_for_task(task: Candidate) -> str:
    title = task.title.lower()
    task_type = task.task_type.lower()
    route_id = task.route_id.lower()
    domain = task.domain.lower()
    joined = " ".join([title, task_type, route_id, domain])
    if task.origin == "review":
        return "Повторение"
    if "лидер" in joined or "leadership" in joined:
        return "Лидерство"
    if "avito" in joined or "авито" in joined or "муцп" in joined or "модели управления" in joined or "decision memo" in joined:
        return "МУЦП и Avito"
    if "цбм" in joined or "цифровые бизнес" in joined or "business-model" in joined or "business model" in joined:
        return "Цифровые бизнес-модели"
    if "техноброкер" in joined:
        return "Техноброкер"
    if "product analytics" in joined or "продуктовая аналитика" in joined or "metric charter" in joined or "метрик" in joined:
        return "Продуктовая аналитика"
    if task.origin == "hse-assignment" or task.hard_deadline:
        return "Задания и дедлайны"
    return "Задания и дедлайны"


def human_task_title(task: Candidate) -> str:
    title = task.title
    replacements = {
        "Output:": "Результат:",
        "Product analytics": "Продуктовая аналитика",
        "metric charter": "карта метрики",
        "HSE assignment": "задание HSE",
        "product decision memo": "записка по продуктовому решению",
        "business-model transformation readout": "разбор трансформации бизнес-модели",
    }
    for source, target in replacements.items():
        title = title.replace(source, target)
    return title


def group_tasks_by_telegram_topic(tasks: list[Candidate]) -> dict[str, list[Candidate]]:
    groups: dict[str, list[Candidate]] = {}
    for task in tasks:
        groups.setdefault(telegram_topic_for_task(task), []).append(task)
    return groups


def build_review_menu_text(suppressed: list[Candidate]) -> str:
    lines = [
        "Меню повторения",
        "",
        "Как пользоваться:",
        "- Выбери дисциплину кнопкой ниже.",
        "- Бот пришлёт карточку в режиме пропуска: в объяснении скрыто ключевое слово.",
        "- Варианты берутся из этой же дисциплины и ближайшего контекста источника.",
        "- Нажимай `Ответ А/Б/В/Г`, `Не знаю`, `Показать ответ` или `Позже`.",
        "- После ответа бот сам пришлёт следующую карточку.",
        "- Ничего писать командами не нужно.",
        "- Ответы и слабые места сохраняются в Obsidian.",
    ]
    if suppressed:
        lines.extend(["", "Сегодня автопилот отложил повторение из-за практических задач:"])
        for task in suppressed[:3]:
            lines.append(f"- {task.title.replace('Review: ', '')}")
    return "\n".join(lines)


def build_review_menu_markup(suppressed: list[Candidate]) -> dict[str, Any]:
    rows: list[list[dict[str, Any]]] = []
    webapp_button = configured_ucp_webapp_button()
    if webapp_button:
        rows.append(webapp_button)
    rows.extend(
        [
            [telegram_button("Продуктовая аналитика", "rv:start:pa:5"), telegram_button("МУЦП", "rv:start:mucp:5")],
            [telegram_button("Цифровые бизнес-модели", "rv:start:dbm:5"), telegram_button("Лидерство", "rv:start:leadership:5")],
            [telegram_button("Техноброкер", "rv:start:technobroker:5"), telegram_button("Маркетинг", "rv:start:marketing:5")],
            [telegram_button("Исследования", "rv:start:research:5"), telegram_button("Общая база продукта", "rv:start:product-base:5")],
            [telegram_button("10 карточек: продуктовая аналитика", "rv:start:pa:10")],
            [telegram_button("Настройки повторения", "rv:settings")],
        ]
    )
    return {"inline_keyboard": rows}


def build_telegram_text(tasks: list[Candidate], stale: list[Candidate], suppressed: list[Candidate], phase: str) -> str:
    phase_title = {"morning": "Утренний запуск", "midday": "Полуденная эскалация", "evening": "Вечерний closeout"}.get(phase, phase)
    lines = [
        phase_title,
        "",
        "Что это значит:",
        "- Mandatory 3 — не список для чтения, а 3 результата, которые автопилот считает важнее повторения.",
        "- Review suppressed — повторение временно отложено, чтобы не вытеснить практический output.",
        "- Кнопки ниже делают то же, что команды, но без ручного ввода task-id.",
        "",
        "Mandatory 3:",
    ]
    for task in tasks:
        lines.append(f"- {task.task_id}: {task.title}")
        lines.append(f"  start: {task.next_action}")
        if task.deadline_at:
            lines.append(f"  deadline: {task.deadline_at}")
    if stale:
        lines.append("")
        lines.append("Stale / escalated:")
        for task in stale[:3]:
            lines.append(f"- {task.task_id}: {task.title}")
    if suppressed:
        lines.append("")
        lines.append("Review suppressed:")
        for task in suppressed[:3]:
            lines.append(f"- {task.title}")
    lines.append("")
    lines.append("Команды:")
    lines.append("/start <task-id>")
    lines.append("/done <task-id>")
    lines.append("/block <task-id>")
    lines.append("/snooze <task-id>")
    lines.append("/drop <task-id>")
    return "\n".join(lines)


def build_topic_telegram_text(topic_name: str, tasks: list[Candidate], stale: list[Candidate], phase: str) -> str:
    phase_title = {"morning": "Утренний запуск", "midday": "Полуденная проверка", "evening": "Вечернее закрытие"}.get(phase, phase)
    lines = [
        phase_title,
        f"Тема: {topic_name}",
        "",
        "Что это значит:",
        "- Это не общий отчёт, а рабочий блок именно по этой дисциплине/работе.",
        "- Нажимай кнопки под сообщением; команды руками вводить не нужно.",
        "- `Готово` не закроет задачу, если в Obsidian не заполнен результат и финальный чеклист.",
        "",
        "Что сделать:",
    ]
    if not tasks:
        lines.append("- Сейчас нет обязательных задач в этой теме.")
    for idx, task in enumerate(tasks, 1):
        lines.append(f"{idx}. {human_task_title(task)}")
        if task.next_action:
            lines.append(f"   Первый шаг: {task.next_action}")
        if task.finish_checklist:
            checklist = "; ".join(task.finish_checklist[:3])
            lines.append(f"   Проверка финиша: {checklist}")
        if task.deadline_at:
            lines.append(f"   Срок: {task.deadline_at}")
    topic_stale = [task for task in stale if telegram_topic_for_task(task) == topic_name]
    if topic_stale:
        lines.extend(["", "Зависло / требует решения:"])
        for task in topic_stale[:3]:
            lines.append(f"- {human_task_title(task)}")
    lines.extend(["", "Повторение и карточки вынесены отдельно в тему `Повторение`."])
    return "\n".join(lines)


def load_dispatch_state() -> dict[str, Any]:
    state = load_json(DISPATCH_STATE_PATH, {})
    if not isinstance(state, dict):
        state = {}
    return state


def message_signature(tasks: list[Candidate], phase: str) -> str:
    seed = "|".join([phase] + [task.task_id for task in tasks])
    return hashlib.sha1(seed.encode("utf-8")).hexdigest()


def maybe_dispatch_telegram(env: dict[str, str], tasks: list[Candidate], stale: list[Candidate], suppressed: list[Candidate], phase: str, dry_run: bool, force_dispatch: bool) -> dict[str, Any]:
    state = load_dispatch_state()
    today = now_local().strftime("%Y-%m-%d")
    signature = message_signature(tasks, phase)
    sent_for_phase = state.get(today, {}).get(phase)
    if sent_for_phase == signature and not force_dispatch:
        return {"status": "skipped", "reason": "already-sent", "phase": phase}
    topic_groups = group_tasks_by_telegram_topic(tasks)
    results: dict[str, Any] = {}
    for topic_name, topic_tasks in topic_groups.items():
        text = build_topic_telegram_text(topic_name, topic_tasks, stale, phase)
        reply_markup = build_telegram_reply_markup(topic_tasks, suppressed)
        topic_phase = f"{phase}-{slugify(topic_name, 20)}"
        results[topic_name] = send_telegram_message(env, text, topic_phase, dry_run, reply_markup=reply_markup, topic_name=topic_name)
    statuses = [str(result.get("status", "degraded")) for result in results.values()]
    if not statuses:
        result = send_telegram_message(env, build_topic_telegram_text("Задания и дедлайны", [], stale, phase), phase, dry_run, reply_markup=None, topic_name="Задания и дедлайны")
        statuses = [str(result.get("status", "degraded"))]
        results["Задания и дедлайны"] = result
    sent_like = {"sent", "dry-run", "dm-fallback"}
    if any(status in sent_like for status in statuses):
        state.setdefault(today, {})[phase] = signature
        write_json(DISPATCH_STATE_PATH, state)
    if all(status == "dry-run" for status in statuses):
        aggregate = "dry-run"
    elif all(status == "sent" for status in statuses):
        aggregate = "sent"
    elif any(status == "sent" for status in statuses):
        aggregate = "partial"
    elif any(status == "dm-fallback" for status in statuses):
        aggregate = "dm-fallback"
    else:
        aggregate = "degraded"
    return {"status": aggregate, "phase": phase, "topics": results}


def maybe_dispatch_review_menu(env: dict[str, str], suppressed: list[Candidate], dry_run: bool, force_dispatch: bool) -> dict[str, Any]:
    state = load_dispatch_state()
    today = now_local().strftime("%Y-%m-%d")
    signature = hashlib.sha1(("review-menu|" + "|".join(task.task_id for task in suppressed[:5])).encode("utf-8")).hexdigest()
    sent_for_day = state.get(today, {}).get("review-menu")
    if sent_for_day == signature and not force_dispatch:
        return {"status": "skipped", "reason": "already-sent", "topic_name": "Повторение"}
    text = build_review_menu_text(suppressed)
    reply_markup = build_review_menu_markup(suppressed)
    result = send_telegram_message(env, text, phase="review-menu", dry_run=dry_run, reply_markup=reply_markup, topic_name="Повторение")
    if result.get("status") in {"sent", "dry-run", "dm-fallback"}:
        state.setdefault(today, {})["review-menu"] = signature
        write_json(DISPATCH_STATE_PATH, state)
    return result


def send_telegram_reply(env: dict[str, str], chat_id: str, text: str, reply_to_message_id: str = "", message_thread_id: str = "") -> dict[str, Any]:
    if control_plane_send_reply is not None:
        return control_plane_send_reply(
            env,
            chat_id=chat_id,
            text=text,
            reply_to_message_id=reply_to_message_id,
            message_thread_id=message_thread_id,
            dry_run=False,
        )
    token = env.get("TELEGRAM_BOT_TOKEN", "")
    if not token or not chat_id:
        return {"status": "degraded", "reason": "missing-telegram-config"}
    payload = {"chat_id": chat_id, "text": text, "disable_web_page_preview": "true"}
    if reply_to_message_id:
        payload["reply_parameters"] = json.dumps({"message_id": safe_int(reply_to_message_id)}, ensure_ascii=False)
    if message_thread_id:
        payload["message_thread_id"] = message_thread_id
    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=payload,
        timeout=30,
    )
    result = response.json() if response.headers.get("content-type", "").startswith("application/json") else {"ok": False}
    return {"status": "sent" if response.ok and result.get("ok") else "degraded", "response": result}


def poll_telegram_commands(env: dict[str, str], dry_run: bool) -> list[dict[str, Any]]:
    token = env.get("TELEGRAM_BOT_TOKEN", "")
    if not token:
        return []
    webhook_info = requests.get(
        f"https://api.telegram.org/bot{token}/getWebhookInfo",
        timeout=30,
    )
    webhook_payload = webhook_info.json() if webhook_info.headers.get("content-type", "").startswith("application/json") else {}
    webhook_url = str((webhook_payload.get("result") or {}).get("url") or "").strip()
    if webhook_url:
        return [{"status": "webhook-mode", "reason": webhook_url}]
    allowed_user = str(env.get("TELEGRAM_ALLOWED_USER_ID", "")).strip()
    allowed_chats = {
        value.strip()
        for value in (
            env.get("AUTOPILOT_TELEGRAM_FORUM_CHAT_ID", ""),
            env.get("AUTOPILOT_TELEGRAM_CHAT_ID", ""),
            env.get("TELEGRAM_ALLOWED_USER_ID", ""),
        )
        if value and value.strip()
    }
    state = load_json(TELEGRAM_UPDATES_STATE_PATH, {})
    offset = safe_int(state.get("offset"), 0)
    response = requests.get(
        f"https://api.telegram.org/bot{token}/getUpdates",
        params={"timeout": 1, "offset": offset},
        timeout=30,
    )
    payload = response.json() if response.headers.get("content-type", "").startswith("application/json") else {"ok": False, "result": []}
    if not response.ok or not payload.get("ok"):
        return [{"status": "degraded", "reason": "getUpdates-failed"}]
    results: list[dict[str, Any]] = []
    max_update = offset
    for item in payload.get("result", []):
        update_id = safe_int(item.get("update_id"), offset)
        max_update = max(max_update, update_id + 1)
        callback_query = item.get("callback_query") or {}
        if callback_query:
            data = str(callback_query.get("data") or "").strip()
            message = callback_query.get("message") or {}
            from_id = str((callback_query.get("from") or {}).get("id") or "")
            chat_id = str((message.get("chat") or {}).get("id") or "")
            message_id = str(message.get("message_id") or "")
            message_thread_id = str(message.get("message_thread_id") or "")
            if allowed_user and from_id != allowed_user:
                continue
            if allowed_chats and chat_id not in allowed_chats:
                continue
            if dry_run:
                results.append({"status": "dry-run", "callback_data": data, "chat_id": chat_id})
                continue
            try:
                command_result = handle_callback(data)
                send_telegram_reply(env, chat_id, str(command_result.get("reply_text") or command_result), reply_to_message_id=message_id, message_thread_id=message_thread_id)
                results.append({"status": "applied", "callback_data": data, "result": command_result})
            except Exception as exc:  # noqa: BLE001
                send_telegram_reply(env, chat_id, f"Действие не выполнено: {exc}", reply_to_message_id=message_id, message_thread_id=message_thread_id)
                results.append({"status": "failed", "callback_data": data, "error": str(exc)})
            continue
        message = item.get("message") or item.get("edited_message") or {}
        text = str(message.get("text") or "").strip()
        if not text.startswith("/"):
            continue
        from_id = str((message.get("from") or {}).get("id") or "")
        chat_id = str((message.get("chat") or {}).get("id") or "")
        message_id = str(message.get("message_id") or "")
        message_thread_id = str(message.get("message_thread_id") or "")
        if allowed_user and from_id != allowed_user:
            continue
        if allowed_chats and chat_id not in allowed_chats:
            continue
        if not re.match(r"^/(start|done|block|snooze|drop)\s+ap-[A-Za-z0-9]+\s*$", text):
            continue
        if dry_run:
            results.append({"status": "dry-run", "command": text, "chat_id": chat_id})
            continue
        try:
            command_result = handle_command(text)
            ack = f"{command_result['task_id']} -> {command_result['status']}"
            send_telegram_reply(env, chat_id, ack, reply_to_message_id=message_id, message_thread_id=message_thread_id)
            results.append({"status": "applied", "command": text, "result": command_result})
        except Exception as exc:  # noqa: BLE001
            error_text = f"command failed: {exc}"
            send_telegram_reply(env, chat_id, error_text, reply_to_message_id=message_id, message_thread_id=message_thread_id)
            results.append({"status": "failed", "command": text, "error": str(exc)})
    write_json(TELEGRAM_UPDATES_STATE_PATH, {"offset": max_update, "updated_at": iso_now()})
    return results


def review_scope_title(scope: str) -> str:
    return REVIEW_SCOPE_TITLES.get(scope.lower().strip(), scope)


def discipline_review_root(discipline: str) -> Path:
    return TPM_ROOT / "ВШЭ" / discipline


def flashcard_deck_paths(scope: str) -> list[Path]:
    scope = scope.lower().strip() or "pa"
    if scope in DISCIPLINE_REVIEW_SCOPES:
        roots = [discipline_review_root(DISCIPLINE_REVIEW_SCOPES[scope])]
    elif scope == "product-base":
        roots = [PRODUCT_ANALYTICS_ROOT / "90 Сервисные материалы" / "95 Flashcards"]
    elif scope == "all-product":
        roots = [discipline_review_root(discipline) for discipline in DISCIPLINE_REVIEW_SCOPES.values()]
    elif scope == "tpm":
        roots = [TPM_ROOT]
    else:
        roots = [discipline_review_root(DISCIPLINE_REVIEW_SCOPES["pa"])]
    paths: list[Path] = []
    for root in roots:
        if root.exists():
            paths.extend(path for path in root.rglob("95 Термины*.md") if path.is_file())
    if not paths and scope in DISCIPLINE_REVIEW_SCOPES:
        fallback_root = PRODUCT_ANALYTICS_ROOT / "90 Сервисные материалы" / "95 Flashcards"
        if fallback_root.exists():
            paths.extend(path for path in fallback_root.rglob("95 Термины*.md") if path.is_file())
    return sorted(set(paths))


def flashcard_subject_from_path(path: Path, frontmatter: dict[str, Any]) -> str:
    parts = list(path.parts)
    if "ВШЭ" in parts:
        idx = parts.index("ВШЭ")
        if idx + 1 < len(parts):
            return parts[idx + 1]
    if "Бауманка" in parts:
        idx = parts.index("Бауманка")
        if idx + 1 < len(parts):
            return parts[idx + 1]
    if "95 Flashcards" in parts:
        return "Общая база продукта"
    value = str(frontmatter.get("module") or frontmatter.get("domain") or path.parent.parent.name).strip()
    return value or path.parent.parent.name


def parse_flashcard_cards(path: Path) -> list[dict[str, str]]:
    cards: list[dict[str, str]] = []
    text = read_text(path)
    frontmatter, _ = split_frontmatter(text)
    subject = flashcard_subject_from_path(path, frontmatter)
    topic = str(frontmatter.get("title") or path.stem).replace("95 Термины - ", "").strip()
    source_docs = frontmatter.get("source_docs") or []
    if isinstance(source_docs, str):
        source_docs = [source_docs]
    if not isinstance(source_docs, list):
        source_docs = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("|") or line.startswith("#") or "::" not in line:
            continue
        term, answer = line.split("::", 1)
        term = term.strip()
        answer = answer.strip()
        if not term or not answer:
            continue
        cards.append(
            {
                "term": term,
                "answer": answer,
                "source": str(path),
                "source_link": vault_wikilink(path, path.stem),
                "subject": subject,
                "topic": topic,
                "source_docs": [str(item) for item in source_docs if str(item).strip()],
            }
        )
    return cards


def select_flashcards_for_review(scope: str, limit: int) -> list[dict[str, str]]:
    cards: list[dict[str, str]] = []
    for path in flashcard_deck_paths(scope):
        cards.extend(parse_flashcard_cards(path))
    today = now_local().strftime("%Y-%m-%d")
    cards.sort(key=lambda card: hashlib.sha1(f"{today}|{scope}|{card['source']}|{card['term']}".encode("utf-8")).hexdigest())
    return cards[: max(1, min(limit, 20))]


def clean_review_text(text: str) -> str:
    text = re.sub(r"\[\[([^|\]]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"[*_#>|]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def review_source_paths(card: dict[str, Any]) -> list[Path]:
    paths: list[Path] = []
    source = str(card.get("source") or "").strip()
    if source:
        paths.append(Path(source))
    source_docs = card.get("source_docs") or []
    if isinstance(source_docs, str):
        source_docs = [source_docs]
    if isinstance(source_docs, list):
        for item in source_docs:
            value = str(item).strip()
            if not value:
                continue
            path = Path(value)
            paths.append(path if path.is_absolute() else VAULT_ROOT / path)
    unique: list[Path] = []
    seen: set[str] = set()
    for path in paths:
        try:
            resolved = path.resolve()
        except FileNotFoundError:
            resolved = path
        key = str(resolved)
        if key not in seen and path.exists() and path.is_file():
            unique.append(path)
            seen.add(key)
    return unique


def review_context_text(card: dict[str, Any], max_chars: int = 120_000) -> str:
    chunks = [str(card.get("answer") or ""), str(card.get("term") or "")]
    for path in review_source_paths(card):
        chunks.append(read_text(path)[:max_chars])
    return clean_review_text("\n".join(chunks))[:max_chars]


def review_tokens(text: str) -> list[str]:
    return re.findall(r"[A-Za-zА-Яа-яЁё][A-Za-zА-Яа-яЁё0-9+.-]*(?:-[A-Za-zА-Яа-яЁё0-9+.-]+)?", clean_review_text(text))


def normalize_review_token(token: str) -> str:
    return token.strip(".,;:!?()[]{}«»\"'").replace("ё", "е")


def display_review_token(token: str) -> str:
    return token.strip(".,;:!?()[]{}«»\"'")


def is_review_acronym(token: str) -> bool:
    return bool(re.fullmatch(r"[A-ZА-ЯЁ0-9]{2,10}", token.strip()))


def is_meaningful_review_token(token: str) -> bool:
    token = normalize_review_token(token)
    if not token or token.lower() in REVIEW_STOPWORDS:
        return False
    if token.isdigit():
        return False
    if len(token) < 4 and not is_review_acronym(token):
        return False
    if len(token) > 34:
        return False
    return bool(re.search(r"[A-Za-zА-Яа-яЁё]", token))


def review_token_script(token: str) -> str:
    if re.search(r"[А-Яа-яЁё]", token):
        return "cyrillic"
    if re.search(r"[A-Za-z]", token):
        return "latin"
    return "mixed"


def choose_cloze_target(card: dict[str, Any]) -> str:
    answer = str(card.get("answer") or "").strip()
    term_words = {normalize_review_token(token).lower() for token in review_tokens(str(card.get("term") or ""))}
    scored: list[tuple[int, str]] = []
    for raw_token in review_tokens(answer):
        token = display_review_token(raw_token)
        normalized = normalize_review_token(token)
        if not is_meaningful_review_token(normalized):
            continue
        lower = normalized.lower()
        score = len(normalized)
        if is_review_acronym(normalized):
            score += 14
        if re.search(r"\d", normalized):
            score += 4
        if re.search(r"[A-ZА-ЯЁ]", token[:1]):
            score += 2
        if lower in term_words:
            score -= 10
        if lower in {"метрика", "данные", "продукт", "пользователь", "пользователя"}:
            score -= 4
        scored.append((score, token))
    if scored:
        scored.sort(key=lambda item: (-item[0], item[1].lower()))
        return scored[0][1]
    fallback_tokens = [display_review_token(token) for token in review_tokens(answer) if display_review_token(token)]
    return fallback_tokens[0] if fallback_tokens else str(card.get("term") or "ответ").strip()


def cloze_text(answer: str, target: str) -> str:
    answer = clean_review_text(answer)
    if not answer or not target:
        return answer
    pattern = re.compile(re.escape(target), re.I)
    if pattern.search(answer):
        return pattern.sub("____", answer, count=1)
    return answer.replace(target, "____", 1)


def option_matches_target_shape(option: str, target: str) -> bool:
    if not is_meaningful_review_token(option):
        return False
    if is_review_acronym(target):
        if not is_review_acronym(option):
            return False
        if review_token_script(option) != review_token_script(target):
            return False
        if not re.search(r"\d", target) and re.search(r"\d", option):
            return False
        if len(option) > max(6, len(target) + 2):
            return False
        return True
    if is_review_acronym(option):
        return False
    if target[:1].isupper() and not option[:1].isupper():
        return False
    return review_token_script(option) == review_token_script(target)


def same_source_option_pool(card: dict[str, Any], cards: list[dict[str, Any]], target: str) -> list[str]:
    target_lower = target.lower()
    same_source = str(card.get("source") or "")
    chunks: list[str] = []
    if is_review_acronym(target) and same_source:
        source_path = Path(same_source)
        if source_path.exists() and source_path.is_file():
            chunks.append(read_text(source_path))
    else:
        chunks.append(review_context_text(card))
    for other in cards:
        if str(other.get("source") or "") == same_source:
            chunks.append(str(other.get("term") or ""))
            chunks.append(str(other.get("answer") or ""))
    pool: list[str] = []
    seen: set[str] = {target_lower}
    for raw_token in review_tokens("\n".join(chunks)):
        token = display_review_token(raw_token)
        lower = normalize_review_token(token).lower()
        if lower in seen:
            continue
        if target_lower in lower or lower in target_lower:
            continue
        if not option_matches_target_shape(token, target):
            continue
        pool.append(token)
        seen.add(lower)
    return pool


def option_pool_from_text(text: str, target: str) -> list[str]:
    target_lower = target.lower()
    pool: list[str] = []
    seen: set[str] = {target_lower}
    for raw_token in review_tokens(text):
        token = display_review_token(raw_token)
        lower = normalize_review_token(token).lower()
        if lower in seen:
            continue
        if target_lower in lower or lower in target_lower:
            continue
        if not option_matches_target_shape(token, target):
            continue
        pool.append(token)
        seen.add(lower)
    return pool


def nearby_source_text(card: dict[str, Any], radius: int = 10) -> str:
    source = str(card.get("source") or "").strip()
    term = str(card.get("term") or "").strip()
    if not source or not term:
        return ""
    path = Path(source)
    if not path.exists() or not path.is_file():
        return ""
    lines = read_text(path).splitlines()
    term_lower = term.lower()
    match_index = -1
    for idx, line in enumerate(lines):
        if "::" not in line:
            continue
        left = line.split("::", 1)[0].strip().lower()
        if left == term_lower:
            match_index = idx
            break
    if match_index < 0:
        return ""
    start = max(0, match_index - radius)
    end = min(len(lines), match_index + radius + 1)
    return "\n".join(lines[start:end])


def nearby_source_options(card: dict[str, Any], target: str, radius: int = 10) -> list[str]:
    source = str(card.get("source") or "").strip()
    term = str(card.get("term") or "").strip()
    if not source or not term:
        return []
    path = Path(source)
    if not path.exists() or not path.is_file():
        return []
    lines = read_text(path).splitlines()
    term_lower = term.lower()
    match_index = -1
    for idx, line in enumerate(lines):
        if "::" not in line:
            continue
        left = line.split("::", 1)[0].strip().lower()
        if left == term_lower:
            match_index = idx
            break
    if match_index < 0:
        return []

    scored: list[tuple[int, int, str]] = []
    seen: set[str] = {target.lower()}
    start = max(0, match_index - radius)
    end = min(len(lines), match_index + radius + 1)
    for idx in range(start, end):
        distance = abs(idx - match_index)
        if not lines[idx].strip() or "::" not in lines[idx]:
            continue
        left_side = lines[idx].split("::", 1)[0]
        for raw_token in review_tokens(lines[idx]):
            token = display_review_token(raw_token)
            lower = normalize_review_token(token).lower()
            if lower in seen:
                continue
            if target.lower() in lower or lower in target.lower():
                continue
            if not option_matches_target_shape(token, target):
                continue
            on_term_side = left_side.find(raw_token) >= 0
            term_side_bonus = 0 if on_term_side else 1
            mixed_term_penalty = 4 if is_review_acronym(target) and on_term_side and re.search(r"[А-Яа-яЁё]", left_side) else 0
            scored.append((distance + mixed_term_penalty, distance, term_side_bonus, token))
            seen.add(lower)
    scored.sort(key=lambda item: (item[0], item[1], item[2], item[3].lower()))
    return [item[3] for item in scored]


def append_unique_options(target: list[str], candidates: list[str], seen: set[str]) -> None:
    for candidate in candidates:
        lower = normalize_review_token(candidate).lower()
        if lower in seen:
            continue
        target.append(candidate)
        seen.add(lower)


def build_review_choices(cards: list[dict[str, Any]], index: int, session_id: str, target: str) -> list[dict[str, str]]:
    if not cards:
        return []
    current = cards[index]
    pool: list[str] = []
    seen: set[str] = {normalize_review_token(target).lower()}
    seen.update(
        normalize_review_token(token).lower()
        for token in review_tokens(str(current.get("term") or ""))
        if normalize_review_token(token)
    )
    local_pool = option_pool_from_text(str(current.get("answer") or ""), target)
    local_pool.sort(key=lambda option: hashlib.sha1(f"{session_id}|{index}|local|{target}|{option}".encode("utf-8")).hexdigest())
    append_unique_options(pool, local_pool, seen)
    nearby_pool = nearby_source_options(current, target)
    append_unique_options(pool, nearby_pool, seen)
    source_pool = same_source_option_pool(current, cards, target)
    source_pool.sort(key=lambda option: hashlib.sha1(f"{session_id}|{index}|source|{target}|{option}".encode("utf-8")).hexdigest())
    append_unique_options(pool, source_pool, seen)
    if len(pool) < 3:
        broad_pool: list[str] = []
        for other in cards:
            for raw_token in review_tokens(f"{other.get('term', '')} {other.get('answer', '')}"):
                token = display_review_token(raw_token)
                if option_matches_target_shape(token, target):
                    broad_pool.append(token)
        broad_pool.sort(key=lambda option: hashlib.sha1(f"{session_id}|{index}|broad|{target}|{option}".encode("utf-8")).hexdigest())
        append_unique_options(pool, broad_pool, seen)
    fallback = ["метрика", "гипотеза", "когорта", "сегмент", "ценность", "барьер", "риск", "эксперимент"]
    for token in fallback:
        if token.lower() != target.lower() and option_matches_target_shape(token, target) and token.lower() not in seen:
            pool.append(token)
            seen.add(token.lower())
    options = [{"answer": target, "correct": "true"}] + [{"answer": item, "correct": "false"} for item in pool[:3]]
    options.sort(key=lambda option: hashlib.sha1(f"{session_id}|{index}|choice|{option['answer']}".encode("utf-8")).hexdigest())
    return [
        {"label": label, "answer": str(option["answer"]), "correct": str(option["correct"])}
        for label, option in zip(REVIEW_OPTION_LABELS, options)
    ]


def review_session_card_payload(session: dict[str, Any], index: int) -> tuple[str, dict[str, Any], str, dict[str, Any]]:
    cards = session.get("cards", [])
    if not isinstance(cards, list) or not cards:
        return "В этой сессии нет карточек.", {"inline_keyboard": []}, "", {}
    index = max(0, min(index, len(cards) - 1))
    card = cards[index]
    session_id = str(session.get("session_id", "rv"))
    target = choose_cloze_target(card)
    hidden_answer = cloze_text(str(card.get("answer") or ""), target)
    choices = build_review_choices(cards, index, session_id, target)
    correct_label = next((choice["label"] for choice in choices if choice["correct"] == "true"), "А")
    text_lines = [
        f"Карточка {index + 1} из {len(cards)}",
        "Режим: пропуск ключевого слова",
        "",
        f"Дисциплина: {card.get('subject', '-')}",
        f"Раздел: {card.get('topic', '-')}",
        f"Заметка-источник: {card.get('source_link', '-')}",
        "",
        f"Термин: {card.get('term', '-')}",
        "Задание: вставь пропущенное слово или короткую фразу.",
        "",
        hidden_answer,
        "",
        "Варианты:",
    ]
    for choice in choices:
        text_lines.append(f"{choice['label']}. {choice['answer']}")
    rows = [
        [telegram_button(f"Ответ {choice['label']}", f"rv:ans:{session_id}:{index}:{choice['label']}") for choice in choices],
        [
            telegram_button("Показать ответ", f"rv:show:{session_id}:{index}"),
            telegram_button("Не знаю", f"rv:miss:{session_id}:{index}"),
            telegram_button("Позже", f"rv:later:{session_id}:{index}"),
        ],
    ]
    cloze_meta = {
        "cloze_target": target,
        "cloze_text": hidden_answer,
        "choices": choices,
        "correct_label": correct_label,
    }
    return "\n".join(text_lines), {"inline_keyboard": rows}, correct_label, cloze_meta


def send_review_card(session_id: str, index: int, dry_run: bool = False) -> dict[str, Any]:
    state = load_json(REVIEW_SESSIONS_STATE_PATH, {})
    session = state.get(session_id, {}) if isinstance(state, dict) else {}
    text, reply_markup, correct_label, cloze_meta = review_session_card_payload(session, index)
    if isinstance(session, dict):
        cards = session.get("cards", [])
        if isinstance(cards, list) and 0 <= index < len(cards):
            cards[index]["correct_label"] = correct_label
            cards[index].update(cloze_meta)
            session["cards"] = cards
            session["current_index"] = index
            session["updated_at"] = iso_now()
            state[session_id] = session
            write_json(REVIEW_SESSIONS_STATE_PATH, state)
    result = send_telegram_message(load_env(), text, phase=f"card-{session_id}-{index + 1}", dry_run=dry_run, reply_markup=reply_markup, topic_name="Повторение")
    result["session_id"] = session_id
    result["card_index"] = index
    return result


def render_review_session_note(session_id: str, scope: str, cards: list[dict[str, str]]) -> str:
    scope_title = review_scope_title(scope)
    frontmatter = {
        "title": f"Telegram повторение - {scope_title} - {now_local().strftime('%Y-%m-%d')}",
        "kind": "review-session",
        "status": "active",
        "origin": "telegram-button",
        "scope": scope,
        "scope_title": scope_title,
        "session_id": session_id,
        "cards_total": len(cards),
        "created_at": iso_now(),
        "tags": ["technical-product-management", "telegram", "review", "flashcards"],
    }
    lines = [
        f"# Telegram повторение - {scope_title}",
        "",
        "> [!summary]",
        "> Сессия создана кнопкой Telegram. Сначала отвечай по памяти в боте; ответы ниже нужны для проверки и разбора ошибок.",
        "",
        "## Вопросы",
    ]
    for idx, card in enumerate(cards, 1):
        lines.append(f"- [ ] {idx}. {card['term']} — ответить без подсказки.")
    lines.extend(["", "## Ответы"])
    for idx, card in enumerate(cards, 1):
        lines.append(f"- **{idx}. {card['term']}**: {card['answer']}")
        lines.append(f"  источник: {card['source_link']}")
    lines.extend(
        [
            "",
            "## Закрытие сессии",
            "- [ ] Все ответы проговорены вслух.",
            "- [ ] Ошибки выписаны как пары `путал с ...` или `не знал ...`.",
            "- [ ] Один слабый термин связан с практической заметкой или заданием.",
            "",
        ]
    )
    return dump_frontmatter(frontmatter) + "\n".join(lines)


def create_review_session(scope: str, limit: int, send_first_card: bool = True) -> dict[str, Any]:
    scope = scope.lower().strip() or "pa"
    scope_title = review_scope_title(scope)
    cards = select_flashcards_for_review(scope, limit)
    if not cards:
        return {"status": "empty", "reply_text": f"Нет карточек для темы: {scope_title}."}
    seed = f"{now_local().strftime('%Y-%m-%d')}|{scope}|{limit}|" + "|".join(card["term"] for card in cards)
    session_id = "rv-" + hashlib.sha1(seed.encode("utf-8")).hexdigest()[:10]
    path = REVIEW_SESSIONS_ROOT / now_local().strftime("%Y") / now_local().strftime("%m") / f"{now_local().strftime('%Y-%m-%d')} - review - {scope} - {session_id}.md"
    if not path.exists():
        write_text_atomic(path, render_review_session_note(session_id, scope, cards))
    state = load_json(REVIEW_SESSIONS_STATE_PATH, {})
    if not isinstance(state, dict):
        state = {}
    state[session_id] = {"session_id": session_id, "scope": scope, "limit": limit, "note_path": str(path), "cards": cards, "current_index": 0, "answers": [], "updated_at": iso_now()}
    write_json(REVIEW_SESSIONS_STATE_PATH, state)
    card_status = send_review_card(session_id, 0, dry_run=False) if send_first_card else {"status": "not-sent"}
    reply_text = "\n".join(
        [
            f"Сессия повторения: {scope_title}",
            f"Карточек: {len(cards)}",
            f"Заметка в Obsidian: {path}",
            "",
            "Первая карточка отправлена в тему `Повторение`.",
        ]
    )
    return {"status": "review-session", "session_id": session_id, "note_path": str(path), "cards_total": len(cards), "card_status": card_status, "reply_text": reply_text}


def review_settings_reply() -> str:
    return "\n".join(
        [
            "Настройки повторения:",
            "- Карточки запускаются кнопками, команды руками вводить не нужно.",
            "- Каждая дисциплина берёт карточки только из своей папки `03 Повторение`.",
            "- Основной режим — пропуск ключевого слова в объяснении, а не выбор чужого полного определения.",
            "- Варианты подбираются из текущего ответа, соседних строк deck-файла и источника дисциплины.",
            "- `Коротко` — 5 карточек, если мало сил.",
            "- `Нормально` — 10 карточек, если готов к полноценному проходу.",
            "- На карточке всегда есть дисциплина, раздел и заметка-источник.",
            "- Каждый ответ сохраняется в Obsidian в заметку сессии.",
            "",
            "Если нужна новая дисциплина в меню — добавь для неё `95 Термины*.md`, и я подключу отдельную кнопку.",
        ]
    )


def handle_callback(raw: str) -> dict[str, Any]:
    ensure_runtime_dirs()
    data = raw.strip()
    if data.startswith("/callback "):
        data = data.split(" ", 1)[1].strip()
    parts = data.split(":")
    if len(parts) >= 3 and parts[0] == "ap":
        verb = parts[1]
        task_id = parts[2]
        if verb in {"start", "done", "block", "snooze", "drop"}:
            result = handle_command(f"/{verb} {task_id}")
            result["reply_text"] = f"{task_id} -> {result['status']}"
            return result
        if verb == "open":
            registry = load_registry()
            payload = registry.get("actions", {}).get(task_id, {})
            note_path = str(payload.get("note_path", "")).strip()
            workbench_path = str(payload.get("workbench_note_path", "")).strip()
            reply_text = "\n".join([f"{task_id}", f"action: {note_path or '-'}", f"draft: {workbench_path or '-'}"])
            return {"status": "opened", "task_id": task_id, "note_path": note_path, "workbench_note_path": workbench_path, "reply_text": reply_text}
    if len(parts) >= 2 and parts[0] == "rv":
        if parts[1] == "settings":
            return {"status": "review-settings", "reply_text": review_settings_reply()}
        if len(parts) == 4 and parts[1] == "start":
            scope = parts[2]
            limit = safe_int(parts[3], 5)
            return create_review_session(scope, limit)
        if len(parts) == 5 and parts[1] == "ans":
            session_id = parts[2]
            index = safe_int(parts[3], 0)
            selected = parts[4]
            state = load_json(REVIEW_SESSIONS_STATE_PATH, {})
            session = state.get(session_id, {}) if isinstance(state, dict) else {}
            cards = session.get("cards", []) if isinstance(session, dict) else []
            if not isinstance(cards, list) or not (0 <= index < len(cards)):
                raise ValueError(f"Unknown review card: {session_id}:{index}")
            card = cards[index]
            correct_label = str(card.get("correct_label") or "")
            choices = card.get("choices") if isinstance(card, dict) else []
            selected_answer = ""
            correct_answer = str(card.get("cloze_target") or "")
            if isinstance(choices, list):
                for choice in choices:
                    if not isinstance(choice, dict):
                        continue
                    if str(choice.get("label") or "") == selected:
                        selected_answer = str(choice.get("answer") or "")
                    if str(choice.get("correct") or "") == "true":
                        correct_answer = str(choice.get("answer") or correct_answer)
            is_correct = selected == correct_label
            answer_entry = {
                "ts": iso_now(),
                "index": index,
                "term": card.get("term", ""),
                "selected": selected,
                "selected_answer": selected_answer,
                "correct_label": correct_label,
                "correct_answer": correct_answer,
                "cloze_text": card.get("cloze_text", ""),
                "correct": is_correct,
            }
            session.setdefault("answers", []).append(answer_entry)
            state[session_id] = session
            write_json(REVIEW_SESSIONS_STATE_PATH, state)
            next_result = send_review_card(session_id, index + 1, dry_run=False) if index + 1 < len(cards) else {"status": "finished"}
            reply = [
                "Верно." if is_correct else f"Неверно. Правильный вариант: {correct_label or '-'} — {correct_answer or '-'}",
                f"Термин: {card.get('term', '-')}",
                f"Пропуск: {card.get('cloze_text', '-')}",
                f"Полный ответ: {card.get('answer', '-')}",
            ]
            if next_result.get("status") == "finished":
                reply.append("Сессия закончена. Открой note и выпиши слабые места.")
            else:
                reply.append("Следующая карточка отправлена в тему `Повторение`.")
            return {"status": "review-answer", "session_id": session_id, "correct": is_correct, "next": next_result, "reply_text": "\n".join(reply)}
        if len(parts) == 4 and parts[1] in {"show", "miss", "later"}:
            session_id = parts[2]
            index = safe_int(parts[3], 0)
            state = load_json(REVIEW_SESSIONS_STATE_PATH, {})
            session = state.get(session_id, {}) if isinstance(state, dict) else {}
            cards = session.get("cards", []) if isinstance(session, dict) else []
            if not isinstance(cards, list) or not (0 <= index < len(cards)):
                raise ValueError(f"Unknown review card: {session_id}:{index}")
            card = cards[index]
            action_label = {"show": "Показан ответ", "miss": "Отмечено как не знаю", "later": "Отложено"}[parts[1]]
            session.setdefault("answers", []).append(
                {
                    "ts": iso_now(),
                    "index": index,
                    "term": card.get("term", ""),
                    "selected": parts[1],
                    "correct_answer": card.get("cloze_target", ""),
                    "cloze_text": card.get("cloze_text", ""),
                    "correct": False,
                }
            )
            state[session_id] = session
            write_json(REVIEW_SESSIONS_STATE_PATH, state)
            if parts[1] in {"miss", "later"} and index + 1 < len(cards):
                send_review_card(session_id, index + 1, dry_run=False)
            return {
                "status": f"review-{parts[1]}",
                "session_id": session_id,
                "reply_text": f"{action_label}\nТермин: {card.get('term', '-')}\nПропущено: {card.get('cloze_target', '-')}\nПолный ответ: {card.get('answer', '-')}",
            }
    raise ValueError(f"Unsupported callback data: {raw}")


def load_telegram_signal_candidates() -> list[Candidate]:
    if control_plane_load_json is None or TELEGRAM_CONTROL_SUMMARY_PATH == Path("/nonexistent"):
        return []
    summary = control_plane_load_json(TELEGRAM_CONTROL_SUMMARY_PATH, {})
    raw_candidates = summary.get("action_candidates", []) if isinstance(summary, dict) else []
    results: list[Candidate] = []
    for item in raw_candidates:
        if not isinstance(item, dict):
            continue
        signal_type = str(item.get("signal_type", "")).strip() or "telegram"
        priority = 68 if signal_type in {"deadline", "assignment"} else 36
        hard_deadline = signal_type in {"deadline", "assignment"}
        context = [f"telegram_scope_id: {item.get('scope_id', '-')}", f"message_id: {item.get('message_id', '-')}"]
        if item.get("message_link"):
            context.append(f"message_link: {item['message_link']}")
        results.append(
            Candidate(
                task_id=make_task_id("telegram-signal", str(item.get("candidate_id", "")), str(item.get("message_id", ""))),
                title=str(item.get("title", "Telegram signal")).strip(),
                origin="telegram-signal",
                domain="cross-domain",
                priority=priority,
                source_ref=str(item.get("scope_id", "")),
                source_url=str(item.get("message_link", "")),
                hard_deadline=hard_deadline,
                deadline_at="",
                energy_mode="routine",
                stall_profile="false_finish90" if hard_deadline else "start30",
                next_action=str(item.get("next_action", "Открыть Telegram signal и превратить его в явный deliverable.")).strip(),
                finish_checklist=[
                    "Сигнал переведён в явную задачу с deliverable.",
                    "Есть явное решение: делать, отложить или дропнуть.",
                    "Источник и deadline зафиксированы в note.",
                ],
                context=context,
                route_id=str(item.get("scope_id", "")),
                task_type=signal_type,
            )
        )
    return results


def try_upsert_calendar_event(event: dict[str, str], dry_run: bool) -> tuple[bool, str]:
    if dry_run:
        return True, "dry-run"
    start = datetime.fromisoformat(event["start_at"])
    end = datetime.fromisoformat(event["end_at"])
    start_literal = start.strftime("%m/%d/%Y %H:%M:%S")
    end_literal = end.strftime("%m/%d/%Y %H:%M:%S")
    description = f"calendar_event_id: {event['calendar_event_id']}"
    event_id = event["calendar_event_id"].replace('"', '\\"')
    event_title = event["title"].replace('"', '\\"')
    event_description = description.replace('"', '\\"')
    script = textwrap.dedent(
        f"""
        set eventId to "{event_id}"
        set eventTitle to "{event_title}"
        set eventDescription to "{event_description}"
        set startDate to date "{start_literal}"
        set endDate to date "{end_literal}"
        tell application "Calendar"
          activate
          if not (exists calendar "{CALENDAR_LABEL}") then
            make new calendar with properties {{name:"{CALENDAR_LABEL}"}}
          end if
          tell calendar "{CALENDAR_LABEL}"
            set foundEvent to missing value
            repeat with existingEvent in (every event)
              try
                if description of existingEvent contains eventId then
                  set foundEvent to existingEvent
                  exit repeat
                end if
              end try
            end repeat
            if foundEvent is missing value then
              set foundEvent to make new event with properties {{summary:eventTitle, start date:startDate, end date:endDate, description:eventDescription}}
            else
              set summary of foundEvent to eventTitle
              set start date of foundEvent to startDate
              set end date of foundEvent to endDate
              set description of foundEvent to eventDescription
            end if
          end tell
        end tell
        """
    ).strip()
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    if result.returncode == 0:
        return True, "calendar"
    return False, result.stderr.strip() or result.stdout.strip() or "osascript-failed"


def build_ics(events: dict[str, dict[str, str]]) -> str:
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Pernya//Personal Autopilot//RU",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{CALENDAR_LABEL}",
    ]
    generated = utc_timestamp(now_local())
    for event in events.values():
        start = datetime.fromisoformat(event["start_at"])
        end = datetime.fromisoformat(event["end_at"])
        lines.extend(
            [
                "BEGIN:VEVENT",
                f"UID:{event['calendar_event_id']}",
                f"DTSTAMP:{generated}",
                f"DTSTART:{utc_timestamp(start)}",
                f"DTEND:{utc_timestamp(end)}",
                f"SUMMARY:{event['title']}",
                f"DESCRIPTION:calendar_event_id: {event['calendar_event_id']}",
                "END:VEVENT",
            ]
        )
    lines.append("END:VCALENDAR")
    return "\n".join(lines) + "\n"


def sync_calendar(tasks: list[Candidate], scheduled: dict[str, dict[str, str]], dry_run: bool) -> dict[str, Any]:
    direct_ok = True
    messages: list[str] = []
    for task in tasks:
        event = scheduled.get(task.task_id)
        if not event:
            continue
        ok, channel = try_upsert_calendar_event(event, dry_run=dry_run)
        if not ok:
            direct_ok = False
            messages.append(channel)
    ics_content = build_ics(scheduled)
    write_text_atomic(CALENDAR_ICS_PATH, ics_content)
    return {
        "status": "calendar" if direct_ok else "ics-fallback",
        "ics_path": str(CALENDAR_ICS_PATH),
        "messages": messages[:5],
    }


def render_service_note(tasks: list[Candidate], action_paths: dict[str, Path], stale: list[Candidate], suppressed_reviews: list[Candidate], queue_health: list[QueueHealth], telegram_status: dict[str, Any], calendar_status: dict[str, Any], command_results: list[dict[str, Any]], telegram_signal_candidates: list[Candidate], review_card_audit: dict[str, Any]) -> str:
    lines = [
        "---",
        'title: "13 Личный автопилот - фокус, дедлайны и эскалации"',
        'kind: "service"',
        'domain: "cross-domain"',
        'status: "active"',
        "tags:",
        "  - technical-product-management",
        "  - autopilot",
        "  - service",
        "---",
        "",
        "# 13 Личный автопилот - фокус, дедлайны и эскалации",
        "",
        "> [!summary]",
        f"> Последний прогон: `{iso_now()}`. Source of truth остаётся в Obsidian, Telegram и Calendar работают как enforcement layer поверх него.",
        "",
        "## Сегодня",
        f"- WIP limit: `{WIP_LIMIT}`",
        f"- telegram: `{telegram_status.get('status', 'unknown')}`",
        f"- calendar: `{calendar_status.get('status', 'unknown')}`",
        "",
        "## Коммитменты",
    ]
    for task in tasks:
        action_path = action_paths.get(task.task_id)
        rel = str(action_path.relative_to(VAULT_ROOT)).replace(".md", "") if action_path else ""
        link = f"[[{rel}|{task.title}]]" if rel else task.title
        lines.append(f"- {link}")
        lines.append(f"  deadline: {task.deadline_at or '-'}")
        lines.append(f"  next_action: {task.next_action}")
        output_link = candidate_workbench_link(task)
        if output_link:
            lines.append(f"  output_note: {output_link}")
    lines.extend(["", "## Stale / Escalated"])
    if stale:
        for task in stale:
            action_path = action_paths.get(task.task_id)
            rel = str(action_path.relative_to(VAULT_ROOT)).replace(".md", "") if action_path else ""
            link = f"[[{rel}|{task.title}]]" if rel else task.title
            lines.append(f"- {link}")
    else:
        lines.append("- явных stale action-notes сейчас нет.")
    lines.extend(["", "## Queue health", "| queue | launchd | inbox | processing | failed | done |", "| --- | --- | --- | --- | --- | --- |"])
    for item in queue_health:
        lines.append(
            f"| {item.name} | {item.launchd_status} | {item.counts.get('inbox', 0)} | {item.counts.get('processing', 0)} | {item.counts.get('failed', 0)} | {item.counts.get('done', 0)} |"
        )
    lines.extend(["", "## HSE risks"])
    hse_risks = [task for task in tasks if task.origin == "hse-assignment" and task.hard_deadline]
    if hse_risks:
        for task in hse_risks:
            lines.append(f"- {task.title} -> `{task.deadline_at}`")
    else:
        lines.append("- жёстких учебных дедлайнов в текущем committed set нет.")
    lines.extend(["", "## Output factory"])
    output_tasks = [task for task in tasks if task.origin == "output-factory"]
    if output_tasks:
        for task in output_tasks:
            output_link = candidate_workbench_link(task)
            suffix = f" -> {output_link}" if output_link else ""
            lines.append(f"- {task.title}{suffix}")
            lines.append(f"  next_action: {task.next_action}")
    else:
        lines.append("- output-factory не попал в committed set; проверить WIP, hard deadlines или stale carry-over.")
    lines.extend(["", "## Telegram scope / thread health"])
    if control_plane_load_json is not None:
        plane_summary = control_plane_load_json(TELEGRAM_CONTROL_SUMMARY_PATH, {})
        write_surface = (plane_summary.get("write_surface") or {}) if isinstance(plane_summary, dict) else {}
        topics = ((plane_summary.get("topics") or {}).get("topics") or {}) if isinstance(plane_summary, dict) else {}
        lines.append(f"- write_surface: `{write_surface.get('chat_type', '-')}` `{write_surface.get('chat_id', '-')}`")
        lines.append(f"- topic_status: `{((plane_summary.get('topics') or {}).get('status', 'unknown')) if isinstance(plane_summary, dict) else 'unknown'}`")
        lines.append(f"- reader_status: `{((plane_summary.get('reader') or {}).get('status', 'unknown')) if isinstance(plane_summary, dict) else 'unknown'}`")
        if topics:
            for name, payload in sorted(topics.items()):
                lines.append(f"- `{name}` -> `{payload.get('message_thread_id', '-')}`")
    else:
        lines.append("- telegram control plane summary пока недоступен.")
    lines.extend(["", "## Review due but suppressed"])
    if suppressed_reviews:
        for task in suppressed_reviews:
            lines.append(f"- {task.title}")
    else:
        lines.append("- review не был вытеснен дедлайнами в этом прогоне.")
    lines.extend(
        [
            "",
            "## Review card audit",
            f"- status: `{review_card_audit.get('status', 'unknown')}`",
            f"- scopes checked: `{review_card_audit.get('scopes_total', 0)}`",
            f"- issues: `{review_card_audit.get('issues_total', 0)}`",
            f"- report: `{REVIEW_CARD_AUDIT_PATH.relative_to(VAULT_ROOT)}`",
        ]
    )
    if review_card_audit.get("issues_total"):
        for scope in review_card_audit.get("scopes", [])[:5]:
            if not scope.get("issues_count"):
                continue
            lines.append(f"- {scope.get('scope_title', scope.get('scope', '-'))}: `{scope.get('issues_count')}` issues")
    lines.extend(["", "## Telegram command intake"])
    if command_results:
        for item in command_results[:10]:
            lines.append(f"- `{item.get('status', 'unknown')}` -> {item.get('command', '-')}")
    else:
        lines.append("- новых команд с Telegram в этом цикле не было.")
    lines.extend(["", "## Telegram-derived signals"])
    if telegram_signal_candidates:
        for item in telegram_signal_candidates[:10]:
            lines.append(f"- {item.title}")
    else:
        lines.append("- новых external-pressure сигналов из Telegram сейчас нет.")
    lines.extend(
        [
            "",
            "## Telegram contract",
            "- `/start <task-id>` -> пометить задачу как `in-progress`.",
            "- `/done <task-id>` -> явное завершение action-note.",
            "- `/block <task-id>` -> перевести в `blocked`.",
            "- `/snooze <task-id>` -> вернуть в `backlog` без ложного done.",
            "- `/drop <task-id>` -> честно снять задачу с активного контура.",
            "- `/scopes` -> показать whitelisted Telegram scopes.",
            "- `/digest <scope-id>` -> показать последний digest по выбранному scope.",
            "- `/search <scope-id> <query>` -> поиск по cached Telegram messages.",
            "- `/capture <scope-id> <message-ref>` -> поднять конкретное сообщение в vault как raw capture.",
        ]
    )
    return "\n".join(lines) + "\n"


def render_queue_health_note(queue_health: list[QueueHealth]) -> str:
    lines = [
        "---",
        'title: "14 Очереди automation и STT - health"',
        'kind: "service"',
        'domain: "cross-domain"',
        'status: "active"',
        "tags:",
        "  - technical-product-management",
        "  - automation",
        "  - queue-health",
        "---",
        "",
        "# 14 Очереди automation и STT - health",
        "",
        f"> [!summary]\n> Снимок очередей и launchd на `{iso_now()}`.",
        "",
        "| queue | launchd | degraded | inbox | processing | failed | done |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for item in queue_health:
        lines.append(
            f"| {item.name} | {item.launchd_status} | {'yes' if item.degraded else 'no'} | {item.counts.get('inbox', 0)} | {item.counts.get('processing', 0)} | {item.counts.get('failed', 0)} | {item.counts.get('done', 0)} |"
        )
    return "\n".join(lines) + "\n"


def stale_open_actions(selected: list[Candidate], registry: dict[str, Any]) -> list[Candidate]:
    stale: list[Candidate] = []
    for candidate in open_action_candidates(registry):
        frontmatter = load_action_frontmatter(Path(candidate.note_path))
        status = str(frontmatter.get("status", "backlog"))
        last_progress = str(frontmatter.get("last_progress_at", "")).strip()
        if status not in {"committed", "in-progress", "blocked"}:
            continue
        if candidate.task_id in {task.task_id for task in selected}:
            continue
        if not last_progress:
            stale.append(candidate)
            continue
        try:
            dt = datetime.fromisoformat(last_progress)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=LOCAL_TZ)
            if (now_local() - dt.astimezone(LOCAL_TZ)).total_seconds() >= 24 * 3600:
                stale.append(candidate)
        except ValueError:
            stale.append(candidate)
    return stale


def demote_nonselected_actions(selected_ids: set[str], registry: dict[str, Any]) -> list[str]:
    demoted: list[str] = []
    for task_id, payload in registry.get("actions", {}).items():
        note_path = Path(str(payload.get("note_path", "")))
        if not note_path.exists():
            continue
        frontmatter, body = split_frontmatter(read_text(note_path))
        status = str(frontmatter.get("status", "backlog"))
        if task_id in selected_ids or status in {"done", "dropped", "blocked"}:
            continue
        if status in {"committed", "in-progress"}:
            frontmatter["status"] = "backlog"
            frontmatter["updated_at"] = iso_now()
            write_text_atomic(note_path, dump_frontmatter(frontmatter) + body)
            demoted.append(task_id)
    return demoted


def parse_user_command(raw: str) -> tuple[str, str]:
    match = re.match(r"^\s*/(?P<verb>start|done|block|snooze|drop)\s+(?P<task>ap-[A-Za-z0-9]+)\s*$", raw)
    if not match:
        raise ValueError("Command must look like /start ap-xxxx, /done ap-xxxx, /block ap-xxxx, /snooze ap-xxxx or /drop ap-xxxx")
    return match.group("verb"), match.group("task")


def log_command(command: str, result: dict[str, Any]) -> None:
    LOG_ROOT.mkdir(parents=True, exist_ok=True)
    payload = {"ts": iso_now(), "command": command, "result": result}
    with COMMAND_LOG_PATH.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, ensure_ascii=False) + "\n")


def handle_command(raw: str) -> dict[str, Any]:
    ensure_runtime_dirs()
    registry = load_registry()
    verb, task_id = parse_user_command(raw)
    payload = registry.get("actions", {}).get(task_id)
    if not payload:
        raise FileNotFoundError(f"Unknown task_id: {task_id}")
    path = Path(str(payload.get("note_path", "")))
    if not path.exists():
        raise FileNotFoundError(f"Action note missing: {path}")
    frontmatter, body = split_frontmatter(read_text(path))
    if verb == "done":
        workbench_path = str(frontmatter.get("workbench_note_path") or "").strip()
        if workbench_path:
            complete, issues = workbench_finish_complete(Path(workbench_path))
            if not complete:
                raise ValueError(f"Cannot mark done before output workbench checklist is complete: {', '.join(issues)}")
    status_map = {
        "start": "in-progress",
        "done": "done",
        "block": "blocked",
        "snooze": "backlog",
        "drop": "dropped",
    }
    frontmatter["status"] = status_map[verb]
    frontmatter["updated_at"] = iso_now()
    frontmatter["last_progress_at"] = iso_now()
    write_text_atomic(path, dump_frontmatter(frontmatter) + body)
    result = {"task_id": task_id, "status": frontmatter["status"], "note_path": str(path)}
    log_command(raw, result)
    return result


def autopilot_run(dry_run: bool, forced_phase: str | None, force_dispatch: bool) -> dict[str, Any]:
    ensure_runtime_dirs()
    env = load_env()
    registry = load_registry()
    roadmap = parse_roadmap_items(ROADMAP_NOTE)
    disciplines = parse_hse_board(HSE_BOARD_NOTE)
    hse_sources = load_hse_source_registry(HSE_BATCH_SUMMARY)
    existing_actions = open_action_candidates(registry)
    roadmap_candidates = build_roadmap_candidates(roadmap)
    hse_candidates = build_hse_candidates(disciplines, hse_sources)
    review_candidates = review_due_from_frontmatter()
    telegram_signal_candidates = load_telegram_signal_candidates()
    output_factory_candidates = build_output_factory_candidates(registry)
    merged = merge_candidates(existing_actions, hse_candidates, output_factory_candidates, roadmap_candidates, review_candidates, telegram_signal_candidates)
    selected, suppressed_reviews = select_committed(merged)
    scheduled = schedule_events(selected)
    selected_ids = {task.task_id for task in selected}
    action_paths: dict[str, Path] = {}
    action_statuses: dict[str, str] = {}
    workbench_paths: dict[str, Path] = {}
    for candidate in merged.values():
        event_meta = scheduled.get(candidate.task_id, {})
        path, status = write_action_note(candidate, registry, event_meta, selected_ids)
        action_paths[candidate.task_id] = path
        action_statuses[candidate.task_id] = status
        if candidate.origin == "output-factory":
            workbench_path = ensure_output_workbench_note(candidate, path)
            if workbench_path is not None:
                workbench_paths[candidate.task_id] = workbench_path
    output_workbench_index = output_workbench_index_path()
    write_text_atomic(output_workbench_index, render_output_workbench_index(output_factory_candidates, action_paths, workbench_paths))
    demoted = demote_nonselected_actions(selected_ids, registry)
    stale = stale_open_actions(selected, registry)
    phase = forced_phase or dispatch_phase(now_local())
    command_results = poll_telegram_commands(env, dry_run=dry_run)
    telegram_status = maybe_dispatch_telegram(env, selected, stale, suppressed_reviews, phase, dry_run=dry_run, force_dispatch=force_dispatch)
    review_menu_status = maybe_dispatch_review_menu(env, suppressed_reviews, dry_run=dry_run, force_dispatch=force_dispatch)
    calendar_status = sync_calendar(selected, scheduled, dry_run=dry_run)
    queue_health = collect_queue_health()
    review_card_audit = audit_review_cards(limit=10)
    write_json(REVIEW_CARD_AUDIT_PATH, review_card_audit)
    write_text_atomic(AUTOPILOT_NOTE, render_service_note(selected, action_paths, stale, suppressed_reviews, queue_health, telegram_status, calendar_status, command_results, telegram_signal_candidates, review_card_audit))
    write_text_atomic(QUEUE_HEALTH_NOTE, render_queue_health_note(queue_health))

    daily_note = ensure_daily_note(now_local())
    daily_text = replace_marker_block(read_text(daily_note), build_daily_block(selected, stale, suppressed_reviews, phase))
    write_text_atomic(daily_note, daily_text)

    weekly_note = ensure_weekly_note(now_local())
    done_count = sum(1 for task_id, payload in registry.get("actions", {}).items() if str(payload.get("title")) and load_action_frontmatter(Path(payload.get("note_path", ""))).get("status") == "done")
    weekly_text = replace_marker_block(read_text(weekly_note), build_weekly_block(selected, stale, done_count))
    write_text_atomic(weekly_note, weekly_text)

    write_json(REGISTRY_PATH, registry)
    summary = {
        "generated_at": iso_now(),
        "dry_run": dry_run,
        "phase": phase,
        "selected_tasks": [
            {
                "task_id": task.task_id,
                "title": task.title,
                "origin": task.origin,
                "deadline_at": task.deadline_at,
                "action_note": str(action_paths.get(task.task_id, "")),
                "workbench_note": str(workbench_paths.get(task.task_id, "")),
            }
            for task in selected
        ],
        "suppressed_reviews": [task.title for task in suppressed_reviews],
        "stale": [task.title for task in stale],
        "demoted": demoted,
        "telegram": telegram_status,
        "telegram_review_menu": review_menu_status,
        "telegram_commands": command_results,
        "telegram_signal_candidates": [task.title for task in telegram_signal_candidates],
        "review_card_audit": {
            "status": review_card_audit.get("status"),
            "issues_total": review_card_audit.get("issues_total"),
            "report": str(REVIEW_CARD_AUDIT_PATH),
        },
        "output_factory_candidates": [task.title for task in output_factory_candidates],
        "output_workbench_notes": {task_id: str(path) for task_id, path in workbench_paths.items()},
        "output_workbench_index": str(output_workbench_index),
        "calendar": calendar_status,
        "service_note": str(AUTOPILOT_NOTE),
        "daily_note": str(daily_note),
        "weekly_note": str(weekly_note),
    }
    write_json(RUN_SUMMARY_PATH, summary)
    return summary


def audit_review_cards(scopes: list[str] | None = None, limit: int = 10) -> dict[str, Any]:
    selected_scopes = scopes or [*DISCIPLINE_REVIEW_SCOPES.keys(), "product-base"]
    scope_reports: list[dict[str, Any]] = []
    total_issues = 0
    for scope in selected_scopes:
        cards = select_flashcards_for_review(scope, limit)
        issues: list[dict[str, Any]] = []
        for index, card in enumerate(cards[:limit]):
            _text, _reply_markup, _correct_label, meta = review_session_card_payload(
                {"session_id": f"rv-audit-{scope}", "cards": cards},
                index,
            )
            choices = meta.get("choices") if isinstance(meta, dict) else []
            answers = [str(choice.get("answer") or "") for choice in choices if isinstance(choice, dict)]
            term_tokens = {
                normalize_review_token(token).lower()
                for token in review_tokens(str(card.get("term") or ""))
                if normalize_review_token(token)
            }
            if len(answers) < 4:
                issues.append({"index": index, "term": card.get("term", ""), "issue": "less_than_4_choices", "answers": answers})
            if any(len(answer) > 34 for answer in answers):
                issues.append({"index": index, "term": card.get("term", ""), "issue": "long_choice", "answers": answers})
            bad_term_choices = [
                answer
                for answer in answers
                if normalize_review_token(answer).lower() in term_tokens
                and answer.lower() != str(meta.get("cloze_target", "")).lower()
            ]
            if bad_term_choices:
                issues.append({"index": index, "term": card.get("term", ""), "issue": "choice_from_visible_term", "answers": answers, "bad": bad_term_choices})
            if "____" not in str(meta.get("cloze_text", "")):
                issues.append({"index": index, "term": card.get("term", ""), "issue": "missing_cloze_blank", "answers": answers})
        total_issues += len(issues)
        scope_reports.append(
            {
                "scope": scope,
                "scope_title": review_scope_title(scope),
                "cards_checked": len(cards[:limit]),
                "issues_count": len(issues),
                "issues": issues[:10],
            }
        )
    return {
        "generated_at": iso_now(),
        "status": "ok" if total_issues == 0 else "issues",
        "scopes_total": len(scope_reports),
        "issues_total": total_issues,
        "scopes": scope_reports,
    }


def print_json(payload: Any) -> None:
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Personal local-first autopilot for the Obsidian vault.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Execute the autopilot cycle.")
    run_parser.add_argument("--dry-run", action="store_true")
    run_parser.add_argument("--phase", choices=["morning", "midday", "evening"])
    run_parser.add_argument("--force-dispatch", action="store_true")

    cmd_parser = subparsers.add_parser("handle-command", help="Handle a Telegram-style command.")
    cmd_parser.add_argument("command_text")

    callback_parser = subparsers.add_parser("handle-callback", help="Handle a Telegram inline-button callback payload.")
    callback_parser.add_argument("callback_data")

    audit_parser = subparsers.add_parser("audit-review-cards", help="Audit Telegram review card option quality.")
    audit_parser.add_argument("--scope", action="append", dest="scopes")
    audit_parser.add_argument("--limit", type=int, default=10)

    subparsers.add_parser("status", help="Show last run summary.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.command == "run":
            print_json(autopilot_run(dry_run=bool(args.dry_run), forced_phase=args.phase, force_dispatch=bool(args.force_dispatch)))
            return 0
        if args.command == "handle-command":
            print_json(handle_command(args.command_text))
            return 0
        if args.command == "handle-callback":
            print_json(handle_callback(args.callback_data))
            return 0
        if args.command == "audit-review-cards":
            audit = audit_review_cards(scopes=args.scopes, limit=args.limit)
            ensure_runtime_dirs()
            write_json(REVIEW_CARD_AUDIT_PATH, audit)
            print_json(audit)
            return 0
        if args.command == "status":
            print_json(load_json(RUN_SUMMARY_PATH, {}))
            return 0
    except Exception as exc:  # noqa: BLE001
        print_json({"error": exc.__class__.__name__, "message": str(exc)})
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
