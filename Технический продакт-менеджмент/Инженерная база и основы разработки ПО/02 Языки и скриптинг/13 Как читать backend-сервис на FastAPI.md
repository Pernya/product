---
title: 13 Как читать backend-сервис на FastAPI
kind: concept
module: Языки и скриптинг
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- mstu app/api
- mstu overview.rst
- mstu FUNCTION_REFERENCE.md
depends_on:
- 10 Python - синтаксис, функции, классы, тесты
- 11 Python-библиотеки и runtime-стек
related:
- 35 Карта сервисов, портов и зависимостей в mstu
- 64 Code Reading Deck - API, business logic, workers, scripts
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- python
- fastapi
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Языки и скриптинг
review_interval_days: 0
completion_state_auto: not-started
---

# 13 Как читать backend-сервис на FastAPI

> [!summary]
> Техпродакту не нужно читать backend как senior engineer, но нужно быстро понимать: где вход в систему, где API, где бизнес-логика, где зависимости, где фоновая обработка и где критичные для продукта функции.

## Каркас `mstu`
Из `overview.rst` и структуры проекта видно:
- `app/main.py` — точка входа приложения;
- `app/api` — HTTP-роуты;
- `app/business_logic` — полезная доменная логика;
- `app/models.py` — ORM-модели и схема данных;
- `app/workers` и `app/consumers` — фоновые процессы;
- `deps` — общие зависимости: auth, Redis, Kafka.

## Как читать проект сверху вниз
### 1. Найди entrypoint
В FastAPI это обычно `app/main.py`.

Что ты там ищешь:
- создание объекта `FastAPI`;
- подключение роутеров;
- middleware;
- startup/shutdown;
- health endpoints.

### 2. Посмотри API-поверхность
В `app/api` у тебя есть:
- `routes_auth.py`
- `routes_products.py`
- `routes_orders.py`
- `routes_users.py`
- `routes_cart.py`
- `routes_notification.py`
- `analytics_routes.py`
- `couriers_routes.py`
- `receipts.py`

Это уже говорит, какие продуктовые capabilities вообще существуют.

### 3. Пойми доменные зоны
По названиям роутов видно основные bounded contexts:
- auth;
- catalog/products;
- cart;
- orders/payments;
- users/profile/addresses;
- favorites;
- notifications;
- analytics;
- couriers;
- receipts/OCR.

### 4. Проверь, что вынесено в business_logic
Если роут тонкий, а логика вынесена в сервисные классы и отдельные модули, проект зрелее и проще для изменений.

## Что показывает `FUNCTION_REFERENCE.md`
Это удобная карта функций и зависимостей.

### Примеры важных endpoint-функций
- `register`, `login`, `logout`, `refresh_token_endpoint`
- `search_products`, `get_product_details`, `track_product_view`
- `checkout`, `create_payment`, `get_payment_status`
- `get_profile`, `update_profile`
- `upload_receipt`, `validate_receipt`

### Что видно из зависимостей
- многие роуты получают `db` через `app.db.get_db`;
- protected endpoints используют `deps.auth_dep.get_current_user`;
- cart/courier/receipt логика часто тянет Redis;
- order/checkout тянут бизнес-логику и модели.

## Как читать функцию endpoint
Смотри по порядку:
1. какие параметры принимает;
2. нужен ли `current_user`;
3. нужен ли `db` или `redis`;
4. какие модели читает/пишет;
5. делает ли побочный эффект: событие, письмо, пуш, Kafka.

## Типовой path reading
### Кейс: checkout
По `routes_orders.py` видно:
- используется `CartCalculator`;
- используется `CheckoutTransaction`;
- используется `CheckoutValidator`.

Вывод:
- checkout — не просто один SQL insert;
- там есть валидация, расчёт корзины и транзакционный контур.

### Кейс: product analytics
`analytics_routes.py` содержит:
- `get_top_viewed_products`
- `get_popular_searches`

Это значит, что в коде уже есть подготовленный аналитический слой, а не только сырые события.

### Кейс: receipts
`receipts.py` содержит:
- загрузку чека;
- проверку статуса;
- валидацию;
- использование Redis и БД.

Это признак multi-step async workflow.

## Как быстро находить ценность для продукта
- `routes_products.py` = discoverability и catalog UX;
- `routes_orders.py` = conversion и payment flow;
- `routes_cart.py` = cart UX и abandonment risks;
- `routes_notification.py` = retention/engagement;
- `analytics_routes.py` = reporting and insight layer.

## Что повторять
- entrypoint
- router
- dependency injection
- DB dependency
- current_user
- business_logic layer
- workers/consumers
