---
title: 01 SDLC - жизненный цикл разработки ПО
kind: framework
module: Основы разработки ПО
domain: software-engineering
learning_stage: core
pm_value: high
source_pages: ''
source_docs:
- Терминология - Основы разработки ПО.xlsx
- Drive assignments
depends_on: []
related:
- 02 Методологии разработки - Agile, Scrum, Kanban, Waterfall
- 40 ITSM и ITIL - сервисное управление и процессы
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- framework
- sdlc
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Основы разработки ПО
review_interval_days: 0
completion_state_auto: not-started
---

# 01 SDLC - жизненный цикл разработки ПО

> [!summary]
> `SDLC` описывает полный путь программного продукта: требования -> дизайн -> разработка -> тестирование -> деплой -> поддержка -> вывод из эксплуатации. Для техпродакта это главный скелет всей инженерной работы.

## Схема жизненного цикла

```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 18
skinparam linetype ortho
skinparam rectangle {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

rectangle "Discovery /\nтребования" as Discovery
rectangle "Дизайн /\nархитектура" as Design
rectangle "Разработка" as Build
rectangle "Тестирование" as Test
rectangle "Release /\ndeployment" as Release
rectangle "Эксплуатация /\nподдержка" as Operate
rectangle "Изменения /\nretirement" as Change

Discovery --> Design
Design --> Build
Build --> Test
Test --> Release
Release --> Operate
Operate --> Change
Change --> Discovery
@enduml
```

## Что такое SDLC
В терминологии курса `SDLC` определяется как жизненный цикл разработки ПО. Важно, что это не только кодинг. SDLC включает:
- постановку требований;
- архитектурное и техническое проектирование;
- реализацию;
- тестирование;
- выпуск;
- эксплуатацию;
- изменения и завершение жизни продукта.

## Фазы SDLC
### 1. Discovery и требования
- формулируется проблема;
- собираются бизнес-требования;
- определяются пользователи, сценарии, ограничения, KPI;
- продукт и аналитики фиксируют scope.

Выходы:
- PRD, BRD, user stories, backlog, acceptance criteria.

### 2. Дизайн и архитектура
- проектируется целевая система;
- выбираются хранилища, интеграции, API, очереди, контуры безопасности;
- закладываются NFR: производительность, отказоустойчивость, безопасность, наблюдаемость.

Выходы:
- схемы архитектуры;
- модель данных;
- технические решения;
- план миграций.

### 3. Разработка
- команда пишет код, тесты, миграции;
- поднимает окружения;
- использует ветки, ревью, CI;
- обновляет документацию.

### 4. Тестирование
- unit/integration/e2e;
- ручная и автоматизированная проверка;
- тестирование сценариев отказа и security;
- проверка регрессии.

### 5. Release / deployment
- сборка артефактов;
- выкладка в staging/prod;
- миграции БД;
- smoke tests;
- feature flags, rollback, release notes.

### 6. Эксплуатация и поддержка
- мониторинг;
- алерты;
- incident/problem/change management;
- performance tuning;
- поддержка пользователей и SLA.

### 7. Завершение или переработка
- decommission legacy;
- архивирование данных;
- миграция на новую платформу;
- закрытие техдолга старого решения.

## Где здесь техпродакт
- на входе задаёт `зачем` и `что должно измениться`;
- в середине удерживает `scope`, `приоритеты`, `trade-offs`;
- на выходе следит, чтобы продукт действительно дошёл до эксплуатации, а не умер на этапе разработки.

## Связь SDLC с твоими материалами
- Python/Bash домашки закрывают слой `разработка` и `операционные основы`.
- DB/Redis/Neo4j/Mongo задания покрывают `данные` и `хранилища`.
- Docker/Kubernetes из `mstu` показывают `release` и `deployment`.
- Модель угроз закрывает безопасность как часть проектирования и эксплуатации.
- ITIL/ITSM закрывают уже фазу `support` и `service operations`.

## На что смотреть в каждой фазе
| Фаза | Главный вопрос техпродакта | Типичные артефакты |
| --- | --- | --- |
| Требования | Что и зачем меняем? | PRD, backlog, stories |
| Дизайн | Как система это выдержит? | C4, data model, ADR |
| Разработка | Как разбить на поставляемые куски? | tasks, branches, API contracts |
| Тестирование | Что может сломаться? | test plan, checklist |
| Release | Как выкатить безопасно? | pipeline, rollout plan |
| Эксплуатация | Как увидеть проблему и быстро отреагировать? | dashboards, runbooks, alerts |

## Частая ошибка
Путать `SDLC` с методологией. SDLC отвечает на вопрос `какие стадии проходит продукт`, а Scrum/Kanban/Waterfall отвечают `как организована работа внутри этих стадий`.
