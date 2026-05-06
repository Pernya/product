---
title: 43 Наблюдаемость, health checks и operational signals
kind: concept
module: Эксплуатация и сервис-менеджмент
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- smoke.sh
- README.Docker.md
- k8s api.yaml
depends_on:
- 32 DevOps, CI-CD и операционная готовность
related:
- 42 Release, smoke tests, load tests и incident response
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- observability
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Эксплуатация и сервис-менеджмент
review_interval_days: 0
completion_state_auto: not-started
---

# 43 Наблюдаемость, health checks и operational signals

> [!summary]
> Наблюдаемость нужна, чтобы продукт не просто работал, а был управляемым. Эта заметка про сигналы, которые дают команде право говорить, что сервис действительно жив, готов и стабилен.

## Схема operational signals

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

rectangle "Liveness /\nhealth" as Health
rectangle "Readiness /\ntraffic gate" as Readiness
rectangle "Logs /\nstartup markers" as Logs
rectangle "Metrics /\nload / latency /\nerrors" as Metrics
rectangle "Smoke / load\ntests" as Tests
rectangle "Release /\nincident decision" as Decision

Health --> Decision
Readiness --> Decision
Logs --> Decision
Metrics --> Decision
Tests --> Decision
@enduml
```

## Минимальный набор сигналов
- `health`
- `readiness`
- `liveness`
- логи
- метрики нагрузки
- smoke tests
- load tests

## Разница между health и readiness
### Health
Отвечает на вопрос: процесс жив?

### Readiness
Отвечает на вопрос: можно ли уже пускать на него трафик?

Это принципиально разные вещи. Сервис может быть жив, но не готов:
- не применились миграции;
- не поднялась Kafka;
- не подключился Redis;
- прогревается модель;
- не подгрузился конфиг.

## В `mstu`
### Compose
Проверяются:
- `/health`
- `/api/v2/health`

### Kubernetes
У API есть:
- `startupProbe`
- `readinessProbe`
- `livenessProbe`

## Логи как сигнал
В `smoke.sh` есть проверка startup markers в логах consumers. Это очень полезный operational pattern:
- одного статуса `running` недостаточно;
- по логу можно увидеть, действительно ли consumer/worker инициализировался.

## Monitoring stack
В compose есть:
- `Grafana`
- `Loki`
- `Promtail`

То есть у проекта уже есть контур:
- сбор логов;
- хранение логов;
- визуализация и расследование.

## Что должен спрашивать техпродакт
- какие есть health endpoints?
- чем readiness отличается от liveness в этом сервисе?
- какие ошибки алертят команду?
- где смотреть логи во время инцидента?
- какой сигнал считается release gate?

## Главная мысль
Наблюдаемость — это не дашборд ради дашборда. Это система вопросов:
- живо ли?
- готово ли?
- деградирует ли?
- почему именно деградирует?
