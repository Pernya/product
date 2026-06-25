---
title: "07.1 Gap analysis, plateau и migration roadmap в ArchiMate"
kind: process
module: "Репозиторий и изменения"
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: "ArchiMate excerpt, HSE seminars 2026-05-16, 2026-05-23 and 2026-06-15"
depends_on:
  - "07 Переходная архитектура и roadmap изменений"
  - "05.7 Phase F - Migration Planning"
tags:
  - technical-product-management
  - enterprise-architecture
  - gap-analysis
  - plateau
  - roadmap
  - archimate
  - review
  - review/enterprise-architecture
  - review/concepts
study_read: false
study_practiced: false
review_group: "Репозиторий и изменения"
review_interval_days: 0
completion_state_auto: not-started
---

# 07.1 Gap analysis, plateau и migration roadmap в ArchiMate

> [!summary]
> Gap analysis показывает, что изменилось между текущей и целевой архитектурой: что добавилось, что ушло, что изменилось и какие work packages нужны. В ArchiMate для этого особенно важны `Plateau`, `Gap`, `Work Package` и `Deliverable`.

## Базовые понятия

| Термин | Смысл | Для чего нужен |
| --- | --- | --- |
| Baseline / current state | Текущее состояние архитектуры. | Отправная точка, даже если "ничего нет". |
| Target state | Целевое состояние архитектуры. | То, к чему должна прийти организация. |
| Plateau | Относительно стабильное состояние архитектуры на ограниченный период. | Удобно фиксировать current, transition и target. |
| Gap | Различие между двумя plateau. | Показывает, что нужно изменить. |
| Work Package | Управляемый блок работ. | Переводит gap в реализуемый кусок roadmap. |
| Deliverable | Чётко определённый результат work package. | То, что можно проверить или принять. |

## Почему current state обязателен

Преподаватель отдельно акцентировал: текущая архитектура существует даже тогда, когда в ней "ничего нет".

Это важно, потому что без current state невозможно:
- доказать, что именно изменилось;
- построить gap-analysis;
- показать инкремент;
- объяснить, почему roadmap устроен именно так;
- защитить целевую модель от вопроса "а что было до этого?".

## Схема migration logic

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

rectangle "Plateau 1:\nCurrent architecture" as Current
rectangle "Gap 1:\nчто добавляем,\nменяем, убираем" as Gap1
rectangle "Work package 1:\nцифровой канал" as WP1
rectangle "Plateau 2:\nTransition architecture" as Transition
rectangle "Gap 2:\nостатки legacy\nи data debt" as Gap2
rectangle "Work package 2:\nединый профиль" as WP2
rectangle "Plateau 3:\nTarget architecture" as Target

Current --> Gap1
Gap1 --> WP1
WP1 --> Transition
Transition --> Gap2
Gap2 --> WP2
WP2 --> Target
@enduml
```

## Как делать gap-analysis в ДЗ

Минимальная таблица:

| Область | Current | Target | Gap | Work package | Риск |
| --- | --- | --- | --- | --- | --- |
| Business | Заявки принимаются вручную | Онлайн-заявки идут в процесс | Нет цифрового приёма | Внедрить e-commerce intake | Сопротивление операционного блока |
| Application | CRM не принимает онлайн-заявки | CRM получает заявки через API | Нет интеграции | API CRM + orchestration | Ошибки данных и SLA |
| Data | Нет единого статуса доставки | Статус доступен клиенту и поддержке | Нет status model | Единый status object | Несогласованность статусов |
| Technology | Нет общего SSO/backup | Инфраструктурные сервисы поддерживают контур | Нет platform controls | SSO, backup, logging | Эксплуатационные сбои |

## Легенда изменений

В layer model полезно явно помечать:

| Маркер | Смысл |
| --- | --- |
| Added | Элемент появляется в target. |
| Removed | Элемент уходит из target. |
| Changed | Элемент остаётся, но меняет роль, связь или реализацию. |
| Unchanged | Элемент есть в current и target без существенных изменений. |
| Temporary | Элемент нужен только в transition state. |
| Risk | Элемент несёт архитектурный риск и требует governance. |

Если инструмент не позволяет красивую легенду, добавь отдельный блок `Legend` рядом со схемой.

## Plateau vs roadmap

`Plateau` - состояние архитектуры.

`Roadmap` - порядок достижения состояний.

`Work Package` - управляемый кусок работы внутри roadmap.

Ошибочно делать roadmap просто списком задач. В архитектуре roadmap должен объяснять, как меняются состояния и почему последовательность именно такая.

## Типовые work packages

- Внедрить онлайн-приём заявки.
- Создать единый клиентский профиль.
- Настроить интеграцию CRM -> WMS.
- Ввести SSO и единые роли доступа.
- Перенести часть данных в DWH или витрину.
- Вывести legacy-ручной процесс из эксплуатации.
- Настроить мониторинг, backup и журналирование.

## Хорошие вопросы на защите

- Чем current state отличается от target state?
- Какие элементы добавились, а какие исчезли?
- Почему этот gap закрывается именно этим work package?
- Какие временные решения останутся в transition architecture?
- Какой exit criteria у transition state?
- Какие элементы нельзя выключить сразу и почему?

## Частые ошибки

- Рисовать только target architecture.
- Называть gap-analysis обычным перечнем "что надо сделать".
- Не показывать, что удаляется из current state.
- Не связывать work packages с конкретными gaps.
- Оставлять временные bridge/adapter без срока жизни и owner.
- Смешивать transition architecture и финальный target state.

## Связанные заметки

- [[07 Переходная архитектура и roadmap изменений]]
- [[05.6 Phase E - Opportunities and Solutions]]
- [[05.7 Phase F - Migration Planning]]
- [[08.3 Business capabilities, value streams и capability map]]
- [[12 Практика ДЗ и экзамена - ArchiMate модели, отчёт и защита]]
