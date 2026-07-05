---
title: "35 Карта сервисов, портов и зависимостей в mstu"
kind: "map"
module: "Контейнеры и платформы"
domain: "software-engineering"
learning_stage: "advanced"
pm_value: "high"
source_pages: ""
source_docs:
  - "runtime_ports.rst"
  - "overview.rst"
  - "docker-compose.yaml"
depends_on:
  - "30 Docker - образы, контейнеры, Compose и Dockerfile"
related:
  - "13 Как читать backend-сервис на FastAPI"
  - "33 Docker Compose - runbook и диагностика"
  - "34 Kubernetes - runbook диагностики и rollout"
status: "evergreen"
mastery: "understood"
date_created: 2026-04-19
tags:
  - technical-product-management
  - software-engineering
  - map
  - docker
  - kubernetes
---

# 35 Карта сервисов, портов и зависимостей в mstu

> [!summary]
> Эта заметка нужна, чтобы быстро видеть topology проекта: какие сервисы есть, на каких портах они живут, кто от кого зависит и что именно exposed наружу.

## Compose-порты
Из `runtime_ports.rst`:
- `python-app` -> `8000`
- `nginx` -> `8080`
- `docmost` -> `6875`
- `grafana` -> `3000`
- `loki` -> `3100`
- `postgres` -> `5555 -> 5432`
- `redis_master` -> `6379`
- `redis_replica` -> `6380 -> 6379`
- `redis_sentinel` -> `26379`
- `kafka-broker1` -> `9092`
- `kafka-broker2` -> `9093`
- `kafka-broker3` -> `9094`
- `loadgen` -> `8089`
- `ngrok` -> `4040`

## Kubernetes service ports
- `mstu-api` -> `80 -> 8000`
- `postgres` -> `5432`
- `redis-master` -> `6379`
- `redis-replica` -> `6379`
- `redis-sentinel` -> `26379`
- `kafka-bootstrap` -> `9092`
- `kafka-controller` -> `9093`
- `mstu-loadgen` -> `8089`

## Логика сервисов
### Продуктовый слой
- `python-app` / `mstu-api`
- `workers`
- `consumers`

### Data layer
- `Postgres`
- `Redis`

### Messaging
- `Kafka`

### Observability
- `Grafana`
- `Loki`
- `Promtail`

### Documentation / knowledge ops
- `Docmost`
- docs automation pipeline

## Почему эта карта полезна техпродакту
- помогает быстро понять blast radius при инциденте;
- помогает правильно ставить вопросы команде;
- помогает не путать внутренние и внешние порты;
- помогает связывать фичу с runtime-компонентами.

## Мини-правило
Если продуктовая capability зависит от нескольких систем, держи в голове не только маршрут пользователя, но и маршрут технического вызова:
`client -> nginx -> api -> db/cache/broker -> workers -> notifications/analytics`.
