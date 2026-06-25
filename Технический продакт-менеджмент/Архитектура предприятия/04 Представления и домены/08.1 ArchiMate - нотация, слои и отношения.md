---
title: "08.1 ArchiMate - нотация, слои и отношения"
kind: framework
module: "Представления и домены"
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: "ArchiMate excerpt, HSE seminars 2026-04-11 and 2026-05-16"
depends_on:
  - "08 Модели представления архитектуры"
  - "04 Домены, слои и уровни архитектуры"
tags:
  - technical-product-management
  - enterprise-architecture
  - archimate
  - notation
  - review
  - review/enterprise-architecture
  - review/concepts
study_read: false
study_practiced: false
review_group: "Представления и домены"
review_interval_days: 0
completion_state_auto: not-started
---

# 08.1 ArchiMate - нотация, слои и отношения

> [!summary]
> ArchiMate нужен не для "красивых квадратиков", а для строгого описания архитектуры предприятия через типы элементов и допустимые отношения. На защите и экзамене проверяется не только наличие схемы, но и корректность слоя, смысла элемента, направления стрелки и типа связи.

## Главное различие

`ArchiMate` - это язык моделирования.

`Archi` - это редактор, который помогает строить модели на этом языке и частично защищает от невозможных связей.

`draw.io / diagrams.net` можно использовать как fallback, но там проще ошибиться: инструмент не проверяет семантику отношений так строго, как Archi. Поэтому для draw.io нужна ручная проверка связей.

## Ментальная карта ArchiMate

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

rectangle "Motivation\nwhy change" as Motivation
rectangle "Strategy\nwhat capability\nand course" as Strategy
rectangle "Business\nroles, services,\nprocesses" as Business
rectangle "Application\ncomponents,\nservices, data" as Application
rectangle "Technology\nnodes, networks,\ntech services" as Technology
rectangle "Implementation\nwork packages,\nplateaus, gaps" as Migration

Motivation --> Strategy : goals constrain options
Strategy --> Business : capability changes work
Business --> Application : processes need systems
Application --> Technology : apps run on platform
Strategy --> Migration : roadmap and increments
Migration --> Business : transition affects operations
Migration --> Application
Migration --> Technology
@enduml
```

## Слои и типовые элементы

| Слой | Что описывает | Основные элементы | Как не ошибиться |
| --- | --- | --- | --- |
| Motivation | Почему изменение нужно | Stakeholder, Driver, Assessment, Goal, Outcome, Principle, Requirement, Constraint | Это не процесс и не система. Это причины, цели, ограничения и требования. |
| Strategy | Какие способности и курс действий нужны | Resource, Capability, Course of Action | Capability - способность организации, а не кнопка в системе. |
| Business | Как бизнес создаёт ценность | Business Actor, Role, Collaboration, Interface, Process, Function, Service, Object | Actor/Role исполняют поведение, Process создаёт результат, Service доступен потребителю. |
| Application | Какие приложения и данные обеспечивают бизнес | Application Component, Collaboration, Interface, Function, Interaction, Service, Data Object | Component реализует service, приложения обмениваются flow, data object читается или изменяется через access. |
| Technology | Где и на чём всё работает | Node, Device, System Software, Communication Network, Technology Service, Artifact | Node/Device не равны приложению. Это runtime и инфраструктура. |
| Physical | Материальные объекты | Equipment, Facility, Distribution Network, Material | Используется, когда важны физические машины, помещения, логистика или материалы. |
| Implementation and Migration | Как перейти от текущего к целевому состоянию | Work Package, Deliverable, Implementation Event, Plateau, Gap | Это слой roadmap, delivery increments и разрывов между состояниями. |

## Визуальные элементы из тестов

В PDF есть вопросы с картинками элементов ArchiMate. Запоминай не номера вариантов, а смысл пиктограмм:

| Вопрос из теста | Смысловой ответ |
| --- | --- |
| Информационная система в слое приложений | `Application Component` или `Application Collaboration` |
| Объект данных в слое приложений | `Data Object` |
| Бизнес-продукт и бизнес-сервис | `Business Product` и `Business Service` |

Практическое правило: система в application layer обычно моделируется как `Application Component`; данные, которыми она оперирует, - как `Data Object`; бизнес-ценность наружу показывается через `Business Service` или `Product`.

## Отношения, которые нужно знать

| Отношение | Смысл | Типичный пример |
| --- | --- | --- |
| Composition | Сильная декомпозиция: целое состоит из частей. | Процесс состоит из подпроцессов. |
| Aggregation | Более слабая группировка. | Capability group объединяет capabilities. |
| Assignment | Активный элемент назначен выполнять поведение или роль. | Business Role выполняет Business Process. |
| Realization | Конкретный элемент реализует более абстрактный. | Application Component реализует Application Service. |
| Serving | Элемент предоставляет функциональность потребителю. | Application Service обслуживает Business Process. |
| Access | Поведение или активный элемент читает, пишет или меняет пассивный объект. | Process создаёт Business Object, Application Function пишет Data Object. |
| Triggering | Один элемент поведения запускает другой. | Приём заявки запускает обработку заявки. |
| Flow | Что-то передаётся от одного элемента к другому. | CRM передаёт заказ в WMS. |
| Influence | Мотивационный элемент влияет на достижение другого. | Assessment влияет на Goal. |
| Specialization | Один элемент является частным случаем другого. | Constraint уточняет Requirement. |
| Association | Неуточнённая связь, когда сильнее тип связи не подходит. | Stakeholder связан с Driver. |

## Правила направления стрелок

- `Realization` направляй от конкретного к абстрактному: компонент -> сервис, требование -> цель.
- `Serving` направляй от поставщика сервиса к потребителю: сервис -> процесс, technology service -> приложение.
- `Assignment` направляй от исполнителя к поведению: роль -> процесс, компонент -> функция.
- `Access` направляй от поведения к объекту, с явным смыслом read/write/create/update.
- `Triggering` направляй по времени: что запускает -> что начинается.
- `Flow` направляй по передаче: отправитель -> получатель, обязательно подпиши, что передаётся.

## Частые ошибки на схемах

### Оторванные элементы
Элемент без связей почти всегда ошибка. Если он ни на что не влияет и ни с чем не связан, нужно либо связать его с архитектурой, либо убрать.

### Клиент как Object
Клиент, сотрудник, курьер, оператор - это обычно `Business Actor` или `Business Role`. `Business Object` или `Data Object` - это данные о клиенте, а не сам клиент.

### Interface вместо Flow
Между приложениями чаще всего нужна связь `Flow`, потому что передаются данные, события или документы. Interface показывает точку доступа, но сам по себе не описывает обмен.

### Business Process вместо Business Function
`Business Process` - последовательность поведения во времени.

`Business Function` - набор поведения по компетенции или зоне ответственности.

Если есть явная последовательность "принять -> обработать -> доставить", это процесс. Если описывается устойчивая функция "управление логистикой", это function/capability-level рассуждение.

### Слишком много стрелок на подпроцессах
Если процесс декомпозирован через `Composition`, связи часто лучше вешать на родительский процесс. Иначе схема превращается в паутину и теряет смысл.

## Мини-чек-лист перед сдачей схемы

- У каждого элемента понятен слой.
- У каждого элемента есть хотя бы одна осмысленная связь.
- Все потоки `Flow` подписаны.
- Нет системы без роли в бизнес-процессе, сервисе, данных или инфраструктуре.
- Не перепутаны `Realization`, `Serving`, `Assignment`, `Flow`.
- Current, target и transition не смешаны без легенды.
- Цвета помогают читать слои, но смысл не держится только на цвете.

## Что важно техпродакту

Техпродакт использует ArchiMate как язык согласования:
- с бизнесом - какие capability и процессы меняются;
- с архитектором - какие отношения допустимы;
- с delivery - какие work packages и transition states нужны;
- с data/infra - где ownership, runtime, интеграции и риски.

## Связанные заметки

- [[08 Модели представления архитектуры]]
- [[08.2 Motivation layer - stakeholders, drivers, goals, requirements и KPI]]
- [[08.3 Business capabilities, value streams и capability map]]
- [[09.4 IT landscape - front, middle, back и technology layer]]
- [[07.1 Gap analysis, plateau и migration roadmap в ArchiMate]]
- [[12 Практика ДЗ и экзамена - ArchiMate модели, отчёт и защита]]
- [[13 Разбор тестов - ADM, Repository, ArchiMate и Data]]
