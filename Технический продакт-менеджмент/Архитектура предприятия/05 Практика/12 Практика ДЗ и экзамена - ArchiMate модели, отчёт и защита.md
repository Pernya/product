---
title: "12 Практика ДЗ и экзамена - ArchiMate модели, отчёт и защита"
kind: practice
module: "Практика"
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: "HSE seminars 2026-05-16, 2026-05-23, 2026-06-15; local guide"
depends_on:
  - "08.1 ArchiMate - нотация, слои и отношения"
  - "08.2 Motivation layer - stakeholders, drivers, goals, requirements и KPI"
  - "08.3 Business capabilities, value streams и capability map"
  - "07.1 Gap analysis, plateau и migration roadmap в ArchiMate"
  - "09.4 IT landscape - front, middle, back и technology layer"
tags:
  - technical-product-management
  - enterprise-architecture
  - practice
  - homework
  - exam
  - archimate
  - review
  - review/enterprise-architecture
  - review/practice
study_read: false
study_practiced: false
review_group: "Практика"
review_interval_days: 0
completion_state_auto: not-started
---

# 12 Практика ДЗ и экзамена - ArchiMate модели, отчёт и защита

> [!summary]
> Эта заметка превращает курс в пошаговый pipeline для ДЗ и экзамена: что моделировать, какие файлы сдавать, как проверять ArchiMate-связи, как использовать ИИ-ассистента и как готовиться к практическому кейсу.

## Что требуется по курсу

По материалам курса ключевые deliverables:

- Word-отчёт по ДЗ 1.
- Word-отчёт по ДЗ 2.
- Один `.archimate` файл, общий для моделей.
- Скриншоты моделей в отчётах.
- Защита ДЗ 2 онлайн, с возможными вопросами по ДЗ 1.
- Экзамен: тест плюс практический кейс.

`draw.io / diagrams.net` допустим как fallback, особенно если Archi плохо работает на Mac. Но семантику ArchiMate-связей тогда нужно проверять вручную.

## Что должно быть в модели

### ДЗ 1

Обычно фокус на бизнесовом и мотивационном слое:

- описание предметной области;
- верхнеуровневая бизнес-модель;
- детальная модель бизнес-слоя;
- мотивационная модель;
- связь stakeholders, drivers, goals, requirements, constraints и KPI.

### ДЗ 2

Фокус на текущем, целевом и переходном состоянии:

- послойная модель текущей архитектуры;
- послойная модель целевой архитектуры;
- модель бизнес-возможностей;
- gap-analysis между current и target;
- roadmap или work packages;
- при необходимости - technology/application detail.

## Pipeline работы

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

rectangle "1. Собрать контекст:\nкейс, методичка,\nлекции, нотация" as Context
rectangle "2. Выделить inventory:\nactors, processes,\nsystems, data" as Inventory
rectangle "3. Построить current\narchitecture" as Current
rectangle "4. Построить target\narchitecture" as Target
rectangle "5. Capability map\nand motivation" as Capability
rectangle "6. Gap analysis\nand roadmap" as Gap
rectangle "7. Validate:\nсвязи, слои,\nнет orphan" as Validate
rectangle "8. Export PNG\nand Word report" as Report
rectangle "9. Защита:\nобъяснить решения" as Defense

Context --> Inventory
Inventory --> Current
Current --> Target
Target --> Capability
Capability --> Gap
Gap --> Validate
Validate --> Report
Report --> Defense
@enduml
```

## Что грузить в ИИ-ассистента

Если используешь ChatGPT, Claude или другого ассистента для генерации `.archimate`, давай контекст сразу пачкой:

1. методичка и кейс;
2. требования преподавателя;
3. выдержка из нотации ArchiMate;
4. расшифровки лекций и семинаров;
5. презентации и примеры моделей;
6. шаблон отчёта;
7. текущий `.archimate` файл, если он уже есть;
8. скриншоты проблемных views после каждой итерации.

Короткий запрос "сделай архитектуру" почти гарантированно даст слабую модель.

## Шаблон запроса к ИИ

```text
Ты помогаешь подготовить ДЗ по курсу "Совершенствование архитектуры предприятия".

Контекст:
- нужно построить ArchiMate 3.x модель по кейсу;
- преподаватель проверяет корректность слоёв, типов элементов, направлений связей и отсутствие оторванных элементов;
- нужно разделить current state, target state, capability map, motivation model, gap-analysis и roadmap;
- итоговый файл должен открываться в Archi 5.x;
- если есть сомнение по связи, объясни выбор и предложи альтернативу.

Задача:
1. Выдели inventory: actors, roles, processes, services, application components, data objects, nodes, technology services, capabilities, goals, gaps.
2. Предложи views.
3. Для каждого view дай таблицу элементов и связей.
4. Проверь типы отношений.
5. Сгенерируй .archimate или инструкции для draw.io.
```

## Как описывать правки ассистенту

Плохо:

- "Сделай красиво".
- "Тут всё плохо".
- "Исправь стрелки".

Хорошо:

- "В view Target Application Layer CRM и WMS налезают друг на друга, расставь слева направо".
- "Связь между CRM и WMS должна быть Flow с подписью `delivery order`, а не Association".
- "Добавь Business Actor `Клиент` и свяжи его через Serving с бизнес-сервисом `Онлайн-заявка`".
- "Убери orphan element `DWH`, либо свяжи его с data flow и BI capability".

## Проверка перед сдачей

### Семантика

- Все элементы находятся в правильном слое.
- Нет orphan elements.
- Потоки между приложениями подписаны.
- Application Component реализует Application Service.
- Application Service обслуживает Business Process.
- Node или Technology Service обслуживает Application Component.
- Current и target не смешаны без легенды.

### Содержание

- Есть baseline/current state.
- Есть target state.
- Есть motivation model.
- Есть capability map.
- Есть gap-analysis.
- Есть work packages или migration logic.
- Есть explanation в Word, а не только картинки.

### Защита

На защите нужно уметь объяснить:

- почему выделены именно эти actors и roles;
- почему процесс является основным или вспомогательным;
- почему система попала во front, middle или back;
- какие данные передаются между системами;
- какие capability развиваются;
- какие gaps закрывает каждый work package;
- какие временные решения допустимы только в transition state.

## Типовые вопросы на экзамене

- Сколько фаз ADM и почему Preliminary не считается фазой A-H?
- Почему Requirements Management находится в центре ADM?
- Чем текущая архитектура отличается от целевой?
- Почему current architecture существует даже "если ничего нет"?
- Чем Business Actor отличается от Business Object?
- Когда использовать Flow, а когда Interface?
- Что такое Capability и чем она отличается от процесса?
- Чем Plateau отличается от Gap?
- Почему оторванные элементы являются ошибкой?
- Как разделить front, middle и back systems?
- Какие технологические сервисы нужно показать в technology layer?

## Быстрый алгоритм практического кейса на экзамене

1. Прочитай кейс и выпиши actors, цели, процессы, системы, данные.
2. Построй motivation chain: stakeholder -> driver -> goal -> requirement -> outcome.
3. Выдели 3-5 business capabilities.
4. Нарисуй бизнес-слой: actors, roles, processes, services.
5. Нарисуй application layer: components, services, data objects, flows.
6. Нарисуй technology layer: nodes, system software, tech services, network.
7. Отметь current/target/gap.
8. Проверь orphan elements и направления связей.

## Углублённый маршрут после этой заметки

Если базовый pipeline понятен, дальше лучше идти не в новые общие конспекты, а в два прикладных слоя:

- [[14 Практикум ОО Доставка - от целей до инфраструктуры]] - показывает, как собрать одну модель от motivation до technology layer.
- [[15 Защита ДЗ - типовые вопросы и критерии качества]] - превращает модель в объяснимую защиту: почему выбран элемент, связь, слой, current/target/transition.
- [[16 Разбор защит ДЗ - реальные вопросы и ошибки студентов]] - показывает реальные паттерны вопросов преподавателя: driver vs goal, source of truth, data security, KPI и traceability.
- [[95 Экзамен - лекции и семинары, углубление]] - карточки для повторения deep-layer из лекций и семинаров.
- [[95 Экзамен - application, technology radar и защита ДЗ]] - карточки по application styles, technology radar, data modeling и defense traps.

## Где не надо усложнять

- Не пытайся покрыть весь enterprise в одной view.
- Не делай сотни элементов данных, если достаточно 3-7 ключевых объектов.
- Не рисуй технологический слой глубже, чем требуется для понимания runtime и сервисов.
- Не превращай capability map в оргструктуру.
- Не используй Association как универсальную замену нормальным отношениям.

## Связанные заметки

- [[08.1 ArchiMate - нотация, слои и отношения]]
- [[08.2 Motivation layer - stakeholders, drivers, goals, requirements и KPI]]
- [[08.3 Business capabilities, value streams и capability map]]
- [[07.1 Gap analysis, plateau и migration roadmap в ArchiMate]]
- [[09.4 IT landscape - front, middle, back и technology layer]]
- [[14 Практикум ОО Доставка - от целей до инфраструктуры]]
- [[15 Защита ДЗ - типовые вопросы и критерии качества]]
- [[16 Разбор защит ДЗ - реальные вопросы и ошибки студентов]]
- [[99 Вопросы для повторения]]
