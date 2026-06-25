---
title: "08.3 Business capabilities, value streams и capability map"
kind: framework
module: "Представления и домены"
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: "ArchiMate excerpt, HSE seminars 2026-05-16 and 2026-05-23"
depends_on:
  - "05.3 Phase B - Business Architecture"
  - "08.2 Motivation layer - stakeholders, drivers, goals, requirements и KPI"
tags:
  - technical-product-management
  - enterprise-architecture
  - capability-map
  - strategy
  - archimate
  - review
  - review/enterprise-architecture
  - review/concepts
study_read: false
study_practiced: false
review_group: "Представления и домены"
review_interval_days: 0
completion_state_auto: not-started
---

# 08.3 Business capabilities, value streams и capability map

> [!summary]
> Capability map показывает не "как сейчас ходит процесс", а какими способностями должна обладать организация. Это особенно важно для ДЗ: преподаватель отдельно выделял модель бизнес-возможностей как бизнесовый артефакт, связанный с мотивационной моделью и gap-analysis.

## Что такое capability

`Capability` - способность организации выполнять определённый тип работы или создавать определённую ценность.

Capability отвечает на вопрос:

> Что организация должна уметь стабильно делать?

Она не равна:
- подразделению;
- конкретному процессу;
- приложению;
- экрану;
- микросервису.

## Capability vs process vs system

| Понятие | Отвечает на вопрос | Пример |
| --- | --- | --- |
| Capability | Что организация умеет? | Управлять онлайн-заявками на доставку |
| Business Process | Как выполняется работа во времени? | Принять заявку -> обработать -> назначить курьера |
| Business Function | Какая область поведения сгруппирована по компетенции? | Логистика, клиентский сервис, управление данными |
| Application Component | Какая система реализует часть поведения? | CRM, WMS, мобильное приложение курьера |
| Technology Service | Какая инфраструктурная услуга обеспечивает работу? | SSO, backup, logging, hosting |

## Зачем capability map

Capability map полезна, когда нужно:
- отделить бизнесовую способность от текущей оргструктуры;
- понять, какие способности уже есть, а какие надо создать;
- связать цели с изменениями в процессах, системах и данных;
- построить roadmap не по "фичам", а по развитию возможностей;
- показать разрывы между baseline и target.

## Типовая структура capability map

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

rectangle "Customer management" as CUST {
  rectangle "Онлайн-заявки" as Online
  rectangle "Статус доставки" as Status
  rectangle "Поддержка клиента" as Support
}

rectangle "Logistics management" as LOG {
  rectangle "Маршрутизация" as Route
  rectangle "Управление курьерами" as Courier
  rectangle "Управление автопарком" as Fleet
}

rectangle "Data management" as DATA {
  rectangle "Клиентский профиль" as Profile
  rectangle "Качество данных" as Quality
  rectangle "Отчётность и KPI" as KPI
}

Online --> Route : triggers demand
Status --> Support : reduces manual contacts
Profile --> Online : customer context
KPI --> CUST : measures capability health
KPI --> LOG
@enduml
```

## Как строить capability map для ДЗ

1. Выпиши стратегические цели и drivers из мотивационной модели.
2. Определи 3-6 крупных capability-групп.
3. Внутри каждой группы выдели способности уровня 2.
4. Для каждой ключевой capability укажи состояние: есть, усиливается, создаётся, выводится.
5. Свяжи capability с процессами, приложениями, данными и roadmap.
6. Не перегружай карту операционными шагами. Для шагов нужен business process view.

## Пример связки с мотивацией

| Motivation | Capability | Что меняется |
| --- | --- | --- |
| Goal: сократить время обработки заявки | Управление онлайн-заявками | Ручной приём заменяется цифровым контуром |
| Goal: повысить прозрачность доставки | Управление статусом доставки | Клиент и поддержка видят актуальный статус |
| Goal: снизить потери данных | Управление клиентским профилем | Появляется owner, качество и единая запись |
| Constraint: персональные данные | Управление consent и доступом | Нужны правила обработки и ограничения доступа |

## Capability maturity

Capability полезно оценивать не только как "есть/нет", но и по зрелости:

| Уровень | Признак |
| --- | --- |
| 0. Missing | Способность отсутствует или выполняется ad hoc |
| 1. Manual | Работает вручную, зависит от людей и Excel |
| 2. Supported | Есть система, но процесс частично ручной |
| 3. Integrated | Есть сквозной процесс, данные и интеграции |
| 4. Managed | Есть KPI, owner, governance и регулярное улучшение |
| 5. Optimized | Capability измеряется, автоматизируется и адаптируется |

## Связь с value stream

`Value Stream` показывает, как создаётся ценность для клиента или организации.

Capability map показывает, какие способности нужны, чтобы этот value stream работал.

Для кейса доставки value stream может быть:

```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 16
skinparam linetype ortho
skinparam rectangle {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

rectangle "Заявка" as Request
rectangle "Приём" as Accept
rectangle "Обработка" as Process
rectangle "Маршрут" as Route
rectangle "Доставка" as Delivery
rectangle "Подтверждение" as Confirm

Request --> Accept
Accept --> Process
Process --> Route
Route --> Delivery
Delivery --> Confirm
@enduml
```

Каждый шаг value stream опирается на capability. Если capability слабая, value stream ломается.

## Частые ошибки

- Делать capability map как оргструктуру.
- Называть capability глаголом "обработать заявку" вместо существительного "управление заявками".
- Добавлять приложения внутрь capability map как capability.
- Не показывать, какие capability являются current, target или gap.
- Не связывать capability с мотивационной моделью и roadmap.

## Хорошие вопросы

- Какая capability является главным объектом изменения?
- Какая capability отсутствует в current state?
- Какая capability уже есть, но требует зрелости выше?
- Какие KPI показывают здоровье capability?
- Какие системы и данные нужны, чтобы capability реально работала?
- Какие work packages развивают capability в roadmap?

## Связанные заметки

- [[05.3 Phase B - Business Architecture]]
- [[08.2 Motivation layer - stakeholders, drivers, goals, requirements и KPI]]
- [[07.1 Gap analysis, plateau и migration roadmap в ArchiMate]]
- [[12 Практика ДЗ и экзамена - ArchiMate модели, отчёт и защита]]
