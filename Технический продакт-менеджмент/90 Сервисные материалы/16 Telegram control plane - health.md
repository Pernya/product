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
> Последний прогон: `2026-06-25T15:22:59+03:00`. Этот слой отвечает за thread-aware bot write surface и read-only Telegram user session.

## Write surface
- chat_id: `7109119832`
- chat_type: `private`
- title: `wsecapsom`
- status: `degraded`
- reason: `private-chat-has-no-topics`

## Fixed topics
- topic mapping пока пуст. Для fixed topics нужен `forum supergroup`, а не обычный личный чат.

## Read scopes
- `education-intel` | chat_mode=`whole_chat` | ingest_mode=`digest` | enabled=`true`
- `education-assignments` | chat_mode=`forum_topics` | ingest_mode=`assignment_watch` | enabled=`false`

## Reader bridge
- status: `degraded`
- reason: `missing-mtproto-api-credentials`
- `education-intel` -> new_messages=`0` latest_digest=`-`

## Setup blockers
- write-surface всё ещё обычный private chat. Для fixed topics нужен отдельный `forum supergroup` и его id в `AUTOPILOT_TELEGRAM_FORUM_CHAT_ID`.
- для read-only user session ещё не заданы `TG_API_ID` и `TG_API_HASH`.

## Что бот может
- писать только в ваш выделенный write-surface и, если это forum-supergroup, только в фиксированные темы `Autopilot`, `Capture`, `Group Intel`, `HSE`, `Review`
- принимать команды `/start`, `/done`, `/block`, `/snooze`, `/drop` для action-notes без model-run
- показывать `/scopes`, `/digest <scope-id>`, `/search <scope-id> <query>` и `/capture <scope-id> <message-ref>` по whitelisted Telegram scopes
- собирать digest и deadline/assignment-class сигналы из выбранных групп или forum-topics

## Что бот не должен делать
- писать в source-группы автоматически
- читать Telegram вне whitelist из registry note
- писать от вашего личного аккаунта
- тихо деградировать из forum-topics в бесструктурный поток без отражения этого статуса в note
