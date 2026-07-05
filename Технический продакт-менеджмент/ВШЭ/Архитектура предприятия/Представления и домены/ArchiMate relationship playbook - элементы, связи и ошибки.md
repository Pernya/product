---
title: "08.4 ArchiMate relationship playbook - элементы, связи и ошибки"
kind: practice
module: "Представления и домены"
domain: enterprise-architecture
learning_stage: applied
pm_value: high
source_origin: "HSE / Совершенствование архитектуры предприятия"
source_docs:
  - "2026-04-11__Совершенствование архитектуры предприятия__семинар__Практика по ArchiMate и типам отношений в моделях.txt"
  - "2026-05-16__Совершенствование архитектуры предприятия__семинар__Применение ArchiMate и KPI в мотивационных моделях.txt"
  - "2026-05-30__Совершенствование архитектуры предприятия__семинар__Продвинутое моделирование ArchiMate и оценка KPI.txt"
  - "ВЫДЕРЖКА ИЗ НОТАЦИИ ARCHIMATE (1) (1).pdf"
depends_on:
  - "08.1 ArchiMate - нотация, слои и отношения"
related:
  - "12 Практика ДЗ и экзамена - ArchiMate модели, отчёт и защита"
  - "15 Защита ДЗ - типовые вопросы и критерии качества"
tags:
  - technical-product-management
  - enterprise-architecture
  - archimate
  - relationships
  - modeling
  - review
study_read: false
study_practiced: false
review_group: "ArchiMate"
review_interval_days: 0
completion_state_auto: not-started
---

# 08.4 ArchiMate relationship playbook - элементы, связи и ошибки

> [!summary]
> Эта заметка переводит семинарную практику в рабочий алгоритм: как выбирать элемент ArchiMate, как выбирать связь и как не получить модель, которая выглядит красиво, но семантически неверна.

## Алгоритм выбора элемента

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

rectangle "Это причина,\nцель, ограничение\nили KPI?" as Motivation
rectangle "Motivation:\nStakeholder, Driver,\nAssessment, Goal,\nRequirement, Constraint,\nOutcome" as M
rectangle "Это способность\nорганизации?" as Capability
rectangle "Strategy:\nCapability,\nValue Stream,\nCourse of Action" as S
rectangle "Это человек,\nроль, процесс\nили бизнес-сервис?" as Business
rectangle "Business layer" as B
rectangle "Это приложение,\nсервис приложения\nили data object?" as Application
rectangle "Application layer" as A
rectangle "Это сервер,\nсеть, runtime,\nbackup, SSO?" as Technology
rectangle "Technology layer" as T
rectangle "Это состояние,\ngap или work package?" as Migration
rectangle "Implementation /\nMigration layer" as I

Motivation --> M : yes
Motivation --> Capability : no
Capability --> S : yes
Capability --> Business : no
Business --> B : yes
Business --> Application : no
Application --> A : yes
Application --> Technology : no
Technology --> T : yes
Technology --> Migration : no
Migration --> I : yes
@enduml
```

## Алгоритм выбора связи

| Вопрос | Обычно нужна связь | Пример |
| --- | --- | --- |
| Кто выполняет поведение? | `Assignment` | Business Role -> Business Process |
| Что является частью целого? | `Composition` | Process -> subprocess |
| Что является слабой группой? | `Aggregation` | Capability group -> capability |
| Что реализует более абстрактный элемент? | `Realization` | Application Component -> Application Service |
| Кто предоставляет сервис кому? | `Serving` | Application Service -> Business Process |
| Кто читает или меняет данные? | `Access` | Application Function -> Data Object |
| Что запускает следующий шаг? | `Triggering` | Receive order -> Process order |
| Что передаётся между элементами? | `Flow` | CRM -> WMS: order |
| Что влияет на цель или требование? | `Influence` | Principle -> Goal |
| Что уточняет более общий элемент? | `Specialization` | Constraint -> Requirement |

## Ошибки, которые преподаватель реально проверяет

### Клиент как Object

Клиент, курьер, оператор, сотрудник - это обычно `Business Actor` или `Business Role`.

`Business Object` или `Data Object` - это данные о клиенте, заявке, заказе или маршруте.

### Interface вместо Flow

Если приложение передаёт данные другому приложению, нужна связь `Flow` и подпись, что передаётся.

`Interface` показывает точку доступа, но не заменяет сам факт передачи.

### Application Component вместо Node

`Application Component` - это прикладная система: CRM, WMS, routing service.

`Node` - это вычислительный/инфраструктурный ресурс, на котором может работать приложение.

### Business Process вместо Business Function

`Business Process` - последовательность во времени.

`Business Function` - область поведения или компетенция.

Если есть "принять заявку -> обработать -> доставить", это process. Если есть "управление доставкой" как устойчивая зона ответственности, это function/capability-level.

### Goal как действие

Goal - желаемое состояние, а не задача. Плохо: "внедрить CRM". Лучше: "сократить время обработки заявки".

### Requirement без связи с Goal

Требование должно быть объяснено целью, принципом, ограничением или stakeholder concern. Иначе оно выглядит как случайная хотелка.

## Мини-таблица для кейса доставки

| Фраза в кейсе | Вероятный элемент | Почему |
| --- | --- | --- |
| Клиент оформляет доставку | Business Actor / Role | Это участник процесса. |
| Курьер получает маршрут | Business Role + Application Component | Курьер как роль, приложение курьера как компонент. |
| Заявка на доставку | Business Object или Data Object | Зависит от слоя: бизнес-объект или объект данных приложения. |
| CRM принимает заявку | Application Component + Application Function | Система и её поведение. |
| WMS резервирует товар | Application Component + Application Function | Система склада и функция резервирования. |
| Маршрут передаётся курьеру | Flow | Есть передаваемый объект: маршрут. |
| Требование времени доставки | Requirement / Outcome | Если это target constraint, то requirement; если измеряемый результат, то outcome. |
| Ограничение бюджета | Constraint | Сужает допустимые варианты реализации. |

## Проверка модели перед сдачей

- У каждого элемента есть тип и слой.
- Каждый элемент связан хотя бы с одним другим элементом.
- Все потоки между приложениями подписаны.
- В current/target не смешаны состояния без легенды.
- У требований есть связь с goals/principles/constraints.
- У приложений есть связь с бизнес-процессами или сервисами.
- У technology layer понятно, что размещает, обслуживает или защищает приложение.

## Связанные заметки

- [[08.1 ArchiMate - нотация, слои и отношения]]
- [[08.5 Motivation model, SWOT, дерево целей и KPI]]
- [[09.5 Инфраструктурная архитектура - on-prem, cloud, доступы и technology services]]
- [[12 Практика ДЗ и экзамена - ArchiMate модели, отчёт и защита]]

