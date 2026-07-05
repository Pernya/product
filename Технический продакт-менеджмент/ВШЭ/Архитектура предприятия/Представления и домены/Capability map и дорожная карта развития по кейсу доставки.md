---
title: "08.6 Capability map и дорожная карта развития по кейсу доставки"
kind: practice
module: "Представления и домены"
domain: enterprise-architecture
learning_stage: applied
pm_value: high
source_origin: "HSE / Совершенствование архитектуры предприятия"
source_docs:
  - "2026-05-23__Совершенствование архитектуры предприятия__семинар__Разработка Capability Map и дорожных карт развития.txt"
  - "2026-05-30__Совершенствование архитектуры предприятия__семинар__Продвинутое моделирование ArchiMate и оценка KPI.txt"
  - "_КрамаренкоАА_Совершенствование_архитектуры_предприятия_v1_04_20260522.pdf"
depends_on:
  - "08.3 Business capabilities, value streams и capability map"
  - "07.1 Gap analysis, plateau и migration roadmap в ArchiMate"
related:
  - "14 Практикум ОО Доставка - от целей до инфраструктуры"
tags:
  - technical-product-management
  - enterprise-architecture
  - capability-map
  - roadmap
  - delivery-case
  - review
study_read: false
study_practiced: false
review_group: "ArchiMate"
review_interval_days: 0
completion_state_auto: not-started
---

# 08.6 Capability map и дорожная карта развития по кейсу доставки

> [!summary]
> Capability map показывает, какие способности организации нужны для целевой архитектуры. В курсе она особенно важна для кейса доставки: нужно показать не только приложения, но и бизнес-возможности, которые эти приложения поддерживают.

## Capability map не равна оргструктуре

Capability отвечает на вопрос "что организация должна уметь стабильно делать".

Она не равна:
- подразделению;
- приложению;
- процессу;
- роли;
- одному проекту.

Пример: `Управление маршрутизацией доставки` может выполняться разными людьми, системами и процессами, но capability остаётся бизнесовой способностью.

## Capability map для доставки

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

package "Customer-facing capabilities" {
  rectangle "Приём заявки\nна доставку" as C1
  rectangle "Статус и\nкоммуникации" as C2
  rectangle "Управление\nклиентским опытом" as C3
}

package "Operational capabilities" {
  rectangle "Маршрутизация\nи диспетчеризация" as O1
  rectangle "Управление\nкурьерами" as O2
  rectangle "Складская\nоперация" as O3
  rectangle "Управление\nинцидентами" as O4
}

package "Data and platform capabilities" {
  rectangle "Единый профиль\nклиента" as D1
  rectangle "MDM / справочники" as D2
  rectangle "DWH / BI\nаналитика" as D3
  rectangle "SSO / security /\nbackup" as D4
}

C1 --> O1
O1 --> O2
O1 --> O3
O2 --> C2
O4 --> C2
D1 --> C1
D2 --> O1
D3 --> C3
D4 --> C1
@enduml
```

## Как проставлять состояние capability

| Состояние | Смысл | Пример |
| --- | --- | --- |
| Missing | Способность отсутствует. | Нет централизованного статуса доставки. |
| Manual | Способность есть, но держится на ручном труде. | Оператор вручную уточняет статус у склада. |
| Supported | Есть система поддержки, но не сквозная. | CRM принимает заявку, но маршрут строится отдельно. |
| Integrated | Capability поддержана несколькими связанными системами. | CRM, WMS, routing и courier app обмениваются событиями. |
| Managed | Есть KPI, owners, monitoring и governance. | Время доставки, SLA статусов, инциденты и data quality контролируются. |

## Capability -> roadmap

Capability map сама по себе не roadmap. Roadmap появляется, когда current capability maturity сравнивается с target maturity.

| Capability | Current | Target | Gap | Work package |
| --- | --- | --- | --- | --- |
| Приём заявки | Supported | Integrated | Нет сквозной проверки availability. | Интеграция CRM с WMS/routing. |
| Маршрутизация | Manual/Supported | Managed | Ручная диспетчеризация и слабая оптимизация. | Routing service + courier app flow. |
| Статус доставки | Manual | Integrated | Клиент не видит точный статус. | Status service + event flow. |
| Единый профиль клиента | Fragmented | Managed | Дубли клиентов и разные справочники. | MDM/golden record. |
| Аналитика доставки | Basic reports | Managed | Нет end-to-end BI по delivery funnel. | DWH marts + KPI layer. |

## Как связать capability с ArchiMate

- Capability реализуется через business processes, application services и technology services.
- Value stream показывает, где capability создают ценность.
- Goal объясняет, зачем capability нужна.
- Work package закрывает gap в maturity capability.

Минимальная цепочка:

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

rectangle "Goal:\nсократить время\nдоставки" as Goal
rectangle "Capability:\nмаршрутизация\nи диспетчеризация" as Cap
rectangle "Business Process:\nобработать заказ\nна доставку" as Process
rectangle "Application Service:\nroute optimization" as Service
rectangle "Application Component:\nrouting service" as App
rectangle "Work Package:\nвнедрить routing\nи courier flow" as WP

Cap --> Goal : contributes
Process --> Cap : realizes
Service --> Process : serves
App --> Service : realizes
WP --> Cap : improves
@enduml
```

## Ошибки в capability map

- Рисовать приложения вместо capabilities.
- Рисовать оргструктуру вместо способностей.
- Не показывать current/target maturity.
- Не связывать capability с goals и roadmap.
- Делать capability слишком мелкой, как task.
- Делать capability слишком общей, как стратегия.

## Для защиты

По каждой важной capability будь готов ответить:
- почему она нужна;
- какая она сейчас;
- какой target;
- какие системы её поддерживают;
- какой gap закрывается;
- какой work package в roadmap за неё отвечает.

## Связанные заметки

- [[08.3 Business capabilities, value streams и capability map]]
- [[07.1 Gap analysis, plateau и migration roadmap в ArchiMate]]
- [[14 Практикум ОО Доставка - от целей до инфраструктуры]]
- [[15 Защита ДЗ - типовые вопросы и критерии качества]]

