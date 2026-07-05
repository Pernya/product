---
title: 21 Redis - структуры данных, кеш и Sentinel
kind: concept
module: Данные и хранилища
domain: software-engineering
learning_stage: core
pm_value: high
source_pages: ''
source_docs:
- Требуется консультация
- Redis notebook
- mstu docker-compose
depends_on:
- 20 PostgreSQL и SQL для техпродакта
related:
- 61 Практикум по Postgres и NoSQL - задачи и решения
- 30 Docker - образы, контейнеры, Compose и Dockerfile
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- redis
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Данные и хранилища
review_interval_days: 0
completion_state_auto: not-started
---

# 21 Redis - структуры данных, кеш и Sentinel

> [!summary]
> Redis нужен для кэша, временных данных, быстрых операций и высокой скорости доступа. В твоих материалах он встречается сразу в двух режимах: как учебная структура данных и как production-компонент с Sentinel.

## Учебный кейс из домашки
В документе `Требуется консультация` был сценарий со списком дел:
- `LPUSH` — добавить задачи в список;
- `LRANGE` — посмотреть весь список;
- `LSET` — заменить элемент по индексу;
- `LREM` — удалить элемент.

### Команды
```text
LPUSH to_do ...
LRANGE to_do 0 -1
LSET to_do 2 "new value"
LREM to_do 0 "5. Relax"
```

Что они показывают:
- Redis умеет не только `key -> value`;
- структуры данных в Redis — это часть модели продукта;
- некоторые сценарии удобнее и быстрее решаются не в SQL.

## Python-кейс с кэшированием
В ноутбуке был `cached_function(key, value=None, ttl=None)`:
- если ключа нет — положить значение;
- если ключ есть — вернуть значение;
- поддержать `ttl`;
- обработать `ConnectionError` и `TimeoutError`.

Практический смысл:
- техпродакт должен понимать, что cache может быть `write-through`, `read-through`, `cache-aside`;
- поведение на cache miss и cache failure должно быть явным.

## Redis в локальном `mstu`
В compose-файле есть:
- `redis_master`
- `redis_replica`
- `redis_sentinel`

Это уже не учебная, а production-like схема.

### Что такое Sentinel
`Redis Sentinel` следит за master/replica и помогает с failover.

Нужно понимать:
- где master;
- где replica;
- как клиенты узнают актуальный master;
- что будет при падении master.

## Когда Redis полезен в продукте
- сессии;
- rate limiting;
- cache для дорогих запросов;
- short-lived state;
- pub/sub;
- очереди простого уровня;
- locks;
- leaderboard / counters.

## Когда Redis не заменяет PostgreSQL
- если нужна сложная реляционная модель;
- если критична строгая долговременная консистентность;
- если нужно много ad hoc SQL-запросов и аналитики.

## Что повторять
- `SET`, `GET`, `EXPIRE`, `TTL`
- `LPUSH`, `LRANGE`, `LSET`, `LREM`
- cache hit / miss
- TTL
- Sentinel / master / replica
