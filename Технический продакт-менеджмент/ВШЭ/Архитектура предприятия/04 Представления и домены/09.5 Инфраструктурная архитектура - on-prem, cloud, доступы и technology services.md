---
title: "09.5 Инфраструктурная архитектура - on-prem, cloud, доступы и technology services"
kind: domain
module: "Представления и домены"
domain: technology
learning_stage: applied
pm_value: high
source_origin: "HSE / Совершенствование архитектуры предприятия"
source_pages: "89-97"
source_docs:
  - "_КрамаренкоАА_Совершенствование_архитектуры_предприятия_v1_04_20260522.pdf"
  - "2026-04-18__Совершенствование архитектуры предприятия__лекция__IT-ландшафт, инфраструктура и он-прем vs облако.txt"
  - "2026-04-11__Совершенствование архитектуры предприятия__семинар__Практика по ArchiMate и типам отношений в моделях.txt"
depends_on:
  - "09.4 IT landscape - front, middle, back и technology layer"
related:
  - "08.4 ArchiMate relationship playbook - элементы, связи и ошибки"
tags:
  - technical-product-management
  - enterprise-architecture
  - infrastructure
  - technology-layer
  - cloud
  - on-prem
  - review
study_read: false
study_practiced: false
review_group: "Представления и домены"
review_interval_days: 0
completion_state_auto: not-started
---

# 09.5 Инфраструктурная архитектура - on-prem, cloud, доступы и technology services

> [!summary]
> Инфраструктурная архитектура отвечает на вопрос, на чём и какими технологическими сервисами работает application landscape. В курсе это нужно не как "серверы ради серверов", а как связь приложений, доступов, надёжности, безопасности, backup и scalability.

## Что входит в infrastructure layer

| Объект | Смысл | ArchiMate |
| --- | --- | --- |
| Сервер / кластер | Вычислительный ресурс для размещения приложений. | Node / Device |
| Системное ПО | Runtime, ОС, СУБД, application server, Kubernetes. | System Software |
| Сеть | LAN, VPN, WAN, сегменты, каналы связи. | Communication Network |
| Backup | Резервное копирование и восстановление. | Technology Service + Artifact |
| SSO / IAM | Единый вход, управление доступами. | Technology Service |
| Monitoring / logging | Наблюдаемость и диагностика. | Technology Service |
| Сетевой доступ к источнику | Условие подключения данных или интеграции. | Technology Service / Network |

## On-prem vs cloud

| Критерий | On-prem | Cloud |
| --- | --- | --- |
| Скорость масштабирования | Медленнее, зависит от закупок и capacity. | Быстрее, ресурсы можно докупить сервисно. |
| Контроль | Больше локального контроля. | Больше зависимости от provider. |
| CapEx/OpEx | Больше капитальных затрат. | Больше операционной модели оплаты. |
| Compliance | Часто проще объяснить регулятору. | Требует проверки юрисдикции, данных и контракта. |
| Эксплуатация | Нужны сильные внутренние компетенции. | Часть ответственности у провайдера. |
| Vendor lock-in | Ниже на уровне provider, но выше на legacy. | Может быть высоким из-за managed services. |

## Technology services в модели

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

rectangle "Application:\nCRM / WMS /\nRouting / Status" as Apps
rectangle "Node:\napp cluster" as Node
rectangle "System Software:\nLinux / DB /\nKubernetes" as SW
rectangle "Communication Network:\nLAN / VPN /\nDMZ" as Net
rectangle "Technology Service:\nSSO / IAM" as SSO
rectangle "Technology Service:\nBackup / restore" as Backup
rectangle "Technology Service:\nMonitoring /\nlogging" as Mon
rectangle "Artifact:\nbackup snapshot /\ncontainer image" as Artifact

Node --> Apps : hosts
SW --> Node : runtime
Net --> Node : connects
SSO --> Apps : serves
Backup --> Apps : serves
Mon --> Apps : serves
Backup --> Artifact : produces
@enduml
```

## Как не путать application и infrastructure

| Если говорим про... | Это скорее |
| --- | --- |
| CRM, WMS, routing service, courier app | Application Component |
| Сервер, VM, Kubernetes node, cluster | Node / Device |
| PostgreSQL как СУБД/runtime | System Software |
| Данные заявки | Data Object |
| Backup snapshot | Artifact |
| Backup capability как услуга | Technology Service |

## Доступы к источникам и системам

Из PDF по data-source lifecycle видно, что подключение к источнику требует не только "знать таблицу". Нужно обеспечить:
- сетевой доступ;
- доступ к СУБД;
- учётную запись или сервисную учётку;
- права чтения/записи;
- API credentials, если источник API;
- проверку маршрута между средами;
- журналирование и контроль действий.

Это инфраструктурная часть data architecture.

## Вопросы к infrastructure layer на защите

- Где размещаются ключевые приложения?
- Какая сеть связывает front, middle и back?
- Как устроен SSO/IAM?
- Где backup и restore path?
- Есть ли monitoring/logging для критичных компонентов?
- Какие компоненты on-prem, cloud или hybrid?
- Какие технологические сервисы обслуживают application layer?
- Как инфраструктура поддерживает KPI: скорость, доступность, безопасность, масштабируемость?

## Типовые ошибки

- Рисовать сервер как приложение.
- Показывать приложение без runtime.
- Не показывать SSO, backup и monitoring, хотя они критичны.
- Не объяснять, почему выбран cloud или on-prem.
- Не связывать инфраструктуру с требованиями и KPI.
- Делать technology layer отдельной картинкой без связи с application components.

## Связанные заметки

- [[09.4 IT landscape - front, middle, back и technology layer]]
- [[09.7 Technology radar - стандарты, lifecycle технологий и импортозамещение]]
- [[08.4 ArchiMate relationship playbook - элементы, связи и ошибки]]
- [[10.7 Data source lifecycle - требования, доступы, тестирование, SCD, push-pull]]
- [[15 Защита ДЗ - типовые вопросы и критерии качества]]
