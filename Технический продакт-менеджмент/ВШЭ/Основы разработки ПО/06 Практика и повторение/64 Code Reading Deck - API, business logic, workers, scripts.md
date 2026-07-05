---
title: 64 Code Reading Deck - API, business logic, workers, scripts
kind: practice
module: Практика и повторение
domain: software-engineering
learning_stage: review
pm_value: high
source_pages: ''
source_docs:
- FUNCTION_REFERENCE.md
- FILE_REFERENCE.md
- overview.rst
depends_on:
- 13 Как читать backend-сервис на FastAPI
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

# 64 Code Reading Deck - API, business logic, workers, scripts

> [!summary]
> Эта заметка тренирует не программирование, а чтение кода. Формат: `файл/зона -> что там искать -> зачем это важно продукту`.

## Схема runtime-flow чтения кода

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

rectangle "API routes /\nentry points" as API
rectangle "Business logic /\nuse cases" as Logic
rectangle "DB / events /\nexternal effects" as SideEffects
rectangle "Workers /\nasync processing" as Workers
rectangle "Scripts /\nops / deploy /\ndocs" as Scripts

API --> Logic
Logic --> SideEffects
SideEffects --> Workers
Scripts --> API
Scripts --> Workers
@enduml
```

## API layer
- `routes_auth.py` -> register/login/logout/refresh -> auth funnel и user lifecycle.
- `routes_products.py` -> search/get product/view/reviews -> каталог и discovery.
- `routes_orders.py` -> checkout/order/payment -> conversion и checkout risk.
- `routes_users.py` -> profile/addresses -> account management.
- `receipts.py` -> upload/status/validate -> async document workflow.

## Business logic
- `cart.py` -> расчёт корзины и доставки.
- `checkout_transaction.py` -> транзакционный контур заказа.
- `checkout_validator.py` -> правила допустимости checkout.
- `promotion_service.py` -> скидки и промо-механики.
- `user_service.py` -> логика профиля и адресов.

## Workers / consumers
- `analytics_consumer.py` -> асинхронная аналитика и агрегаты.
- `notification_consumer.py` -> пользовательские уведомления.
- `email_consumer.py` -> email side-effects.
- `receipt_etl.py` -> OCR / ETL обработка чеков.

## Scripts
- `smoke.sh` -> быстрый post-deploy smoke.
- `loadtest.sh` -> нагрузочное тестирование.
- `migration_guard.py` -> безопасный запуск миграций.
- `maintenance_cleanup.py` -> регулярный operational cleanup.
- `generate_docs.py` / `publish_to_docmost.py` -> docs-as-code контур.

## Как тренироваться
- открой файл и за 30 секунд ответь: это API, domain logic, worker или ops script?
- сформулируй, какая продуктовая capability завязана на этом файле;
- отметь, есть ли здесь рискованный side effect: запись в БД, отправка события, auth, payment, cleanup.
