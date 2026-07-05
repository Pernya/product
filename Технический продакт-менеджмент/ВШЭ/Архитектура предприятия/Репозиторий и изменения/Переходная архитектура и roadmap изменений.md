---
title: 07 Переходная архитектура и roadmap изменений
kind: process
module: Репозиторий и изменения
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: '28'
depends_on:
- 05.6 Phase E - Opportunities and Solutions
- 05.7 Phase F - Migration Planning
- 06 Architecture Repository и Enterprise Continuum
tags:
- technical-product-management
- enterprise-architecture
- transition-architecture
- roadmap
- review
- review/enterprise-architecture
- review/concepts
study_read: false
study_practiced: false
review_group: Репозиторий и изменения
review_interval_days: 0
completion_state_auto: not-started
---

# 07 Переходная архитектура и roadmap изменений

> [!summary]
> Переходная архитектура связывает текущее состояние и target state через реалистичную последовательность промежуточных шагов, которые не ломают бизнес. Это не компромисс “потому что так удобнее”, а управляемое временное состояние с понятным долгом, риском и критериями выхода.

## Схема transition roadmap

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

rectangle "As-is" as AsIs
rectangle "Transition\nstate 1" as T1
rectangle "Transition\nstate 2" as T2
rectangle "Target state" as Target
rectangle "Legacy /\nadapters /\ndual write" as Debt
rectangle "Exit criteria /\nowners /\nrisks" as Exit

AsIs --> T1
T1 --> T2
T2 --> Target
Debt --> T1
Debt --> T2
Exit --> T1
Exit --> T2
@enduml
```

## Зачем это техпродакту
- Это архитектурный эквивалент продуктового roadmap, но с учётом legacy, данных, процессов и межкомандных зависимостей.
- Помогает не обещать целевое состояние одним скачком там, где нужна поэтапная миграция.

## Что такое transition architecture
Большинство крупных изменений не могут произойти за один релиз:
- часть систем нельзя выключить сразу;
- данные мигрируются поэтапно;
- бизнес-процессы перестраиваются волнами;
- команды не готовы синхронно изменить все компоненты;
- business continuity нельзя нарушать.

Поэтому между as-is и target нужны устойчивые промежуточные состояния.

Хорошая transition architecture:
- операционно допустима;
- ограничена по сроку жизни;
- явно фиксирует временные компромиссы;
- связана с roadmap и governance.

## Экзаменационный срез из тестов

На вопрос "обязательно ли наличие транзитной/переходной архитектуры для перехода от текущей архитектуры к целевой" правильный смысл такой:
- она обязательна при определённых условиях;
- её необходимость не универсальна и определяется при проектировании ИТ-архитектуры.

Не выбирай формулировку "обязательна всегда". Переходная архитектура нужна там, где target state нельзя безопасно достигнуть одним скачком.

## Что проектируют в переходном состоянии
### Границы состояния
Нужно понимать:
- какие capability уже перенесены;
- какие legacy-компоненты ещё живут;
- какие интеграции временно работают через bridge или adapter;
- где остаётся двойная запись или двойное чтение.

### Допустимый долг
Transition state почти всегда содержит временный долг:
- adapters;
- двойные данные;
- урезанный функционал;
- временные ручные операции;
- повышенную стоимость эксплуатации.

Этот долг нужно видеть и контролировать, а не надеяться, что он “потом исчезнет”.

### Критерии выхода
Для каждого состояния важно определить:
- какая capability считается доставленной;
- какие риски сняты;
- какие метрики должны улучшиться;
- что должно быть выключено или мигрировано дальше.

## Как это выглядит в реальной инициативе
Представь миграцию с legacy CRM на новую customer platform.

Target state:
- единый профиль клиента;
- новые API;
- event-driven обмен;
- нормальная аналитика и traceability.

Но реальный путь выглядит так:
- сначала новый профиль обслуживает только часть каналов;
- legacy CRM ещё остаётся system of record для отдельных сценариев;
- часть интеграций идёт через adapter;
- аналитика временно собирается из двух источников.

Это и есть transition architecture. Она допустима только если:
- срок её жизни ограничен;
- exit criteria понятны;
- owners временных компромиссов назначены;
- roadmap действительно ведёт к следующему состоянию.

## Как применять
- Для крупной инициативы проектируй минимум три состояния: as-is, ближайшая transition architecture, target state.
- Сопоставляй переходные состояния с work packages, инвестициями и readiness команд.
- Фиксируй не только желаемую картинку, но и временные компромиссы, риск и срок удаления.

Удобно описывать transition state через таблицу:
- состояние;
- уже изменённые capability;
- остающиеся legacy-элементы;
- временный компромисс;
- риск;
- owner;
- exit criteria.

## Артефакты и результаты
- Current state, transition state и target state.
- Architecture roadmap.
- Exit criteria по каждому переходу.
- Журнал компромиссов и ограничений.

## Где ошибаются
- Подменяют transition architecture обычным релизным планом.
- Не фиксируют срок жизни временного решения.
- Пытаются сделать big bang там, где организация к нему не готова.
- Не связывают переход с метриками и readiness criteria.
- Позволяют transition state жить слишком долго и превращаться в случайную permanent architecture.

## Хорошие вопросы
- Почему target state нельзя достичь за один шаг?
- Какие временные решения допустимы, а какие слишком рискованны?
- Какие capability уже должны работать в transition state?
- Что именно покажет, что можно двигаться дальше?
- Какие долги переходят вместе с этим состоянием?

## Чек-лист качества
- Явно описаны as-is, transition и target.
- Переходное состояние операционно жизнеспособно.
- Временные компромиссы видимы и имеют owners.
- Есть exit criteria и метрики.
- Переход связан с governance, work packages и roadmap.

## Предпосылки
- [[05.6 Phase E - Opportunities and Solutions]]
- [[05.7 Phase F - Migration Planning]]
- [[06 Architecture Repository и Enterprise Continuum]]

## Инфографика из презентации
![[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/_assets/slides/slide-28.png|900]]

## Связанные заметки
- [[05.7 Phase F - Migration Planning]]
- [[05.9 Phase H - Architecture Change Management]]
- [[11 Практика техпродакта - как работать с архитектурой]]
- [[13 Разбор тестов - ADM, Repository, ArchiMate и Data]]
