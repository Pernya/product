---
title: 61 Практикум по Postgres и NoSQL - задачи и решения
kind: practice
module: Практика и повторение
domain: software-engineering
learning_stage: practice
pm_value: high
source_pages: ''
source_docs:
- DB assignments
depends_on:
- 20 PostgreSQL и SQL для техпродакта
- 21 Redis - структуры данных, кеш и Sentinel
- 22 Neo4j и Cypher - графовые запросы
- 23 MongoDB - коллекции, фильтры и агрегации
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

# 61 Практикум по Postgres и NoSQL - задачи и решения

> [!summary]
> Этот практикум связывает реляционное и нереляционное мышление. Главное не выучить синтаксис ради синтаксиса, а понимать, какой storage решает какую задачу.

## Схема выбора storage в практикуме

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

rectangle "Задача /\nтип данных" as Problem
rectangle "PostgreSQL:\nconstraints /\ntransactions" as Postgres
rectangle "Redis:\nfast mutable list /\ncache" as Redis
rectangle "Neo4j:\nrelations /\ntraversal" as Neo4j
rectangle "MongoDB:\ndocument /\naggregation" as Mongo

Problem --> Postgres
Problem --> Redis
Problem --> Neo4j
Problem --> Mongo
@enduml
```

## PostgreSQL
### Задача
Определи по логам, что произошло:
- duplicate key;
- authentication failed;
- relation does not exist.

Решение:
- `duplicate key` -> конфликт уникальности;
- `authentication failed` -> проблемы с доступом/секретами;
- `relation does not exist` -> ошибка схемы, миграции или неверное имя таблицы.

## Redis
### Задача
Сделать простой todo list.

Решение:
```text
LPUSH to_do ...
LRANGE to_do 0 -1
LSET to_do 2 "..."
LREM to_do 0 "..."
```

Смысл:
- list как структура данных;
- быстрое чтение и изменение без реляционной схемы.

## Neo4j
### Задача
Найти друзей Анны и книги, которые читали её друзья.

Идея решения:
- сначала `MATCH` по узлу пользователя;
- затем traversal по связи `FRIEND_OF`;
- затем traversal по `HAS_READ`.

## MongoDB
### Задача
Посчитать среднюю цену товаров по категории.

Идея решения:
- использовать aggregation pipeline;
- сгруппировать по `category`;
- посчитать `avg(price)` и `count`.

## Как закреплять
- проговори, почему здесь недостаточно одной только PostgreSQL;
- проговори, почему Redis/Neo4j/Mongo не заменяют реляционную БД во всех сценариях;
- сформулируй один продуктовый кейс под каждое хранилище.
