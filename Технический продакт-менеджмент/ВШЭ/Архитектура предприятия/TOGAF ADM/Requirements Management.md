---
title: 05.10 Requirements Management
kind: phase
module: TOGAF ADM
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: '25'
depends_on:
- 05 TOGAF и ADM - обзор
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

# 05.10 Requirements Management

> [!summary]
> Requirements Management - это сквозной контур, который обеспечивает видимость, согласованность и актуальность требований на всех фазах ADM. Он нужен, чтобы бизнес-требования, NFR, ограничения, assumptions и change requests не распались по отдельным документам и не потеряли связь с архитектурными решениями.

## Схема requirements traceability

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

rectangle "Business driver /\nstakeholder need" as Driver
rectangle "Requirement /\nconstraint / NFR" as Requirement
rectangle "Architecture\ndecision" as Decision
rectangle "Work package /\nimplementation" as Work
rectangle "Compliance /\noutcome" as Outcome
rectangle "Change request" as Change

Driver --> Requirement
Requirement --> Decision
Decision --> Work
Work --> Outcome
Change --> Requirement
Outcome --> Change
@enduml
```

## Главный вопрос фазы
Как сделать так, чтобы требования не распались по фазам и не противоречили друг другу?

## Почему это не отдельная “последняя фаза”
Несмотря на нумерацию, Requirements Management не живёт в конце процесса. Это сквозной контур, который должен сопровождать весь ADM:
- в Phase A формулируются бизнес-драйверы и high-level constraints;
- в Phase B появляются process, capability и governance requirements;
- в Phase C и Phase D требования переводятся в data, application и technology language;
- в Phase E/F требования влияют на sequencing и переходные состояния;
- в Phase G/H появляются новые требования из реализации, эксплуатации и change requests.

Если этот контур слабый, организация быстро теряет traceability:
- никто уже не помнит, почему было принято архитектурное решение;
- NFR живут отдельно от product backlog;
- change requests спорят с “предыдущими договорённостями”, которые нигде не закреплены;
- delivery реализует одно, а стейкхолдеры ожидают другое.

## Что реально происходит в Requirements Management
### 1. Сбор и классификация требований
Требования бывают разными:
- business requirements;
- stakeholder concerns;
- functional needs;
- non-functional requirements;
- regulatory and legal constraints;
- operational requirements;
- migration and transition constraints.

Смысл не только в том, чтобы их перечислить, а в том, чтобы различать их тип и влияние на архитектуру.

### 2. Формирование baseline требований
Важно зафиксировать, что именно считается текущим набором требований. Иначе любые дальнейшие обсуждения превращаются в спор воспоминаний.

Baseline requirements нужны для:
- оценки изменений;
- impact analysis;
- управления scope;
- отслеживания конфликтов между требованиями.

### 3. Traceability между требованиями и решениями
Одно из главных качеств зрелой архитектурной работы - возможность провести цепочку:
- business driver;
- stakeholder need;
- architecture requirement;
- solution decision;
- work package;
- compliance check;
- post-implementation outcome.

Для техпродакта это особенно ценно, потому что позволяет связывать PRD, NFR, dependency map и migration logic.

### 4. Управление изменениями требований
Требования не статичны. По ходу цикла появляются:
- новые ограничения;
- уточнения от стейкхолдеров;
- сигналы из compliance и security;
- lessons learned из реализации;
- изменения стратегии.

Requirements Management должен не просто “добавлять новые пункты”, а оценивать:
- что изменилось;
- на какие решения это влияет;
- нужен ли пересмотр архитектуры;
- какие артефакты надо обновить.

### 5. Repository и версия требований
Требования должны жить не в разрозненных чатах и презентациях, а в управляемом repository. Там важно видеть:
- текущую версию;
- историю изменений;
- связи с другими артефактами;
- владельца требования;
- статус и степень обязательности.

## Основные выходы
- Актуальный репозиторий требований.
- Traceability между требованиями, архитектурными решениями и изменениями.
- Основание для prioritization и impact analysis.

## Какие артефакты особенно важны
### Requirements repository
Единая точка, где требования видимы, версионируются и связаны с решениями.

### Requirement taxonomy
Нужно явно понимать, что является business requirement, а что NFR или operational constraint.

### Traceability matrix
Позволяет видеть цепочку от требования до реализации и обратно.

### Change log
Фиксирует, какие требования изменились и почему.

## На что должен смотреть техпродакт
- Связывать PRD, NFR, legal constraints и архитектурные решения в единую трассу.
- Не терять требования при переходе от discovery к solution и migration planning.
- Проверять, какие change requests действительно меняют архитектурные требования, а какие только implementation details.

Также важно:
- заранее отделять обязательные требования от предпочтений;
- следить, чтобы NFR имели owner и критерии проверки;
- не позволять одному и тому же требованию жить в нескольких версиях без master-source;
- понимать, когда изменение требования сдвигает весь architecture roadmap.

## Как это выглядит в реальной инициативе
Представь запуск платформы внутренних API для партнёров. В начале команда фиксирует:
- time-to-integrate партнёра;
- SLA;
- требования security и auditability;
- ограничения по data exposure;
- совместимость с legacy-каналами.

По ходу проекта возникают новые обстоятельства:
- legal требует дополнительные ограничения по логированию;
- один крупный партнёр просит другой authentication flow;
- operations настаивает на более строгих SLO;
- delivery обнаруживает, что часть функций legacy невозможно мигрировать в исходные сроки.

Без Requirements Management это быстро превращается в хаос и конфликт ожиданий. С ним команда видит:
- какие требования изменились;
- на какие фазы ADM это влияет;
- какие решения нужно пересмотреть;
- какие компромиссы допустимы и где.

## Где ошибаются
- Фрагментация требований по документам и командам.
- Потеря связи между изменением требования и изменением архитектуры.
- Отсутствие версии baseline, из-за чего спорят не о фактах, а о воспоминаниях.

Ещё типовые ошибки:
- NFR формулируются слишком абстрактно и потом не проверяются;
- один и тот же constraint дублируется в PRD, ADR и презентации с разными формулировками;
- repository существует, но не встроен в реальный процесс review и delivery;
- требования к migration и transition недооцениваются по сравнению с target-state requirements.

## Хорошие вопросы для контроля
- Где находится master-source требований по инициативе?
- Какие требования являются архитектурообразующими?
- Какие NFR имеют чёткие критерии проверки?
- Как change request меняет baseline требований?
- Что именно должно быть обновлено в repository после delivery или post-implementation review?

## Чек-лист качества
- Есть единый requirements repository.
- Требования классифицированы и имеют owner.
- Есть baseline и история изменений.
- Прослеживается связь между требованиями, решениями и delivery.
- NFR и migration constraints не теряются.
- Контур связан со всеми фазами ADM, а не существует отдельно.

## Предпосылки
- [[05 TOGAF и ADM - обзор]]

## Инфографика из презентации
![[Технический продакт-менеджмент/ВШЭ/Архитектура предприятия/_assets/slides/slide-25.png|900]]

## Связанные заметки
- [[06 Architecture Repository и Enterprise Continuum]]
- [[05.8 Phase G - Implementation Governance]]
- [[05.9 Phase H - Architecture Change Management]]
