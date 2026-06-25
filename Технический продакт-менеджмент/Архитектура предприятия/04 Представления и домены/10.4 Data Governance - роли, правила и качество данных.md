---
title: "10.4 Data Governance - роли, правила и качество данных"
kind: governance
module: "Представления и домены"
domain: data
learning_stage: core
pm_value: high
source_origin: "HSE / Совершенствование архитектуры предприятия"
source_pages: "3, 8, 50-54"
source_docs:
  - "_КрамаренкоАА_Совершенствование_архитектуры_предприятия_v1_04_20260522.pdf"
  - "Гайд_по_архитектуре (1).html"
  - "test answers: 2026-06-21"
depends_on:
  - "10 Домен данных - обзор"
related:
  - "10.5 DWH, MDM и аналитический контур"
  - "10.6 Data Contract, холодные и горячие данные"
status: evergreen
tags:
  - technical-product-management
  - enterprise-architecture
  - data-governance
  - data-quality
  - data-office
  - data
  - review
  - review/data
  - review/concepts
study_read: false
study_practiced: false
review_group: "Представления и домены"
review_interval_days: 0
completion_state_auto: not-started
---

# 10.4 Data Governance - роли, правила и качество данных

> [!summary]
> Data Governance - это не DWH и не ETL. Это управленческий слой: роли, правила, владельцы, глоссарий и контроль качества данных. Его задача - сделать данные управляемым активом, а не побочным продуктом приложений.

## Короткое определение

**Data Governance** - совокупность процессов, ролей и правил управления данными в организации.

Он отвечает на вопросы:
- кто владеет данными;
- как называются и трактуются бизнес-термины;
- какие правила моделирования и качества обязательны;
- кто принимает решения по спорным данным;
- как контролируется соблюдение правил.

## Схема Data Governance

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

rectangle "Business terms /\nGlossary" as Glossary
rectangle "Data Owners:\nрешения и ответственность" as Owner
rectangle "Data Stewards:\nконтроль правил\nи качества" as Steward
rectangle "Modeling rules /\nstandards" as Rules
rectangle "Data Quality:\nchecks / incidents /\nremediation" as Quality
rectangle "DWH / MDM /\nBI / ML consumers" as Consumers

Owner --> Glossary
Owner --> Rules
Steward --> Glossary
Steward --> Quality
Rules --> Consumers
Quality --> Consumers
@enduml
```

## Что входит в Data Governance

Обязательный экзаменационный минимум:
- ведение и развитие бизнес-глоссария;
- разработка правил моделирования;
- определение владельцев данных;
- управление качеством данных.

Расширенный смысл для архитектуры:
- единые определения сущностей и метрик;
- правила ownership и escalation;
- data quality thresholds;
- lineage и audit;
- политики доступа и использования;
- decision rights по изменениям модели данных.

## Экзаменационное уточнение из PDF

В PDF `тесты.pdf` на вопрос "В задачи Data Governance входят" правильным отмечен только вариант:
- ведение и развитие бизнес-глоссария.

Это не отменяет полной теории выше. Для понимания держи Data Governance шире: owners, правила моделирования, качество данных и глоссарий. Для конкретного PDF-вопроса отвечай по ключу: бизнес-глоссарий.

## Что не относится к Data Governance

Важно не смешивать governance с реализацией data platform.

Не относится к Data Governance:
- подключение источников данных;
- разработка ETL;
- визуализация данных;
- реализация физических моделей данных.

Эти работы могут выполняться Data Office или DWH-командой, но governance задаёт правила, владельцев и критерии качества, а не пишет pipeline вместо инженеров.

## Бизнес-глоссарий

**Бизнес-глоссарий** - единый справочник бизнес-терминов и их определений.

Он нужен, чтобы:
- "клиент", "активный клиент", "выручка", "заявка" означали одно и то же для бизнеса, аналитиков и IT;
- BI-отчёты не создавали несколько версий правды;
- DWH и MDM строились вокруг согласованных понятий;
- спорные определения имели владельца.

## Роли

### Data Owner

**Data Owner** - бизнес-владелец данных, отвечающий за их использование и качество.

Он принимает решения:
- какие данные считаются критичными;
- какие определения корректны;
- кто имеет право использовать данные;
- какой quality bar допустим для бизнес-процесса.

### Data Steward

**Data Steward** - ответственный за контроль качества и соблюдение правил работы с данными.

Он следит за тем, чтобы:
- определения из глоссария применялись одинаково;
- quality checks не были декоративными;
- инциденты качества разбирались;
- изменения данных проходили по правилам.

Короткая разница: Data Owner принимает решения, Data Steward контролирует выполнение правил.

## Data Governance vs DWH

| Data Governance | DWH |
| --- | --- |
| Управляет правилами | Управляет данными и загрузками |
| Определяет владельцев данных | Подключает источники |
| Ведёт глоссарий | Делает ETL/ELT и хранение |
| Задаёт quality policy | Готовит витрины данных |

Главная мысль: DWH может быть технически сильным и при этом порождать хаос, если нет governance. И наоборот: governance без работающего DWH останется политикой без исполнения.

## Что спросить на защите

- Кто Data Owner для ключевой сущности?
- Где закреплено бизнес-определение этой сущности?
- Кто проверяет качество и разбирает инциденты?
- Какие правила моделирования обязательны?
- Что произойдёт, если источник изменит смысл поля или схему?

## Связанные заметки

- [[10 Домен данных - обзор]]
- [[10.5 DWH, MDM и аналитический контур]]
- [[10.6 Data Contract, холодные и горячие данные]]
- [[13 Разбор тестов - ADM, Repository, ArchiMate и Data]]
