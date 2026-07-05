---
title: 09.1 Solution architecture, clean architecture и bounded contexts
kind: domain
module: Представления и домены
domain: application
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- Домашнее задание №4 от 2026.03.21 - Чистая архитектура
- ДЗ__АВИТО__Хайретдинов.ipynb
source_origin: Central University
source_unit: HW04
depends_on:
- 09 Домен приложений
- 05.4 Phase C - Information Systems Architectures
related:
- Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/Основы разработки/05 Чистая архитектура, слои, use cases и границы системы
- 09.2 Integration patterns - API Gateway, брокеры, event-driven и enterprise integrations
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- enterprise-architecture
- solution-architecture
- clean-architecture
- bounded-contexts
- application
- review
- review/application
- review/concepts
study_read: false
study_practiced: false
review_group: Представления и домены
review_interval_days: 0
completion_state_auto: not-started
---

# 09.1 Solution architecture, clean architecture и bounded contexts

> [!summary]
> Enterprise architecture описывает ландшафт организации, а solution architecture опускается на уровень конкретного решения, сервиса и его границ. Именно здесь встречаются bounded contexts, use cases, API-контракты и internal layering. Для техпродакта это мост между roadmap инициативы и реальной схемой реализации.

## Зачем нужна отдельная note
`09 Домен приложений` описывает application layer на уровне систем и интеграций. Но при переходе к реальной реализации нужен ещё один уровень приближения:
- как разрезать решение на bounded contexts;
- где границы модулей внутри сервиса;
- как организовать use cases и adapters;
- как не спутать enterprise view с code-level design.

## Enterprise architecture vs solution architecture
### Enterprise architecture
Отвечает на вопросы:
- какие capability нужны компании;
- какие системы и домены есть;
- как строится target state;
- как идут изменения по roadmap.

### Solution architecture
Отвечает на вопросы:
- как конкретная инициатива будет реализована;
- какие сервисы, модули и хранилища понадобятся;
- где boundaries;
- какие integration contracts нужны;
- какие NFR критичны именно здесь.

Enterprise architecture задаёт рамку, solution architecture делает решение исполнимым.

## Где здесь clean architecture
Clean architecture живёт не на уровне всего предприятия, а внутри решения или сервиса. Она помогает:
- держать бизнес-правила отдельно от инфраструктуры;
- снижать coupling между use cases и delivery layer;
- облегчать тестирование и смену технических деталей.

Для EA это важно не как “паттерн кода”, а как индикатор качества внутренних границ.

## Bounded contexts
Bounded context — это граница, внутри которой термины и правила интерпретируются единообразно.

Пример для сервиса объявлений:
- `Identity`;
- `Catalog`;
- `Listing lifecycle`;
- `Payments`;
- `Notifications`;
- `Analytics`.

Ошибка многих команд: сделать один гигантский “сервис объявлений”, который знает про всё сразу.

Правильный подход:
- сначала найти устойчивые контексты;
- затем определить, какие из них должны стать отдельными модулями или сервисами;
- только потом обсуждать инфраструктуру.

## Как читать `HW04` в архитектурной рамке
Домашнее задание по clean architecture показывает хороший учебный переход:
- от enterprise-level discussion к solution-level decomposition;
- от capability “сервис объявлений” к сущностям, use cases и adapters;
- от abstract “нужна система” к исполнимой структуре папок и зависимостей.

Архитектурная ценность задания не в самом SQLite, а в демонстрации слоёв:
- entities;
- services;
- use cases;
- repositories;
- controllers.

Это не весь enterprise architecture, но это важный кусок solution design.

## Что должен видеть техпродакт
### 1. Сервисная граница
Где заканчивается контекст сервиса?

### 2. Core rules
Какие правила считаются доменными и должны пережить смену delivery stack?

### 3. External dependencies
Что можно заменить без переписывания core logic?

### 4. Invariants
Какие инварианты нельзя нарушать независимо от UI, API и БД?

### 5. Evolution path
Может ли модульный монолит эволюционировать в сервисный ландшафт без болезненного переписывания?

## Артефакты solution architecture
- context diagram;
- use case map;
- bounded context map;
- dependency diagram слоёв;
- integration contracts;
- NFR sheet;
- deployment/runtime constraints.

## Типовые ошибки
- сразу спорить про микросервисы, не определив contexts;
- смешивать controller, use case и repository;
- считать, что папки в проекте автоматически означают хорошую архитектуру;
- делать shared database между логически разными контекстами;
- не связывать solution design с roadmap и requirements.

## Связанные заметки
- [[09 Домен приложений]]
- [[05.4 Phase C - Information Systems Architectures]]
- [[Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/Основы разработки/05 Чистая архитектура, слои, use cases и границы системы]]
- [[09.6 Application architecture - монолит, модульная, микросервисы и гибрид]]
- [[09.2 Integration patterns - API Gateway, брокеры, event-driven и enterprise integrations]]
