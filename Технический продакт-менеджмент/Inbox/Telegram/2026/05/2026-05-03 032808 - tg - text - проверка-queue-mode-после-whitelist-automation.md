---
title: "Проверка queue mode после whitelist automation"
date_created: "2026-05-03"
kind: "source"
source_url: ""
source_author: "Telegram"
domain: ""
status: "inbox"
processed: false
capture_source: "telegram"
capture_type: "text"
capture_stage: "enriched"
telegram_scope: "dm"
telegram_message_id: "502"
telegram_chat_id: "7109119832"
attachment_path: ""
domain_candidate: "Инженерная база и основы разработки ПО"
filing_recommendation: "needs_review"
review_required: true
tags:
  - inbox
  - source
  - telegram
  - software-engineering
  - automation
  - n8n
---
## Source
- capture_source: telegram
- capture_type: text

## Raw Payload
проверка queue mode после whitelist automation

## Structured Summary
Нужно проверить, что Telegram capture через Docker `queue mode` продолжает работать после изменений в `whitelist automation`: сообщение должно пройти allowlist-фильтр, попасть в `automation/inbox`, быть обработанным локальным worker и завершиться без зависания в `processing`.

### Applied Interpretation for TPM
Это короткий operational capture про контур `Telegram -> n8n -> automation queue -> Codex worker`. В сообщении нет результата проверки и нет деталей о регрессии, поэтому его безопаснее оставить в `Inbox` как review item, а не auto-file в доменный draft.

## Suggested Links
- [[Scripts/n8n/README|Scripts/n8n README]]
- [[Scripts/n8n/workflows/telegram_capture_queue_mode|Telegram Capture Queue Mode]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/05 Архитектура Capture для Obsidian|05 Архитектура Capture для Obsidian]]
- [[Технический продакт-менеджмент/90 Сервисные материалы/06 Архитектура Automation Queue для n8n и Codex|06 Архитектура Automation Queue для n8n и Codex]]

## Filing Actions
- [ ] Проверить, что `IF — Allowed Sender And Chat` по-прежнему пропускает `dm` от `7109119832`.
- [ ] Прогнать smoke path `Telegram -> automation/inbox -> worker -> done/results`.
- [ ] После проверки перенести фактический outcome в одну из service-notes и закрыть capture вручную.
