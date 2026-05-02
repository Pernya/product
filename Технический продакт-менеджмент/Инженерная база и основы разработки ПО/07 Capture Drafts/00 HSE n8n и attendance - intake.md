---
title: "00 HSE n8n и attendance - intake"
kind: "capture"
module: "Capture Drafts"
domain: "software-engineering"
learning_stage: "core"
status: "processed"
date_created: 2026-04-30
source_docs:
  - "01 HSE - Семинар 1 - Первые автоматизации в n8n.pdf"
  - "02 HSE - Семинар 2 - Сложные сценарии n8n.pdf"
  - "03 attendance_with_roster_import.json"
  - "04 attendance_roster_upload_form.json"
  - "05 attendance_with_roster_tables.md"
tags:
  - technical-product-management
  - software-engineering
  - capture-draft
  - hse
  - n8n
  - attendance
---

# 00 HSE n8n и attendance - intake

> [!summary]
> Эти HSE-материалы лежали в `_source`, но не были подключены ни к одной заметке. Здесь они собраны как единый intake-пакет для последующей раскладки по инженерному домену.

> [!success]
> Постоянная интеграция выполнена в [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/06 Практика и повторение/67 n8n - workflow orchestration и attendance pipeline|67 n8n - workflow orchestration и attendance pipeline]].

## Сырьё

- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/_source/01 HSE - Семинар 1 - Первые автоматизации в n8n.pdf|Семинар 1: первые автоматизации в n8n]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/_source/02 HSE - Семинар 2 - Сложные сценарии n8n.pdf|Семинар 2: сложные сценарии n8n]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/_source/03 attendance_with_roster_import.json|Workflow: import attendance + roster]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/_source/04 attendance_roster_upload_form.json|Workflow: roster upload form]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/_source/05 attendance_with_roster_tables.md|Data Tables schema]]

## Что это даёт

- `n8n` как прикладной оркестратор для внутренних процессов.
- Разделение ingestion, normalization, deduplication и final table.
- Практику по workflow-дизайну, загрузке roster и сборке attendance pipeline.
- Живой пример low-code автоматизации поверх `Yandex Disk`, `XLSX` и `Data Tables`.

## Куда раскладывать дальше

- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/00 Навигация/03 ВШЭ - Основы разработки ПО: карта курса и связи|Карта курса HSE]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/02 Языки и скриптинг/12 Bash и Unix-инструменты для техпродакта|Bash и Unix-инструменты]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/06 Практика и повторение/60 Практикум по Python и Bash - задачи и решения|Практикум по Python и Bash]]

## Итог

- Источники больше не висят бесхозным сырьём.
- Основная рабочая точка теперь: [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/06 Практика и повторение/67 n8n - workflow orchestration и attendance pipeline|67 n8n - workflow orchestration и attendance pipeline]].
