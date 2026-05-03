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
> Capture делится на два потока: локальный быстрый `daily/Inbox` и внешний `Inbox/Telegram`. Для native `n8n` на macOS допустим прямой `Execute Command -> Codex`, но для Docker-контейнера канонический путь теперь: `n8n -> automation queue -> macOS worker -> Codex`.

## Цель

- мгновенно сохранять мысли локально через Raycast
- принимать текст, ссылки и voice из Telegram
- не держать тяжёлую AI-обработку в облаке
- использовать локальный `Codex CLI` как primary processor
- держать `Ollama` только как optional fallback, а не как обязательную зависимость
- не ломать текущий `Inbox -> processed -> domain` workflow

## Поток данных

```plantuml
@startuml
top to bottom direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 16
skinparam linetype ortho
skinparam rectangle {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

rectangle "Raycast Quick Capture" as A
rectangle "daily/YYYY-MM-DD.md\n-> ## Inbox" as B
rectangle "Telegram DM /\nSupergroup /capture" as C
rectangle "n8n Telegram Trigger" as D
diamond "n8n runtime" as E
rectangle "Local raw note +\nExecute Command -> Codex CLI" as F
rectangle "automation/inbox\ntask-*.json" as G
rectangle "macOS queue worker" as H
rectangle "Codex CLI" as I
rectangle "Enriched Inbox note" as J
rectangle "Domain draft\nor review queue" as K
rectangle "Canonical domain\nprocessing" as L

A --> B
C --> D
D --> E
E --> F : native macOS
E --> G : Docker
G --> H
H --> I
F --> J
I --> J
I --> K
F --> K
K --> L
@enduml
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

### Native local n8n bridge

- `n8n` может вызывать `Codex` сразу по одному note через:
  - `Scripts/capture/run_codex_for_note.sh`
- допустимый сценарий:
  - `Telegram -> local n8n -> create raw note locally -> Execute Command -> Codex -> git push`
- использовать только если `n8n` запущен на macOS-хосте, а не в Docker

### Docker n8n bridge через automation queue

- очередь: `automation/`
- producer:
  - `n8n` пишет `task-*.tmp` и атомарно переименовывает в `task-*.json`
- consumer:
  - `Scripts/automation/codex_queue_worker.py`
- модель:
  - `Telegram -> Docker n8n -> automation/inbox -> macOS worker -> Codex`
- свойства:
  - idempotent locks
  - `state/` registry
  - `processing/ -> done/failed`
  - watcher + редкий reconcile вместо постоянного polling

## Файлы реализации

- `Scripts/n8n/README.md`
- `Scripts/n8n/docker-compose.yml`
- `Scripts/n8n/workflows/telegram_capture_queue_mode.md`
- `Scripts/n8n/workflows/telegram_capture_v1.json`
- `Scripts/capture/README.md` as legacy reference
- `Scripts/capture/codex_capture_worker.py`
- `Scripts/capture/stt_runner.py`
- `Scripts/capture/com.pernya.obsidian-capture.plist`
- `Scripts/automation/README.md`
- `Scripts/automation/codex_queue_worker.py`
- `Scripts/automation/com.pernya.codex-automation-queue.plist`

## Важные operational rules

- `n8n` не делает AI и не классифицирует домены
- Docker `n8n` не вызывает `Codex` напрямую
- native `n8n` на macOS может вызывать `Codex` напрямую
- Docker `n8n` пишет задачу в `automation/inbox`, а локальный queue worker вызывает `Codex`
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
