---
title: 45 Decision Tree - от симптома к командам и слою проблемы
kind: method
module: Эксплуатация и сервис-менеджмент
domain: software-engineering
learning_stage: review
pm_value: high
source_pages: ''
source_docs:
- release_and_incident_runbook.rst
- bash_command_catalog.rst
- docker_compose_runbook.rst
- kubernetes_runbook.rst
depends_on:
- 33 Docker Compose - runbook и диагностика
- 34 Kubernetes - runbook диагностики и rollout
- 42 Release, smoke tests, load tests и incident response
related:
- 36 Docker и Kubernetes - типовые ошибки, анти-паттерны и разбор инцидентов
- 65 Tech Recall Deck - Python, Postgres, Docker, Kubernetes
status: review
mastery: practiced
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- method
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Эксплуатация и сервис-менеджмент
review_interval_days: 0
completion_state_auto: not-started
---

# 45 Decision Tree - от симптома к командам и слою проблемы

> [!summary]
> Эта заметка нужна для реального рабочего мышления: не метаться между `docker`, `kubectl`, логами и БД, а быстро понять, в каком слое искать проблему и какие команды дают первый полезный сигнал.

## Главный принцип
Не начинай с “любимой команды”. Начинай с вопроса:
- проблема в процессе;
- в контейнере;
- в orchestration;
- в сети;
- в БД;
- в бизнес-логике;
- во внешней зависимости.

## Decision tree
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

rectangle "Симптом" as A
diamond "Сервис вообще\nдоступен?" as B
rectangle "Проверь runtime status" as C
rectangle "docker compose ps" as C1
rectangle "kubectl get pods\n-n mstu" as C2
rectangle "Проверь health /\nreadiness и логи" as D
rectangle "curl /health и\n/readiness" as D1
rectangle "logs / describe" as D2
diamond "Проблема в startup\nили dependency?" as E
rectangle "env, secrets,\nconfig, probes" as F
rectangle "Postgres / Redis /\nKafka / external API" as G
rectangle "psql / redis-cli /\nkafka-topics / timeout logs" as G1
diamond "Проблема в данных?" as H
rectangle "миграции, schema,\nlocks, unique, query plan" as I
rectangle "бизнес-логика, код,\nworkers, queue flow" as J
diamond "Compose или K8s?" as K
rectangle "ps -> logs -> exec env\n-> health" as L
rectangle "get -> describe -> logs\n-> rollout" as M

A --> B
B --> C : Нет
C --> C1
C --> C2
B --> D : Да, но ответы ошибочны
D --> D1
D --> D2
D --> E
E --> F : Startup / config
E --> G : Dependency
G --> G1
D --> H
H --> I : Да
H --> J : Нет
C --> K
K --> L : Compose
K --> M : K8s
@enduml
```

## Сценарий 1. Сервис не поднимается вообще
### Compose
Первые команды:
```bash
docker compose ps
docker compose logs --tail 200 python-app
docker compose exec python-app env | sort
```

Ищи:
- crash on startup;
- missing env;
- bad import / migration issue;
- dependency unavailable.

### Kubernetes
Первые команды:
```bash
kubectl get pods -n mstu
kubectl describe pod <pod-name> -n mstu
kubectl logs --tail=300 <pod-name> -n mstu
```

Ищи:
- image pull errors;
- secret/config problems;
- failing probes;
- initContainer waits.

## Сценарий 2. Сервис поднят, но не готов
Первые команды:
```bash
curl -i http://localhost:8000/readiness
docker compose logs --tail 200 python-app
kubectl describe pod <pod-name> -n mstu
```

Частые причины:
- приложение ждёт Postgres/Redis/Kafka;
- не прошли миграции;
- readiness endpoint честно сообщает о незавершённом startup.

## Сценарий 3. HTTP отвечает, но фича не работает
Переходи из инфраструктуры в предметный слой:
- есть ли корректные данные;
- есть ли migration mismatch;
- живы ли workers и queue-consumers;
- не сломан ли конкретный business flow.

Полезные шаги:
```bash
docker compose exec python-app alembic current
docker compose logs --tail 200 python-app
docker compose logs --tail 200 kafka-broker1
```

## Сценарий 4. После релиза всё стало нестабильно
Сначала определяй, что изменилось:
- image;
- config;
- schema;
- rollout strategy;
- нагрузка.

Первые действия:
- smoke test;
- health/readiness;
- logs;
- rollout status / rollback path.

## Сценарий 5. Подозрение на БД
Признаки:
- `relation does not exist`
- `duplicate key`
- рост latency;
- connection issues;
- проблемы после миграций.

Первые действия:
```bash
docker compose exec postgres psql -U user -d project_db -c "select now();"
docker compose exec python-app alembic current
```

Далее мыслить так:
- схема совместима?
- миграция применена?
- проблема в locks / pool / query?

## Сценарий 6. Инфраструктура выглядит здоровой, а пользователи всё равно жалуются
Это часто означает:
- проблема в бизнес-логике;
- неправильный state transition;
- broken async flow;
- degraded external integration;
- неверные данные, а не падение сервиса.

Тогда открывай:
- API entrypoint;
- business logic;
- workers;
- event flow.

## Мини-шпаргалка "первый полезный сигнал"
| Симптом | Первая команда | Что хочешь узнать |
|---|---|---|
| сервис не встаёт | `docker compose ps` / `kubectl get pods` | вообще жив ли runtime |
| сервис не ready | `curl /readiness` | честно ли сервис признаёт неготовность |
| rollout завис | `kubectl rollout status` | идёт ли выкладка или стопорится |
| фича не работает | `alembic current` + app logs | нет ли schema mismatch |
| БД подозрительна | `psql select now()` | доступна ли БД как dependency |
| подозрение на worker flow | logs worker/consumer | жив ли async контур |

## Что повторять
- symptom first, not tool first
- runtime status
- logs
- health / readiness
- config / env / secrets
- schema / migration
- queue / worker / external dependency
