---
title: 32 DevOps, CI-CD и операционная готовность
kind: framework
module: Контейнеры и платформы
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- Терминология - Основы разработки ПО.xlsx
- mstu README.Docker.md
- mstu/BASH_COMMANDS.md
depends_on:
- 30 Docker - образы, контейнеры, Compose и Dockerfile
- 31 Kubernetes - манифесты, kubectl и эксплуатация
related:
- 40 ITSM и ITIL - сервисное управление и процессы
- 41 Моделирование угроз для веб-сервиса
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- devops
- ci-cd
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Контейнеры и платформы
review_interval_days: 0
completion_state_auto: not-started
---

# 32 DevOps, CI-CD и операционная готовность

> [!summary]
> DevOps - это не один инструмент, а способ связать разработку и эксплуатацию в непрерывный и автоматизированный поток доставки. Для техпродакта это язык выпуска, стабильности и скорости изменений.

## Терминология курса
- `DevOps` — культура и практики объединения разработки и эксплуатации.
- `CI/CD` — автоматическая сборка, тестирование, доставка и иногда автоматический deployment.
- `DevSecOps` — включение безопасности в этот же контур.

## Как DevOps виден в твоих артефактах
### В `mstu`
- health checks;
- compose profiles;
- docs pipeline;
- migrations guard;
- maintenance cleanup;
- load testing;
- observability через Loki/Grafana;
- Kubernetes manifests и HPA;
- smoke tests.

### В терминологии
- есть явное определение DevOps и CI/CD.

## Основные составляющие DevOps
### 1. Build
- собрать image;
- проверить зависимости;
- прогнать тесты и линтеры.

### 2. Release
- зафиксировать артефакт;
- подготовить changelog;
- определить rollback strategy.

### 3. Deploy
- выкатить на staging/prod;
- проверить readiness;
- не сломать миграции и конфиги.

### 4. Operate
- логирование;
- мониторинг;
- алерты;
- cleanup jobs;
- производительность и capacity.

## Что особенно полезно из `mstu`
### Smoke tests
```bash
./scripts/smoke.sh
```
Смысл: после релиза быстро проверить, что приложение вообще живо.

### Load test
```bash
docker compose --profile loadtest up -d loadgen
USERS=20 SPAWN_RATE=5 DURATION=1m ./scripts/loadtest.sh
```
Смысл: проверить не только корректность, но и поведение под нагрузкой.

### Migrations guard
Есть параметры:
- `RUN_MIGRATIONS`
- `MIGRATION_GUARD_MODE`
- `MIGRATION_GUARD_FORCE`

Это уже зрелый подход к выпуску схемы БД.

### Maintenance Cron
Периодический cleanup старых uploads/logs и memory purge для Redis.

## Что должен спрашивать техпродакт
- как устроен pipeline сборки и релиза?
- какие есть quality gates?
- где smoke tests?
- как происходит rollback?
- как отделён config от secrets?
- как система наблюдается после релиза?
- где bottleneck: CPU, память, БД, очередь, сеть?

## Частая ошибка
Считать, что DevOps = Docker + CI. На самом деле без наблюдаемости, безопасных миграций, rollback и зрелой эксплуатации это неполный контур.
