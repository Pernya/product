---
title: 33 Docker Compose - runbook и диагностика
kind: method
module: Контейнеры и платформы
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- docker_compose_runbook.rst
- bash_command_catalog.rst
depends_on:
- 30 Docker - образы, контейнеры, Compose и Dockerfile
related:
- 35 Карта сервисов, портов и зависимостей в mstu
- 42 Release, smoke tests, load tests и incident response
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- docker
- runbook
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Контейнеры и платформы
review_interval_days: 0
completion_state_auto: not-started
---

# 33 Docker Compose - runbook и диагностика

> [!summary]
> Docker Compose для техпродакта — это язык локального runtime и быстрых инцидентных проверок. Здесь собраны не только команды, но и логика, в каком порядке смотреть на стек.

## Жизненный цикл стека
### Старт
```bash
docker compose up -d
docker compose ps
```

### Перезапуск сервиса
```bash
docker compose restart python-app
```

### Логи
```bash
docker compose logs -f python-app
docker compose logs -f kafka-broker1
docker compose logs -f docmost
```

### Остановка
```bash
docker compose down
```

### Полный destructive reset
```bash
docker compose down -v
```

Использовать только когда понимаешь риск потери данных.

## Operational checks
```bash
docker compose ps --status running --services
docker stats --no-stream
docker compose top python-app
```

Зачем:
- проверить, все ли сервисы живы;
- посмотреть нагрузку по CPU/памяти;
- увидеть процессы внутри контейнера.

## Внутриконтейнерные проверки
```bash
docker compose exec python-app env | sort
docker compose exec python-app alembic current
docker compose exec python-app alembic upgrade head
docker compose exec redis_master redis-cli -a 'Dapeha56!' ping
docker compose exec kafka-broker1 kafka-topics --list --bootstrap-server kafka-broker1:9092
```

## Как диагностировать проблему
### Симптом: API не отвечает
Шаги:
1. `docker compose ps`
2. `docker compose logs -f python-app`
3. `curl /health`
4. проверить `postgres`, `redis`, `kafka`

### Симптом: стек поднят, но фича не работает
Шаги:
1. проверить env vars внутри контейнера;
2. проверить миграции;
3. проверить зависимый сервис;
4. проверить логи reverse proxy, если запрос идёт через nginx.

## Практический вывод
Compose — это лучший формат, чтобы техпродакт тренировался читать инфраструктуру как систему: сервисы, зависимости, порты, наблюдаемость, data stores и фоновые процессы.
