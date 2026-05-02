---
title: 20 PostgreSQL и SQL для техпродакта
kind: concept
module: Данные и хранилища
domain: software-engineering
learning_stage: core
pm_value: high
source_pages: ''
source_docs:
- Bash homework
- mstu docker-compose
- Модель угроз - Задание.docx
depends_on:
- 12 Bash и Unix-инструменты для техпродакта
related:
- 21 Redis - структуры данных, кеш и Sentinel
- 30 Docker - образы, контейнеры, Compose и Dockerfile
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- postgres
- sql
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Данные и хранилища
review_interval_days: 0
completion_state_auto: not-started
---

# 20 PostgreSQL и SQL для техпродакта

> [!summary]
> PostgreSQL для техпродакта - это не только язык запросов. Это ещё конфигурация, healthcheck, миграции, connection management, журналы и понимание того, как БД живёт в контейнерной инфраструктуре.

## Где PostgreSQL встречается в твоих материалах
- В Bash-домашке: `postgresql.log`, `postgresql.conf`, `max_connections`, authentication errors.
- В модели угроз: сервис на `Python 3.8 + Flask 2.3 + PostgreSQL 10.3` внутри Docker-контейнеров.
- В `mstu` и локальных compose-файлах: `postgres:15`, `postgres:16-alpine`, `pg_isready`, volume, env vars.

## Что важно понимать
### 1. PostgreSQL как сервис
В Docker Compose сервис обычно описывается через:
- image;
- user/password/db;
- port mapping;
- volume для персистентности;
- healthcheck.

Пример паттерна:
```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U user -d project_db"]
```

### 2. Конфиги
В домашке фигурировали:
- `listen_addresses`
- `max_connections`
- `shared_buffers`

Что это значит:
- `listen_addresses` — откуда БД принимает подключения;
- `max_connections` — верхняя граница коннектов;
- `shared_buffers` — часть памяти под буферизацию.

### 3. Логи
Логи позволяют видеть:
- duplicate key;
- missing relation/table;
- authentication failures;
- startup/shutdown events.

Для техпродакта это важно, потому что по логам ты отличаешь:
- продуктовый баг;
- проблему данных;
- неверный конфиг;
- инцидент доступа.

## SQL как язык работы с relational данными
Нужно уверенно читать:
- `SELECT`
- `WHERE`
- `ORDER BY`
- `GROUP BY`
- `JOIN`
- `INSERT`
- `UPDATE`
- `DELETE`
- `CREATE TABLE`

## Что ещё должен понимать техпродакт
### Миграции
Если модель меняется, нужны миграции. В `mstu` это прямо связано с `Alembic` и флагом `RUN_MIGRATIONS=true`.

### Connection pool
Если API растёт, БД может упереться в число соединений. Тогда вопросы про `max_connections` и размер pool уже не академические.

### Healthcheck
`pg_isready` — простой, но очень важный способ понять, что БД готова принимать соединения.

## Типовые вопросы к инженерам
- какая схема данных меняется и нужна ли миграция?
- что будет с совместимостью старых клиентов?
- что случится при росте соединений?
- есть ли индекс под критичный запрос?
- как делаем backup / restore?

## Практический кейс
В твоей Bash-домашке было:
- найти `ERROR`;
- посмотреть `FATAL password authentication failed`;
- поднять `max_connections` с `100` до `200`.

Это уже настоящий мини-кейс по эксплуатации БД:
- диагностика;
- изменение конфига;
- понимание, что ограничивает throughput.

## Что повторять
- `pg_isready`
- `SELECT / WHERE / GROUP BY / JOIN`
- конфиги `listen_addresses`, `max_connections`
- логи PostgreSQL
- миграции
