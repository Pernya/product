---
title: 63 Command Deck - Bash, Docker, kubectl, SQL
kind: practice
module: Практика и повторение
domain: software-engineering
learning_stage: review
pm_value: high
source_pages: ''
source_docs:
- bash_command_catalog.rst
- docker_compose_runbook.rst
- kubernetes_runbook.rst
depends_on:
- 14 Каталог команд shell, git, curl и окружения
- 33 Docker Compose - runbook и диагностика
- 34 Kubernetes - runbook диагностики и rollout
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

# 63 Command Deck - Bash, Docker, kubectl, SQL

> [!summary]
> Формат этой заметки: `ситуация -> команда -> зачем`. Используй её как быструю колоду повторения перед работой или интервью.

## Схема выбора команды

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

rectangle "Проблема /\nвопрос" as Problem
rectangle "Bash:\nlogs / files /\nconfig" as Bash
rectangle "Docker Compose:\nlocal stack /\nservice status" as Docker
rectangle "SQL / DB ops:\naccess / migrations /\nschema" as SQL
rectangle "kubectl:\ncluster / pods /\nrollout" as K8s
rectangle "Сигнал успеха /\nследующий шаг" as Signal

Problem --> Bash
Problem --> Docker
Problem --> SQL
Problem --> K8s
Bash --> Signal
Docker --> Signal
SQL --> Signal
K8s --> Signal
@enduml
```

## Bash
- Нужно найти ошибки в логах -> `grep -i "error" postgresql.log` -> быстро выделить проблемные строки.
- Нужно посмотреть последние события -> `tail -n 5 postgresql.log` -> увидеть свежий контекст.
- Нужно заменить параметр в конфиге -> `sed -i 's/^max_connections.*/max_connections = 200/' postgresql.conf` -> переписать значение без редактора.

## Docker Compose
- Нужно понять, поднялся ли стек -> `docker compose ps` -> список сервисов и статусов.
- Нужно посмотреть логи API -> `docker compose logs -f python-app` -> runtime-диагностика.
- Нужно полностью снести стек и volumes -> `docker compose down -v` -> destructive reset.

## SQL / DB ops
- Нужно проверить доступ к БД -> `docker compose exec postgres psql -U user -d project_db -c "select now();"` -> убедиться, что база отвечает.
- Нужно проверить ревизию миграций -> `docker compose exec python-app alembic current` -> узнать текущее состояние схемы.
- Нужно применить миграции -> `docker compose exec python-app alembic upgrade head` -> довести схему до последней версии.

## Kubernetes
- Нужно увидеть состояние объектов -> `kubectl get pods -A` -> быстрый срез кластера.
- Нужно понять, почему pod не стартует -> `kubectl describe pod <pod-name> -n mstu` -> events, probes, image, secrets.
- Нужно посмотреть rollout -> `kubectl rollout status deploy/mstu-api -n mstu` -> идёт ли выкладка нормально.
- Нужно откатиться -> `kubectl rollout undo deploy/mstu-api -n mstu` -> rollback к предыдущей ревизии.

## Как повторять
- закрой заметку и попробуй восстановить 3 команды на каждый стек;
- для каждой команды проговори `какой сигнал успеха`;
- отдельно держи в голове, какие команды destructive.
