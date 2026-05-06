---
title: 44 SDLC, DevOps, ITSM и ITIL - единая операционная модель
kind: framework
module: Эксплуатация и сервис-менеджмент
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- Терминология - Основы разработки ПО.xlsx
- mstu runbooks
depends_on:
- 01 SDLC - жизненный цикл разработки ПО
- 32 DevOps, CI-CD и операционная готовность
- 40 ITSM и ITIL - сервисное управление и процессы
related:
- 42 Release, smoke tests, load tests и incident response
- 43 Наблюдаемость, health checks и operational signals
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- sdlc
- devops
- itsm
- itil
- framework
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Эксплуатация и сервис-менеджмент
review_interval_days: 0
completion_state_auto: not-started
---

# 44 SDLC, DevOps, ITSM и ITIL - единая операционная модель

> [!summary]
> Главная ошибка — воспринимать `SDLC`, `DevOps` и `ITSM/ITIL` как конкурирующие миры. На самом деле это одна цепочка создания и поддержки сервиса: SDLC описывает жизненный цикл разработки, DevOps ускоряет и автоматизирует delivery, ITSM/ITIL удерживают управляемость, поддержку и качество сервиса после релиза.

## Схема единой операционной модели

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

rectangle "SDLC:\nidea -> build" as SDLC
rectangle "DevOps:\nCI/CD -> release" as DevOps
rectangle "Service in\nproduction" as Service
rectangle "ITSM / ITIL:\nincident / change /\nproblem / request" as ITSM
rectangle "Improve /\nbacklog / architecture" as Improve

SDLC --> DevOps
DevOps --> Service
Service --> ITSM
ITSM --> Improve
Improve --> SDLC
@enduml
```

## Единая картина
- `SDLC` отвечает на вопрос: как продукт проходит путь от идеи до эксплуатации.
- `DevOps` отвечает на вопрос: как сделать доставку изменений быстрой, повторяемой и инженерно устойчивой.
- `ITSM` отвечает на вопрос: как управлять сервисом как системой обязательств и процессов.
- `ITIL` даёт практики для change, release, incident, problem, request и service management.

## Как они стыкуются по фазам
### 1. Discovery и требования
Доминирует:
- продуктовый анализ;
- системный анализ;
- первые архитектурные решения.

Здесь техпродакт задаёт вопросы:
- какой бизнес-процесс меняется;
- какой сервисный контур будет затронут;
- какие ограничения по SLA, данным, интеграциям и безопасности.

### 2. Design и implementation
Доминирует:
- SDLC как фаза проектирования и разработки;
- инженерные практики;
- архитектурные trade-offs.

Здесь нужны:
- декомпозиция;
- контракты API;
- схема данных;
- тестовая стратегия;
- понимание, как change повлияет на runtime.

### 3. Build, test, release
Доминирует:
- DevOps;
- CI/CD;
- контейнеризация;
- миграции и release orchestration.

Ключевые вопросы:
- как собирается артефакт;
- какие автоматические проверки проходят;
- как применяется миграция;
- как выглядит rollback.

### 4. Operate и support
Доминирует:
- ITSM/ITIL;
- observability;
- support;
- SLA/SLO;
- incident management.

Ключевые вопросы:
- как быстро замечаем поломку;
- кто реагирует;
- как классифицируем priority/impact;
- как документируем и устраняем root cause.

### 5. Improve
Здесь все три контура снова сходятся:
- problem management рождает улучшения;
- product backlog забирает системные долги;
- DevOps улучшает delivery pipeline;
- архитектура и данные перерабатываются под реальные ограничения эксплуатации.

## Таблица соответствий
| Слой | Главный вопрос | Типовые артефакты | Что должен видеть техпродакт |
|---|---|---|---|
| SDLC | что и как строим | backlog, ADR, design, code, tests | где change рождается |
| DevOps | как change доставляется | pipeline, image, compose, k8s, migration plan | как change попадает в production |
| ITSM | как сервис поддерживается | incident, problem, request, SLA, change calendar | как change влияет на реальный сервис |
| ITIL | какими практиками это организовано | release, incident, problem, change practices | по каким правилам работает support/ops |

## Ключевые мосты между мирами
### Change Management <-> CI/CD
Наличие pipeline не отменяет change management.

Правильный вопрос:
- не “нужен ли нам change control”, а “как встроить контроль риска в быстрый delivery”.

### Release Management <-> Rollout
Release — это организационный и сервисный контур.
Rollout — это техническое применение версии.

Они связаны, но не совпадают.

### Incident Management <-> Observability
Без сигналов нет качественного incident response.

Если нет:
- логов;
- health endpoints;
- метрик;
- alerting;

то ITSM-процесс превращается в хаос.

### Problem Management <-> Backlog
Root cause должна превращаться в управляемую работу:
- техдолг;
- рефакторинг;
- redesign;
- новые проверки в CI/CD;
- изменение архитектуры.

## Практические кейсы
### Кейс 1. Команда быстро деплоит, но сервис часто ломается
Что это значит:
- DevOps ускорён;
- ITSM/operational maturity отстаёт;
- change risk не управляется.

Что делать:
- усиливать release gates;
- вводить smoke tests;
- нормализовать rollback;
- формализовать incident/problem loop.

### Кейс 2. Команда слишком тяжело согласует каждый релиз
Что это значит:
- ITSM реализован бюрократически;
- DevOps automation не используется как средство снижения риска.

Что делать:
- разделять standard changes и high-risk changes;
- опираться на pipeline, автотесты и типовые runbooks.

### Кейс 3. Инциденты повторяются одними и теми же паттернами
Что это значит:
- incident management есть;
- problem management слабый.

Что делать:
- фиксировать root cause;
- превращать выводы в backlog и engineering changes.

## Как этим пользоваться техпродакту
- На этапе фичи думай не только о delivery, но и о support/load/security.
- На этапе релиза проверяй не только готовность кода, но и миграции, observability и rollback.
- После инцидента требуй не только фикса, но и системное улучшение.

## Что повторять
- SDLC = lifecycle
- DevOps = fast and reliable delivery
- ITSM = service operating model
- ITIL = service management practices
- release != rollout
- incident != problem
- change control != bureaucracy by default
