---
title: "05 Архитектура Capture для Obsidian"
kind: "service"
domain: "vault"
status: "evergreen"
tags:
  - capture
  - telegram
  - n8n
  - obsidian
  - codex
related:
  - "[[Home]]"
  - "[[Технический продакт-менеджмент/Inbox/README|Inbox — README]]"
  - "[[Технический продакт-менеджмент/00 Мой рабочий процесс (Workflow)|Мой Workflow]]"
---
# Архитектура Capture для Obsidian

> [!summary]
> Capture делится на два потока: локальный быстрый `daily/Inbox` и внешний `Inbox/Telegram`. `n8n` отвечает за ingress и передачу конкретного note в `Codex CLI`, а локальный `Codex worker` делает enrichment, filing и review.

## Цель

- мгновенно сохранять мысли локально через Raycast
- принимать текст, ссылки и voice из Telegram
- не держать тяжёлую AI-обработку в облаке
- использовать локальный `Codex CLI` как primary processor
- держать `Ollama` только как optional fallback, а не как обязательную зависимость
- не ломать текущий `Inbox -> processed -> domain` workflow

## Поток данных

```mermaid
flowchart TD
    A["Raycast Quick Capture"] --> B["daily/YYYY-MM-DD.md -> ## Inbox"]
    C["Telegram DM / Supergroup /capture"] --> D["n8n Telegram Trigger"]
    D --> E["Local raw note + attachments in Inbox/Telegram"]
    E --> F["Execute Command -> Codex CLI"]
    F --> G["Enriched Inbox note"]
    F --> H["Domain draft or review queue"]
    H --> I["Canonical domain processing"]
```

## Контракты

### Локальный capture

- путь: `daily/YYYY-MM-DD.md`
- секция: `## Inbox`
- формат записи:

```md
- [ ] 14:32 capture: идея или ссылка
```

### Telegram capture

- notes: `Технический продакт-менеджмент/Inbox/Telegram/YYYY/MM/`
- attachments: `Технический продакт-менеджмент/Inbox/_attachments/telegram/YYYY/MM/`
- note lifecycle:
  - `capture_stage: raw`
  - `capture_stage: enriched`
  - `capture_stage: filed`
  - `capture_stage: failed`

### Локальный worker

- `Scripts/capture/codex_capture_worker.py`
- запускается через `launchd`
- cadence: `600s`
- использует:
  - обычный `codex exec`
  - optional `Ollama JSON mode` только если явно включён fallback
  - `faster-whisper` для voice

### Local n8n bridge

- `n8n` может вызывать `Codex` сразу по одному note через:
  - `Scripts/capture/run_codex_for_note.sh`
- рекомендуемый сценарий:
  - `Telegram -> local n8n -> create raw note locally -> Execute Command -> Codex -> git push`
- если нужен always-on ingress при выключенном Mac, допустим альтернативный remote-режим через GitHub API

## Файлы реализации

- `Scripts/n8n/README.md`
- `Scripts/n8n/docker-compose.yml`
- `Scripts/n8n/workflows/telegram_capture_v1.json`
- `Scripts/capture/README.md`
- `Scripts/capture/codex_capture_worker.py`
- `Scripts/capture/stt_runner.py`
- `Scripts/capture/com.pernya.obsidian-capture.plist`

## Важные operational rules

- `n8n` не делает AI и не классифицирует домены
- `n8n` пишет raw note и attachment, а затем может сразу вызвать `Codex`
- `Codex worker` обогащает и при необходимости создаёт domain draft
- старые canonical notes не переписываются автоматически
- если git-репозиторий грязный вне capture-области, worker не делает `pull/push`, чтобы не зацепить пользовательские изменения

## Troubleshooting

### Telegram Trigger: `bad webhook: An HTTPS URL must be provided for webhook`

Это означает, что `n8n` поднят без публичного HTTPS. Даже если `n8n` локальный, для Telegram Trigger всё равно обязательны:

- `N8N_HOST=<public-domain>`
- `N8N_PROTOCOL=https`
- `WEBHOOK_URL=https://<public-domain>/`

`localhost`, plain HTTP и приватный IP для этого trigger не подходят. Для локального `n8n` нужен tunnel или reverse proxy с валидным `https://` URL.
