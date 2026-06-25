from __future__ import annotations

from pathlib import Path

from personal_autopilot import (
    Candidate,
    DisciplineItem,
    SessionItem,
    AssignmentItem,
    build_hse_candidates,
    build_roadmap_candidates,
    classify_stall_profile,
    make_task_id,
    merge_candidates,
    load_telegram_signal_candidates,
    normalize_assignment_checklist,
    parse_hse_board,
    parse_roadmap_items,
    parse_user_command,
    replace_marker_block,
    select_committed,
)


def test_parse_roadmap_items(tmp_path: Path) -> None:
    note = tmp_path / "roadmap.md"
    note.write_text(
        """---
title: Test
---
## 🏃‍♂️ In Progress (Спринт этой недели)
- [ ] [[11 Метрики продукта — полная система]] #learning_task
## 🧠 Review (Практика / Повторение)
- [ ] [[94 Статистика - Recall Deck]] #learning_task
""",
        encoding="utf-8",
    )
    items = parse_roadmap_items(note)
    assert [item.column for item in items] == ["in-progress", "review"]
    assert items[0].title == "11 Метрики продукта — полная система"


def test_parse_hse_board_assignments(tmp_path: Path) -> None:
    note = tmp_path / "hse.md"
    note.write_text(
        """### Продуктовая аналитика
- module: Сквозной фундамент
- domain: Продуктовая аналитика и бизнес-анализ
- tracking: course-source
- route_id: `hse-442301-product-analytics`
- canonical_focus: [[Focus]]
- latest_state: `pending`
- next_action: разобрать ближайшее задание

#### Ближайшие занятия
| when | summary | session |
| --- | --- | --- |
| 2026-05-25 18:05 | Лекция | [session](https://example.com/session) |

#### Официальные задания
- `Домашнее задание - Задание 1-2` (homework) - [source](https://example.com/homework)
  - снять условия задачи
  - собрать данные
""",
        encoding="utf-8",
    )
    disciplines = parse_hse_board(note)
    assert len(disciplines) == 1
    assert disciplines[0].assignments[0].title == "Домашнее задание - Задание 1-2"
    assert disciplines[0].assignments[0].next_session is not None


def test_build_hse_candidates_inherits_deadline() -> None:
    discipline = DisciplineItem(
        name="Маркетинг",
        module="GTM",
        domain="Продуктовая аналитика и бизнес-анализ",
        tracking="course-source",
        route_id="hse-413904-marketing-launch",
        canonical_focus="[[Focus]]",
        next_action="разобрать проект",
        sessions=[SessionItem(when=None, summary="skip", session_url=""), SessionItem(when=__import__("datetime").datetime(2099, 5, 23, 18, 5), summary="Лекция", session_url="https://example.com/session")],
        assignments=[
            AssignmentItem(
                discipline="Маркетинг",
                module="GTM",
                domain="Продуктовая аналитика и бизнес-анализ",
                tracking="course-source",
                route_id="hse-413904-marketing-launch",
                canonical_focus="[[Focus]]",
                next_action="разобрать проект",
                title="Проектное задание",
                task_type="link",
                source_url="https://example.com/project",
                decomposition=["снять критерии", "собрать артефакт", "проверить финальную подачу"],
            )
        ],
    )
    discipline.assignments[0].next_session = discipline.sessions[1].when.replace(tzinfo=__import__("zoneinfo").ZoneInfo("Europe/Moscow"))
    discipline.assignments[0].next_session_url = discipline.sessions[1].session_url
    candidates = build_hse_candidates([discipline], {})
    assert len(candidates) == 1
    assert candidates[0].hard_deadline is True
    assert candidates[0].deadline_at


def test_select_committed_suppresses_review_under_deadline() -> None:
    roadmap = build_roadmap_candidates(
        [
            type("RoadmapItemStub", (), {"title": "Deep work", "wikilink": "[[Deep]]", "column": "in-progress", "priority": 50})(),
        ]
    )
    review = [
        Candidate(
            task_id=make_task_id("review", "a"),
            title="Review: Topic",
            origin="review",
            domain="cross-domain",
            priority=40,
            next_action="review",
            finish_checklist=["one"],
        )
    ]
    deadline = [
        Candidate(
            task_id=make_task_id("hse", "b"),
            title="HSE urgent",
            origin="hse-assignment",
            domain="cross-domain",
            priority=99,
            hard_deadline=True,
            deadline_at="2026-05-22T18:05+03:00",
            next_action="ship",
            finish_checklist=["one"],
        )
    ]
    merged = merge_candidates(roadmap, review, deadline)
    selected, suppressed = select_committed(merged)
    assert any(item.origin == "hse-assignment" for item in selected)
    assert any(item.origin == "review" for item in suppressed)


def test_replace_marker_block_is_idempotent() -> None:
    text = "# Note\n\nhello\n"
    first = replace_marker_block(text, "## Autopilot\n- a\n")
    second = replace_marker_block(first, "## Autopilot\n- b\n")
    assert second.count("<!-- autopilot:start -->") == 1
    assert "- b" in second
    assert "\n- a\n" not in second


def test_parse_user_command() -> None:
    verb, task_id = parse_user_command("/done ap-123abc")
    assert verb == "done"
    assert task_id == "ap-123abc"


def test_normalize_assignment_checklist_adds_defaults() -> None:
    checklist = normalize_assignment_checklist("Homework", "homework", ["Снять условие"])
    assert len(checklist) >= 3
    assert checklist[0] == "Снять условие"


def test_classify_stall_profile() -> None:
    assert classify_stall_profile("review", "Review note") == "start30"
    assert classify_stall_profile("roadmap", "Контентный долг") == "perfection80"
    assert classify_stall_profile("hse-assignment", "Задание 1") == "false_finish90"


def test_load_telegram_signal_candidates(tmp_path: Path, monkeypatch) -> None:
    import personal_autopilot as pa

    summary = {
        "action_candidates": [
            {
                "candidate_id": "abc123",
                "scope_id": "education-assignments",
                "signal_type": "assignment",
                "title": "Telegram assignment",
                "message_id": 7,
                "message_link": "https://t.me/c/1/7",
                "next_action": "Открыть источник",
            }
        ]
    }
    summary_path = tmp_path / "telegram-summary.json"
    summary_path.write_text(__import__("json").dumps(summary, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(pa, "TELEGRAM_CONTROL_SUMMARY_PATH", summary_path)
    monkeypatch.setattr(pa, "control_plane_load_json", lambda path, default: summary)
    candidates = load_telegram_signal_candidates()
    assert len(candidates) == 1
    assert candidates[0].origin == "telegram-signal"
    assert candidates[0].hard_deadline is True
