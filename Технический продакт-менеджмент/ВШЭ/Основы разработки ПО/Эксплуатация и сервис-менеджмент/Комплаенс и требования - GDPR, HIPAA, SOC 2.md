---
title: 47 Комплаенс и требования - GDPR, HIPAA, SOC 2
kind: governance
module: Эксплуатация и сервис-менеджмент
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- 'roadmap: Enterprise Architecture и безопасность'
- Домашнее задание №8 18.04.2026 - модель угроз
source_origin: Central University
source_unit: HW08 / target-architecture
depends_on:
- 41 Моделирование угроз для веб-сервиса
- 46 Аутентификация, авторизация, OAuth 2.0, OIDC, JWT, SAML, SSO
related:
- 40 ITSM и ITIL - сервисное управление и процессы
- 44 SDLC, DevOps, ITSM и ITIL - единая операционная модель
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- compliance
- gdpr
- hipaa
- soc2
- governance
- software-engineering
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Эксплуатация и сервис-менеджмент
review_interval_days: 0
completion_state_auto: not-started
---

# 47 Комплаенс и требования - GDPR, HIPAA, SOC 2

> [!summary]
> Комплаенс для техпродакта - это не юрблок в конце проекта, а набор ограничений на продуктовые решения, схемы хранения данных, доступы, аудит, процессы change management и пост-релизный контроль. Если эти требования всплывают слишком поздно, продукт платит за это дорогой переделкой архитектуры.

## Схема compliance impact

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

rectangle "Regulatory /\ntrust framework:\nGDPR / HIPAA / SOC 2" as Framework
rectangle "Product design:\nfields / consent /\nuser rights" as Product
rectangle "Architecture:\nstorage / access /\naudit / encryption" as Architecture
rectangle "Processes:\nchange / incident /\naccess review / evidence" as Process
rectangle "Enterprise\ntrust / sales /\nrisk posture" as Trust

Framework --> Product
Framework --> Architecture
Framework --> Process
Product --> Trust
Architecture --> Trust
Process --> Trust
@enduml
```

## Зачем PM это знать
- требования к данным меняют дизайн фич;
- требования к логированию и аудиту меняют архитектуру;
- требования к доступам меняют identity model;
- требования к инцидентам и контролям меняют delivery process;
- enterprise-продажи часто останавливаются не на product fit, а на trust gap.

## Что надо различать
### GDPR
Фокус на персональных данных и правах субъекта данных.

PM должен помнить про:
- lawful basis;
- purpose limitation;
- data minimization;
- retention policy;
- право на удаление и доступ;
- экспорт данных;
- privacy by design.

### HIPAA
Фокус на защищённой медицинской информации и жёстком режиме доступа, аудита и обработки.

Даже если продукт не является чистым healthtech, похожая дисциплина нужна там, где:
- чувствительные данные;
- медицинский контент;
- интеграции с клиниками или insurance stack;
- высокий регуляторный риск.

### SOC 2
Не закон, а аудиторская рамка доверия по контролям:
- security;
- availability;
- confidentiality;
- processing integrity;
- privacy.

Для SaaS это часто язык enterprise-продаж и vendor review.

## Как это влияет на продукт
### На дизайн фич
Вопросы становятся такими:
- нужно ли нам собирать это поле вообще;
- на каком этапе пользователь даёт согласие;
- можно ли решить задачу агрегированными данными;
- кто сможет увидеть эти данные;
- как пользователь запросит удаление или экспорт.

### На архитектуру
Появляются требования:
- сегментация данных;
- encryption at rest и in transit;
- audit log;
- access reviews;
- retention jobs;
- backup policy;
- incident reporting;
- tenant isolation.

### На процессы
Нужно определить:
- кто approving owner изменений;
- как проходит onboarding/offboarding доступов;
- как документируются инциденты;
- как выглядит change log для чувствительных конфигураций;
- как проходит review сторонних интеграций.

## GDPR: что техпрод должен уметь проектировать
### Data inventory
Надо знать:
- какие персональные данные есть;
- где они хранятся;
- кто их читает;
- куда они передаются;
- сколько живут;
- как удаляются.

### Data minimization
Каждое новое поле должно отвечать на вопрос:
`зачем именно это поле нужно продукту и можно ли без него?`

### User rights
В продукте должен быть ответ на:
- доступ к данным;
- исправление;
- удаление;
- ограничение обработки;
- переносимость.

Если фича не умеет обслужить эти сценарии, privacy debt уже растёт.

## HIPAA: что важно понять даже вне healthtech
HIPAA полезно изучать как пример жёсткой дисциплины работы с чувствительными данными.

Там особенно важны:
- least privilege;
- строгий audit trail;
- контроль доступа по ролям;
- шифрование;
- процессы реагирования на утечки;
- vendor management.

Для PM это урок: чем чувствительнее данные, тем раньше нужно проектировать security boundary и операционный контур.

## SOC 2: взгляд техпродакта
SOC 2 не требует “конкретной базы данных” или “конкретного фреймворка”. Он спрашивает:
- какие у вас контроли;
- кто за них отвечает;
- как они доказуемо работают;
- как вы ловите и эскалируете нарушения.

С точки зрения продукта это означает, что нужны:
- документированные процессы;
- owner map;
- evidence collection;
- понятная история изменений;
- управляемый доступ;
- логирование и мониторинг.

## Где комплаенс ломает продукт, если не учтён заранее
- фича уже использует данные, которые нельзя было собирать;
- нет способа удалить данные из downstream-систем;
- B2B-клиент требует SSO и audit trail, а продукт не умеет;
- support видит слишком много;
- staging содержит реальные пользовательские данные;
- third-party tool тянет чувствительные события без достаточного review.

## Практический чек-лист для PM
- классифицированы ли данные по чувствительности;
- есть ли карта data flows;
- определены ли retention policy и legal basis;
- есть ли роли доступа и регулярные access review;
- понятно ли, где живёт audit log;
- можно ли выполнить deletion/export request;
- есть ли vendor review для внешних SaaS и API;
- известно ли, какие user journeys требуют privacy notice или consent;
- включены ли security/compliance требования в DoD и release review.

## Артефакты
- data inventory;
- data flow diagram;
- control matrix;
- access model;
- retention matrix;
- incident and escalation policy.

## Связанные заметки
- [[46 Аутентификация, авторизация, OAuth 2.0, OIDC, JWT, SAML, SSO]]
- [[41 Моделирование угроз для веб-сервиса]]
- [[40 ITSM и ITIL - сервисное управление и процессы]]
- [[44 SDLC, DevOps, ITSM и ITIL - единая операционная модель]]
