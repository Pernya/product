---
title: 24 SQL, миграции и эксплуатационная диагностика БД
kind: method
module: Данные и хранилища
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- mstu migration_guard.py
- mstu bash_command_catalog.rst
- Bash homework
depends_on:
- 20 PostgreSQL и SQL для техпродакта
related:
- 42 Release, smoke tests, load tests и incident response
- 61 Практикум по Postgres и NoSQL - задачи и решения
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- sql
- postgres
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Данные и хранилища
review_interval_days: 0
completion_state_auto: not-started
---

# 24 SQL, миграции и эксплуатационная диагностика БД

> [!summary]
> Для техпродакта SQL важен не только как язык запросов, но и как часть релиза, диагностики и устойчивости. Эта заметка про то, как думать о БД в runtime.

## Быстрые operational команды
```bash
docker compose exec postgres psql -U user -d project_db -c "select now();"
docker compose exec python-app alembic current
docker compose exec python-app alembic upgrade head
```

Что они проверяют:
- доступность БД;
- текущую ревизию миграций;
- готовность схемы к последней версии приложения.

## Как думать о миграциях
Миграция — это не просто SQL-файл, а изменение контракта между приложением и данными.

Риски:
- код ожидает новую колонку, а её нет;
- миграция сломала обратную совместимость;
- rollout прошёл, а rollback стал невозможен;
- часть подов живёт на старой схеме, часть на новой.

## Что показывает `migration_guard.py`
В проекте есть зрелый паттерн:
- вычисляется hash по моделям и migration-файлам;
- используется advisory lock в PostgreSQL;
- при неизменном hash миграции можно пропустить;
- состояние хранится в `app_migration_state`.

Это очень важный operational pattern:
- не гонять миграции без необходимости;
- не запускать конкурентные миграции;
- делать выпуск схемы более безопасным.

## Что должен понимать техпродакт
- схема данных - часть релиза;
- миграция может быть самым рискованным шагом во всём deploy;
- health приложения без корректной схемы мало что значит.

## Типовые симптомы
### `relation does not exist`
Обычно:
- миграция не применена;
- неверная схема;
- не тот environment.

### `duplicate key`
Обычно:
- конфликт уникальности;
- повторная запись;
- нарушение идемпотентности.

### `password authentication failed`
Обычно:
- неверный секрет;
- неправильный env;
- сломанный rotation паролей.

## SQL-мысль для продакта
Когда читаешь SQL-задачу или query:
- какие сущности участвуют;
- есть ли join path;
- есть ли фильтры по индексу;
- это online запрос или batch/analytics;
- что произойдёт при росте данных.

## Что повторять
- `psql`
- `alembic current`
- `alembic upgrade head`
- migration revision
- advisory lock
- schema compatibility
