---
title: "Telegram Inbox — README"
kind: "service"
domain: "vault"
status: "evergreen"
processed: true
tags:
  - telegram
  - inbox
  - capture
---
# Telegram Inbox

Эта папка предназначена для capture-заметок, которые приходят из Telegram через `n8n`.

## Что лежит здесь

- raw notes от `n8n`
- enriched notes после локального `Codex worker`
- notes, которые ещё не разложены по доменам и требуют review

## Что не лежит здесь

- локальные быстрые capture из Raycast
- canonical notes доменов
- вложения voice: они лежат в `Технический продакт-менеджмент/Inbox/_attachments/telegram`

## Поля frontmatter

- `capture_source: telegram`
- `capture_type: text|link|voice`
- `capture_stage: raw|enriched|filed|failed`
- `processed: false` до тех пор, пока note не будет разложен окончательно

## Статусы

- `raw` — note создан, но ещё не прошёл enrichment
- `enriched` — note уже разобран Codex, но ещё находится в Inbox
- `filed` — на его основе создан domain draft, а исходник можно считать обработанным
- `failed` — worker не смог закончить обработку; проверьте лог и зависимости STT / Codex
