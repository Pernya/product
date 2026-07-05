---
title: "02 Покрытие источников - PDF и расшифровки"
kind: source-map
module: "Навигация"
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_origin: "HSE / Совершенствование архитектуры предприятия"
source_docs:
  - "_КрамаренкоАА_Совершенствование_архитектуры_предприятия_v1_04_20260522.pdf"
  - "HSE seminar transcripts 2026-04-04..2026-06-15"
depends_on:
  - "01 Источник и контекст"
tags:
  - technical-product-management
  - enterprise-architecture
  - source-coverage
  - learning-map
---

# 02 Покрытие источников - PDF и расшифровки

> [!summary]
> Эта заметка закрывает проблему "материалы есть, но непонятно, что уже перенесено". Здесь видно, какие страницы PDF и какие расшифровки во что превращены в vault.

## Объём источников

| Источник | Объём | Что важно |
| --- | ---: | --- |
| `_КрамаренкоАА_Совершенствование_архитектуры_предприятия_v1_04_20260522.pdf` | 98 страниц | Полная презентация курса: основы, роли, TOGAF, repository, applications, data, infrastructure. |
| `Крамаренко - Совершенствование архитектуры предприятия.pdf` | 39 страниц | Ранний срез презентации, уже разложен по базовым notes. |
| `ВЫДЕРЖКА ИЗ НОТАЦИИ ARCHIMATE...pdf` | 11 страниц | Нотация ArchiMate и визуальные элементы. |
| `тесты.pdf` | 16 страниц | Экзаменационные тесты 1-4 с ключами ответов. |
| 10 HSE расшифровок | около 124 тыс. слов | Живые объяснения, критерии ДЗ, замечания преподавателя, кейс доставки, практические ArchiMate-модели. |

## Карта импорта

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

rectangle "PDF 1-19:\nEA basics, roles,\ndomains" as P1
rectangle "PDF 20-31:\nADM phases" as P2
rectangle "PDF 32-36:\nRepository,\nContinuum, views" as P3
rectangle "PDF 37-44:\nApplications,\nIT landscape,\ntech radar" as P4
rectangle "PDF 45-88:\nData lifecycle,\nDWH, access,\ntesting, SCD" as P5
rectangle "PDF 89-97:\nInfrastructure\nlayer" as P6
rectangle "Transcripts:\nArchiMate practice,\nHW defense,\ncase delivery" as TR

rectangle "03.1 Governance" as N1
rectangle "05.11 ADM in delivery" as N2
rectangle "08.4 Relationship\nplaybook" as N3
rectangle "08.5 Motivation /\nSWOT / KPI" as N4
rectangle "08.6 Capability\nroadmap" as N5
rectangle "09.5 Infrastructure" as N6
rectangle "10.7 Data source\nlifecycle" as N7
rectangle "14 Case delivery" as N8
rectangle "15 HW defense" as N9
rectangle "09.6 App styles" as N10
rectangle "09.7 Tech radar" as N11
rectangle "10.8 Data modeling" as N12
rectangle "16 Defense mistakes" as N13

P1 --> N1
P2 --> N2
P3 --> N3
P4 --> N6
P4 --> N10
P4 --> N11
P5 --> N7
P5 --> N12
P6 --> N6
P6 --> N11
TR --> N3
TR --> N4
TR --> N5
TR --> N8
TR --> N9
TR --> N10
TR --> N11
TR --> N12
TR --> N13
@enduml
```

## PDF coverage

| Страницы | Содержание | Куда перенесено |
| --- | --- | --- |
| 1-4 | План курса, оценивание, контрольные мероприятия | [[01 Источник и контекст]], [[15 Защита ДЗ - типовые вопросы и критерии качества]] |
| 5-13 | Что такое архитектура, архитектор, IT/Data Office, управление архитектурой | [[02 Архитектура предприятия - базовые понятия]], [[03 Роли архитектора и operating model]], [[03.1 Architecture governance - комитет, стандарты, техдолг и exceptions]] |
| 14 | Карта бизнес-возможностей | [[08.3 Business capabilities, value streams и capability map]], [[08.6 Capability map и дорожная карта развития по кейсу доставки]] |
| 15-31 | TOGAF, ADM, Preliminary, A-H, Requirements Management | [[05 TOGAF и ADM - обзор]], [[05.11 ADM в delivery - change, run, проекты, value streams и текущая деятельность]] |
| 32-33 | Architecture Repository и Enterprise Continuum | [[06 Architecture Repository и Enterprise Continuum]], [[03.1 Architecture governance - комитет, стандарты, техдолг и exceptions]] |
| 34 | Пример неоптимизированного процесса заключения договоров | [[14 Практикум ОО Доставка - от целей до инфраструктуры]] |
| 35-36 | 4+1 и Zachman | [[08 Модели представления архитектуры]] |
| 37-44 | Домен приложений, IT landscape, front/middle/back, радар технологий | [[09.4 IT landscape - front, middle, back и technology layer]], [[09.5 Инфраструктурная архитектура - on-prem, cloud, доступы и technology services]], [[09.6 Application architecture - монолит, модульная, микросервисы и гибрид]], [[09.7 Technology radar - стандарты, lifecycle технологий и импортозамещение]] |
| 45-61 | Домен данных, Data Office, DWH, MDM, предметные области данных | [[10 Домен данных - обзор]], [[10.4 Data Governance - роли, правила и качество данных]], [[10.5 DWH, MDM и аналитический контур]], [[10.8 Data modeling - концептуальная, логическая, физическая модели и цифровые двойники]] |
| 62-88 | Сбор данных, источники, доступы, тестирование, моделирование, SCD, push/pull | [[10.7 Data source lifecycle - требования, доступы, тестирование, SCD, push-pull]] |
| 89-97 | Домен инфраструктуры и technology layer | [[09.5 Инфраструктурная архитектура - on-prem, cloud, доступы и technology services]], [[09.7 Technology radar - стандарты, lifecycle технологий и импортозамещение]], [[09.4 IT landscape - front, middle, back и technology layer]] |
| 98 | Финальный слайд | [[01 Источник и контекст]] |

## Расшифровки coverage

| Дата | Тип | Главные темы | Куда перенесено |
| --- | --- | --- | --- |
| 2026-04-04 | лекция | TOGAF, ADM, связь с ArchiMate, роль архитектора, монолит/модульная/микросервисная архитектура, ЦОД/Cisco example | [[05 TOGAF и ADM - обзор]], [[05.11 ADM в delivery - change, run, проекты, value streams и текущая деятельность]], [[09.6 Application architecture - монолит, модульная, микросервисы и гибрид]], [[09.7 Technology radar - стандарты, lifecycle технологий и импортозамещение]] |
| 2026-04-04 | семинар | IT-руководители, current/target, применение TOGAF/ArchiMate | [[03 Роли архитектора и operating model]], [[14 Практикум ОО Доставка - от целей до инфраструктуры]] |
| 2026-04-11 | семинар | Практика ArchiMate, relationships, серверы, SSO, backup | [[08.4 ArchiMate relationship playbook - элементы, связи и ошибки]], [[09.5 Инфраструктурная архитектура - on-prem, cloud, доступы и technology services]] |
| 2026-04-18 | лекция | Change/run, architecture board, IT landscape, front/middle/back, client-server, containers, on-prem/cloud, technology radar | [[03.1 Architecture governance - комитет, стандарты, техдолг и exceptions]], [[05.11 ADM в delivery - change, run, проекты, value streams и текущая деятельность]], [[09.4 IT landscape - front, middle, back и technology layer]], [[09.6 Application architecture - монолит, модульная, микросервисы и гибрид]], [[09.7 Technology radar - стандарты, lifecycle технологий и импортозамещение]] |
| 2026-04-25 | семинар | SWOT, мотивационная модель, принцип/требование/constraint | [[08.5 Motivation model, SWOT, дерево целей и KPI]] |
| 2026-05-12 | лекция | CxO, TOGAF, Data Governance, capability, enterprise architecture, technology radar | [[03.1 Architecture governance - комитет, стандарты, техдолг и exceptions]], [[08.6 Capability map и дорожная карта развития по кейсу доставки]], [[10.4 Data Governance - роли, правила и качество данных]], [[09.7 Technology radar - стандарты, lifecycle технологий и импортозамещение]] |
| 2026-05-16 | семинар | KPI, motivation layer, ArchiMate relations | [[08.5 Motivation model, SWOT, дерево целей и KPI]], [[08.4 ArchiMate relationship playbook - элементы, связи и ошибки]] |
| 2026-05-23 | семинар | Capability Map, roadmap, MDM, SCD, push/pull | [[08.6 Capability map и дорожная карта развития по кейсу доставки]], [[10.7 Data source lifecycle - требования, доступы, тестирование, SCD, push-pull]] |
| 2026-05-30 | семинар | Продвинутое моделирование ArchiMate, оценка KPI | [[08.4 ArchiMate relationship playbook - элементы, связи и ошибки]], [[08.5 Motivation model, SWOT, дерево целей и KPI]] |
| 2026-06-15 | семинар | Защита ДЗ, замечания, вопросы по реализации целей, source of truth, data security, driver vs goal | [[15 Защита ДЗ - типовые вопросы и критерии качества]], [[16 Разбор защит ДЗ - реальные вопросы и ошибки студентов]], [[14 Практикум ОО Доставка - от целей до инфраструктуры]] |

## Что ещё осталось на будущие проходы

- Дополнительно разобрать все защиты 2026-06-15 по каждому студенту, если понадобится персональный чек-лист ошибок. Общие паттерны уже вынесены в [[16 Разбор защит ДЗ - реальные вопросы и ошибки студентов]].
- Вытащить из PDF все слайды 89-97 как отдельные изображения, если нужно визуальное покрытие infrastructure layer.
- Сформировать `.archimate` practice-модель по кейсу доставки, если Archi MCP будет доступен.
