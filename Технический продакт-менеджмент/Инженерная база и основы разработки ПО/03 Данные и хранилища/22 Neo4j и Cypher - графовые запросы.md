---
title: 22 Neo4j и Cypher - графовые запросы
kind: concept
module: Данные и хранилища
domain: software-engineering
learning_stage: core
pm_value: medium
source_pages: ''
source_docs:
- ДЗ_СУБД.sql
- Требуется консультация
depends_on:
- 20 PostgreSQL и SQL для техпродакта
related:
- 61 Практикум по Postgres и NoSQL - задачи и решения
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- neo4j
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Данные и хранилища
review_interval_days: 0
completion_state_auto: not-started
---

# 22 Neo4j и Cypher - графовые запросы

> [!summary]
> Neo4j полезен там, где важны связи: друзья, рекомендации, маршруты, зависимости, графы знаний. В твоём задании это было реализовано через социальную сеть `Книголюбы`.

## Модель из задания
Узлы:
- `User`
- `Book`
- `Genre`

Связи:
- `FRIEND_OF`
- `HAS_READ`
- `BELONGS_TO_GENRE`

Это хороший пример того, что в графовой БД отношения - сущность первого класса, а не просто foreign key.

## Базовый синтаксис Cypher
### Создание узла
```cypher
CREATE (:User {id: 1, name: 'Анна', age: 25, city: 'Москва'});
```

### Создание связи
```cypher
MATCH (a:User {name: 'Анна'}), (b:User {name: 'Иван'})
CREATE (a)-[:FRIEND_OF {since: 1990}]->(b);
```

### Поиск
```cypher
MATCH (u:User {city: 'Москва'}) RETURN u;
```

## Что важно понимать техпродакту
- граф хорош, когда смысл лежит именно в `связях`;
- сложные traversals иногда естественнее в Neo4j, чем в SQL;
- recommendation, social graph, dependency graph, knowledge graph часто удобнее моделировать в графе.

## Кейсы из задания
- найти всех пользователей из Москвы;
- найти книги после 1900 года;
- найти друзей Анны;
- найти книги, которые читали друзья Анны, но она ещё не читала.

Это показывает реальную силу графовой модели: запросы про `связи второго порядка` естественны.

## Когда использовать Neo4j
- social graph;
- рекомендации;
- fraud and anomaly investigation;
- влияние и зависимости между сущностями;
- knowledge graph.

## Когда не стоит
- если у тебя обычные таблицы, CRUD и отчёты;
- если графовые traversals не являются core-задачей продукта.
