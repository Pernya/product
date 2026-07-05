---
title: "05.11 ADM в delivery - change, run, проекты, value streams и текущая деятельность"
kind: process
module: "TOGAF ADM"
domain: enterprise-architecture
learning_stage: applied
pm_value: high
source_origin: "HSE / Совершенствование архитектуры предприятия"
source_docs:
  - "2026-04-18__Совершенствование архитектуры предприятия__лекция__IT-ландшафт, инфраструктура и он-прем vs облако.txt"
  - "_КрамаренкоАА_Совершенствование_архитектуры_предприятия_v1_04_20260522.pdf"
depends_on:
  - "05 TOGAF и ADM - обзор"
  - "03.1 Architecture governance - комитет, стандарты, техдолг и exceptions"
related:
  - "05.8 Phase G - Implementation Governance"
  - "07 Переходная архитектура и roadmap изменений"
tags:
  - technical-product-management
  - enterprise-architecture
  - adm
  - delivery
  - change
  - value-stream
  - review
study_read: false
study_practiced: false
review_group: "TOGAF ADM"
review_interval_days: 0
completion_state_auto: not-started
---

# 05.11 ADM в delivery - change, run, проекты, value streams и текущая деятельность

> [!summary]
> ADM не живёт отдельно от delivery. В лекциях преподаватель связывает архитектуру с тремя каналами изменений: проектная деятельность, value streams и текущие модификации. Архитектура должна перехватывать не только крупные проекты, но и быстрые изменения, которые могут незаметно сломать target state.

## Change vs run

| Тип IT-деятельности | Что означает | Архитектурный риск |
| --- | --- | --- |
| Run | Поддержка, сопровождение пользователей, эксплуатация, работоспособность систем. | Drift из-за эксплуатационных обходных решений. |
| Change | Доработки, модификации, развитие систем, платформ и IT-ландшафта. | Несогласованные изменения ломают целевую архитектуру. |

Архитектор в лекционной логике особенно внимательно смотрит на `change`: именно там появляются новые зависимости, интеграции, данные, NFR и технические компромиссы.

## Три канала изменения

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

rectangle "Project activity:\nfixed start/end,\nbudget, scope" as Project
rectangle "Value stream:\nagile delivery,\nproduct backlog,\nquarter/month planning" as Stream
rectangle "Current activity:\nurgent stakeholder\nmodifications" as Current
rectangle "Architecture intake:\nconcept / target /\nconstraints / risks" as Intake
rectangle "Architecture Board:\napprove decision\nor exception" as Board
rectangle "Implementation Governance:\ncontrol realization" as Gov
rectangle "Repository:\ndecisions, exceptions,\npatterns" as Repo

Project --> Intake
Stream --> Intake
Current --> Intake
Intake --> Board
Board --> Gov
Gov --> Repo
Board --> Repo
@enduml
```

### Проекты

Проект имеет начало, конец, критерии завершения и ожидаемую ценность. Для архитектуры проект удобен тем, что у него есть формальный вход: scope, budget, stakeholders, documentation.

Риск: команда может начать проектный design раньше, чем прояснены baseline, target, constraints и affected domains.

### Value streams

Value stream - поток разработки вокруг продукта или capability. Он быстрее проекта и ближе к agile-ритму.

Риск: архитектурные решения могут раствориться в backlog, если нет регулярного review и понятных rules of engagement.

### Текущая деятельность

Это не run, если речь идёт о модификации под новую потребность. Стейкхолдер может попросить "быстро поправить", но изменение всё равно может затронуть архитектуру.

Риск: мелкие изменения накапливают drift сильнее, чем большой проект, потому что кажутся безопасными.

## Как ADM накладывается на delivery

| Delivery-ситуация | Что взять из ADM |
| --- | --- |
| Новая крупная инициатива | Phase A, B, C, D, E, F минимум в облегчённом виде. |
| Изменение в value stream | Лёгкий Architecture Vision, affected domains, constraints, architecture decision. |
| Срочная модификация | Быстрая проверка: не ломает ли target, data ownership, integration contract и NFR. |
| Переход на новую платформу | Baseline, target, gap, transition architecture, migration plan. |
| Исключение из стандарта | Phase G governance и запись exception в repository. |

## Architecture intake checklist

Перед тем как изменение попадёт в delivery, нужно зафиксировать:
- бизнес-драйвер;
- impacted capability;
- current state;
- target state;
- затронутые приложения;
- данные и owners;
- интеграции;
- инфраструктурные зависимости;
- NFR;
- возможный technical debt;
- критерии acceptance для архитектуры.

## Что это даёт техпродакту

Техпродакт не обязан "делать TOGAF целиком". Но он обязан понимать, когда продуктовая задача перестаёт быть локальной и становится архитектурным change.

Сигналы:
- меняется системная граница;
- появляются новые источники данных;
- появляется новая интеграция;
- меняется customer-facing SLA;
- затронуты security/compliance;
- нужно временное состояние между current и target.

Если есть хотя бы два сигнала, нужен architecture intake.

## Связанные заметки

- [[05 TOGAF и ADM - обзор]]
- [[03.1 Architecture governance - комитет, стандарты, техдолг и exceptions]]
- [[05.8 Phase G - Implementation Governance]]
- [[07 Переходная архитектура и roadmap изменений]]
- [[11 Практика техпродакта - как работать с архитектурой]]

