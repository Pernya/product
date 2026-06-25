---
title: "08.5 Motivation model, SWOT, дерево целей и KPI"
kind: practice
module: "Представления и домены"
domain: enterprise-architecture
learning_stage: applied
pm_value: high
source_origin: "HSE / Совершенствование архитектуры предприятия"
source_docs:
  - "2026-04-18__Совершенствование архитектуры предприятия__лекция__IT-ландшафт, инфраструктура и он-прем vs облако.txt"
  - "2026-04-25__Совершенствование архитектуры предприятия__семинар__SWOT-анализ и построение моделей в ArchiMate.txt"
  - "2026-05-16__Совершенствование архитектуры предприятия__семинар__Применение ArchiMate и KPI в мотивационных моделях.txt"
  - "2026-06-15__Совершенствование архитектуры предприятия__семинар__Защита ДЗ.txt"
depends_on:
  - "08.2 Motivation layer - stakeholders, drivers, goals, requirements и KPI"
related:
  - "08.4 ArchiMate relationship playbook - элементы, связи и ошибки"
  - "15 Защита ДЗ - типовые вопросы и критерии качества"
tags:
  - technical-product-management
  - enterprise-architecture
  - motivation
  - swot
  - kpi
  - archimate
  - review
study_read: false
study_practiced: false
review_group: "ArchiMate"
review_interval_days: 0
completion_state_auto: not-started
---

# 08.5 Motivation model, SWOT, дерево целей и KPI

> [!summary]
> Мотивационная модель объясняет, зачем меняется архитектура. В курсе она связывает SWOT/проблемы, stakeholder concerns, drivers, goals, KPI, principles, requirements и constraints.

## Что должна ответить motivation model

- Кто заинтересован в изменении?
- Какие внешние или внутренние силы давят на организацию?
- Какие проблемы или возможности видны в current state?
- Какие цели нужно достигнуть?
- Как понять, что цель достигнута?
- Какие принципы нельзя нарушать?
- Какие требования и ограничения сужают выбор решений?

## Цепочка модели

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

rectangle "Stakeholder:\nCEO / CIO / Customer /\nOperations" as Stakeholder
rectangle "Driver:\ncompetition,\nservice quality,\ncost pressure" as Driver
rectangle "Assessment:\nslow delivery,\nmanual process,\ndata fragmentation" as Assessment
rectangle "Goal:\nimprove delivery\nspeed and quality" as Goal
rectangle "Outcome / KPI:\ndelivery < 90 min,\nNPS +X,\nprocess maturity 4.1/5" as KPI
rectangle "Principle:\ncustomer quality,\nscalability,\ndata security" as Principle
rectangle "Requirement:\napp faster than competitors,\nmodern UI/UX,\nroute optimization" as Req
rectangle "Constraint:\nbudget,\n152-FZ,\ntransport regulation" as Constraint

Stakeholder --> Driver
Driver --> Assessment
Assessment --> Goal
Goal --> KPI
Principle --> Goal : influence
Principle --> Req : influence
Constraint --> Req : specialization
Req --> Goal : realization
@enduml
```

## SWOT как вход в Motivation

SWOT не является финальной архитектурной моделью. Это удобный вход для формулировки drivers и assessments.

| SWOT | Как переводить в ArchiMate Motivation |
| --- | --- |
| Strength | Может стать resource, capability или позитивным assessment. |
| Weakness | Чаще становится assessment current state. |
| Opportunity | Часто становится driver или goal. |
| Threat | Часто становится driver, assessment или constraint. |

Пример:
- `Слабость: ручная обработка заявок` -> Assessment: низкая автоматизация обработки заявок.
- `Угроза: конкуренты доставляют быстрее` -> Driver: давление по скорости доставки.
- `Возможность: рост mobile demand` -> Driver или Goal: развитие мобильного канала.

## KPI в мотивационной модели

KPI нельзя вешать как случайную метрику. Он должен отвечать на вопрос "как измерить goal или outcome".

Хорошие KPI:
- время доставки;
- доля автоматизированных заявок;
- NPS или CSI;
- MAU мобильного приложения;
- доля ошибок маршрутизации;
- maturity level процесса;
- доля заявок с корректным статусом.

Плохие KPI:
- "внедрить CRM" - это deliverable или requirement, не KPI;
- "сделать красиво" - не измеряется;
- "использовать облако" - это возможное решение, не результат.

## Пример для доставки

| Элемент | Пример |
| --- | --- |
| Stakeholder | Клиент, операционный директор, CIO, курьерская служба. |
| Driver | Рост ожиданий по скорости доставки, конкуренция, рост числа заказов. |
| Assessment | Ручная маршрутизация, задержки статусов, разрозненные данные. |
| Goal | Сократить время доставки и повысить управляемость процесса. |
| Outcome/KPI | Доставка менее 90 минут в городе, точность статуса 95%, maturity 4.1/5. |
| Principle | Не ухудшать качество клиентского обслуживания. |
| Requirement | Мобильное приложение должно работать быстрее конкурентов на 20%. |
| Constraint | Бюджет, 152-ФЗ, требования транспортного регулирования. |

## Почему сроки не всегда рисуют на схеме

В семинаре преподаватель отдельно пояснял: сроки могут быть в описании модели, но если их добавить прямо в motivation view, схема быстро перегружается. Motivation view должна на одной странице показать направление, причины, ограничения и цели.

Если срок критичен, лучше:
- вынести его в описание requirement/outcome;
- показать в roadmap;
- связать с work package;
- не перегружать motivation diagram календарными деталями.

## Проверка перед защитой

- Есть stakeholders, а не только цели.
- Drivers объясняют, почему изменение нужно.
- Assessment описывает current problem.
- Goals сформулированы как желаемое состояние.
- KPI измеряют результат, а не активность.
- Principles влияют на goals/requirements.
- Constraints сужают допустимые решения.
- Requirements связаны с целями, а не висят отдельно.

## Связанные заметки

- [[08.2 Motivation layer - stakeholders, drivers, goals, requirements и KPI]]
- [[08.4 ArchiMate relationship playbook - элементы, связи и ошибки]]
- [[08.6 Capability map и дорожная карта развития по кейсу доставки]]
- [[15 Защита ДЗ - типовые вопросы и критерии качества]]

