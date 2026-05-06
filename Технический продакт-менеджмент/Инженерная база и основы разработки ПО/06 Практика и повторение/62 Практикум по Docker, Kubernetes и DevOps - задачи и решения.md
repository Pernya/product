---
title: 62 Практикум по Docker, Kubernetes и DevOps - задачи и решения
kind: practice
module: Практика и повторение
domain: software-engineering
learning_stage: practice
pm_value: high
source_pages: ''
source_docs:
- mstu
- local docker-compose files
depends_on:
- 30 Docker - образы, контейнеры, Compose и Dockerfile
- 31 Kubernetes - манифесты, kubectl и эксплуатация
- 32 DevOps, CI-CD и операционная готовность
related:
- 99 Вопросы для повторения
status: review
mastery: practiced
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- practice
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Практика и повторение
review_interval_days: 0
completion_state_auto: not-started
---

# 62 Практикум по Docker, Kubernetes и DevOps - задачи и решения

> [!summary]
> Практикум построен по реальным артефактам `mstu`. Это значит, что повторять можно не на абстрактных примерах, а на реальных compose-файлах, Dockerfile и k8s-манифестах.

## Схема практикума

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

rectangle "Docker /\nlocal stack" as Docker
rectangle "Compose /\ndependencies" as Compose
rectangle "Kubernetes /\napply + probes" as K8s
rectangle "Observability /\nlogs + health" as Signals
rectangle "Release /\nrollback decision" as Decision

Docker --> Compose
Compose --> K8s
K8s --> Signals
Signals --> Decision
@enduml
```

## Docker
### Задача
Поднять стек локально и проверить, что API работает.

Команды:
```bash
docker compose up --build
docker compose ps
curl -fsS http://localhost:8000/health
```

Логика решения:
- поднять все контейнеры;
- убедиться, что healthcheck зелёный;
- проверить, что API отвечает.

## Compose
### Задача
Понять, какие зависимости критичны для старта API.

Решение:
- смотреть `depends_on`;
- смотреть env vars;
- смотреть readiness сервисов `Postgres`, `Redis`, `Kafka`.

## Kubernetes
### Задача
Развернуть весь стек через kustomize.

Команда:
```bash
kubectl apply -k k8s
```

### Задача
Понять, почему сервис ещё не принимает трафик.

Решение:
- проверить pods;
- посмотреть readiness/liveness probes;
- проверить логи deployment;
- убедиться, что сервис и ingress смотрят в правильный targetPort.

## DevOps
### Задача
После релиза проверить, что система не умерла.

Решение:
- smoke tests;
- health endpoints;
- логи;
- если нужно, rollback.

## Вопрос на закрепление
- чем отличается `container is running` от `service is ready`?
- зачем нужен `HPA`?
- зачем нужен `CronJob`?
- почему без observability контейнеризация сама по себе не спасает?
