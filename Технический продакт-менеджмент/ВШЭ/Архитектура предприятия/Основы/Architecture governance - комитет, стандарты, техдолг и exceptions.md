---
title: "03.1 Architecture governance - комитет, стандарты, техдолг и exceptions"
kind: governance
module: "Основы"
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_origin: "HSE / Совершенствование архитектуры предприятия"
source_pages: "6-13, 32-33"
source_docs:
  - "_КрамаренкоАА_Совершенствование_архитектуры_предприятия_v1_04_20260522.pdf"
  - "2026-04-18__Совершенствование архитектуры предприятия__лекция__IT-ландшафт, инфраструктура и он-прем vs облако.txt"
  - "тесты.pdf"
depends_on:
  - "03 Роли архитектора и operating model"
  - "05.8 Phase G - Implementation Governance"
related:
  - "06 Architecture Repository и Enterprise Continuum"
  - "07 Переходная архитектура и roadmap изменений"
tags:
  - technical-product-management
  - enterprise-architecture
  - governance
  - architecture-board
  - technical-debt
  - review
study_read: false
study_practiced: false
review_group: "Основы"
review_interval_days: 0
completion_state_auto: not-started
---

# 03.1 Architecture governance - комитет, стандарты, техдолг и exceptions

> [!summary]
> Architecture governance - это механизм, который не даёт архитектуре остаться красивой схемой. Он связывает роли, стандарты, архитектурный комитет, контроль отклонений, repository и delivery.

## Почему governance нужен отдельно от delivery

В лекциях преподаватель разделяет обычную IT-деятельность и управление архитектурой. Разработка, поддержка, project management и value streams отвечают за поставку изменений. Архитектурная функция отвечает за целостность, развитие и предотвращение проблем заранее.

Если architecture governance отсутствует:
- проект идёт быстро, но размазывает target architecture;
- временные отклонения становятся постоянными;
- решения живут в чатах и презентациях;
- архитекторы подключаются слишком поздно;
- команда не знает, какой стандарт обязателен, а где допустимо исключение.

## Контур governance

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

rectangle "Strategy /\narchitecture principles" as Strategy
rectangle "Architecture\nstandards" as Standards
rectangle "Architecture\nBoard" as Board
rectangle "Project /\nvalue stream /\ncurrent change" as Change
rectangle "Exception /\ntechnical debt" as Debt
rectangle "Architecture\nRepository" as Repo
rectangle "Implementation\nGovernance" as Gov

Strategy --> Standards
Standards --> Board
Change --> Board : key decisions
Board --> Gov : approved target
Board --> Debt : approved deviation
Debt --> Repo
Gov --> Repo
Repo --> Change : reusable decisions
@enduml
```

## Architecture Board

Архитектурный комитет - это не "ещё один созвон". Его задача - удерживать целостность решений, когда изменения приходят из проектов, value streams и текущей деятельности.

В экзаменационном ключе задачи комитета:
- проверка и согласование ключевых архитектурных решений на этапе проектирования;
- согласование осознанных отклонений от стандартов или компенсирующих контрмер;
- стратегическое планирование развития IT-ландшафта компании или бизнес-домена;
- рассмотрение, согласование и пересмотр архитектурных стандартов, шаблонов и руководств.

Основная ответственность: соответствие ИТ-решений и проектов утверждённым архитектурным стандартам и долгосрочной стратегии развития компании.

## Что приносить на архитектурный комитет

Минимальный набор:
- бизнес-цель и affected capability;
- current state и target state;
- затронутые домены: business, data, application, technology;
- ключевые решения и альтернативы;
- интеграции и data contracts;
- NFR: availability, performance, security, scalability, auditability;
- риски, ограничения, временные компромиссы;
- что нужно утвердить: target decision или exception.

## Технологический долг

В тесте технологический долг определяется строго: зафиксированное отклонение от согласованных в целевой архитектуре технологических решений с принятым обязательством по реализации в будущем.

Это важно. Не каждое плохое решение - техдолг в governance-смысле.

| Ситуация | Как трактовать |
| --- | --- |
| Команда нарушила стандарт и никого не уведомила | Нарушение governance, неуправляемый риск. |
| Комитет согласовал временное отклонение, owner и срок закрытия известны | Управляемый technical debt / exception. |
| Команда выбрала другой паттерн, потому что он лучше для target state | Не долг, а architecture decision, если решение согласовано. |
| Временный adapter остался навсегда без owner | Transition debt превратился в permanent debt. |

## Exception

`Exception` - осознанное отклонение от стандарта или target architecture.

Хорошее exception-решение должно иметь:
- причину;
- owner;
- риск;
- срок жизни;
- компенсирующие меры;
- критерий закрытия;
- запись в repository или governance log.

## Типовые governance-ошибки

- Architecture Board используется как формальная бюрократия, а не как decision forum.
- Комитет проверяет только документы, но не контролирует implementation.
- Exceptions не имеют срока жизни.
- Стандарты есть, но их невозможно найти.
- Архитектурные решения не связаны с roadmap.
- Техдолг называют "временным", но не назначают owner.

## Для техпродакта

Перед большим change задай пять вопросов:
- Кто владеет target architecture?
- Какие стандарты обязательны?
- Какие решения требуют architecture board?
- Какие deviations уже известны?
- Где после review будет жить решение?

Если на эти вопросы нет ответов, продуктовый roadmap имеет скрытый архитектурный риск.

## Связанные заметки

- [[03 Роли архитектора и operating model]]
- [[05.8 Phase G - Implementation Governance]]
- [[06 Architecture Repository и Enterprise Continuum]]
- [[07 Переходная архитектура и roadmap изменений]]
- [[13 Разбор тестов - ADM, Repository, ArchiMate и Data]]

