---
title: 05.8 Phase G - Implementation Governance
kind: phase
module: TOGAF ADM
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: '23'
depends_on:
- 05.7 Phase F - Migration Planning
- 03 Роли архитектора и operating model
tags:
- technical-product-management
- enterprise-architecture
- togaf
- adm
- review
- review/enterprise-architecture
- review/concepts
study_read: false
study_practiced: false
review_group: TOGAF ADM
review_interval_days: 0
completion_state_auto: not-started
---

# 05.8 Phase G - Implementation Governance

> [!summary]
> Phase G обеспечивает governance во время реализации: архитектура не должна раствориться в delivery и потеряться под давлением сроков. Это фаза, где target architecture встречается с реальным engineering pressure, а команда проверяет, что проект не ушёл в неуправляемый drift ещё до запуска.

## Схема implementation governance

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

rectangle "Target\narchitecture" as Target
rectangle "Agreed\nconstraints" as Constraints
rectangle "Delivery /\nimplementation" as Delivery
rectangle "Compliance\nreview" as Review
rectangle "Exception\nregister" as Exceptions
rectangle "Implemented\nsolution" as Implemented
rectangle "Post-\nimplementation\nreview" as Post

Target --> Constraints
Constraints --> Delivery
Delivery --> Review
Review --> Implemented
Review --> Exceptions
Exceptions --> Delivery
Implemented --> Post
@enduml
```

## Главный вопрос фазы
Как гарантировать, что реализуемое решение действительно соответствует согласованной target architecture?

## Зачем нужна эта фаза
До Phase G архитектура в основном описывается и планируется. Но настоящая проверка начинается в delivery:
- сроки давят;
- зависимости проявляются поздно;
- команды локально оптимизируют решения;
- возникает соблазн “временно” обойти стандарт;
- часть требований оказывается дороже, чем ожидалось.

Если у архитектуры нет governance во время реализации, то target state остаётся только в документах. Phase G нужен, чтобы:
- вшить architecture review в delivery cadence;
- сделать отклонения явными и управляемыми;
- различать допустимый компромисс и разрушение архитектурной логики;
- зафиксировать, что реально было внедрено.

## Что реально происходит на фазе
### 1. Перевод архитектуры в режим исполнения
Команда должна понять, как именно архитектурные решения будут проверяться по ходу реализации:
- какие design reviews обязательны;
- на каких этапах требуется compliance check;
- кто принимает решения по exception handling;
- как фиксируются согласованные отклонения.

Это нельзя оставлять на “архитектор посмотрит по мере возможности”. Governance должен быть встроен в ритм delivery.

### 2. Architecture compliance analysis
Это не экзамен по правильности диаграммы, а механизм оценки:
- соответствует ли реализация целевым принципам;
- соблюдаются ли agreed constraints;
- не появились ли новые зависимости и риски;
- не сломаны ли NFR в угоду срокам.

Обычно проверяют:
- system boundaries;
- integration contracts;
- security controls;
- observability;
- operational readiness;
- traceability изменений.

### 3. Управление отклонениями
В реальности почти любой крупный проект отклоняется от target architecture хотя бы частично. Вопрос не в том, чтобы запретить отклонения, а в том, чтобы сделать их прозрачными.

Каждое отклонение желательно описывать через:
- что именно отклоняется;
- почему принято решение;
- какой риск принимается;
- до какого срока действует компромисс;
- кто owner исправления или пересмотра.

Иначе “временное исключение” превращается в постоянный невидимый долг.

### 4. Поддержка delivery-команд
Implementation Governance - это не только контроль. Это ещё и помощь реализации:
- разъяснение принципов и архитектурных решений;
- быстрые ответы по спорным design choices;
- эскалация межкомандных конфликтов;
- корректировка пути без потери целевой логики.

Если governance выглядит только как блокирующий gate, команды начинают обходить его неформально.

### 5. Post-implementation review
После внедрения нужно проверить:
- что действительно доставлено;
- какие архитектурные решения реализованы не так, как планировалось;
- какие trade-offs были приняты;
- какие последствия переходят в следующий цикл.

Именно здесь закладывается мост к [[05.9 Phase H - Architecture Change Management]].

## Основные выходы
- Architecture compliance checks.
- Решения по отклонениям, exception handling и governance log.
- Post-implementation review.

## Какие артефакты особенно важны
### Architecture contract / agreed constraints
Фиксирует, какие архитектурные правила обязательны для конкретной инициативы.

### Compliance log
Позволяет хранить результаты review и решения по отклонениям.

### Exception register
Отдельно фиксирует осознанные отклонения и срок их жизни.

### Post-implementation findings
Нужны, чтобы не потерять знания для следующих изменений.

## На что должен смотреть техпродакт
- Закладывать architecture review в delivery cadence, а не переносить его на конец проекта.
- Фиксировать отклонения как осознанные trade-offs с датой пересмотра.
- После запуска сверять фактическую реализацию с target state, а не только с релизным планом.

Дополнительно важно:
- различать “не успели” и “приняли осознанный риск”;
- видеть, какие отклонения локальны, а какие бьют по enterprise-wide capability;
- проверять, не разрушены ли продуктовые и операционные метрики из-за shortcut-решений;
- не путать release readiness и architecture compliance.

## Как фаза выглядит в реальной инициативе
Представь запуск новой billing-платформы. На архитектурном уровне были согласованы:
- единая модель тарифов;
- event-driven интеграция с продуктовым контуром;
- обязательный audit trail;
- observability и алерты по расчётам.

В delivery команда начинает упираться в сроки и предлагает:
- часть событий заменить nightly batch;
- audit trail вести не в полном объёме;
- временно отказаться от части monitoring dashboards.

Phase G должен не просто сказать “нельзя”. Он должен:
- оценить, какие из компромиссов допустимы;
- зафиксировать срок их жизни;
- понять, что сломается в target model;
- определить, что должно войти в post-release backlog как обязательный corrective action.

## Где ошибаются
- Delivery в обход архитектурных review.
- Локальные оптимизации команд без оценки системного эффекта.
- Отсутствие post-implementation анализа и накопление скрытого долга.

Ещё типовые ошибки:
- governance подключают слишком поздно, когда выбор уже сделан в коде;
- архитекторы проверяют только диаграммы, а не реальную operational readiness;
- exceptions согласуются устно и быстро теряются;
- никто не проверяет, что фактически попало в production.

## Хорошие вопросы на фазе
- Какие проверки должны происходить до code freeze, а какие после запуска?
- Где именно команда имеет право отклониться от target architecture, а где нет?
- Какие NFR чаще всего страдают под давлением сроков?
- Как фиксируются временные исключения и кто владеет их устранением?
- Что покажет, что внедрение успешно не только по сроку релиза, но и по архитектурному качеству?

## Чек-лист качества
- Architecture governance встроен в cadence delivery.
- Есть compliance checks и понятные критерии review.
- Все отклонения зафиксированы и имеют owner.
- Проверяются не только функциональные требования, но и NFR.
- Есть post-implementation review.
- Результаты переходят в [[05.9 Phase H - Architecture Change Management]] и [[05.10 Requirements Management]].

## Предпосылки
- [[05.7 Phase F - Migration Planning]]
- [[03 Роли архитектора и operating model]]

## Инфографика из презентации
![[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/_assets/slides/slide-23.png|900]]

## Связанные заметки
- [[05.9 Phase H - Architecture Change Management]]
- [[05.10 Requirements Management]]
- [[11 Практика техпродакта - как работать с архитектурой]]
