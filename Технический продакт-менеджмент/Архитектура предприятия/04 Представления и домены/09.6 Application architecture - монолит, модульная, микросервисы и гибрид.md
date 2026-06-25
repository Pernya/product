---
title: "09.6 Application architecture - монолит, модульная, микросервисы и гибрид"
kind: domain
module: "Представления и домены"
domain: application
learning_stage: applied
pm_value: high
source_origin: "HSE / Совершенствование архитектуры предприятия"
source_pages: "37-44, 90, 94-95"
source_docs:
  - "_КрамаренкоАА_Совершенствование_архитектуры_предприятия_v1_04_20260522.pdf"
  - "2026-04-04__Совершенствование архитектуры предприятия__лекция__TOGAF ADM и связь с ArchiMate.txt"
  - "2026-04-18__Совершенствование архитектуры предприятия__лекция__IT-ландшафт, инфраструктура и он-прем vs облако.txt"
depends_on:
  - "09 Домен приложений"
  - "09.1 Solution architecture, clean architecture и bounded contexts"
  - "09.4 IT landscape - front, middle, back и technology layer"
related:
  - "09.2 Integration patterns - API Gateway, брокеры, event-driven и enterprise integrations"
  - "09.5 Инфраструктурная архитектура - on-prem, cloud, доступы и technology services"
tags:
  - technical-product-management
  - enterprise-architecture
  - application-architecture
  - monolith
  - microservices
  - review
study_read: false
study_practiced: false
review_group: "Представления и домены"
review_interval_days: 0
completion_state_auto: not-started
---

# 09.6 Application architecture - монолит, модульная, микросервисы и гибрид

> [!summary]
> На лекции отдельно подчёркивалось, что application architecture нельзя сводить к слову "микросервисы". Для курса нужно различать монолитную, модульную, микросервисную и гибридную архитектуру, а также понимать, как клиент-серверная модель, API, интеграции и infrastructure constraints влияют на выбор.

## Почему это отдельная тема

В application domain есть два разных вопроса:

- какие системы и сервисы есть в IT landscape;
- как конкретная система или группа сервисов устроена внутри.

Первый вопрос закрывают [[09 Домен приложений]], [[09.4 IT landscape - front, middle, back и technology layer]] и integration map. Второй вопрос - это application architecture style: монолит, модульная архитектура, микросервисы или гибрид.

На экзамене и защите слабый ответ выглядит так: "сделаем микросервисы, потому что современно". Сильный ответ объясняет, какие bounded contexts есть, как они меняются, какие данные и интеграции между ними идут, какая нагрузка ожидается и какую цену эксплуатации команда готова платить.

## Карта выбора

```plantuml
@startuml
top to bottom direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 16
skinparam linetype ortho
skinparam rectangle {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

rectangle "Business change:\nnew capability,\nnew channel,\nnew load" as Change
rectangle "Domain analysis:\nbounded contexts,\nownership,\ndata boundaries" as Domain
rectangle "Monolith:\none deployable,\nshared runtime" as Mono
rectangle "Modular architecture:\nclear modules,\none or few deployables" as Modular
rectangle "Microservices:\nindependent services,\nindependent lifecycle" as Micro
rectangle "Hybrid:\ncore modules +\nselected services" as Hybrid
rectangle "Infrastructure:\ncontainers,\nobservability,\nCI/CD, network" as Infra
rectangle "Governance:\nstandards,\ncontracts,\ntech debt" as Gov

Change --> Domain
Domain --> Mono
Domain --> Modular
Domain --> Micro
Domain --> Hybrid
Infra --> Micro
Infra --> Hybrid
Gov --> Modular
Gov --> Micro
Gov --> Hybrid
@enduml
```

## Четыре стиля

| Стиль | Суть | Когда уместен | Основной риск |
| --- | --- | --- | --- |
| Монолит | Одна система и один deployable, внутри которого живёт большая часть логики. | Небольшой продукт, ранняя стадия, мало команд, важна скорость запуска. | Быстро становится трудным для изменения, если границы доменов не выделены. |
| Модульная архитектура | Логика разделена на модули с явными границами, но deployment может оставаться единым. | Нужно навести порядок без немедленного перехода к распределённой системе. | Модули легко становятся "папками", если нет enforcement границ. |
| Микросервисы | Несколько автономных сервисов с отдельным lifecycle, API/contracts и независимым deployment. | Есть разные команды, разные темпы изменений, разные нагрузки, зрелая эксплуатация. | Сложность распределённой системы: сеть, consistency, observability, CI/CD, contracts. |
| Гибрид | Часть домена остаётся модульной, часть выносится в сервисы. | Реалистичный путь для enterprise: не всё надо дробить одновременно. | Нужна явная карта, иначе получается хаотичный полумонолит. |

## Клиент-серверная архитектура

Клиент-серверная архитектура - это не замена монолиту или микросервисам. Это распределение вычислений между клиентом и серверной частью.

В лекции подчёркивалось:

- мобильное или web-приложение обычно является клиентом;
- тяжёлые вычисления, хранение и бизнес-операции живут на серверной стороне;
- на клиенте могут оставаться UI, локальный cache и небольшая часть логики;
- распределение вычислений влияет на latency, безопасность, offline behavior и требования к infrastructure.

Поэтому в ArchiMate клиентское приложение и backend-сервисы можно показать как разные `Application Component`, а runtime и размещение - через technology layer.

## Как выбирать стиль

### Вопросы по бизнесу

- Сколько capability меняются независимо?
- Какие части продукта требуют разной скорости релизов?
- Сколько команд будет владеть изменениями?
- Есть ли regulatory/security boundaries?
- Какой downtime допустим?

### Вопросы по данным

- Где source of truth для ключевых сущностей?
- Можно ли разделить данные по bounded contexts?
- Нужна ли строгая consistency или допустима eventual consistency?
- Есть ли shared database anti-pattern?

### Вопросы по эксплуатации

- Есть ли CI/CD для множества сервисов?
- Есть ли logs, traces, metrics, alerting?
- Есть ли API gateway, service discovery, retries, idempotency?
- Кто будет поддерживать distributed failure modes?

## Микросервисы как архитектурный долг

Микросервисы могут быть не решением, а источником долга, если:

- у команды нет зрелой эксплуатации;
- доменные границы не выделены;
- все сервисы ходят в одну общую базу;
- release всё равно общий;
- tracing и monitoring отсутствуют;
- API contracts не управляются;
- нет ownership по сервисам.

Тогда фактически получается распределённый монолит: много deployment units, но единый coupling и высокая цена изменения.

## Гибридный путь

Реалистичный enterprise-переход:

1. Зафиксировать current application landscape.
2. Выделить bounded contexts.
3. Навести модульные границы внутри core-системы.
4. Вынести только те контуры, где есть независимый lifecycle или нагрузка.
5. Описать data contracts и integration flows.
6. Усилить infrastructure services: CI/CD, monitoring, logging, SSO, backup.
7. Зафиксировать временные exceptions и tech debt.

## Как моделировать в ArchiMate

| Что описываем | ArchiMate элемент |
| --- | --- |
| CRM, WMS, mobile app, routing service | `Application Component` |
| API или внешне предоставляемая функция приложения | `Application Service` |
| Внутренняя логика компонента | `Application Function` |
| Передача заказа, статуса, события | `Flow`, обязательно подписанный |
| Клиентские данные, заказ, статус доставки | `Data Object` |
| Сервер, runtime, Kubernetes cluster | `Node` / `System Software` |
| SSO, monitoring, backup, hosting | `Technology Service` |

## Пример для доставки

| Capability | Стиль | Почему |
| --- | --- | --- |
| Приём заявки | Модуль или отдельный frontend/backend service | Высокая связь с клиентским каналом и CRM. |
| Маршрутизация | Отдельный сервис | Меняется независимо, может иметь отдельные алгоритмы и нагрузку. |
| Управление курьерами | Отдельный service или модуль middle-layer | Требует интеграции с mobile courier app и status events. |
| DWH/BI | Отдельный аналитический контур | Не должен быть частью transactional монолита. |
| MDM | Отдельный master-data contour | Нужен для source of truth по клиентам, адресам, товарам или подразделениям. |

## Проверка перед защитой

- Можешь объяснить, почему выбран именно этот стиль.
- Видно, какие bounded contexts есть.
- Нет общей базы как скрытого coupling между "микросервисами".
- Потоки между компонентами подписаны.
- Есть связь с data ownership.
- Есть infrastructure prerequisites: CI/CD, containers, monitoring, logging, SSO.
- Есть migration path: что остаётся монолитом, что выделяется, что является временным долгом.

## Связанные заметки

- [[09 Домен приложений]]
- [[09.1 Solution architecture, clean architecture и bounded contexts]]
- [[09.2 Integration patterns - API Gateway, брокеры, event-driven и enterprise integrations]]
- [[09.4 IT landscape - front, middle, back и technology layer]]
- [[09.5 Инфраструктурная архитектура - on-prem, cloud, доступы и technology services]]
- [[15 Защита ДЗ - типовые вопросы и критерии качества]]
