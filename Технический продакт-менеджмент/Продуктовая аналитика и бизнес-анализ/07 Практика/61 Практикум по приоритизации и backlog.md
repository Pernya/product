---
title: 61 Практикум по приоритизации и backlog
kind: practice
module: Практика
domain: product
learning_stage: advanced
pm_value: high
source_pages: 'Notion: Приоритизация'
source_docs:
- 01 Notion - Приоритизация.md
- vc.ru prioritization article
depends_on:
- 20 Приоритизация как система управления ресурсом
- 21 Фреймворки приоритизации - обзор и формулы
tags:
- technical-product-management
- practice
- prioritization
- product
- review
- review/product
- review/concepts
study_read: false
study_practiced: false
review_group: Практика
review_interval_days: 0
completion_state_auto: not-started
---

# 61 Практикум по приоритизации и backlog

> [!summary]
> Практика приоритизации начинается не с формулы, а с правильной постановки контекста: на какой стадии находится инициатива, что мы знаем и что ограничивает систему. Ниже — набор типовых ситуаций, в которых важен не только score, но и логика выбора.

## Схема разбора backlog-решения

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

rectangle "Тип задачи /\nstage of certainty" as Type
rectangle "Metric driver /\npain / value" as Driver
rectangle "Constraint /\nbottleneck /\nrisk" as Constraint
rectangle "Framework choice:\nRICE / WSJF /\nKano / discovery first" as Framework
rectangle "Sequencing /\nbacklog action" as Sequence

Type --> Driver
Driver --> Constraint
Constraint --> Framework
Framework --> Sequence
@enduml
```

## Как работать с кейсами
На каждый кейс полезно отвечать в одном и том же порядке:
1. Что это за тип задачи?
2. На какой стадии определённости она находится?
3. Какой metric driver она двигает?
4. Какой bottleneck или constraint важен?
5. Какой фреймворк здесь уместен?
6. Какое решение по порядку действий вытекает?

## Кейс 1. Что сначала: фича или надёжность?
### Условие
В бэклоге:
- реферальная механика;
- фикс нестабильности checkout;
- редизайн профиля;
- ускорение импорта данных.

### Разбор
- Рефералка и редизайн — growth / UX-инициативы.
- Checkout reliability — базовая гигиена и риск выручки.
- Импорт данных может быть bottleneck для activation в B2B или аналитики.

### Решение
Сначала отделяем must-have и reliability от остальных задач. Затем смотрим cost of delay и system impact. Во многих системах fix checkout идёт раньше growth-фичи, даже если growth выглядит “вкуснее”.

## Кейс 2. RICE для discovery-инициатив
### Условие
- Инициатива A: высокий reach, средний impact, низкий confidence.
- Инициатива B: средний reach, высокий impact, высокий confidence, умеренный effort.

### Разбор
RICE нужен здесь не только для выбора победителя, но и для того, чтобы увидеть слабое место оценки.

### Решение
Если у A низкий confidence, правильным следующим шагом может быть не delivery, а дополнительный discovery.

## Кейс 3. Kano и roadmap
### Условие
Команда хочет добавить “умную анимацию приветствия”, но пользователи жалуются на нестабильную синхронизацию данных.

### Разбор
- Анимация может быть attractive.
- Синхронизация — must-be.

### Решение
Если базовый сценарий ненадёжен, delighters приоритизируются после закрытия базового ожидания. Kano здесь нужен, чтобы не спутать “интересное” и “обязательное”.

## Кейс 4. Все задачи стали must-have
### Условие
На roadmap-сессии каждый стейкхолдер доказывает, что его задача критична.

### Разбор
Это классический сбой приоритизации: нет единого контекста и единой системы ограничений.

### Решение
Вернуться к:
- общей цели;
- metric driver;
- bottleneck системы;
- разделению discovery / delivery / compliance.

Полезно попросить каждого явно связать инициативу с:
- проблемой;
- сегментом;
- метрикой;
- ценой задержки.

## Кейс 5. Важная, но невидимая задача
### Условие
В бэклоге есть platform-work, который не виден пользователю напрямую, но без него дорожает каждое следующее изменение.

### Разбор
Такие задачи часто проигрывают user-facing инициативам, если смотреть только на short-term impact.

### Решение
Нужно рассматривать:
- снижение будущего effort;
- уменьшение риска;
- влияние на throughput;
- устранение bottleneck.

Именно здесь полезны WSJF и взгляд через ограничения системы.

## Правильный шаблон разбора инициативы
- Что это за тип задачи?
- На какой стадии определённости она находится?
- Какую проблему и чей pain она закрывает?
- Какой metric driver двигает?
- Какова цена задержки?
- Какие есть зависимости и ограничения?
- Является ли это must-have, performance или delighter?

## Что важно помнить
- Формула не заменяет контекст.
- Приоритизация без stage awareness и system constraints даёт ложную уверенность.
- Хороший backlog — это не список победителей, а управляемый портфель разных типов работ.

## Связанные заметки
- [[20 Приоритизация как система управления ресурсом]]
- [[21 Фреймворки приоритизации - обзор и формулы]]
- [[22 Как комбинировать фреймворки и вести backlog]]
- [[42 Ограничения системы и непрерывное улучшение]]
