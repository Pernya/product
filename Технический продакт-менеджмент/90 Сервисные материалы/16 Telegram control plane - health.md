---
title: "16 Telegram control plane - health"
kind: "service"
domain: "cross-domain"
status: "active"
tags:
  - telegram
  - automation
  - service
---

# 16 Telegram control plane - health

> [!summary]
> Последний прогон: `2026-07-04T20:47:07+03:00`. Этот слой отвечает за thread-aware bot write surface и read-only Telegram user session.

## Write surface
- chat_id: `-1003844098030`
- chat_type: `supergroup`
- title: `Education`
- status: `degraded`
- reason: `supergroup-topics-disabled`

## Fixed topics
- topic mapping пока пуст.
- ожидаемые темы: `Autopilot`, `Capture`, `Group Intel`, `HSE`, `Review`, `Повторение`, `Продуктовая аналитика`, `МУЦП и Avito`, `Цифровые бизнес-модели`, `Лидерство`, `Техноброкер`, `Задания и дедлайны`
- для fixed topics нужен `forum supergroup` с включёнными `Topics`, а не личный чат и не обычная supergroup.

## Read scopes
- `education-intel` | chat_mode=`whole_chat` | ingest_mode=`digest` | enabled=`true`
- `education-assignments` | chat_mode=`forum_topics` | ingest_mode=`assignment_watch` | enabled=`false`

## Reader bridge
- status: `degraded`
- reason: `missing-mtproto-api-credentials`
- `education-intel` -> new_messages=`0` latest_digest=`-`

## Setup blockers
- write-surface уже supergroup, но в ней выключены `Topics`. Включите темы в настройках группы или укажите id другой forum-группы.
- для read-only user session ещё не заданы `TG_API_ID` и `TG_API_HASH`.

## Что бот может
- писать только в выделенный forum write-surface и только в фиксированные темы из registry
- вести рабочие темы `Продуктовая аналитика`, `МУЦП и Avito`, `Цифровые бизнес-модели`, `Лидерство`, `Техноброкер`, `Задания и дедлайны`
- вести повторение в теме `Повторение`: карточки показывают предмет, тему, источник и варианты ответа
- принимать действия по кнопкам `Начать`, `Открыть`, `Готово`, `Отложить`, `Заблокировано` без ручного ввода команд
- показывать digest/search/capture по whitelisted Telegram scopes
- собирать digest и deadline/assignment-class сигналы из выбранных групп или forum-topics

## Что бот не должен делать
- писать в source-группы автоматически
- читать Telegram вне whitelist из registry note
- писать от вашего личного аккаунта
- тихо деградировать из forum-topics в бесструктурный поток без отражения этого статуса в note
