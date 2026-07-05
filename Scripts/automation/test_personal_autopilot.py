from __future__ import annotations

from pathlib import Path

from personal_autopilot import (
    Candidate,
    DisciplineItem,
    SessionItem,
    AssignmentItem,
    build_telegram_reply_markup,
    build_topic_telegram_text,
    build_review_menu_markup,
    build_hse_candidates,
    build_daily_block,
    build_output_factory_candidates,
    build_roadmap_candidates,
    classify_stall_profile,
    create_review_session,
    ensure_output_workbench_note,
    make_task_id,
    merge_candidates,
    load_telegram_signal_candidates,
    normalize_assignment_checklist,
    parse_flashcard_cards,
    parse_hse_board,
    parse_roadmap_items,
    parse_user_command,
    replace_marker_block,
    render_output_workbench_index,
    resolve_output_workbench_path,
    review_session_card_payload,
    score_open_action_priority,
    select_committed,
    telegram_topic_for_task,
    workbench_finish_complete,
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
| 2099-05-25 18:05 | Лекция | [session](https://example.com/session) |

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


def test_merge_candidates_prefers_fresh_output_factory_context() -> None:
    carry = Candidate(
        task_id="ap-output",
        title="Output carry",
        origin="output-factory",
        domain="product-analytics",
        priority=98,
        context=["existing_status: committed"],
    )
    fresh = Candidate(
        task_id="ap-output",
        title="Output fresh",
        origin="output-factory",
        domain="product-analytics",
        priority=94,
        context=["practice_note: [[Practice]]"],
    )
    merged = merge_candidates([carry], [fresh])
    assert merged["ap-output"].title == "Output fresh"
    assert merged["ap-output"].context == ["practice_note: [[Practice]]"]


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


def test_telegram_task_markup_uses_russian_buttons() -> None:
    task = Candidate(
        task_id="ap-123abc",
        title="Output task",
        origin="output-factory",
        domain="product-analytics",
        priority=90,
    )
    markup = build_telegram_reply_markup([task], [])
    text = " ".join(button["text"] for row in markup["inline_keyboard"] for button in row)
    data = [button["callback_data"] for row in markup["inline_keyboard"] for button in row]
    assert "Начать" in text
    assert "Открыть" in text
    assert "Готово" in text
    assert "ap:start:ap-123abc" in data


def test_telegram_topic_for_output_tasks() -> None:
    metric = Candidate(
        task_id="ap-metric",
        title="Output: Product analytics — metric charter",
        origin="output-factory",
        domain="product-analytics",
        priority=90,
    )
    avito = Candidate(
        task_id="ap-avito",
        title="Output: МУЦП / Avito — product decision memo",
        origin="output-factory",
        domain="product-analytics",
        priority=90,
    )
    cbm = Candidate(
        task_id="ap-cbm",
        title="Output: ЦБМ — business-model transformation readout",
        origin="output-factory",
        domain="product-analytics",
        priority=90,
    )
    assert telegram_topic_for_task(metric) == "Продуктовая аналитика"
    assert telegram_topic_for_task(avito) == "МУЦП и Avito"
    assert telegram_topic_for_task(cbm) == "Цифровые бизнес-модели"


def test_topic_telegram_text_hides_manual_commands() -> None:
    task = Candidate(
        task_id="ap-123abc",
        title="Output: Product analytics — metric charter",
        origin="output-factory",
        domain="product-analytics",
        priority=90,
        next_action="Открыть шаблон карты метрики.",
        finish_checklist=["Заполнить решение", "Заполнить основную метрику", "Заполнить guardrails"],
    )
    text = build_topic_telegram_text("Продуктовая аналитика", [task], [], "morning")
    assert "Тема: Продуктовая аналитика" in text
    assert "команды руками вводить не нужно" in text
    assert "/done" not in text
    assert "ap-123abc" not in text


def test_review_menu_markup_routes_to_review_callbacks() -> None:
    markup = build_review_menu_markup([])
    buttons = [button for row in markup["inline_keyboard"] for button in row]
    assert any(button["text"] == "Продуктовая аналитика" for button in buttons)
    assert any(button["text"] == "МУЦП" for button in buttons)
    assert any(button["text"] == "Цифровые бизнес-модели" for button in buttons)
    assert any(button["callback_data"] == "rv:start:pa:5" for button in buttons)
    assert any(button["callback_data"] == "rv:start:mucp:5" for button in buttons)
    assert any(button["text"] == "Настройки повторения" for button in buttons)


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


def test_score_open_action_priority_demotes_expired_stale_action() -> None:
    priority, hard_deadline, context = score_open_action_priority(
        status="committed",
        last_progress_at="",
        deadline_at="2000-01-01T10:00:00+03:00",
        hard_deadline=True,
        date_created="2000-01-01",
    )
    assert priority <= 42
    assert hard_deadline is False
    assert any("expired_deadline_days" in item for item in context)


def test_score_open_action_priority_demotes_month_old_progress() -> None:
    priority, hard_deadline, context = score_open_action_priority(
        status="in-progress",
        last_progress_at="2000-01-01T10:00:00+03:00",
        deadline_at="",
        hard_deadline=False,
        date_created="2000-01-01",
    )
    assert priority <= 42
    assert hard_deadline is False
    assert any("stale_progress_days" in item for item in context)


def test_build_output_factory_candidates(tmp_path: Path, monkeypatch) -> None:
    import personal_autopilot as pa

    product_root = tmp_path / "product"
    factory = product_root / "90 Сервисные материалы" / "19 Output artifact factory - product analytics.md"
    factory.parent.mkdir(parents=True)
    factory.write_text("# factory\n", encoding="utf-8")
    monkeypatch.setattr(pa, "VAULT_ROOT", tmp_path)
    monkeypatch.setattr(pa, "TPM_ROOT", tmp_path / "Технический продакт-менеджмент")
    monkeypatch.setattr(pa, "PRODUCT_ANALYTICS_ROOT", product_root)
    monkeypatch.setattr(pa, "OUTPUT_FACTORY_NOTE", factory)
    candidates = build_output_factory_candidates({"actions": {}})
    assert len(candidates) == 4
    assert all(candidate.origin == "output-factory" for candidate in candidates)
    assert any("metric charter" in item.task_type for item in candidates)
    assert all("Output Workbench" in item.workbench_note_path for item in candidates)
    assert all("workbench_note:" in "\n".join(item.context) for item in candidates)


def test_build_output_factory_candidates_reuses_registry_workbench_path(tmp_path: Path, monkeypatch) -> None:
    import personal_autopilot as pa

    product_root = tmp_path / "product"
    factory = product_root / "90 Сервисные материалы" / "19 Output artifact factory - product analytics.md"
    factory.parent.mkdir(parents=True)
    factory.write_text("# factory\n", encoding="utf-8")
    existing_path = product_root / "07 Практика" / "Output Workbench" / "2026" / "07" / "existing.md"
    monkeypatch.setattr(pa, "VAULT_ROOT", tmp_path)
    monkeypatch.setattr(pa, "TPM_ROOT", tmp_path / "Технический продакт-менеджмент")
    monkeypatch.setattr(pa, "PRODUCT_ANALYTICS_ROOT", product_root)
    monkeypatch.setattr(pa, "OUTPUT_FACTORY_NOTE", factory)
    task_id = make_task_id("output-factory", "metric-charter")
    registry = {"actions": {task_id: {"workbench_note_path": str(existing_path)}}}
    resolved = resolve_output_workbench_path(task_id, "metric-charter", registry)
    candidates = build_output_factory_candidates(registry)
    metric = next(item for item in candidates if item.task_id == task_id)
    assert resolved == existing_path
    assert metric.workbench_note_path == str(existing_path)


def test_ensure_output_workbench_note_creates_fillable_output(tmp_path: Path, monkeypatch) -> None:
    import personal_autopilot as pa

    product_root = tmp_path / "product"
    monkeypatch.setattr(pa, "VAULT_ROOT", tmp_path)
    monkeypatch.setattr(pa, "PRODUCT_ANALYTICS_ROOT", product_root)
    candidate = Candidate(
        task_id="ap-output",
        title="Output: Test metric charter",
        origin="output-factory",
        domain="product-analytics",
        priority=90,
        source_ref="[[factory]]",
        next_action="fill charter",
        finish_checklist=["Есть decision rule", "Есть guardrails"],
        context=["practice_note: [[Practice]]"],
        task_type="metric charter",
        workbench_note_path=str(product_root / "07 Практика" / "Output Workbench" / "2026" / "07" / "output.md"),
    )
    action_path = tmp_path / "actions" / "action.md"
    path = ensure_output_workbench_note(candidate, action_path)
    assert path is not None
    text = path.read_text(encoding="utf-8")
    assert "kind: output" in text
    assert "## Template" in text
    assert "OEC / primary metric" in text
    assert "Есть decision rule" in text


def test_build_daily_block_links_output_workbench() -> None:
    candidate = Candidate(
        task_id="ap-output",
        title="Output: Test",
        origin="output-factory",
        domain="product-analytics",
        priority=90,
        next_action="fill",
        workbench_note_path="/vault/product/07 Практика/Output Workbench/output.md",
    )
    block = build_daily_block([candidate], [], [], "morning")
    assert "output draft" in block


def test_render_output_workbench_index_contains_draft_and_action_links(tmp_path: Path, monkeypatch) -> None:
    import personal_autopilot as pa

    monkeypatch.setattr(pa, "VAULT_ROOT", tmp_path)
    monkeypatch.setattr(pa, "PRODUCT_ANALYTICS_ROOT", tmp_path / "product")
    draft = tmp_path / "product" / "07 Практика" / "Output Workbench" / "draft.md"
    action = tmp_path / "actions" / "action.md"
    draft.parent.mkdir(parents=True)
    action.parent.mkdir(parents=True)
    draft.write_text("---\nstatus: draft\n---\n# Draft\n", encoding="utf-8")
    action.write_text("---\nstatus: committed\n---\n# Action\n", encoding="utf-8")
    candidate = Candidate(
        task_id="ap-output",
        title="Output: Test",
        origin="output-factory",
        domain="product-analytics",
        priority=90,
        task_type="metric charter",
        workbench_note_path=str(draft),
    )
    text = render_output_workbench_index([candidate], {"ap-output": action}, {"ap-output": draft})
    assert "Metric charter - HSE product analytics" in text
    assert "| `draft` |" in text
    assert "decision, OEC, denominator" in text


def test_workbench_finish_complete_requires_checked_checklist(tmp_path: Path) -> None:
    draft = tmp_path / "draft.md"
    draft.write_text(
        """# Draft

## Finish Checklist
- [x] First item
- [ ] Second item

## Decision / Next Action
- Decision:
""",
        encoding="utf-8",
    )
    complete, issues = workbench_finish_complete(draft)
    assert complete is False
    assert any("unchecked_items" in item for item in issues)


def test_workbench_finish_complete_accepts_all_checked_items(tmp_path: Path) -> None:
    draft = tmp_path / "draft.md"
    draft.write_text(
        """# Draft

## Draft Output
- Minimal finished output.

## Finish Checklist
- [x] First item
- [X] Second item

## Decision / Next Action
- Decision: Ship draft.
- Next action: Move summary to homework note.
""",
        encoding="utf-8",
    )
    complete, issues = workbench_finish_complete(draft)
    assert complete is True
    assert issues == []


def test_workbench_finish_complete_rejects_placeholder_output_even_with_checked_items(tmp_path: Path) -> None:
    draft = tmp_path / "draft.md"
    draft.write_text(
        """# Draft

## Draft Output
- 

## Finish Checklist
- [x] First item
- [x] Second item

## Decision / Next Action
- Decision:
- Next action:
""",
        encoding="utf-8",
    )
    complete, issues = workbench_finish_complete(draft)
    assert complete is False
    assert "draft_output_missing" in issues
    assert "decision_missing" in issues
    assert "next_action_missing" in issues


def test_parse_flashcard_cards_includes_subject_topic_and_source(tmp_path: Path, monkeypatch) -> None:
    import personal_autopilot as pa

    monkeypatch.setattr(pa, "VAULT_ROOT", tmp_path)
    deck = tmp_path / "product" / "95 Термины - Метрики.md"
    deck.parent.mkdir(parents=True)
    deck.write_text(
        """---
title: "95 Термины - Метрики"
module: "Продуктовая аналитика"
domain: "product-analytics"
---
# Deck

Retention::Возвращаемость пользователей во времени.
""",
        encoding="utf-8",
    )
    cards = parse_flashcard_cards(deck)
    assert cards[0]["term"] == "Retention"
    assert cards[0]["subject"] == "Продуктовая аналитика"
    assert cards[0]["topic"] == "Метрики"
    assert "95 Термины - Метрики" in cards[0]["source_link"]


def test_create_review_session_writes_obsidian_note(tmp_path: Path, monkeypatch) -> None:
    import personal_autopilot as pa

    product_root = tmp_path / "product"
    deck_dir = product_root / "90 Сервисные материалы" / "95 Flashcards"
    deck_dir.mkdir(parents=True)
    deck = deck_dir / "95 Термины - Метрики.md"
    deck.write_text(
        """---
title: "95 Термины - Метрики"
module: "Продуктовая аналитика"
domain: "product-analytics"
---
Retention::Возвращаемость пользователей во времени.
Activation::Получение пользователем первой ценности.
Guardrail::Ограничительная метрика, которую нельзя ухудшить.
""",
        encoding="utf-8",
    )
    monkeypatch.setattr(pa, "VAULT_ROOT", tmp_path)
    monkeypatch.setattr(pa, "TPM_ROOT", tmp_path / "tpm")
    monkeypatch.setattr(pa, "PRODUCT_ANALYTICS_ROOT", product_root)
    monkeypatch.setattr(pa, "REVIEW_SESSIONS_ROOT", tmp_path / "review-sessions")
    monkeypatch.setattr(pa, "REVIEW_SESSIONS_STATE_PATH", tmp_path / "review-state.json")
    result = create_review_session("pa", 2, send_first_card=False)
    assert result["status"] == "review-session"
    note = Path(result["note_path"])
    text = note.read_text(encoding="utf-8")
    assert "kind: review-session" in text
    assert "## Вопросы" in text
    assert "## Ответы" in text


def test_review_card_uses_cloze_word_options_not_foreign_answers(tmp_path: Path) -> None:
    deck = tmp_path / "95 Термины - МУЦП.md"
    deck.write_text(
        """
Payback / ROMI::Срок окупаемости CAC / возврат на маркетинговые инвестиции.
NSM::North Star Metric — главная метрика долгосрочной ценности и роста.
OMTM::One Metric That Matters — временная метрика фокуса на текущем ограничении.
ARPU::Средний доход на активного пользователя.
""",
        encoding="utf-8",
    )
    cards = parse_flashcard_cards(deck)
    session = {"session_id": "rv-test", "cards": cards}
    text, _reply_markup, correct_label, meta = review_session_card_payload(session, 0)
    options = meta["choices"]

    assert "____" in text
    assert "Режим: пропуск ключевого слова" in text
    assert correct_label in {"А", "Б", "В", "Г"}
    assert any(option["correct"] == "true" for option in options)
    assert all(len(option["answer"]) <= 34 for option in options)
    assert not any(option["answer"] == cards[1]["answer"] for option in options)


def test_review_card_prefers_nearby_metric_acronyms(tmp_path: Path) -> None:
    deck = tmp_path / "95 Термины - МУЦП.md"
    deck.write_text(
        """
Юнит-экономика::Анализ прибыли/издержек на одну единицу.
ARPU / ARPPU::Средний доход на активного / на платящего пользователя.
AOV::Average Order Value — средний чек одной сделки.
CAC::Customer Acquisition Cost — стоимость привлечения клиента.
Payback / ROMI::Срок окупаемости CAC / возврат на маркетинговые инвестиции.
Когорта::Группа клиентов, пришедших в один период; основа честного расчёта LTV.
Бэклог / DEEP::Список работ / критерии здорового бэклога: Detailed, Estimated, Emergent, Prioritized.
MoSCoW / ICE / RICE / WSJF / Kano::Фреймворки приоритизации.
""",
        encoding="utf-8",
    )
    cards = parse_flashcard_cards(deck)
    index = next(idx for idx, card in enumerate(cards) if card["term"] == "Payback / ROMI")
    session = {"session_id": "rv-test", "cards": cards}
    _text, _reply_markup, _correct_label, meta = review_session_card_payload(session, index)
    answers = {option["answer"] for option in meta["choices"]}

    assert "CAC" in answers
    assert {"AOV", "ARPPU", "LTV"} & answers
    assert "RICE" not in answers
    assert "DEEP" not in answers
    assert "ROMI" not in answers
