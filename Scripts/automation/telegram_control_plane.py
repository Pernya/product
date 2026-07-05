#!/usr/bin/env python3
from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import os
import re
import sys
import tempfile
import textwrap
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import requests
import yaml


SCRIPT_DIR = Path(__file__).resolve().parent
VAULT_ROOT = Path(os.getenv("OBSIDIAN_VAULT", str(SCRIPT_DIR.parents[1]))).resolve()
TPM_ROOT = VAULT_ROOT / "Технический продакт-менеджмент"
SERVICE_ROOT = TPM_ROOT / "90 Сервисные материалы"
AUTOMATION_ROOT = VAULT_ROOT / "automation"

RUNTIME_ROOT = AUTOMATION_ROOT / "telegram_control_plane"
STATE_ROOT = RUNTIME_ROOT / "state"
LOG_ROOT = RUNTIME_ROOT / "logs"
OUTBOX_ROOT = RUNTIME_ROOT / "outbox"
HEALTH_ROOT = RUNTIME_ROOT / "health"

REGISTRY_NOTE = SERVICE_ROOT / "15 Telegram control plane - registry.md"
HEALTH_NOTE = SERVICE_ROOT / "16 Telegram control plane - health.md"
SETUP_NOTE = SERVICE_ROOT / "17 Telegram control plane - setup.md"
DIGEST_ROOT = SERVICE_ROOT / "16 Telegram control plane - Digests"
CAPTURE_ROOT = TPM_ROOT / "Inbox" / "Telegram"

SUMMARY_PATH = STATE_ROOT / "last_run.json"
TOPICS_STATE_PATH = STATE_ROOT / "private_topics.json"
SCOPES_STATE_PATH = STATE_ROOT / "scope_cursors.json"
MESSAGES_ROOT = STATE_ROOT / "messages"
DIALOGS_STATE_PATH = STATE_ROOT / "dialogs_inventory.json"
TOPICS_INVENTORY_PATH = STATE_ROOT / "topics_inventory.json"

LOCAL_TZ = ZoneInfo(os.getenv("AUTOPILOT_TIMEZONE", "Europe/Moscow"))
LAUNCHD_LABEL = "com.pernya.telegram-control-plane"
DEFAULT_PRIVATE_TOPICS = [
    "Autopilot",
    "Capture",
    "Group Intel",
    "HSE",
    "Review",
    "Повторение",
    "Продуктовая аналитика",
    "МУЦП и Avito",
    "Цифровые бизнес-модели",
    "Лидерство",
    "Техноброкер",
    "Задания и дедлайны",
]
READ_COMMAND_RE = re.compile(r"^\s*/(?P<verb>digest|search|capture|scopes)\b(?P<rest>.*)$", re.I)


def now_local() -> datetime:
    return datetime.now(LOCAL_TZ)


def iso_now() -> str:
    return now_local().isoformat(timespec="seconds")


def ensure_runtime_dirs() -> None:
    for path in (RUNTIME_ROOT, STATE_ROOT, LOG_ROOT, OUTBOX_ROOT, HEALTH_ROOT, MESSAGES_ROOT):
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
        values[key.strip()] = value.strip().strip("'").strip('"')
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
    rendered = yaml.safe_dump(data, allow_unicode=True, sort_keys=False).strip()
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
    text = str(value).strip()
    if not text:
        return default
    try:
        return int(float(text))
    except ValueError:
        return default


def slugify(value: str, limit: int = 64) -> str:
    normalized = re.sub(r"[^\w\s-]+", " ", value, flags=re.UNICODE)
    normalized = re.sub(r"\s+", "-", normalized, flags=re.UNICODE).strip("-_ ").lower()
    return normalized[:limit] or "item"


def make_scope_digest_id(scope_id: str, ts: str) -> str:
    return f"{ts}-{slugify(scope_id, 32)}"


def write_registry_note_if_missing() -> None:
    if REGISTRY_NOTE.exists():
        return
    frontmatter = {
        "title": "15 Telegram control plane - registry",
        "kind": "service",
        "domain": "cross-domain",
        "status": "active",
        "telegram_private_topics": [{"name": name, "enabled": True} for name in DEFAULT_PRIVATE_TOPICS],
        "telegram_read_scopes": [
            {
                "scope_id": "education-intel",
                "chat_id": "-1003844098030",
                "chat_title": "Education",
                "chat_mode": "whole_chat",
                "allowed_thread_ids": [],
                "allowed_thread_titles": [],
                "ingest_mode": "digest",
                "enabled": True,
            },
            {
                "scope_id": "education-assignments",
                "chat_id": "-1003844098030",
                "chat_title": "Education",
                "chat_mode": "forum_topics",
                "allowed_thread_ids": [],
                "allowed_thread_titles": [],
                "ingest_mode": "assignment_watch",
                "enabled": False,
            },
        ],
    }
    body = textwrap.dedent(
        """\
        # 15 Telegram control plane - registry

        > [!summary]
        > Эта note — source of truth для Telegram scope и fixed bot topics. Редактируйте frontmatter, а не runtime JSON.

        ## Как это устроено
        - `telegram_private_topics` — фиксированные темы для write-surface бота.
        - `telegram_read_scopes` — whitelist чатов и forum-topics, которые можно читать через ваш local read-only user session.
        - `chat_mode: whole_chat` читает весь чат.
        - `chat_mode: forum_topics` читает только `allowed_thread_ids`.
        - `ingest_mode: digest` делает только digest.
        - `ingest_mode: capture_candidates` создаёт signals для последующего manual capture.
        - `ingest_mode: assignment_watch` ищет assignment/deadline-class сигналы для автопилота.

        ## Важные ограничения
        - Telegram topics работают только в `forum supergroup`, не в обычном личном диалоге.
        - Личный аккаунт Telegram используется только как `read-only user session`.
        - Бот не должен писать в source-группы автоматически.

        ## Команды бота
        - `/scopes`
        - `/digest <scope-id>`
        - `/search <scope-id> <query>`
        - `/capture <scope-id> <message-ref>`
        """
    )
    write_text_atomic(REGISTRY_NOTE, dump_frontmatter(frontmatter) + body)


def normalize_private_topics(raw: Any) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    if not isinstance(raw, list):
        raw = []
    for item in raw:
        if isinstance(item, str):
            result.append({"name": item.strip(), "enabled": True})
            continue
        if not isinstance(item, dict):
            continue
        name = str(item.get("name", "")).strip()
        if not name:
            continue
        result.append({"name": name, "enabled": bool(item.get("enabled", True))})
    if result:
        return result
    return [{"name": name, "enabled": True} for name in DEFAULT_PRIVATE_TOPICS]


def normalize_read_scopes(raw: Any) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    if not isinstance(raw, list):
        raw = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        scope = {
            "scope_id": str(item.get("scope_id", "")).strip(),
            "chat_id": str(item.get("chat_id", "")).strip(),
            "chat_title": str(item.get("chat_title", "")).strip(),
            "chat_mode": str(item.get("chat_mode", "whole_chat")).strip() or "whole_chat",
            "allowed_thread_ids": [safe_int(value) for value in item.get("allowed_thread_ids", []) if safe_int(value) > 0],
            "allowed_thread_titles": [str(value).strip() for value in item.get("allowed_thread_titles", []) if str(value).strip()],
            "ingest_mode": str(item.get("ingest_mode", "digest")).strip() or "digest",
            "enabled": bool(item.get("enabled", True)),
        }
        if not scope["scope_id"] or not scope["chat_id"]:
            continue
        result.append(scope)
    return result


def load_registry() -> dict[str, Any]:
    write_registry_note_if_missing()
    frontmatter, body = split_frontmatter(read_text(REGISTRY_NOTE))
    return {
        "path": str(REGISTRY_NOTE),
        "title": str(frontmatter.get("title", "15 Telegram control plane - registry")),
        "private_topics": normalize_private_topics(frontmatter.get("telegram_private_topics")),
        "read_scopes": normalize_read_scopes(frontmatter.get("telegram_read_scopes")),
        "body": body,
    }


def bot_api_request(env: dict[str, str], method: str, params: dict[str, Any], *, use_get: bool = False) -> dict[str, Any]:
    token = env.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        return {"ok": False, "description": "missing-telegram-bot-token"}
    url = f"https://api.telegram.org/bot{token}/{method}"
    try:
        if use_get:
            response = requests.get(url, params=params, timeout=30)
        else:
            response = requests.post(url, data=params, timeout=30)
    except requests.RequestException as exc:
        return {"ok": False, "description": f"request-failed: {exc}"}
    try:
        return response.json()
    except ValueError:
        return {"ok": False, "description": f"non-json-response:{response.status_code}", "status_code": response.status_code}


def preferred_write_chat_id(env: dict[str, str]) -> str:
    return (
        env.get("AUTOPILOT_TELEGRAM_FORUM_CHAT_ID")
        or env.get("AUTOPILOT_TELEGRAM_CHAT_ID")
        or env.get("TELEGRAM_ALLOWED_USER_ID")
        or ""
    ).strip()


def inspect_write_surface(env: dict[str, str]) -> dict[str, Any]:
    chat_id = preferred_write_chat_id(env)
    if not chat_id:
        return {"status": "degraded", "reason": "missing-write-chat-id", "chat_id": ""}
    chat_info = bot_api_request(env, "getChat", {"chat_id": chat_id}, use_get=True)
    if not chat_info.get("ok"):
        return {"status": "degraded", "reason": f"getChat-failed:{chat_info.get('description', 'unknown')}", "chat_id": chat_id}
    result = chat_info.get("result") or {}
    chat_type = str(result.get("type", "unknown"))
    surface = {
        "chat_id": chat_id,
        "chat_type": chat_type,
        "title": result.get("title") or result.get("username") or result.get("first_name") or "",
        "is_forum": bool(result.get("is_forum", False)),
        "status": "ready",
        "reason": "",
    }
    if chat_type == "private":
        surface["status"] = "degraded"
        surface["reason"] = "private-chat-has-no-topics"
        return surface
    if chat_type != "supergroup":
        surface["status"] = "degraded"
        surface["reason"] = "write-surface-is-not-supergroup"
        return surface
    if not surface["is_forum"]:
        surface["status"] = "degraded"
        surface["reason"] = "supergroup-topics-disabled"
        return surface
    admins = bot_api_request(env, "getChatAdministrators", {"chat_id": chat_id}, use_get=True)
    if not admins.get("ok"):
        surface["status"] = "degraded"
        surface["reason"] = f"getChatAdministrators-failed:{admins.get('description', 'unknown')}"
        return surface
    bot_username = (bot_api_request(env, "getMe", {}, use_get=True).get("result") or {}).get("username", "")
    surface["bot_admin"] = False
    surface["can_manage_topics"] = False
    for item in admins.get("result", []):
        user = item.get("user") or {}
        if bool(user.get("is_bot")) and user.get("username") == bot_username:
            surface["bot_admin"] = item.get("status") in {"administrator", "creator"}
            surface["can_manage_topics"] = bool(item.get("can_manage_topics", False))
            break
    if not surface["bot_admin"] or not surface["can_manage_topics"]:
        surface["status"] = "degraded"
        surface["reason"] = "bot-missing-forum-topic-rights"
    return surface


def load_topics_state() -> dict[str, Any]:
    state = load_json(TOPICS_STATE_PATH, {})
    if not isinstance(state, dict):
        state = {}
    state.setdefault("topics", {})
    return state


def bootstrap_private_topics(env: dict[str, str], registry: dict[str, Any], dry_run: bool) -> dict[str, Any]:
    ensure_runtime_dirs()
    surface = inspect_write_surface(env)
    state = load_topics_state()
    state["updated_at"] = iso_now()
    state["write_surface"] = {
        "chat_id": surface.get("chat_id", ""),
        "chat_type": surface.get("chat_type", ""),
        "title": surface.get("title", ""),
    }
    topics_state = state.setdefault("topics", {})
    created: list[str] = []
    skipped: list[str] = []
    errors: list[str] = []
    if surface.get("status") != "ready":
        state["status"] = "degraded"
        state["reason"] = surface.get("reason", "write-surface-not-ready")
        write_json(TOPICS_STATE_PATH, state)
        return {
            "status": "degraded",
            "reason": surface.get("reason", "write-surface-not-ready"),
            "write_surface": surface,
            "topics": topics_state,
            "created": created,
            "skipped": skipped,
        }
    state["status"] = "ready"
    state["reason"] = ""
    for topic in registry["private_topics"]:
        name = str(topic.get("name", "")).strip()
        if not name or not topic.get("enabled", True):
            continue
        if name in topics_state and safe_int(topics_state[name].get("message_thread_id")) > 0:
            skipped.append(name)
            continue
        if dry_run:
            created.append(name)
            continue
        created_payload = bot_api_request(env, "createForumTopic", {"chat_id": surface["chat_id"], "name": name})
        if not created_payload.get("ok"):
            errors.append(f"{name}: {created_payload.get('description', 'unknown-error')}")
            continue
        result = created_payload.get("result") or {}
        topics_state[name] = {
            "message_thread_id": safe_int(result.get("message_thread_id")),
            "name": name,
            "created_at": iso_now(),
        }
        created.append(name)
    if errors:
        state["status"] = "degraded"
        state["reason"] = "; ".join(errors[:3])
    write_json(TOPICS_STATE_PATH, state)
    return {
        "status": state.get("status", "ready"),
        "reason": state.get("reason", ""),
        "write_surface": surface,
        "topics": topics_state,
        "created": created,
        "skipped": skipped,
    }


def topic_thread_id(topic_name: str) -> int:
    state = load_topics_state()
    payload = (state.get("topics") or {}).get(topic_name) or {}
    return safe_int(payload.get("message_thread_id"), 0)


def bot_send_message(env: dict[str, str], text: str, topic_name: str = "Autopilot", dry_run: bool = False, reply_markup: dict[str, Any] | None = None) -> dict[str, Any]:
    surface = inspect_write_surface(env)
    chat_id = surface.get("chat_id") or preferred_write_chat_id(env)
    if not env.get("TELEGRAM_BOT_TOKEN", "").strip() or not chat_id:
        return {"status": "degraded", "reason": "missing-telegram-config", "chat_id": chat_id, "topic_name": topic_name}
    payload = {
        "chat_id": chat_id,
        "text": text,
        "disable_web_page_preview": "true",
    }
    if reply_markup:
        payload["reply_markup"] = json.dumps(reply_markup, ensure_ascii=False)
    if surface.get("status") == "ready" and surface.get("chat_type") == "supergroup":
        thread_id = topic_thread_id(topic_name)
        if thread_id <= 0:
            return {
                "status": "degraded",
                "reason": f"missing-topic-mapping:{topic_name}",
                "chat_id": chat_id,
                "topic_name": topic_name,
            }
        payload["message_thread_id"] = str(thread_id)
    elif surface.get("chat_type") == "private":
        return {"status": "degraded", "reason": "private-chat-has-no-topics", "chat_id": chat_id, "topic_name": topic_name}
    elif surface.get("status") != "ready":
        # Keep current DM fallback working, but do not hide the degraded state.
        if surface.get("chat_type") != "private":
            return {"status": "degraded", "reason": surface.get("reason", "write-surface-not-ready"), "chat_id": chat_id, "topic_name": topic_name}
    if dry_run:
        return {"status": "dry-run", "chat_id": chat_id, "topic_name": topic_name, "payload": payload}
    response = bot_api_request(env, "sendMessage", payload)
    status = "sent" if response.get("ok") else "degraded"
    if surface.get("chat_type") == "private" and status == "sent":
        status = "dm-fallback"
    return {
        "status": status,
        "chat_id": chat_id,
        "topic_name": topic_name,
        "response": response,
        "write_surface": surface,
    }


def bot_send_reply(
    env: dict[str, str],
    chat_id: str,
    text: str,
    reply_to_message_id: str = "",
    message_thread_id: str = "",
    dry_run: bool = False,
) -> dict[str, Any]:
    if not env.get("TELEGRAM_BOT_TOKEN", "").strip() or not chat_id:
        return {"status": "degraded", "reason": "missing-telegram-config"}
    payload: dict[str, Any] = {
        "chat_id": chat_id,
        "text": text,
        "disable_web_page_preview": "true",
    }
    if message_thread_id:
        payload["message_thread_id"] = str(message_thread_id)
    if reply_to_message_id:
        payload["reply_parameters"] = json.dumps({"message_id": safe_int(reply_to_message_id)}, ensure_ascii=False)
    if dry_run:
        return {"status": "dry-run", "payload": payload}
    response = bot_api_request(env, "sendMessage", payload)
    return {"status": "sent" if response.get("ok") else "degraded", "response": response}


def bot_answer_callback(env: dict[str, str], callback_query_id: str, text: str = "", dry_run: bool = False) -> dict[str, Any]:
    callback_query_id = str(callback_query_id or "").strip()
    if not env.get("TELEGRAM_BOT_TOKEN", "").strip() or not callback_query_id:
        return {"status": "degraded", "reason": "missing-telegram-config-or-callback-query-id"}
    payload: dict[str, Any] = {"callback_query_id": callback_query_id}
    if text.strip():
        payload["text"] = text.strip()[:180]
    if dry_run:
        return {"status": "dry-run", "payload": payload}
    response = bot_api_request(env, "answerCallbackQuery", payload)
    return {"status": "sent" if response.get("ok") else "degraded", "response": response}


def telethon_runtime(env: dict[str, str]) -> tuple[str, Any, str]:
    api_id = (env.get("TG_API_ID") or env.get("TELEGRAM_API_ID") or "").strip()
    api_hash = (env.get("TG_API_HASH") or env.get("TELEGRAM_API_HASH") or "").strip()
    if not api_id or not api_hash:
        return "degraded", None, "missing-mtproto-api-credentials"
    try:
        from telethon.sync import TelegramClient  # type: ignore
    except Exception:
        return "degraded", None, "telethon-not-installed"
    session_path = Path(env.get("TELEGRAM_USER_SESSION_PATH", str(STATE_ROOT / "telethon_user"))).expanduser()
    try:
        client = TelegramClient(str(session_path), int(api_id), api_hash)
        client.connect()
        if not client.is_user_authorized():
            client.disconnect()
            return "degraded", None, "telegram-user-session-login-required"
        return "ready", client, ""
    except Exception as exc:  # noqa: BLE001
        return "degraded", None, f"telethon-connect-failed:{exc}"


def open_telethon_client(env: dict[str, str]) -> tuple[str, Any, str]:
    api_id = (env.get("TG_API_ID") or env.get("TELEGRAM_API_ID") or "").strip()
    api_hash = (env.get("TG_API_HASH") or env.get("TELEGRAM_API_HASH") or "").strip()
    if not api_id or not api_hash:
        return "degraded", None, "missing-mtproto-api-credentials"
    try:
        from telethon.sync import TelegramClient  # type: ignore
    except Exception:
        return "degraded", None, "telethon-not-installed"
    session_path = Path(env.get("TELEGRAM_USER_SESSION_PATH", str(STATE_ROOT / "telethon_user"))).expanduser()
    try:
        client = TelegramClient(str(session_path), int(api_id), api_hash)
        client.connect()
        return "ready", client, ""
    except Exception as exc:  # noqa: BLE001
        return "degraded", None, f"telethon-connect-failed:{exc}"


def authorize_user_session(env: dict[str, str], phone: str = "", code: str = "", password: str = "") -> dict[str, Any]:
    status, client, reason = open_telethon_client(env)
    if status != "ready" or client is None:
        return {"status": "degraded", "reason": reason}
    try:
        if client.is_user_authorized():
            me = client.get_me()
            return {
                "status": "ready",
                "reason": "",
                "authorized": True,
                "user_id": safe_int(getattr(me, "id", 0), 0),
                "username": getattr(me, "username", "") or "",
                "display_name": " ".join(filter(None, [getattr(me, "first_name", ""), getattr(me, "last_name", "")])).strip(),
            }
        phone = phone.strip() or env.get("TELEGRAM_PHONE", "").strip()
        if not phone:
            if not sys.stdin.isatty():
                return {"status": "degraded", "reason": "missing-phone-and-noninteractive-shell"}
            phone = input("Telegram phone (+7999...): ").strip()
        sent = client.send_code_request(phone)
        if not code:
            if not sys.stdin.isatty():
                return {"status": "degraded", "reason": "verification-code-required"}
            code = input("Telegram code: ").strip()
        try:
            client.sign_in(phone=phone, code=code, phone_code_hash=sent.phone_code_hash)
        except Exception as exc:  # noqa: BLE001
            if exc.__class__.__name__ == "SessionPasswordNeededError":
                if not password:
                    if not sys.stdin.isatty():
                        return {"status": "degraded", "reason": "2fa-password-required"}
                    password = getpass.getpass("Telegram 2FA password: ").strip()
                client.sign_in(password=password)
            else:
                return {"status": "degraded", "reason": f"sign-in-failed:{exc}"}
        me = client.get_me()
        return {
            "status": "ready",
            "reason": "",
            "authorized": True,
            "user_id": safe_int(getattr(me, "id", 0), 0),
            "username": getattr(me, "username", "") or "",
            "display_name": " ".join(filter(None, [getattr(me, "first_name", ""), getattr(me, "last_name", "")])).strip(),
        }
    finally:
        client.disconnect()


def list_dialogs(env: dict[str, str], groups_only: bool = False, limit: int = 100) -> dict[str, Any]:
    status, client, reason = telethon_runtime(env)
    if status != "ready" or client is None:
        return {"status": "degraded", "reason": reason, "dialogs": []}
    try:
        from telethon import utils  # type: ignore

        dialogs: list[dict[str, Any]] = []
        for dialog in client.iter_dialogs(limit=limit):
            if groups_only and not (dialog.is_group or dialog.is_channel):
                continue
            entity = dialog.entity
            peer_type = "user"
            if dialog.is_group:
                peer_type = "group"
            if dialog.is_channel:
                peer_type = "channel-or-supergroup"
            dialogs.append(
                {
                    "chat_id": str(utils.get_peer_id(entity)),
                    "title": dialog.name,
                    "peer_type": peer_type,
                    "is_forum": bool(getattr(entity, "forum", False)),
                    "username": str(getattr(entity, "username", "") or ""),
                }
            )
        write_json(DIALOGS_STATE_PATH, {"generated_at": iso_now(), "dialogs": dialogs})
        return {"status": "ready", "reason": "", "dialogs": dialogs}
    finally:
        client.disconnect()


def list_forum_topics(env: dict[str, str], chat_id: str, limit: int = 100) -> dict[str, Any]:
    status, client, reason = telethon_runtime(env)
    if status != "ready" or client is None:
        return {"status": "degraded", "reason": reason, "topics": []}
    try:
        from telethon.tl.functions.channels import GetForumTopicsRequest  # type: ignore

        entity = client.get_entity(int(chat_id))
        result = client(
            GetForumTopicsRequest(
                channel=entity,
                offset_date=None,
                offset_id=0,
                offset_topic=0,
                limit=limit,
                q="",
            )
        )
        topics: list[dict[str, Any]] = []
        for topic in getattr(result, "topics", []) or []:
            topics.append(
                {
                    "thread_id": safe_int(getattr(topic, "id", 0), 0),
                    "title": str(getattr(topic, "title", "") or ""),
                    "top_message_id": safe_int(getattr(topic, "top_message", 0), 0),
                }
            )
        write_json(TOPICS_INVENTORY_PATH, {"generated_at": iso_now(), "chat_id": str(chat_id), "topics": topics})
        return {"status": "ready", "reason": "", "chat_id": str(chat_id), "topics": topics}
    except Exception as exc:  # noqa: BLE001
        return {"status": "degraded", "reason": f"list-topics-failed:{exc}", "chat_id": str(chat_id), "topics": []}
    finally:
        client.disconnect()


def message_cache_path(scope_id: str) -> Path:
    return MESSAGES_ROOT / f"{slugify(scope_id, 80)}.jsonl"


def read_cached_messages(scope_id: str) -> list[dict[str, Any]]:
    path = message_cache_path(scope_id)
    if not path.exists():
        return []
    result: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            result.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return result


def append_cached_messages(scope_id: str, messages: list[dict[str, Any]]) -> None:
    if not messages:
        return
    path = message_cache_path(scope_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        for item in messages:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")


def telegram_message_link(chat_id: str, message_id: int) -> str:
    if chat_id.startswith("-100"):
        return f"https://t.me/c/{chat_id[4:]}/{message_id}"
    return ""


def extract_message_thread_id(message: Any) -> int:
    for attr in ("reply_to_top_id", "top_msg_id"):
        value = safe_int(getattr(message, attr, None), 0)
        if value > 0:
            return value
    reply_to = getattr(message, "reply_to", None)
    if reply_to is not None:
        for attr in ("reply_to_top_id", "top_msg_id", "reply_to_msg_id"):
            value = safe_int(getattr(reply_to, attr, None), 0)
            if value > 0:
                return value
    return 0


def render_digest_note(scope: dict[str, Any], messages: list[dict[str, Any]]) -> Path:
    if not messages:
        timestamp = now_local()
    else:
        timestamp = datetime.fromisoformat(messages[-1]["date"])
    note_id = make_scope_digest_id(scope["scope_id"], timestamp.strftime("%Y-%m-%d"))
    path = DIGEST_ROOT / timestamp.strftime("%Y") / timestamp.strftime("%m") / f"{note_id}.md"
    frontmatter = {
        "title": f"Telegram digest - {scope['chat_title']} - {scope['scope_id']}",
        "kind": "service",
        "domain": "cross-domain",
        "status": "active",
        "scope_id": scope["scope_id"],
        "chat_id": scope["chat_id"],
        "ingest_mode": scope["ingest_mode"],
        "date_created": timestamp.strftime("%Y-%m-%d"),
        "tags": ["telegram", "digest", "service"],
    }
    lines = [
        f"# Telegram digest — {scope['chat_title']}",
        "",
        f"- scope_id: `{scope['scope_id']}`",
        f"- ingest_mode: `{scope['ingest_mode']}`",
        f"- new_messages: `{len(messages)}`",
        "",
        "## Messages",
    ]
    for item in messages[:30]:
        lines.append(
            f"- `{item['date']}` | `{item.get('sender_name') or item.get('sender_id') or 'unknown'}` | `{item['message_id']}`"
        )
        if item.get("thread_id"):
            lines.append(f"  thread_id: `{item['thread_id']}`")
        snippet = str(item.get("text", "")).strip().replace("\n", " ")
        lines.append(f"  text: {snippet[:280] or '-'}")
        if item.get("link"):
            lines.append(f"  link: [open]({item['link']})")
    write_text_atomic(path, dump_frontmatter(frontmatter) + "\n".join(lines).rstrip() + "\n")
    return path


def detect_signal_type(scope: dict[str, Any], text: str) -> str | None:
    lowered = text.lower()
    if scope["ingest_mode"] == "assignment_watch":
        if any(token in lowered for token in ["дз", "домаш", "assignment", "homework", "сдать", "deadline", "due", "дедлайн"]):
            return "assignment"
    if any(token in lowered for token in ["дедлайн", "deadline", "due ", "сдать", "submit", "к следующему"]):
        return "deadline"
    if scope["ingest_mode"] == "capture_candidates" and len(lowered) >= 40:
        return "capture_candidate"
    return None


def build_signal_candidates(scope: dict[str, Any], messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for item in messages:
        signal_type = detect_signal_type(scope, str(item.get("text", "")))
        if not signal_type:
            continue
        title_seed = str(item.get("text", "")).strip().replace("\n", " ")
        title = f"Telegram: {scope['chat_title']} — {title_seed[:72] or item['message_id']}"
        results.append(
            {
                "candidate_id": hashlib.sha1(f"{scope['scope_id']}|{item['message_id']}".encode("utf-8")).hexdigest()[:12],
                "scope_id": scope["scope_id"],
                "signal_type": signal_type,
                "title": title,
                "chat_title": scope["chat_title"],
                "chat_id": scope["chat_id"],
                "message_id": item["message_id"],
                "thread_id": item.get("thread_id", 0),
                "date": item["date"],
                "message_link": item.get("link", ""),
                "text": title_seed[:600],
                "next_action": "Открыть сообщение, снять обязательство и перевести его в явный deliverable.",
            }
        )
    return results


def sync_read_scopes(env: dict[str, str], registry: dict[str, Any], dry_run: bool) -> dict[str, Any]:
    enabled_scopes = [scope for scope in registry["read_scopes"] if scope.get("enabled", True)]
    if not enabled_scopes:
        return {"status": "idle", "reason": "no-enabled-scopes", "scopes": [], "action_candidates": []}
    status, client, reason = telethon_runtime(env)
    if status != "ready" or client is None:
        return {"status": "degraded", "reason": reason, "scopes": enabled_scopes, "action_candidates": []}
    cursors = load_json(SCOPES_STATE_PATH, {})
    if not isinstance(cursors, dict):
        cursors = {}
    summaries: list[dict[str, Any]] = []
    all_candidates: list[dict[str, Any]] = []
    try:
        for scope in enabled_scopes:
            scope_id = scope["scope_id"]
            last_id = safe_int((cursors.get(scope_id) or {}).get("last_message_id"), 0)
            entity = client.get_entity(int(scope["chat_id"]))
            new_messages: list[dict[str, Any]] = []
            for message in client.iter_messages(entity, min_id=last_id, reverse=True, limit=200):
                text = str(getattr(message, "text", "") or "").strip()
                if not text:
                    continue
                thread_id = extract_message_thread_id(message)
                if scope["chat_mode"] == "forum_topics" and scope["allowed_thread_ids"]:
                    if thread_id not in set(scope["allowed_thread_ids"]):
                        continue
                record = {
                    "scope_id": scope_id,
                    "chat_id": scope["chat_id"],
                    "message_id": safe_int(getattr(message, "id", 0), 0),
                    "thread_id": thread_id,
                    "date": getattr(message, "date").astimezone(LOCAL_TZ).isoformat(timespec="minutes"),
                    "sender_id": safe_int(getattr(message, "sender_id", 0), 0),
                    "sender_name": "",
                    "text": text,
                    "link": telegram_message_link(scope["chat_id"], safe_int(getattr(message, "id", 0), 0)),
                }
                sender = getattr(message, "sender", None)
                if sender is not None:
                    record["sender_name"] = " ".join(filter(None, [getattr(sender, "first_name", ""), getattr(sender, "last_name", "")])).strip() or str(getattr(sender, "username", "") or "")
                new_messages.append(record)
            if new_messages and not dry_run:
                append_cached_messages(scope_id, new_messages)
                digest_path = render_digest_note(scope, new_messages)
                cursors[scope_id] = {
                    "last_message_id": max(item["message_id"] for item in new_messages),
                    "updated_at": iso_now(),
                    "latest_digest": str(digest_path),
                }
            elif new_messages:
                digest_path = render_digest_note(scope, new_messages)
            else:
                digest_path = Path(str((cursors.get(scope_id) or {}).get("latest_digest", ""))) if (cursors.get(scope_id) or {}).get("latest_digest") else Path()
            candidates = build_signal_candidates(scope, new_messages)
            all_candidates.extend(candidates)
            summaries.append(
                {
                    "scope_id": scope_id,
                    "chat_title": scope["chat_title"],
                    "chat_mode": scope["chat_mode"],
                    "ingest_mode": scope["ingest_mode"],
                    "new_messages": len(new_messages),
                    "latest_digest": str(digest_path) if digest_path else "",
                    "last_message_id": (cursors.get(scope_id) or {}).get("last_message_id", last_id),
                }
            )
    finally:
        client.disconnect()
    if not dry_run:
        write_json(SCOPES_STATE_PATH, cursors)
    return {"status": "ready", "reason": "", "scopes": summaries, "action_candidates": all_candidates}


def load_scope(scope_id: str) -> dict[str, Any]:
    registry = load_registry()
    for scope in registry["read_scopes"]:
        if scope["scope_id"] == scope_id:
            return scope
    raise FileNotFoundError(f"Unknown scope_id: {scope_id}")


def latest_digest_path(scope_id: str) -> Path | None:
    state = load_json(SCOPES_STATE_PATH, {})
    payload = (state.get(scope_id) or {}) if isinstance(state, dict) else {}
    path = str(payload.get("latest_digest", "")).strip()
    return Path(path) if path else None


def search_scope_messages(scope_id: str, query: str) -> list[dict[str, Any]]:
    query_l = query.lower()
    matches = [item for item in reversed(read_cached_messages(scope_id)) if query_l in str(item.get("text", "")).lower()]
    return matches[:10]


def resolve_message_ref(scope_id: str, message_ref: str) -> dict[str, Any]:
    normalized = message_ref.strip()
    if not normalized:
        raise ValueError("message-ref is required")
    candidates = read_cached_messages(scope_id)
    if ":" in normalized:
        left, right = normalized.split(":", 1)
        thread_id = safe_int(left, 0)
        message_id = safe_int(right, 0)
        for item in candidates:
            if safe_int(item.get("message_id"), 0) == message_id and safe_int(item.get("thread_id"), 0) == thread_id:
                return item
    message_id = safe_int(normalized, 0)
    for item in candidates:
        if safe_int(item.get("message_id"), 0) == message_id:
            return item
    raise FileNotFoundError(f"Message ref not found in cache: {message_ref}")


def render_capture_note(scope: dict[str, Any], message: dict[str, Any]) -> Path:
    dt = datetime.fromisoformat(message["date"])
    stamp = dt.strftime("%Y-%m-%d %H%M")
    title = f"Telegram capture - {scope['chat_title']} - {stamp}"
    filename = f"{stamp} - tg - {slugify(scope['chat_title'], 32)} - {message['message_id']}.md"
    path = CAPTURE_ROOT / dt.strftime("%Y") / dt.strftime("%m") / filename
    frontmatter = {
        "title": title,
        "date_created": dt.strftime("%Y-%m-%d"),
        "kind": "source",
        "source_url": message.get("link", ""),
        "source_author": "Telegram",
        "domain": "",
        "status": "inbox",
        "processed": False,
        "capture_source": "telegram-control-plane",
        "capture_stage": "raw",
        "telegram_scope_id": scope["scope_id"],
        "telegram_chat_id": scope["chat_id"],
        "telegram_message_id": str(message["message_id"]),
        "telegram_thread_id": str(message.get("thread_id", "")),
        "tags": ["inbox", "source", "telegram"],
    }
    body = "\n".join(
        [
            f"# {title}",
            "",
            "## Source",
            "- capture_source: telegram-control-plane",
            f"- scope_id: {scope['scope_id']}",
            f"- chat_title: {scope['chat_title']}",
            f"- telegram_message_id: {message['message_id']}",
            f"- telegram_thread_id: {message.get('thread_id') or '-'}",
            f"- source_url: {message.get('link') or '-'}",
            "",
            "## Raw Payload",
            message.get("text", "-"),
            "",
            "## Structured Summary",
            "- ",
            "",
            "## Filing Actions",
            "- [ ] Review and file",
            "",
        ]
    )
    write_text_atomic(path, dump_frontmatter(frontmatter) + body)
    return path


def parse_read_command(raw: str) -> tuple[str, list[str]]:
    match = READ_COMMAND_RE.match(raw)
    if not match:
        raise ValueError("Expected /scopes, /digest <scope-id>, /search <scope-id> <query> or /capture <scope-id> <message-ref>")
    verb = match.group("verb").lower()
    rest = match.group("rest").strip()
    args = [part for part in rest.split() if part] if rest else []
    return verb, args


def handle_command(raw: str) -> dict[str, Any]:
    ensure_runtime_dirs()
    registry = load_registry()
    verb, args = parse_read_command(raw)
    if verb == "scopes":
        enabled = [scope for scope in registry["read_scopes"] if scope.get("enabled", True)]
        reply_text = "Enabled scopes:\n" + "\n".join(
            f"- {scope['scope_id']} ({scope['chat_mode']}, {scope['ingest_mode']})" for scope in enabled
        ) if enabled else "No enabled Telegram read scopes."
        return {"status": "ok", "command": raw, "reply_text": reply_text, "scopes": enabled}
    if verb == "digest":
        if len(args) != 1:
            raise ValueError("Usage: /digest <scope-id>")
        scope = load_scope(args[0])
        digest_path = latest_digest_path(scope["scope_id"])
        if not digest_path or not digest_path.exists():
            raise FileNotFoundError(f"No digest yet for scope_id: {scope['scope_id']}")
        reply_text = f"Latest digest for {scope['scope_id']}:\n{digest_path}"
        return {"status": "ok", "command": raw, "reply_text": reply_text, "digest_path": str(digest_path)}
    if verb == "search":
        if len(args) < 2:
            raise ValueError("Usage: /search <scope-id> <query>")
        scope_id = args[0]
        query = " ".join(args[1:])
        matches = search_scope_messages(scope_id, query)
        if not matches:
            reply_text = f"No cached matches for `{query}` in `{scope_id}`."
        else:
            lines = [f"Search `{query}` in `{scope_id}`:"]
            for item in matches[:5]:
                snippet = str(item.get("text", "")).replace("\n", " ")
                label = f"{item.get('thread_id')}:{item['message_id']}" if item.get("thread_id") else str(item["message_id"])
                lines.append(f"- {label} | {item['date']} | {snippet[:120]}")
            reply_text = "\n".join(lines)
        return {"status": "ok", "command": raw, "reply_text": reply_text, "matches": matches[:5]}
    if verb == "capture":
        if len(args) != 2:
            raise ValueError("Usage: /capture <scope-id> <message-ref>")
        scope = load_scope(args[0])
        message = resolve_message_ref(scope["scope_id"], args[1])
        note_path = render_capture_note(scope, message)
        reply_text = f"Telegram capture created:\n{note_path}"
        return {"status": "ok", "command": raw, "reply_text": reply_text, "note_path": str(note_path)}
    raise ValueError(f"Unsupported command: {verb}")


def render_health_note(registry: dict[str, Any], topics_status: dict[str, Any], reader_status: dict[str, Any], write_surface: dict[str, Any]) -> str:
    lines = [
        "---",
        'title: "16 Telegram control plane - health"',
        'kind: "service"',
        'domain: "cross-domain"',
        'status: "active"',
        "tags:",
        "  - telegram",
        "  - automation",
        "  - service",
        "---",
        "",
        "# 16 Telegram control plane - health",
        "",
        "> [!summary]",
        f"> Последний прогон: `{iso_now()}`. Этот слой отвечает за thread-aware bot write surface и read-only Telegram user session.",
        "",
        "## Write surface",
        f"- chat_id: `{write_surface.get('chat_id', '-') or '-'}`",
        f"- chat_type: `{write_surface.get('chat_type', '-') or '-'}`",
        f"- title: `{write_surface.get('title', '-') or '-'}`",
        f"- status: `{topics_status.get('status', 'unknown')}`",
        f"- reason: `{topics_status.get('reason', '') or '-'}`",
        "",
        "## Fixed topics",
    ]
    topics = topics_status.get("topics") or {}
    if topics:
        for name, payload in sorted(topics.items()):
            lines.append(f"- `{name}` -> `{payload.get('message_thread_id', '-')}`")
    else:
        wanted_topics = ", ".join(f"`{item['name']}`" for item in registry["private_topics"] if item.get("enabled", True))
        lines.append("- topic mapping пока пуст.")
        lines.append(f"- ожидаемые темы: {wanted_topics}")
        lines.append("- для fixed topics нужен `forum supergroup` с включёнными `Topics`, а не личный чат и не обычная supergroup.")
    lines.extend(["", "## Read scopes"])
    if registry["read_scopes"]:
        for scope in registry["read_scopes"]:
            lines.append(
                f"- `{scope['scope_id']}` | chat_mode=`{scope['chat_mode']}` | ingest_mode=`{scope['ingest_mode']}` | enabled=`{str(scope['enabled']).lower()}`"
            )
    else:
        lines.append("- read scopes пока не заданы.")
    lines.extend(["", "## Reader bridge"])
    lines.append(f"- status: `{reader_status.get('status', 'unknown')}`")
    lines.append(f"- reason: `{reader_status.get('reason', '') or '-'}`")
    for scope_summary in reader_status.get("scopes", [])[:10]:
        lines.append(
            f"- `{scope_summary.get('scope_id')}` -> new_messages=`{scope_summary.get('new_messages', 0)}` latest_digest=`{scope_summary.get('latest_digest', '-') or '-'}`"
        )
    lines.extend(["", "## Setup blockers"])
    if write_surface.get("reason") == "private-chat-has-no-topics":
        lines.append("- write-surface всё ещё обычный private chat. Для fixed topics нужен отдельный `forum supergroup` и его id в `AUTOPILOT_TELEGRAM_FORUM_CHAT_ID`.")
    if write_surface.get("reason") == "supergroup-topics-disabled":
        lines.append("- write-surface уже supergroup, но в ней выключены `Topics`. Включите темы в настройках группы или укажите id другой forum-группы.")
    if reader_status.get("reason") == "missing-mtproto-api-credentials":
        lines.append("- для read-only user session ещё не заданы `TG_API_ID` и `TG_API_HASH`.")
    if not lines[-1].startswith("-"):
        lines.append("- явных setup blockers сейчас нет.")
    lines.extend(
        [
            "",
            "## Что бот может",
            "- писать только в выделенный forum write-surface и только в фиксированные темы из registry",
            "- вести рабочие темы `Продуктовая аналитика`, `МУЦП и Avito`, `Цифровые бизнес-модели`, `Лидерство`, `Техноброкер`, `Задания и дедлайны`",
            "- вести повторение в теме `Повторение`: карточки показывают предмет, тему, источник и варианты ответа",
            "- принимать действия по кнопкам `Начать`, `Открыть`, `Готово`, `Отложить`, `Заблокировано` без ручного ввода команд",
            "- показывать digest/search/capture по whitelisted Telegram scopes",
            "- собирать digest и deadline/assignment-class сигналы из выбранных групп или forum-topics",
            "",
            "## Что бот не должен делать",
            "- писать в source-группы автоматически",
            "- читать Telegram вне whitelist из registry note",
            "- писать от вашего личного аккаунта",
            "- тихо деградировать из forum-topics в бесструктурный поток без отражения этого статуса в note",
        ]
    )
    return "\n".join(lines) + "\n"


def render_setup_note(write_surface: dict[str, Any], reader_status: dict[str, Any]) -> str:
    lines = [
        "---",
        'title: "17 Telegram control plane - setup"',
        'kind: "service"',
        'domain: "cross-domain"',
        'status: "active"',
        "tags:",
        "  - telegram",
        "  - setup",
        "  - service",
        "---",
        "",
        "# 17 Telegram control plane - setup",
        "",
        "> [!summary]",
        "> Здесь лежит короткий setup path, чтобы вывести Telegram control plane из `degraded` в полноценный режим с fixed topics и read-only user session.",
        "",
        "## 1. Сделать нормальный write-surface для fixed topics",
        "- Используйте отдельную Telegram-группу типа `supergroup`.",
        "- Включите в ней `Topics / Темы`.",
        "- Добавьте туда `@pernyaevPMBot` админом.",
        "- Дайте боту право `Manage Topics`.",
        "- После этого сохраните id чата в `.env` как `AUTOPILOT_TELEGRAM_FORUM_CHAT_ID`.",
        "- Если id уже указывает на группу, но статус `supergroup-topics-disabled`, проблема не в коде: в этой группе не включён forum/topic mode.",
        "",
        "Команда для проверки:",
        "```bash",
        "python3 Scripts/automation/telegram_control_plane.py status",
        "```",
        "",
        "## 2. Поднять read-only Telegram user session",
        "- Получите `api_id` и `api_hash` на [my.telegram.org](https://my.telegram.org).",
        "- Запишите их в `Scripts/automation/.env` как `TG_API_ID` и `TG_API_HASH`.",
        "- Затем выполните:",
        "```bash",
        "python3 Scripts/automation/telegram_control_plane.py auth-user-session --phone '+7...'",
        "```",
        "",
        "## 3. Найти chat_id и thread_id без ручного поиска",
        "После авторизации user-session:",
        "```bash",
        "python3 Scripts/automation/telegram_control_plane.py list-dialogs --groups-only",
        "python3 Scripts/automation/telegram_control_plane.py list-topics --chat-id <forum-chat-id>",
        "```",
        "- `list-dialogs` покажет доступные группы и supergroups.",
        "- `list-topics` покажет `thread_id` и названия forum topics.",
        "",
        "## 4. Вписать whitelist в registry note",
        f"- Откройте [[{REGISTRY_NOTE.relative_to(VAULT_ROOT).as_posix().replace('.md', '')}|registry]].",
        "- Заполните `telegram_read_scopes`.",
        "- Для чтения всего чата используйте `chat_mode: whole_chat`.",
        "- Для отдельных forum topics используйте `chat_mode: forum_topics` и `allowed_thread_ids`.",
        "",
        "## 5. Проверить, что контур вышел из degraded",
        "```bash",
        "python3 Scripts/automation/telegram_control_plane.py run",
        "python3 Scripts/automation/telegram_control_plane.py status",
        "```",
        "",
        "## Текущий статус",
        f"- write_surface: `{write_surface.get('chat_type', '-')}` `{write_surface.get('chat_id', '-')}` -> `{write_surface.get('reason', '') or 'ok'}`",
        f"- reader: `{reader_status.get('status', 'unknown')}` -> `{reader_status.get('reason', '') or 'ok'}`",
        "",
    ]
    return "\n".join(lines) + "\n"


def control_plane_run(dry_run: bool) -> dict[str, Any]:
    ensure_runtime_dirs()
    env = load_env()
    registry = load_registry()
    topics_status = bootstrap_private_topics(env, registry, dry_run=dry_run)
    reader_status = sync_read_scopes(env, registry, dry_run=dry_run)
    write_surface = inspect_write_surface(env)
    write_text_atomic(HEALTH_NOTE, render_health_note(registry, topics_status, reader_status, write_surface))
    write_text_atomic(SETUP_NOTE, render_setup_note(write_surface, reader_status))
    summary = {
        "generated_at": iso_now(),
        "dry_run": dry_run,
        "registry_note": str(REGISTRY_NOTE),
        "health_note": str(HEALTH_NOTE),
        "setup_note": str(SETUP_NOTE),
        "write_surface": write_surface,
        "topics": topics_status,
        "reader": reader_status,
        "action_candidates": reader_status.get("action_candidates", []),
    }
    write_json(SUMMARY_PATH, summary)
    return summary


def print_json(payload: Any) -> None:
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Telegram control plane for the Obsidian vault.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Refresh registry-derived state, topic bootstrap and reader sync.")
    run_parser.add_argument("--dry-run", action="store_true")

    status_parser = subparsers.add_parser("status", help="Show the last run summary.")

    send_parser = subparsers.add_parser("send", help="Send a bot message into the configured write surface.")
    send_parser.add_argument("--topic", default="Autopilot")
    send_parser.add_argument("--text", required=True)
    send_parser.add_argument("--dry-run", action="store_true")

    auth_parser = subparsers.add_parser("auth-user-session", help="Authorize the local read-only Telegram user session.")
    auth_parser.add_argument("--phone", default="")
    auth_parser.add_argument("--code", default="")
    auth_parser.add_argument("--password", default="")

    dialogs_parser = subparsers.add_parser("list-dialogs", help="List Telegram dialogs available to the authorized user session.")
    dialogs_parser.add_argument("--groups-only", action="store_true")
    dialogs_parser.add_argument("--limit", type=int, default=100)

    topics_parser = subparsers.add_parser("list-topics", help="List forum topics for a given chat id.")
    topics_parser.add_argument("--chat-id", required=True)
    topics_parser.add_argument("--limit", type=int, default=100)

    reply_parser = subparsers.add_parser("reply", help="Reply via the bot into the same chat/thread.")
    reply_parser.add_argument("--chat-id", required=True)
    reply_parser.add_argument("--text", required=True)
    reply_parser.add_argument("--reply-to-message-id", default="")
    reply_parser.add_argument("--message-thread-id", default="")
    reply_parser.add_argument("--dry-run", action="store_true")

    callback_answer_parser = subparsers.add_parser("answer-callback", help="Answer a Telegram inline callback query.")
    callback_answer_parser.add_argument("--callback-query-id", required=True)
    callback_answer_parser.add_argument("--text", default="")
    callback_answer_parser.add_argument("--dry-run", action="store_true")

    command_parser = subparsers.add_parser("handle-command", help="Handle Telegram read-side commands.")
    command_parser.add_argument("command_text")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.command == "run":
            print_json(control_plane_run(dry_run=bool(args.dry_run)))
            return 0
        if args.command == "status":
            print_json(load_json(SUMMARY_PATH, {}))
            return 0
        if args.command == "send":
            print_json(bot_send_message(load_env(), args.text, topic_name=args.topic, dry_run=bool(args.dry_run)))
            return 0
        if args.command == "auth-user-session":
            print_json(authorize_user_session(load_env(), phone=args.phone, code=args.code, password=args.password))
            return 0
        if args.command == "list-dialogs":
            print_json(list_dialogs(load_env(), groups_only=bool(args.groups_only), limit=int(args.limit)))
            return 0
        if args.command == "list-topics":
            print_json(list_forum_topics(load_env(), chat_id=args.chat_id, limit=int(args.limit)))
            return 0
        if args.command == "reply":
            print_json(
                bot_send_reply(
                    load_env(),
                    chat_id=args.chat_id,
                    text=args.text,
                    reply_to_message_id=args.reply_to_message_id,
                    message_thread_id=args.message_thread_id,
                    dry_run=bool(args.dry_run),
                )
            )
            return 0
        if args.command == "answer-callback":
            print_json(bot_answer_callback(load_env(), callback_query_id=args.callback_query_id, text=args.text, dry_run=bool(args.dry_run)))
            return 0
        if args.command == "handle-command":
            print_json(handle_command(args.command_text))
            return 0
    except Exception as exc:  # noqa: BLE001
        print_json({"error": exc.__class__.__name__, "message": str(exc)})
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
