---
title: 67 n8n - workflow orchestration и attendance pipeline
kind: practice
module: Практика и повторение
domain: software-engineering
learning_stage: practice
pm_value: high
source_pages: ''
source_docs:
- 01 HSE - Семинар 1 - Первые автоматизации в n8n.pdf
- 02 HSE - Семинар 2 - Сложные сценарии n8n.pdf
- 03 attendance_with_roster_import.json
- 04 attendance_roster_upload_form.json
- 05 attendance_with_roster_tables.md
depends_on:
- 12 Bash и Unix-инструменты для техпродакта
- 15 Python - стандартная библиотека, функции и полезные паттерны
- 24 SQL, миграции и эксплуатационная диагностика БД
related:
- '03 ВШЭ - Основы разработки ПО: карта курса и связи'
- 63 Command Deck - Bash, Docker, kubectl, SQL
status: review
mastery: practiced
date_created: 2026-04-30
tags:
- technical-product-management
- software-engineering
- practice
- n8n
- workflow
- automation
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Практика и повторение
review_interval_days: 0
completion_state_auto: not-started
---

# 67 n8n - workflow orchestration и attendance pipeline

> [!summary]
> Этот кейс переводит `n8n` из категории "low-code игрушка" в инженерный workflow layer: intake файла, нормализация, дедупликация, `upsert`, quarantine и финальная витрина посещаемости. Для техпродакта это хороший мост между `XLSX`-сырьём, pipeline-мышлением и operational дизайном данных.

## Что здесь происходит

Есть два связанных workflow:

- `attendance_roster_upload_form.json` принимает один `xlsx` со списком студентов, валидирует строки и раскладывает их в `students_master` и `students_quarantine`.
- `attendance_with_roster_import.json` забирает attendance-файлы из публичной папки `Yandex Disk`, нормализует посещаемость, пишет `attendance_raw`, собирает промежуточную сводку и затем строит итоговую таблицу `attendance_final`.

Ключевая мысль:

`roster` загружается один раз в таблицу и больше не читается из файловой системы на каждом запуске. Это делает pipeline стабильнее, повторяемее и проще для повторного запуска.

## Архитектура потока

```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 16
skinparam linetype ortho
skinparam rectangle {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

rectangle "Form Trigger /\nroster XLSX" as A
rectangle "Normalize valid rows" as B
rectangle "Normalize bad rows" as C
rectangle "students_master" as D
rectangle "students_quarantine" as E
rectangle "Yandex Disk\nattendance XLSX" as F
rectangle "Extract sheet\n'Участники'" as G
rectangle "Normalize attendance" as H
rectangle "attendance_raw" as I
rectangle "attendance_summary_partial" as J
rectangle "Merge roster +\nattendance" as K
rectangle "attendance_final" as L

A --> B
A --> C
B --> D
C --> E
F --> G
G --> H
H --> I
I --> J
D --> K
J --> K
K --> L
@enduml
```

## Почему этот кейс хороший

- показывает `ingestion -> normalization -> storage -> summary -> final view` на реальном примере;
- учит не доверять сырому `xlsx`, а строить явный validation layer;
- показывает, зачем нужны стабильные ключи для `upsert`;
- вводит `quarantine` как нормальный инженерный паттерн, а не как "сломанные строки где-то потерялись";
- разделяет `observed` и `expected` attendance, что важно для аналитики и продуктовых решений.

## Важные инженерные решения

### 1. `Upsert` по стабильным ключам

- `attendance_key` для сырых посещений;
- `summary_key` для промежуточной сводки;
- `email` / `roster_key` для списка студентов;
- `final_key` для итоговой витрины.

Это делает повторный прогон безопасным и не плодит дубли.

### 2. Quarantine вместо молчаливого отбрасывания

Проблемные строки roster не исчезают, а складываются в `students_quarantine`. Это правильно, потому что у операции есть след и точка ручной проверки.

### 3. Разделение `observed` и `expected`

`observed_sessions_total` отвечает на вопрос "что реально пришло в данных", а `expected_sessions_total` отвечает на вопрос "сколько событий студенту вообще полагалось". Это принципиально разные метрики.

### 4. Семинары зависят от группы

В итоговой сводке семинарные события фильтруются по группе студента, а лекции считаются общими. Это хороший пример того, как бизнес-правило вшивается в агрегацию, а не остаётся в голове.

## Таблицы данных

Из `Data Tables` здесь реально важны пять сущностей:

- `students_master` как канонический roster;
- `students_quarantine` как слой ручной проверки;
- `attendance_raw` как сырой нормализованный слой;
- `attendance_summary_partial` как промежуточная агрегация;
- `attendance_final` как итоговая витрина для использования.

Подробная схема полей лежит в [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/_source/05 attendance_with_roster_tables.md|attendance tables]].

## Что должен уметь проговорить техпродакт

- почему roster лучше грузить отдельно, а не читать из файловой системы каждый раз;
- почему `upsert` по стабильному ключу важнее "просто append";
- зачем хранить quarantine;
- где в pipeline можно потерять данные или задвоить строки;
- почему итоговая таблица должна содержать и `attended_events_text`, и `missed_events_text`;
- как бы ты диагностировал неправильную attendance-метрику на конкретном студенте.

## Практика

1. Объясни вслух, чем `formTrigger` отличается от `manualTrigger` в этом кейсе.
2. Опиши, где именно возникают `students_master`, `attendance_raw` и `attendance_final`.
3. Представь, что attendance-файл загрузили повторно: почему результат не должен разъехаться?
4. Представь, что в roster нет email: куда уйдёт строка и почему это лучше, чем silently skip?

## Источники

- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/_source/01 HSE - Семинар 1 - Первые автоматизации в n8n.pdf|HSE семинар 1]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/_source/02 HSE - Семинар 2 - Сложные сценарии n8n.pdf|HSE семинар 2]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/_source/03 attendance_with_roster_import.json|attendance import workflow]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/_source/04 attendance_roster_upload_form.json|roster upload workflow]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/_source/05 attendance_with_roster_tables.md|attendance tables]]
