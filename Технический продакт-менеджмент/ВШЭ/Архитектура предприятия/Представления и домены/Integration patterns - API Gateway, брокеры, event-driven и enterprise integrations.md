---
title: 09.2 Integration patterns - API Gateway, брокеры, event-driven и enterprise integrations
kind: domain
module: Представления и домены
domain: application
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- Домашнее задание №5 от 2026.03.28 - СУБД
- Домашнее задание №7 11.04.2026 - DevOps
- 'roadmap: Enterprise Architecture и безопасность'
source_origin: Central University
source_unit: HW05 / HW07 / target-architecture
depends_on:
- 09 Домен приложений
- 05.5 Phase D - Technology Architecture
related:
- 10.2.1 Стратегия хранения - OLTP, cache, object storage, graph, document
- Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/Основы разработки/04 Архитектура API и интеграций - REST, GraphQL, gRPC
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- enterprise-architecture
- integrations
- event-driven
- api-gateway
- message-broker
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

# 09.2 Integration patterns - API Gateway, брокеры, event-driven и enterprise integrations

> [!summary]
> Application domain становится по-настоящему архитектурным только тогда, когда мы понимаем, как системы связаны. Для техпродакта integration pattern - это не техническая деталь, а форма зависимости между командами, latency, reliability, coupling и скорость изменения продукта.

## Какие вопросы решает integration design
- кто кого вызывает;
- какие вызовы синхронные, а какие асинхронные;
- где нужна единая точка входа;
- где нужен broker или queue;
- какие интеграции допустимы для B2B и enterprise-клиентов;
- как будет выглядеть деградация системы при сбое.

## Синхронные паттерны
### REST / HTTP APIs
Подходят, когда:
- нужен request-response;
- контракт должен быть понятен партнёрам;
- latency предсказуем и допустим;
- бизнес-операция ожидает немедленного результата.

Риски:
- tight coupling по availability;
- cascade failures;
- retry storms;
- сложная композиция многих сервисов в одном пользовательском сценарии.

### gRPC
Подходит для internal service-to-service:
- ниже overhead;
- строгий контракт;
- хорошо для внутренних платформенных сервисов.

Риски:
- хуже читаемость и дебаг для внешних интеграций;
- не лучший выбор как универсальный partner-facing API.

### GraphQL / BFF
Подходит, когда:
- фронту нужен агрегированный read model;
- есть много мелких данных из разных сервисов;
- хочется оптимизировать клиентские запросы.

Риск:
- backend complexity уезжает в gateway/BFF слой.

## API Gateway
API Gateway нужен не потому, что “так модно”, а потому что он решает несколько задач централизованно:
- аутентификация;
- rate limiting;
- routing;
- aggregation;
- versioning;
- audit;
- observability.

### Когда gateway полезен
- несколько клиентских приложений;
- единая внешняя API-точка;
- B2B/partner integrations;
- rollout policy и traffic management.

### Когда он становится bottleneck
- если туда пихают бизнес-логику;
- если он знает слишком много о каждом downstream-сервисе;
- если превращается в монолит интеграций.

## Асинхронные паттерны
### Queue
Подходит для job-oriented flow:
- email;
- генерация отчётов;
- обработка медиа;
- ретраи;
- background tasks.

Типичный инструмент: RabbitMQ.

### Event log / streaming
Подходит, когда:
- событие должно читать несколько систем;
- нужен аналитический и операционный downstream;
- важна история событий;
- сервисы должны быть слабо связаны по времени выполнения.

Типичный инструмент: Kafka.

### PM-смысл event-driven подхода
Событие уменьшает coupling по времени и availability, но увеличивает сложность:
- schema governance;
- idempotency;
- ordering;
- duplicate handling;
- eventual consistency;
- replay и reprocessing.

## Enterprise integration patterns
### API-based integration
Хорошо для:
- партнёрских вызовов;
- customer-facing APIs;
- управляемых сценариев с понятным contract.

### File / batch exchange
Даже в 2026 это живо:
- enterprise-клиенты;
- отчётность;
- legacy-системы;
- регламентированные nightly imports/exports.

### Message broker integration
Нужен, когда:
- масштаб;
- decoupling;
- event fan-out;
- long-running workflows.

### ESB и integration hub
В enterprise-контексте всё ещё встречаются интеграционные шины и централизованные integration layer-решения. Их надо понимать не как “старый мир”, а как реальность крупных организаций.

## Service mesh
Service mesh - это уже не бизнес-интеграция, а инфраструктурный слой управления east-west traffic:
- mTLS;
- retries;
- observability;
- traffic shaping;
- policy.

Техпродакту полезно понимать, что mesh:
- не заменяет domain design;
- не решает плохие boundaries;
- помогает операционализировать взаимодействия между сервисами.

## Как выбирать паттерн
### Синхронно
Если:
- ответ нужен сразу;
- пользователь ждёт;
- операция короткая;
- консистентность нужна немедленно.

### Асинхронно
Если:
- можно отделить приём команды от фактической обработки;
- downstream может отработать позже;
- один и тот же факт нужен нескольким потребителям;
- важна устойчивость к временной недоступности.

### Гибридно
Во многих продуктах так и будет:
- командный API синхронный;
- внутренние последствия оформляются событиями.

## Типичные ошибки
- shared database вместо интеграционного контракта;
- event-driven без schema governance;
- отсутствие idempotency;
- попытка решать всё одним gateway;
- синхронный вызов длинной операции;
- отсутствие версии контракта;
- непонимание ownership интеграции.

## Связанные заметки
- [[09 Домен приложений]]
- [[09.3 Типы интеграции - прямая, потоковая и пакетная]]
- [[10.2.1 Стратегия хранения - OLTP, cache, object storage, graph, document]]
- [[Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/Основы разработки/04 Архитектура API и интеграций - REST, GraphQL, gRPC]]
- [[Технический продакт-менеджмент/ВШЭ/Основы разработки ПО/Эксплуатация и сервис-менеджмент/46 Аутентификация, авторизация, OAuth 2.0, OIDC, JWT, SAML, SSO]]
