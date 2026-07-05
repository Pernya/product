---
title: "09.4 IT landscape - front, middle, back и technology layer"
kind: framework
module: "Представления и домены"
domain: enterprise-architecture
learning_stage: core
pm_value: high
source_pages: "HSE lectures 2026-04-18 and 2026-05-12"
depends_on:
  - "09 Домен приложений"
  - "05.5 Phase D - Technology Architecture"
  - "08.1 ArchiMate - нотация, слои и отношения"
tags:
  - technical-product-management
  - enterprise-architecture
  - it-landscape
  - technology-architecture
  - archimate
  - review
  - review/enterprise-architecture
  - review/concepts
study_read: false
study_practiced: false
review_group: "Представления и домены"
review_interval_days: 0
completion_state_auto: not-started
---

# 09.4 IT landscape - front, middle, back и technology layer

> [!summary]
> IT-ландшафт показывает, какие системы взаимодействуют с клиентом, какие обрабатывают запросы за фронтом и какие поддерживают операции в back-office. Technology layer объясняет, на какой инфраструктуре всё это работает: узлы, сети, системное ПО, артефакты и технологические сервисы.

## Front, middle, back

Разделение смотрится с позиции клиента, а не сотрудника компании.

| Слой | Что это | Примеры |
| --- | --- | --- |
| Front | Система или канал, где клиент или внешний пользователь напрямую взаимодействует с организацией. | Мобильное приложение клиента, сайт, банкомат, клиентский портал. |
| Middle | Контур сразу за фронтом, который первым обрабатывает запрос, оркестрирует процесс или обеспечивает клиентский сценарий. | CRM, order management, routing, status service, API gateway, orchestration layer. |
| Back | Системы, поддерживающие операции, учёт, финансы, склад, кадровый контур и аналитический фундамент. | ERP, бухгалтерия, WMS, HR, DWH, MDM, документооборот. |

## Почему это важно

Если не разделять front/middle/back:
- фронтальные обещания делаются без понимания back-office ограничений;
- middle превращается в неявный "комбайн";
- back-office системы начинают обслуживать клиентский real-time сценарий, к которому не готовы;
- сложно понять, где latency, ownership и reliability risk.

## Пример IT-ландшафта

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

package "Front" {
  rectangle "Клиентское\nмобильное приложение" as ClientApp
  rectangle "Мобильное приложение\nкурьера" as CourierApp
}

package "Middle" {
  rectangle "CRM" as CRM
  rectangle "Order / routing\nservice" as Routing
  rectangle "Status service" as Status
}

package "Back" {
  rectangle "WMS" as WMS
  rectangle "ERP / бухгалтерия" as ERP
  rectangle "DWH / BI" as DWH
  rectangle "MDM" as MDM
}

ClientApp --> CRM : заявка
CRM --> Routing : заказ на доставку
Routing --> CourierApp : маршрут
Routing --> WMS : складская операция
CRM --> Status : статус заявки
Status --> ClientApp : обновление статуса
CRM --> MDM : клиентский профиль
CRM --> DWH : события и факты
WMS --> DWH : операции склада
ERP --> DWH : финансы
@enduml
```

## Technology layer

Application landscape отвечает на вопрос "какие системы".

Technology layer отвечает на вопрос "на чём они работают и какими технологическими сервисами обеспечены".

| Элемент ArchiMate | Смысл | Пример |
| --- | --- | --- |
| Node | Вычислительный или физический ресурс, который размещает или взаимодействует с другими ресурсами. | Кластер серверов бизнес-приложений, кластер DWH. |
| Device | Физический ИТ-ресурс. | Сервер, терминал, касса, устройство пожаротушения. |
| System Software | ПО, которое создаёт среду выполнения. | Linux, PostgreSQL, Kubernetes, application server. |
| Communication Network | Сеть передачи данных. | LAN, WAN, VPN, corporate network. |
| Technology Service | Явно предоставляемое технологическое поведение. | SSO, backup, logging, monitoring, hosting. |
| Artifact | Развёртываемый или эксплуатационный артефакт. | Конфигурация, exe, docker image, backup snapshot. |

## Пример technology layer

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

rectangle "Application components:\nCRM, WMS, Routing" as Apps
rectangle "Node:\nbusiness app cluster" as Node
rectangle "System software:\nLinux + DB + app server" as Software
rectangle "Technology service:\nSSO" as SSO
rectangle "Technology service:\nBackup" as Backup
rectangle "Communication network:\nLAN / VPN" as Network
rectangle "Artifact:\nbackup snapshot\nor config" as Artifact

Node --> Apps : hosts / assignment
Software --> Node : runtime environment
Node --> SSO : realizes
Node --> Backup : realizes
SSO --> Apps : serving
Backup --> Apps : serving
Network --> Node : association
Backup --> Artifact : produces
@enduml
```

## On-prem vs cloud

| Вариант | Плюсы | Риски |
| --- | --- | --- |
| On-prem | Контроль, регуляторная ясность, локальная эксплуатация, предсказуемость доступа. | CapEx, долгий provisioning, дефицит компетенций, сложность масштабирования. |
| Cloud | Быстрое масштабирование, сервисная модель, меньше инфраструктурной рутины. | Vendor lock-in, compliance, стоимость при росте нагрузки, вопросы по данным. |
| Hybrid | Можно оставить критичное on-prem, а масштабируемое вынести в cloud. | Сложность сетей, identity, monitoring, data movement и governance. |

## Экзаменационное определение IT-инфраструктуры

В тесте правильными отмечены две эквивалентные формулировки:
- совокупность программных и аппаратных средств, позволяющих эффективно функционировать всем используемым в работе ИТ-системам;
- совокупность аппаратных и программных средств, позволяющих эффективно функционировать всем используемым в работе ИТ-системам.

Смысл один: инфраструктура - это не оргструктура и не набор архитектурных схем, а техническая среда, на которой работают ИТ-системы.

## Вопросы к IT-ландшафту

- Где клиентский front?
- Какая система первой принимает запрос после front?
- Где расположен system of record?
- Какие системы являются middle, а какие back-office?
- Какие данные проходят через landscape и где они сохраняются?
- Какие технологические сервисы обязательны: SSO, backup, logging, monitoring?
- Что будет, если front вырос по нагрузке в 10 раз?
- Какие системы нельзя напрямую нагружать клиентским real-time сценарием?

## Частые ошибки

- Называть CRM front только потому, что с ней работает сотрудник.
- Рисовать фронтальный канал без middle-processing.
- Не показывать back-office, хотя он участвует в завершении процесса.
- Забывать технологические сервисы: backup, SSO, monitoring, logging.
- Путать Application Component и Node.
- Делать DWH частью real-time операционного middle без явного обоснования.

## Связанные заметки

- [[09 Домен приложений]]
- [[09.2 Integration patterns - API Gateway, брокеры, event-driven и enterprise integrations]]
- [[10.5 DWH, MDM и аналитический контур]]
- [[05.5 Phase D - Technology Architecture]]
- [[12 Практика ДЗ и экзамена - ArchiMate модели, отчёт и защита]]
- [[13 Разбор тестов - ADM, Repository, ArchiMate и Data]]
