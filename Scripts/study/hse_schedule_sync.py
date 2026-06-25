#!/usr/bin/env python3
"""Sync HSE iSpring calendar feed, ingest recent sessions, and write results into the vault."""
from __future__ import annotations

import argparse
import contextlib
import json
import re
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Sequence
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import requests

from lecture_pipeline_batch_vault import (
    DEFAULT_CONFIG_PATH,
    DEFAULT_OUTPUT_ROOT,
    DEFAULT_VAULT_ROOT,
    RouteConfig,
    build_cookie_header,
    current_note_transcript_status,
    load_route_configs,
    note_path_for,
    note_title_for,
    process_item,
    runtime_capabilities,
    summarize_statuses,
)
from lecture_pipeline_pro import (
    DEFAULT_HEADERS,
    LecturePipeline,
    MEDIA_EXTENSIONS,
    PipelineConfig,
    atomic_write_json,
    atomic_write_text,
    clean_whitespace,
    extract_date,
    host_of,
)

DEFAULT_ICS_URL = "https://hse.ispringlearn.ru/public/calendar/feed/ical/60c089e4-a754-11f0-adcb-76b085662110.ics"
DEFAULT_STATE_PATH = DEFAULT_OUTPUT_ROOT / "manifests" / "hse_schedule_state.json"
DEFAULT_SYNC_SUMMARY_PATH = DEFAULT_OUTPUT_ROOT / "manifests" / "hse_schedule_sync_summary.json"
DEFAULT_NOTE_PATH = DEFAULT_VAULT_ROOT / "Технический продакт-менеджмент/90 Сервисные материалы/10 HSE календарь и автоинтейк лекций.md"
DEFAULT_BOARD_NOTE_PATH = DEFAULT_VAULT_ROOT / "Технический продакт-менеджмент/90 Сервисные материалы/11 HSE - Мои дисциплины и задания.md"
MOSCOW_TZ = ZoneInfo("Europe/Moscow")
TERMINAL_STATUSES = {"extracted", "metadata_only", "inventory_only"}
ROUTE_ALIASES = {
    "основы разработки программного обеспечения": "hse-442298-engineering",
    "разработка программного обеспечения": "hse-442298-engineering",
    "продуктовая аналитика": "hse-442301-product-analytics",
    "цифровые бизнес-модели": "hse-475724-digital-business-models",
    "маркетинг и запуск цифровых продуктов": "hse-413904-marketing-launch",
    "инновационное лидерство": "hse-442001-innovation-leadership",
    "техноброкер": "hse-441938-technobroker",
    "совершенствование архитектуры предприятия": "hse-enterprise-architecture-improvement",
    "лидерство в корпоративной среде": "hse-leadership-corporate-context",
    "модели упр цп": "hse-models-upr-cp",
}
DISCIPLINE_META = {
    "hse-442298-engineering": {"module": "Сквозной фундамент", "sort": 10, "track": "engineering-core"},
    "hse-442301-product-analytics": {"module": "Сквозной фундамент", "sort": 11, "track": "analytics-core"},
    "hse-475724-digital-business-models": {"module": "1 модуль", "sort": 20, "track": "concept-and-business-models"},
    "hse-441938-technobroker": {"module": "1 модуль", "sort": 21, "track": "validation-and-finance"},
    "hse-413904-marketing-launch": {"module": "Отдельный GTM слой", "sort": 30, "track": "launch-and-growth"},
    "hse-models-upr-cp": {"module": "3 модуль", "sort": 40, "track": "product-operating-model"},
    "hse-442001-innovation-leadership": {"module": "4 модуль", "sort": 50, "track": "leadership-and-growth"},
    "hse-leadership-corporate-context": {"module": "4 модуль", "sort": 51, "track": "leadership-and-growth"},
    "hse-enterprise-architecture-improvement": {"module": "4 модуль", "sort": 52, "track": "enterprise-architecture"},
}
ASSIGNMENT_TOKENS = ("домаш", "задани", "проект", "аттеста", "выбор кейса", "доступ к кейсам")


@dataclass
class CalendarEvent:
    uid: str
    summary: str
    starts_at_utc: datetime
    ends_at_utc: datetime
    session_url: str = ""
    description: str = ""
    route_id: str = ""
    route_status: str = "unmapped"

    @property
    def starts_at_moscow(self) -> datetime:
        return self.starts_at_utc.astimezone(MOSCOW_TZ)

    @property
    def ends_at_moscow(self) -> datetime:
        return self.ends_at_utc.astimezone(MOSCOW_TZ)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime | None) -> str:
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat() if dt else ""


def normalize_text(value: str) -> str:
    text = clean_whitespace(value).lower().replace("ё", "е")
    text = text.replace("«", "").replace("»", "").replace("‎", "")
    return text


def ics_unescape(value: str) -> str:
    return value.replace("\\n", "\n").replace("\\,", ",").replace("\\;", ";").replace("\\\\", "\\")


def unfold_ics_lines(text: str) -> list[str]:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    unfolded: list[str] = []
    for line in lines:
        if line.startswith((" ", "\t")) and unfolded:
            unfolded[-1] += line[1:]
        else:
            unfolded.append(line)
    return unfolded


def parse_ics_dt(value: str) -> datetime:
    raw = clean_whitespace(value)
    if raw.endswith("Z"):
        return datetime.strptime(raw, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    if "T" in raw:
        return datetime.strptime(raw, "%Y%m%dT%H%M%S").replace(tzinfo=MOSCOW_TZ).astimezone(timezone.utc)
    return datetime.strptime(raw, "%Y%m%d").replace(tzinfo=MOSCOW_TZ).astimezone(timezone.utc)


def parse_iso_date(value: str) -> date | None:
    raw = clean_whitespace(value)
    if not raw:
        return None
    with contextlib.suppress(Exception):
        return datetime.strptime(raw, "%Y-%m-%d").date()
    return None


def resolve_child_lecture_date(child: dict[str, Any]) -> str:
    lecture_date = clean_whitespace(child.get("lecture_date"))
    if lecture_date:
        return lecture_date
    for probe in (child.get("title"), child.get("ref")):
        inferred = extract_date(probe)
        if inferred:
            return inferred
    return ""


def matches_target_dates(lecture_date: str, target_dates: list[str], *, window_days: int = 3) -> bool:
    item_date = parse_iso_date(lecture_date)
    if not item_date:
        return True
    target_date_values = [parsed for parsed in (parse_iso_date(item) for item in target_dates) if parsed]
    if not target_date_values:
        return True
    return any(abs((item_date - target_date).days) <= window_days for target_date in target_date_values)


def is_recording_item(child: dict[str, Any]) -> bool:
    title = normalize_text(child.get("title"))
    ref = clean_whitespace(child.get("ref"))
    content_type = normalize_text(child.get("content_type"))
    suffix = Path(urlparse(ref).path).suffix.lower()
    host = host_of(ref)
    return (
        "запис" in title
        or suffix in MEDIA_EXTENSIONS
        or content_type == "link"
        or any(token in host for token in ("kinescope.io", "mts-link", "webinar"))
    )


def extract_first_url(text: str) -> str:
    match = re.search(r"https?://[^\s<>\"]+", text or "", re.I)
    return clean_whitespace(match.group(0)) if match else ""


def parse_ics_events(text: str) -> list[CalendarEvent]:
    events: list[CalendarEvent] = []
    current: dict[str, str] | None = None
    for line in unfold_ics_lines(text):
        if line == "BEGIN:VEVENT":
            current = {}
            continue
        if line == "END:VEVENT":
            if current:
                starts_at = parse_ics_dt(current.get("DTSTART", ""))
                ends_at = parse_ics_dt(current.get("DTEND", current.get("DTSTART", "")))
                description = ics_unescape(current.get("DESCRIPTION", ""))
                event = CalendarEvent(
                    uid=clean_whitespace(current.get("UID")),
                    summary=ics_unescape(current.get("SUMMARY", "")),
                    starts_at_utc=starts_at,
                    ends_at_utc=ends_at,
                    session_url=extract_first_url(description or current.get("X-ALT-DESC", "")),
                    description=description,
                )
                events.append(event)
            current = None
            continue
        if current is None or ":" not in line:
            continue
        key, value = line.split(":", 1)
        current[key.split(";", 1)[0]] = value
    return events


def map_event_to_route(event: CalendarEvent, routes: list[RouteConfig]) -> tuple[str, str]:
    normalized = normalize_text(event.summary)
    route_by_id = {route.route_id: route for route in routes}
    for alias, route_id in ROUTE_ALIASES.items():
        if alias in normalized and route_id in route_by_id:
            return route_id, "mapped"
    for route in routes:
        if normalize_text(route.course_title) in normalized:
            return route.route_id, "mapped"
    if "модели упр цп" in normalized:
        return "", "unresolved-new-course"
    return "", "unmapped"


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def fetch_ics_text(url: str, *, timeout: int = 60) -> str:
    response = requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
    response.raise_for_status()
    return response.text


def format_dt(dt: datetime) -> str:
    return dt.astimezone(MOSCOW_TZ).strftime("%Y-%m-%d %H:%M")


def sync_route_incremental(
    *,
    pipeline: LecturePipeline,
    route: RouteConfig,
    vault_root: Path,
    runtime: dict[str, bool],
    dry_run: bool,
    target_dates: list[str] | None = None,
) -> dict[str, Any]:
    route_target_dates = [clean_whitespace(item) for item in (target_dates or []) if clean_whitespace(item)]
    if route.sync_mode == "calendar_only":
        return {
            "route_id": route.route_id,
            "course_title": route.course_title,
            "course_ref": clean_whitespace(route.course_ref),
            "sync_mode": route.sync_mode,
            "discovered_items": 0,
            "skipped_terminal": 0,
            "skipped_nonrecording": 0,
            "skipped_missing_date": 0,
            "skipped_date_window": 0,
            "processed_notes": 0,
            "notes_by_status": {},
            "target_dates": route_target_dates,
            "event_status": "tracked-no-source",
            "completed_without_sync": True,
            "sync_warning": "Calendar-only route: discipline is tracked in the calendar, but HSE course source is not configured yet.",
            "notes": [],
        }

    course_ref = clean_whitespace(route.course_ref) or f"https://hse.ispringlearn.ru/content/info/{route.course_id}"
    child_items = pipeline.discover_ispring_course_items(course_ref, max_children=120)
    note_results = []
    skipped_terminal = 0
    skipped_nonrecording = 0
    skipped_missing_date = 0
    skipped_date_window = 0
    for child in child_items:
        child_ref = clean_whitespace(child.get("ref"))
        if not child_ref:
            continue
        title = clean_whitespace(child.get("title"))
        lecture_date = resolve_child_lecture_date(child)
        if route_target_dates:
            if not is_recording_item(child):
                skipped_nonrecording += 1
                continue
            if not lecture_date:
                skipped_missing_date += 1
                continue
            if not matches_target_dates(lecture_date, route_target_dates):
                skipped_date_window += 1
                continue
        note_title = note_title_for(route, title, child_ref)
        note_path = note_path_for(route, note_title, lecture_date, child_ref)
        current_status = current_note_transcript_status(str(note_path))
        if current_status in TERMINAL_STATUSES:
            skipped_terminal += 1
            continue
        note_results.append(
            process_item(
                pipeline=pipeline,
                vault_root=vault_root,
                route=route,
                source=child_ref,
                item_title=title,
                lecture_date=lecture_date,
                runtime=runtime,
                dry_run=dry_run,
            )
        )
    return {
        "route_id": route.route_id,
        "course_title": route.course_title,
        "course_ref": course_ref,
        "sync_mode": route.sync_mode,
        "discovered_items": len(child_items),
        "skipped_terminal": skipped_terminal,
        "skipped_nonrecording": skipped_nonrecording,
        "skipped_missing_date": skipped_missing_date,
        "skipped_date_window": skipped_date_window,
        "processed_notes": len(note_results),
        "notes_by_status": summarize_statuses(note_results),
        "target_dates": route_target_dates,
        "event_status": "completed" if note_results else "pending",
        "notes": [asdict(note) for note in note_results],
    }


def route_tracking_label(route: RouteConfig) -> str:
    return "calendar-only" if route.sync_mode == "calendar_only" else "course-source"


def route_module_label(route: RouteConfig) -> str:
    return DISCIPLINE_META.get(route.route_id, {}).get("module", "Отдельный курс")


def route_sort_index(route: RouteConfig) -> int:
    return int(DISCIPLINE_META.get(route.route_id, {}).get("sort", 999))


def build_discipline_rows(events: list[CalendarEvent], routes: list[RouteConfig], generated_at: datetime) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    event_groups: dict[str, list[CalendarEvent]] = {}
    for event in events:
        if event.route_status == "mapped" and event.route_id:
            event_groups.setdefault(event.route_id, []).append(event)
    for route in routes:
        if route.route_id.endswith("learning-track"):
            continue
        group = event_groups.get(route.route_id, [])
        next_event = min((event for event in group if event.starts_at_utc >= generated_at), key=lambda item: item.starts_at_utc, default=None)
        recent_count = sum(1 for event in group if generated_at - timedelta(days=21) <= event.ends_at_utc < generated_at)
        rows.append(
            {
                "module": route_module_label(route),
                "discipline": route.course_title,
                "route_id": route.route_id,
                "domain": route.domain_name,
                "tracking": route_tracking_label(route),
                "next_session": format_dt(next_event.starts_at_utc) if next_event else "-",
                "recent_sessions": str(recent_count),
            }
        )
    return sorted(
        rows,
        key=lambda item: (
            route_sort_index(next(route for route in routes if route.route_id == item["route_id"])),
            item["next_session"] == "-",
            item["next_session"],
            item["discipline"],
        ),
    )


def route_focus_link(route: RouteConfig) -> str:
    if not route.integration_targets:
        return "-"
    for target in route.integration_targets:
        if "Покрытие материалов Бауманка и ВШЭ" in target:
            continue
        return target
    return route.integration_targets[0]


def is_assignment_item(item: dict[str, Any]) -> bool:
    title = normalize_text(item.get("title"))
    content_type = normalize_text(item.get("content_type"))
    if "ведомост" in title:
        return False
    return content_type == "homework" or any(token in title for token in ASSIGNMENT_TOKENS)


def load_route_assignments(route: RouteConfig) -> list[dict[str, str]]:
    if not route.course_id.isdigit():
        return []
    manifest_path = DEFAULT_OUTPUT_ROOT / "manifests" / f"hse_course_{route.course_id}_inventory.json"
    if not manifest_path.exists():
        return []
    items = load_json(manifest_path, [])
    assignments: list[dict[str, str]] = []
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict) or not is_assignment_item(item):
            continue
        assignments.append(
            {
                "title": clean_whitespace(item.get("title")),
                "content_type": clean_whitespace(item.get("content_type")),
                "ref": clean_whitespace(item.get("ref")),
            }
        )
    return assignments


def assignment_decomposition(title: str, route: RouteConfig) -> list[str]:
    low = normalize_text(title)
    if "выбор кейса" in low:
        return [
            "собрать список кейсов и ограничения",
            "сравнить варианты по value, data richness и сложности",
            "выбрать один кейс и зафиксировать критерии выбора",
            "описать гипотезу и ожидаемый результат",
        ]
    if "доступ к кейсам" in low:
        return [
            "проверить доступы и сохранить рабочие ссылки",
            "собрать папку исходников по кейсу",
            "зафиксировать, какие артефакты обязательны для решения",
        ]
    if "проектное задание" in low:
        return [
            "снять критерии оценивания и формат сдачи",
            "сформулировать цель проекта и scope",
            "собрать основной артефакт: анализ, гипотезы, GTM или продуктовый план",
            "проверить числа, narrative и финальную упаковку",
        ]
    if "трекшн" in low or "гипотез" in low:
        return [
            "описать ICP, сегменты и funnel",
            "собрать traction map по каналам",
            "сформулировать тестируемые гипотезы",
            "задать метрики успеха и план экспериментов",
        ]
    if "финмодел" in low:
        return [
            "зафиксировать assumptions и сценарии",
            "построить unit economics и revenue logic",
            "собрать P&L/cash-flow каркас",
            "сделать sensitivity и вывод по жизнеспособности",
        ]
    if "нетворкинг" in low or "правила" in low or "ожидания" in low:
        return [
            "разобрать кейс и контекст взаимодействия",
            "выписать правила и ожидания сторон",
            "сформировать решения и аргументацию",
            "собрать короткий memo или слайды ответа",
        ]
    if "тренд" in low or "идеи" in low:
        return [
            "собрать сигналы рынка и технологические тренды",
            "сгенерировать shortlist идей",
            "оценить идеи по value/feasibility",
            "выбрать 1-2 направления для защиты",
        ]
    if "задание 1-2" in low or "задание 3" in low:
        return [
            "снять условия задачи и ожидаемый формат ответа",
            "собрать данные, формулы и нужные метрики",
            "решить расчётную или аналитическую часть",
            "дописать интерпретацию и управленческий вывод",
        ]
    if route.domain_slug == "enterprise-architecture":
        return [
            "зафиксировать архитектурную проблему и контекст",
            "разложить решение по доменам и уровням",
            "собрать target-state и change-logic",
            "упаковать артефакт в схему, таблицу или memo",
        ]
    return [
        "снять постановку и ограничения",
        "собрать ключевые данные и входы",
        "сделать основной артефакт ответа",
        "проверить финальную структуру и вывод",
    ]


def discipline_next_action(route: RouteConfig, assignments: list[dict[str, str]], next_event: CalendarEvent | None) -> str:
    if route.sync_mode == "calendar_only":
        return "найти course source или material artifact, иначе дисциплина останется только в календарном трекинге"
    if assignments:
        return f"разобрать ближайшее задание: {assignments[0]['title']}"
    if next_event:
        return "дождаться занятия и записи; automation подхватит новые материалы автоматически"
    return "проверить, есть ли новые capture notes и нужно ли руками разложить материалы по домену"


def group_events_by_route(events: list[CalendarEvent]) -> dict[str, list[CalendarEvent]]:
    grouped: dict[str, list[CalendarEvent]] = {}
    for event in events:
        if event.route_status == "mapped" and event.route_id:
            grouped.setdefault(event.route_id, []).append(event)
    return grouped


def render_schedule_note(
    *,
    events: list[CalendarEvent],
    routes: list[RouteConfig],
    state: dict[str, Any],
    sync_runs: list[dict[str, Any]],
    generated_at: datetime,
) -> str:
    upcoming = [event for event in events if event.starts_at_utc >= generated_at and event.starts_at_utc <= generated_at + timedelta(days=21)]
    recent = [event for event in events if event.ends_at_utc < generated_at and event.ends_at_utc >= generated_at - timedelta(days=21)]
    unresolved = [event for event in events if event.route_status != "mapped"]
    discipline_rows = build_discipline_rows(events, routes, generated_at)
    lines = [
        "---",
        'title: "10 HSE календарь и автоинтейк лекций"',
        'kind: "service"',
        'domain: "cross-domain"',
        'status: "active"',
        "tags:",
        "  - technical-product-management",
        "  - hse",
        "  - schedule-sync",
        "  - lecture-intake",
        "---",
        "",
        "# 10 HSE календарь и автоинтейк лекций",
        "",
        "> [!summary]",
        f"> Последний sync: `{format_dt(generated_at)}` по Москве. Следим за расписанием, матчим занятия к HSE route-ам и автоматически подтягиваем новые записи в vault.",
        "> Отдельный board по дисциплинам и заданиям: [[Технический продакт-менеджмент/90 Сервисные материалы/11 HSE - Мои дисциплины и задания|11 HSE - Мои дисциплины и задания]].",
        "",
        "## Статус",
        f"- events_total: {len(events)}",
        f"- upcoming_21d: {len(upcoming)}",
        f"- recent_21d: {len(recent)}",
        f"- unresolved_events: {len(unresolved)}",
        f"- last_sync_runs: {len(sync_runs)}",
        "",
        "## Мои дисциплины",
        "| discipline | domain | tracking | next_session | recent_21d | route |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in discipline_rows:
        lines.append(
            f"| {row['discipline']} | {row['domain']} | {row['tracking']} | {row['next_session']} | {row['recent_sessions']} | {row['route_id']} |"
        )
    lines.extend(
        [
            "",
        "## Ближайшие занятия",
        "| start_msk | end_msk | summary | route | session |",
        "| --- | --- | --- | --- | --- |",
        ]
    )
    for event in sorted(upcoming, key=lambda item: item.starts_at_utc)[:40]:
        route_label = event.route_id or event.route_status
        lines.append(
            f"| {format_dt(event.starts_at_utc)} | {format_dt(event.ends_at_utc)} | {event.summary} | {route_label} | {event.session_url or '-'} |"
        )
    lines.extend(["", "## Недавние занятия и sync state", "| end_msk | summary | route | state | last_checked | completed |", "| --- | --- | --- | --- | --- | --- |"])
    for event in sorted(recent, key=lambda item: item.ends_at_utc, reverse=True)[:40]:
        event_state = state.get("events", {}).get(event.uid, {})
        lines.append(
            f"| {format_dt(event.ends_at_utc)} | {event.summary} | {event.route_id or event.route_status} | {event_state.get('status', 'pending')} | {event_state.get('last_checked_at', '-')} | {event_state.get('completed_at', '-')} |"
        )
    if unresolved:
        lines.extend(["", "## Unresolved / new course signals", "| start_msk | summary | route_status | session |", "| --- | --- | --- | --- |"])
        for event in sorted(unresolved, key=lambda item: item.starts_at_utc)[:40]:
            lines.append(f"| {format_dt(event.starts_at_utc)} | {event.summary} | {event.route_status} | {event.session_url or '-'} |")
    lines.extend(["", "## Последние sync runs"])
    if sync_runs:
        for run in sync_runs[-10:]:
            event_labels = ", ".join(item.get("event_uid", "") for item in run.get("candidate_events", [])) or "-"
            lines.append(
                f"- events=`{event_labels}` -> `{run.get('route_id')}`: processed={run.get('processed_notes', 0)}, statuses={json.dumps(run.get('notes_by_status', {}), ensure_ascii=False)}"
            )
    else:
        lines.append("- -")
    return "\n".join(lines).strip() + "\n"


def render_discipline_board_note(
    *,
    events: list[CalendarEvent],
    routes: list[RouteConfig],
    state: dict[str, Any],
    generated_at: datetime,
) -> str:
    event_groups = group_events_by_route(events)
    route_by_id = {route.route_id: route for route in routes if not route.route_id.endswith("learning-track")}
    grouped_routes: dict[str, list[RouteConfig]] = {}
    for route in route_by_id.values():
        grouped_routes.setdefault(route_module_label(route), []).append(route)

    lines = [
        "---",
        'title: "11 HSE - Мои дисциплины и задания"',
        'kind: "service"',
        'domain: "cross-domain"',
        'status: "active"',
        "tags:",
        "  - technical-product-management",
        "  - hse",
        "  - study-board",
        "  - assignments",
        "---",
        "",
        "# 11 HSE - Мои дисциплины и задания",
        "",
        "> [!summary]",
        f"> Board по дисциплинам HSE на `{format_dt(generated_at)}`. Здесь сведены модули, ближайшие занятия, официально видимые задания и рабочая декомпозиция.",
        "",
        "## Легенда",
        "- `course-source` = у дисциплины есть HSE course inventory, automation может тянуть материалы и записи.",
        "- `calendar-only` = дисциплина уже видна в календаре, но HSE course source пока не найден, поэтому сейчас доступен только трекинг занятий.",
        "",
    ]

    for module in sorted(grouped_routes, key=lambda label: min(route_sort_index(route) for route in grouped_routes[label])):
        lines.extend([f"## {module}", "| discipline | tracking | next_session | official_tasks | next_action | focus |", "| --- | --- | --- | --- | --- | --- |"])
        for route in sorted(grouped_routes[module], key=route_sort_index):
            assignments = load_route_assignments(route)
            next_event = min((event for event in event_groups.get(route.route_id, []) if event.starts_at_utc >= generated_at), key=lambda item: item.starts_at_utc, default=None)
            next_label = f"[{format_dt(next_event.starts_at_utc)}]({next_event.session_url})" if next_event and next_event.session_url else (format_dt(next_event.starts_at_utc) if next_event else "-")
            lines.append(
                f"| {route.course_title} | {route_tracking_label(route)} | {next_label} | {len(assignments)} | {discipline_next_action(route, assignments, next_event)} | {route_focus_link(route)} |"
            )
        lines.append("")

    lines.extend(["## Дисциплины"])
    for route in sorted(route_by_id.values(), key=route_sort_index):
        assignments = load_route_assignments(route)
        route_events = sorted(event_groups.get(route.route_id, []), key=lambda item: item.starts_at_utc)
        next_event = min((event for event in route_events if event.starts_at_utc >= generated_at), key=lambda item: item.starts_at_utc, default=None)
        recent_states = [state.get("events", {}).get(event.uid, {}) for event in route_events[-3:]]
        latest_status = next((clean_whitespace(item.get("status")) for item in reversed(recent_states) if clean_whitespace(item.get("status"))), "pending")
        lines.extend(
            [
                "",
                f"### {route.course_title}",
                f"- module: {route_module_label(route)}",
                f"- domain: {route.domain_name}",
                f"- tracking: {route_tracking_label(route)}",
                f"- route_id: `{route.route_id}`",
                f"- canonical_focus: {route_focus_link(route)}",
                f"- latest_state: `{latest_status}`",
                f"- next_action: {discipline_next_action(route, assignments, next_event)}",
                "",
                "#### Ближайшие занятия",
                "| when | summary | session |",
                "| --- | --- | --- |",
            ]
        )
        upcoming = [event for event in route_events if event.starts_at_utc >= generated_at][:4]
        if upcoming:
            for event in upcoming:
                session_label = f"[session]({event.session_url})" if event.session_url else "-"
                lines.append(f"| {format_dt(event.starts_at_utc)} | {event.summary} | {session_label} |")
        else:
            lines.append("| - | - | - |")

        lines.extend(["", "#### Официальные задания"])
        if assignments:
            for assignment in assignments:
                source_label = f"[source]({assignment['ref']})" if assignment["ref"] else "-"
                lines.append(f"- `{assignment['title']}` ({assignment['content_type'] or 'item'}) - {source_label}")
                for step in assignment_decomposition(assignment["title"], route):
                    lines.append(f"  - {step}")
        else:
            if route.sync_mode == "calendar_only":
                lines.append("- official assignments не видны: для дисциплины пока нет course inventory/source.")
                lines.append("  - вытащить course page или material artifact из HSE.")
                lines.append("  - после появления source включить route в `course-source` режим.")
                lines.append("  - затем automation сможет собирать задания и новые записи автоматически.")
            else:
                lines.append("- official assignments в текущем inventory не найдены.")
                lines.append("  - проверить свежие capture notes и курс на предмет новых homework items.")
                lines.append("  - если задание появится, automation подхватит его на следующем sync.")

    return "\n".join(lines).strip() + "\n"


def build_summary(
    *,
    generated_at: datetime,
    ics_url: str,
    events: list[CalendarEvent],
    events_by_route: dict[str, list[CalendarEvent]],
    sync_runs: list[dict[str, Any]],
    runtime: dict[str, bool],
    note_path: Path,
    board_note_path: Path,
    state_path: Path,
) -> dict[str, Any]:
    return {
        "generated_at": iso(generated_at),
        "ics_url": ics_url,
        "events_total": len(events),
        "mapped_events": sum(1 for event in events if event.route_status == "mapped"),
        "unresolved_events": sum(1 for event in events if event.route_status != "mapped"),
        "candidate_events": sum(len(items) for items in events_by_route.values()),
        "candidate_routes": len(events_by_route),
        "sync_runs": sync_runs,
        "runtime": runtime,
        "note_path": str(note_path.resolve()),
        "board_note_path": str(board_note_path.resolve()),
        "state_path": str(state_path.resolve()),
    }


def persist_outputs(
    *,
    dry_run: bool,
    generated_at: datetime,
    ics_url: str,
    events: list[CalendarEvent],
    routes: list[RouteConfig],
    state: dict[str, Any],
    events_by_route: dict[str, list[CalendarEvent]],
    sync_runs: list[dict[str, Any]],
    runtime: dict[str, bool],
    note_path: Path,
    board_note_path: Path,
    state_path: Path,
    summary_path: Path,
) -> dict[str, Any]:
    note_content = render_schedule_note(events=events, routes=routes, state=state, sync_runs=state.get("sync_runs", []), generated_at=generated_at)
    board_content = render_discipline_board_note(events=events, routes=routes, state=state, generated_at=generated_at)
    summary = build_summary(
        generated_at=generated_at,
        ics_url=ics_url,
        events=events,
        events_by_route=events_by_route,
        sync_runs=sync_runs,
        runtime=runtime,
        note_path=note_path,
        board_note_path=board_note_path,
        state_path=state_path,
    )
    if not dry_run:
        note_path.parent.mkdir(parents=True, exist_ok=True)
        board_note_path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write_text(note_path.resolve(), note_content)
        atomic_write_text(board_note_path.resolve(), board_content)
        atomic_write_json(state_path.resolve(), state)
        atomic_write_json(summary_path.resolve(), summary)
    return summary


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sync HSE calendar feed and auto-ingest recent sessions into Obsidian")
    parser.add_argument("--ics-url", default=DEFAULT_ICS_URL)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--vault-root", type=Path, default=DEFAULT_VAULT_ROOT)
    parser.add_argument("--note-path", type=Path, default=DEFAULT_NOTE_PATH)
    parser.add_argument("--board-note-path", type=Path, default=DEFAULT_BOARD_NOTE_PATH)
    parser.add_argument("--state-path", type=Path, default=DEFAULT_STATE_PATH)
    parser.add_argument("--summary-path", type=Path, default=DEFAULT_SYNC_SUMMARY_PATH)
    parser.add_argument("--lookback-days", type=int, default=21)
    parser.add_argument("--check-cooldown-hours", type=int, default=6)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force-routes", nargs="*", default=[])
    parser.add_argument("--whisper-model", default="tiny")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    generated_at = utc_now()
    config_payload, hse_routes, _ = load_route_configs(args.config.resolve(), args.vault_root.resolve())
    route_by_id = {route.route_id: route for route in hse_routes}

    events = parse_ics_events(fetch_ics_text(args.ics_url))
    for event in events:
        event.route_id, event.route_status = map_event_to_route(event, hse_routes)

    state = load_json(args.state_path.resolve(), {"events": {}, "sync_runs": []})
    cookie_header_by_host: dict[str, str] = {}
    hse_cookie_domain = clean_whitespace(config_payload.get("hse", {}).get("cookie_domain"))
    hse_cookie_file = Path(config_payload.get("hse", {}).get("chrome_cookie_file", "")).expanduser() if config_payload.get("hse", {}).get("chrome_cookie_file") else None
    if hse_cookie_domain:
        cookie_header_by_host[hse_cookie_domain] = build_cookie_header(hse_cookie_domain, cookie_file=hse_cookie_file)
    pipeline = LecturePipeline(
        PipelineConfig(
            output_root=DEFAULT_OUTPUT_ROOT.resolve(),
            whisper_model=args.whisper_model,
            language="ru",
            dry_run=args.dry_run,
            resume=False,
            force=False,
            cookie_header_by_host=cookie_header_by_host,
        )
    )
    runtime = runtime_capabilities()

    candidate_events: list[CalendarEvent] = []
    lookback = timedelta(days=max(1, args.lookback_days))
    cooldown = timedelta(hours=max(1, args.check_cooldown_hours))
    force_routes = {clean_whitespace(item) for item in args.force_routes if clean_whitespace(item)}

    for event in sorted(events, key=lambda item: item.ends_at_utc):
        if event.route_status != "mapped" or not event.route_id:
            continue
        if event.ends_at_utc > generated_at:
            continue
        if event.ends_at_utc < generated_at - lookback:
            continue
        if force_routes and event.route_id not in force_routes:
            continue
        event_state = state.get("events", {}).get(event.uid, {})
        completed_at = clean_whitespace(event_state.get("completed_at"))
        last_checked_at_raw = clean_whitespace(event_state.get("last_checked_at"))
        if completed_at and not force_routes:
            continue
        if last_checked_at_raw and not force_routes:
            with contextlib.suppress(Exception):
                last_checked_at = datetime.fromisoformat(last_checked_at_raw)
                if generated_at - last_checked_at < cooldown:
                    continue
        candidate_events.append(event)

    events_by_route: dict[str, list[CalendarEvent]] = {}
    for event in candidate_events:
        events_by_route.setdefault(event.route_id, []).append(event)

    sync_runs: list[dict[str, Any]] = []
    state.setdefault("sync_runs", [])
    for event in candidate_events:
        event_state = state.setdefault("events", {}).setdefault(event.uid, {})
        event_state.update(
            {
                "summary": event.summary,
                "session_url": event.session_url,
                "route_id": event.route_id,
                "status": "queued" if not args.dry_run else event_state.get("status", "pending"),
            }
        )
    persist_outputs(
        dry_run=args.dry_run,
        generated_at=generated_at,
        ics_url=args.ics_url,
        events=events,
        routes=hse_routes,
        state=state,
        events_by_route=events_by_route,
        sync_runs=sync_runs,
        runtime=runtime,
        note_path=args.note_path,
        board_note_path=args.board_note_path,
        state_path=args.state_path,
        summary_path=args.summary_path,
    )

    for route_id, route_events in sorted(
        events_by_route.items(),
        key=lambda item: (route_by_id[item[0]].sync_mode != "calendar_only", item[0]),
    ):
        route = route_by_id[route_id]
        target_dates = sorted(
            {
                event.starts_at_moscow.date().isoformat()
                for event in route_events
            }
            | {
                event.ends_at_moscow.date().isoformat()
                for event in route_events
            }
        )
        run_summary = sync_route_incremental(
            pipeline=pipeline,
            route=route,
            vault_root=args.vault_root.resolve(),
            runtime=runtime,
            dry_run=args.dry_run,
            target_dates=target_dates,
        )
        run_record = {
            "route_id": route_id,
            "candidate_events": [
                {
                    "event_uid": event.uid,
                    "event_summary": event.summary,
                    "ends_at": iso(event.ends_at_utc),
                }
                for event in sorted(route_events, key=lambda item: item.ends_at_utc)
            ],
            **run_summary,
        }
        sync_runs.append(run_record)
        state["sync_runs"].append(run_record)
        event_status = clean_whitespace(run_summary.get("event_status")) or ("completed" if run_summary["processed_notes"] > 0 else "pending")
        completed_without_sync = bool(run_summary.get("completed_without_sync", False))
        for event in route_events:
            event_state = state.setdefault("events", {}).setdefault(event.uid, {})
            event_state.update(
                {
                    "summary": event.summary,
                    "session_url": event.session_url,
                    "route_id": event.route_id,
                    "status": event_status,
                    "last_checked_at": iso(generated_at),
                    "completed_at": iso(generated_at) if run_summary["processed_notes"] > 0 or completed_without_sync else event_state.get("completed_at", ""),
                    "last_sync_result": {
                        "processed_notes": run_summary["processed_notes"],
                        "notes_by_status": run_summary["notes_by_status"],
                        "sync_mode": run_summary.get("sync_mode", route.sync_mode),
                        "sync_warning": run_summary.get("sync_warning", ""),
                    },
                }
            )
        persist_outputs(
            dry_run=args.dry_run,
            generated_at=generated_at,
            ics_url=args.ics_url,
            events=events,
            routes=hse_routes,
            state=state,
            events_by_route=events_by_route,
            sync_runs=sync_runs,
            runtime=runtime,
            note_path=args.note_path,
            board_note_path=args.board_note_path,
            state_path=args.state_path,
            summary_path=args.summary_path,
        )

    summary = build_summary(
        generated_at=generated_at,
        ics_url=args.ics_url,
        events=events,
        events_by_route=events_by_route,
        sync_runs=sync_runs,
        runtime=runtime,
        note_path=args.note_path,
        board_note_path=args.board_note_path,
        state_path=args.state_path,
    )

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
