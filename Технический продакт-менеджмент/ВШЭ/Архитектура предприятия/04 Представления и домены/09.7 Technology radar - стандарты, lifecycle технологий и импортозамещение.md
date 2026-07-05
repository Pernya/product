---
title: "09.7 Technology radar - стандарты, lifecycle технологий и импортозамещение"
kind: domain
module: "Представления и домены"
domain: technology
learning_stage: applied
pm_value: high
source_origin: "HSE / Совершенствование архитектуры предприятия"
source_pages: "41-42, 91, 96-97"
source_docs:
  - "_КрамаренкоАА_Совершенствование_архитектуры_предприятия_v1_04_20260522.pdf"
  - "2026-05-12__Совершенствование архитектуры предприятия__лекция__Роли CxO, TOGAF, data governance и корпоративная архитектура.txt"
  - "2026-04-18__Совершенствование архитектуры предприятия__лекция__IT-ландшафт, инфраструктура и он-прем vs облако.txt"
depends_on:
  - "03.1 Architecture governance - комитет, стандарты, техдолг и exceptions"
  - "09.5 Инфраструктурная архитектура - on-prem, cloud, доступы и technology services"
related:
  - "05.11 ADM в delivery - change, run, проекты, value streams и текущая деятельность"
tags:
  - technical-product-management
  - enterprise-architecture
  - technology-radar
  - infrastructure
  - governance
  - review
study_read: false
study_practiced: false
review_group: "Представления и домены"
review_interval_days: 0
completion_state_auto: not-started
---

# 09.7 Technology radar - стандарты, lifecycle технологий и импортозамещение

> [!summary]
> Technology radar - это инструмент architecture governance: он помогает управлять стеком технологий, снижать хаос выбора, фиксировать lifecycle технологий и заранее видеть риски импортозамещения, поддержки и инфраструктуры.

## Зачем нужен technology radar

На лекции radar был объяснён как способ на уровне бизнеса управлять спектром технологий и их применением. Это не просто красивая картинка с логотипами. Для enterprise architecture radar отвечает на вопросы:

- какие технологии можно использовать;
- какие технологии только оцениваются;
- какие технологии нужно ограничить;
- какие технологии выводятся из эксплуатации;
- какие решения являются стандартом компании;
- где накапливается technological debt.

Technology radar связан с [[03.1 Architecture governance - комитет, стандарты, техдолг и exceptions]]: architecture board не только согласует отдельные решения, но и пересматривает стандарты, шаблоны, типовые решения и технологический радар.

## Radar как governance loop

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

rectangle "Technology intake:\nnew tool, platform,\nframework, vendor" as Intake
rectangle "Assessment:\nfit, risks, cost,\nsecurity, skills" as Assess
rectangle "Radar decision:\nadopt / trial /\nassess / hold" as Decision
rectangle "Standards:\npatterns, templates,\nreference solutions" as Standards
rectangle "Delivery usage:\nprojects, value streams,\nrun changes" as Usage
rectangle "Feedback:\nincidents, debt,\nlock-in, migration" as Feedback
rectangle "Architecture Board:\nreview and update" as Board

Intake --> Assess
Assess --> Decision
Decision --> Standards
Standards --> Usage
Usage --> Feedback
Feedback --> Board
Board --> Decision
Board --> Standards
@enduml
```

## Типовая структура radar

Единого обязательного стандарта нет, но часто используются:

- сектора: backend, frontend, data, infrastructure, security, integration, observability;
- кольца: adopt, trial, assess, hold;
- временной горизонт: now, next, later;
- risk level: low, medium, high;
- owner: кто отвечает за позицию технологии;
- decision date: когда пересматривать.

Для учебной модели достаточно показать не сам круг, а таблицу решений, если круг перегружает работу.

## Кольца radar

| Кольцо | Смысл | Как использовать в архитектуре |
| --- | --- | --- |
| Adopt | Разрешено и рекомендовано. | Можно закладывать в target architecture и стандарты. |
| Trial | Разрешено в пилотах и ограниченных сценариях. | Нужны критерии успеха и план масштабирования. |
| Assess | Изучается, но не является стандартом. | Нельзя строить critical path без отдельного согласования. |
| Hold | Не использовать в новых решениях. | Нужен migration или exception, если технология уже есть. |

## Что заносить в radar

| Категория | Примеры |
| --- | --- |
| Языки и frameworks | Java, Go, Python, React, Spring, .NET. |
| Data stack | PostgreSQL, ClickHouse, Kafka, Spark, DWH platform, MDM tool. |
| Infrastructure | Kubernetes, Docker, VM platform, cloud provider, backup platform. |
| Security | SSO/IAM, secrets management, DLP, SIEM, crypto tools. |
| Integration | API Gateway, ESB, broker, ETL/ELT tools. |
| Observability | logging, tracing, metrics, alerting, APM. |

## Импортозамещение и lifecycle

Лекционный пример с оборудованием Cisco и ЦОД показывает важную мысль: инфраструктурный риск может быть скрыт до тех пор, пока vendor support работает. Когда vendor уходит или оборудование нельзя заменить, проблема становится архитектурной, а не только эксплуатационной.

Что нужно проверять:

- есть ли vendor support;
- есть ли запасные части или альтернативные поставщики;
- можно ли мигрировать на другое оборудование или cloud;
- какие есть требования к ЦОД: охлаждение, электропитание, влажность, пожарная безопасность;
- есть ли план репатриации или миграции;
- какой RTO/RPO при отказе;
- какие технологии уже должны быть в hold.

## Technology radar и technology debt

Debt возникает, если:

- технология находится в hold, но продолжает использоваться в новых решениях;
- технология не поддерживается vendor-ом;
- нет компетенций сопровождения;
- технология нарушает security/compliance standard;
- migration path не определён;
- exception не зафиксирован.

Управляемый debt должен иметь owner, риск, срок жизни, компенсирующие меры и план закрытия.

## Как связать radar с ADM

| ADM-фаза | Как radar помогает |
| --- | --- |
| Preliminary | Задаёт стандарты и допустимые технологии. |
| Phase A | Помогает оценить feasibility и ограничения видения. |
| Phase C | Ограничивает application/data choices. |
| Phase D | Определяет technology architecture и platform options. |
| Phase E/F | Помогает выбрать migration path и work packages. |
| Phase G | Проверяет, что реализация соответствует стандартам. |
| Phase H | Обновляет radar по результатам incidents, changes, market shifts. |

## Мини-шаблон radar decision

| Поле | Что писать |
| --- | --- |
| Technology | Название технологии или platform. |
| Sector | Data, application, infrastructure, security и т.д. |
| Ring | Adopt, trial, assess, hold. |
| Reason | Почему такой статус. |
| Owner | Кто отвечает за решение. |
| Constraints | Где применять нельзя. |
| Review date | Когда пересмотреть. |
| Migration impact | Что делать с existing usage. |

## Вопросы для защиты

- Почему эта технология допустима в target architecture?
- Есть ли она в technology radar?
- Это стандарт, pilot или exception?
- Какой vendor/support risk?
- Есть ли migration path, если technology попадёт в hold?
- Какие RTO/RPO и DR-требования зависят от этой технологии?
- Как это связано с technology services: SSO, backup, monitoring, logging?

## Связанные заметки

- [[03.1 Architecture governance - комитет, стандарты, техдолг и exceptions]]
- [[05.11 ADM в delivery - change, run, проекты, value streams и текущая деятельность]]
- [[09.5 Инфраструктурная архитектура - on-prem, cloud, доступы и technology services]]
- [[15 Защита ДЗ - типовые вопросы и критерии качества]]
