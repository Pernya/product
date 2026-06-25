from __future__ import annotations

import json
from pathlib import Path

from telegram_control_plane import (
    authorize_user_session,
    build_signal_candidates,
    list_dialogs,
    list_forum_topics,
    normalize_private_topics,
    normalize_read_scopes,
    parse_read_command,
    render_capture_note,
    render_setup_note,
    search_scope_messages,
)


def test_normalize_private_topics_accepts_strings_and_dicts() -> None:
    topics = normalize_private_topics(["Autopilot", {"name": "HSE", "enabled": False}])
    assert topics[0]["name"] == "Autopilot"
    assert topics[1]["enabled"] is False


def test_normalize_read_scopes_filters_invalid_items() -> None:
    scopes = normalize_read_scopes(
        [
            {"scope_id": "a", "chat_id": "1", "chat_mode": "whole_chat", "ingest_mode": "digest", "enabled": True},
            {"scope_id": "", "chat_id": "2"},
        ]
    )
    assert len(scopes) == 1
    assert scopes[0]["scope_id"] == "a"


def test_parse_read_command_variants() -> None:
    assert parse_read_command("/scopes")[0] == "scopes"
    assert parse_read_command("/digest education-intel") == ("digest", ["education-intel"])
    assert parse_read_command("/search education-intel deadline next week")[0] == "search"


def test_build_signal_candidates_detects_assignment_watch() -> None:
    scope = {
        "scope_id": "education-assignments",
        "chat_title": "Education",
        "chat_id": "-1001",
        "ingest_mode": "assignment_watch",
    }
    messages = [
        {
            "message_id": 101,
            "thread_id": 7,
            "date": "2026-05-22T20:00+03:00",
            "link": "https://t.me/c/123/101",
            "text": "Домашнее задание: сдать отчет к следующему занятию",
        }
    ]
    candidates = build_signal_candidates(scope, messages)
    assert len(candidates) == 1
    assert candidates[0]["signal_type"] == "assignment"


def test_search_scope_messages_reads_cache(tmp_path: Path, monkeypatch) -> None:
    import telegram_control_plane as tcp

    monkeypatch.setattr(tcp, "MESSAGES_ROOT", tmp_path)
    cache = tmp_path / "education-intel.jsonl"
    cache.write_text(
        "\n".join(
            [
                json.dumps({"message_id": 1, "text": "hello world"}),
                json.dumps({"message_id": 2, "text": "deadline next week"}),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    matches = search_scope_messages("education-intel", "deadline")
    assert matches[0]["message_id"] == 2


def test_render_capture_note_creates_obsidian_source(tmp_path: Path, monkeypatch) -> None:
    import telegram_control_plane as tcp

    monkeypatch.setattr(tcp, "CAPTURE_ROOT", tmp_path)
    scope = {"scope_id": "education-intel", "chat_title": "Education", "chat_id": "-1001"}
    message = {
        "message_id": 11,
        "thread_id": 5,
        "date": "2026-05-22T18:30+03:00",
        "link": "https://t.me/c/1/11",
        "text": "Полезное сообщение",
    }
    path = render_capture_note(scope, message)
    text = path.read_text(encoding="utf-8")
    assert "capture_source: telegram-control-plane" in text
    assert "Полезное сообщение" in text


def test_render_setup_note_includes_commands() -> None:
    text = render_setup_note(
        {"chat_type": "private", "chat_id": "7109119832", "reason": "private-chat-has-no-topics"},
        {"status": "degraded", "reason": "missing-mtproto-api-credentials"},
    )
    assert "auth-user-session" in text
    assert "list-dialogs" in text
    assert "list-topics" in text


def test_authorize_user_session_without_credentials() -> None:
    result = authorize_user_session({})
    assert result["status"] == "degraded"
    assert result["reason"] == "missing-mtproto-api-credentials"


def test_list_dialogs_without_credentials() -> None:
    result = list_dialogs({}, groups_only=True)
    assert result["status"] == "degraded"


def test_list_topics_without_credentials() -> None:
    result = list_forum_topics({}, chat_id="-1001")
    assert result["status"] == "degraded"
