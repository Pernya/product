---
title: "06 Архитектура Automation Queue для n8n и Codex"
kind: "service"
domain: "vault"
status: "evergreen"
tags:
  - automation
  - n8n
  - codex
  - queue
related:
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/05 Архитектура Capture для Obsidian|05 Архитектура Capture для Obsidian]]"
  - "[[Технический продакт-менеджмент/00 Мой рабочий процесс (Workflow)|Мой Workflow]]"
  - "[[Технический продакт-менеджмент/90 Сервисные материалы/08 Автоматизация intake лекций - registry, sync и filing|08 Автоматизация intake лекций - registry, sync и filing]]"
---
# Архитектура Automation Queue для n8n и Codex

> [!summary]
> Если `n8n` работает в Docker, а `Codex.app` доступен только на macOS-хосте, канонический путь интеграции — не прямой `Execute Command`, а файловая очередь `automation/` c event-driven worker на хосте.

## Цель

- принять событие в `n8n`
- безопасно сформировать задачу для `Codex`
- не вызывать `Codex.app` из Docker-контейнера
- обеспечить идемпотентность и устойчивость к сбоям

## Поток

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

rectangle "Telegram / Webhook /\nвнешний источник" as A
rectangle "n8n (Docker)" as B
rectangle "automation/inbox\ntask-*.json" as C
rectangle "worker (macOS,\nlaunchd + file events)" as D
rectangle "Codex.app" as E
rectangle "automation/results +\nautomation/state" as F
rectangle "automation/done\nor automation/failed" as G

A --> B
B --> C
C --> D
D --> E
E --> F
D --> G
@enduml
```

## Структура очереди

- `automation/inbox`
- `automation/processing`
- `automation/done`
- `automation/failed`
- `automation/results`
- `automation/state`
- `automation/locks`
- `automation/logs`

## Принцип работы

1. `n8n` пишет задачу сначала во временный файл `task-<id>.tmp`.
2. Затем атомарно переименовывает его в `task-<id>.json`.
3. Worker на macOS реагирует на файловое событие и запускает reconcile.
4. Worker валидирует задачу, берёт lock, переводит её в `processing/` и запускает `Codex`.
5. Результат сохраняется в `results/`, состояние — в `state/`.
6. Исходный task-file уходит в `done/` или `failed/`.

## Почему это канонический путь для Docker mode

- контейнер `n8n` не может безопасно вызывать `Codex.app` на хосте
- прямая модель `Execute Command -> Codex` подходит только для native `n8n` на macOS
- файловая очередь даёт идемпотентность, recovery и отделяет ingress от execution

## Основные артефакты

- `Scripts/automation/codex_queue_worker.py`
- `Scripts/automation/run_queue_worker.sh`
- `Scripts/automation/com.pernya.codex-automation-queue.plist`
- `Scripts/automation/lecture_sync.py`
- `Scripts/automation/lecture_sources.toml`
- `Scripts/n8n/workflows/telegram_capture_queue_mode.md`
- `automation/`

## Текущий operational status

- ingress для Telegram живёт в `n8n` workflow `telegram_capture_queue_mode`
- webhook публикуется через `https://n8n.pernyaev.ru`
- host-side worker работает через `launchd` label `com.pernya.codex-automation-queue`
- smoke-check `502/503/504/505` подтвердил полный проход `Telegram -> queue -> Codex -> done/results/state`
- для статуса использовать `Scripts/automation/queue_status.sh`: он показывает и загрузку `launchd`, и размеры директорий очереди
