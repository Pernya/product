---
title: 40 ITSM и ITIL - сервисное управление и процессы
kind: framework
module: Эксплуатация и сервис-менеджмент
domain: software-engineering
learning_stage: advanced
pm_value: high
source_pages: ''
source_docs:
- Терминология - Основы разработки ПО.xlsx
depends_on:
- 01 SDLC - жизненный цикл разработки ПО
related:
- 32 DevOps, CI-CD и операционная готовность
status: evergreen
mastery: understood
date_created: 2026-04-19
tags:
- technical-product-management
- software-engineering
- itsm
- itil
- review
- review/software-engineering
- review/concepts
study_read: false
study_practiced: false
review_group: Эксплуатация и сервис-менеджмент
review_interval_days: 0
completion_state_auto: not-started
---

# 40 ITSM и ITIL - сервисное управление и процессы

> [!summary]
> `ITSM` описывает, как организация управляет ИТ-услугами как системой процессов. `ITIL` — это библиотека практик, которая подсказывает, как выстраивать эти процессы. Для техпродакта это язык поддержки, эксплуатации и зрелости сервиса.

## Схема service management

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

rectangle "Service desk /\nrequest intake" as Desk
rectangle "Incident\nmanagement" as Incident
rectangle "Problem\nmanagement" as Problem
rectangle "Change\nmanagement" as Change
rectangle "Release\nmanagement" as Release
rectangle "Service\nstability" as Service

Desk --> Incident
Desk --> Change
Incident --> Problem
Change --> Release
Release --> Service
Problem --> Change
@enduml
```

## Разница между ITSM и ITIL
### ITSM
В твоей терминологии: процессная модель управления ИТ-услугами. Это ответ на вопрос `как вообще организовано service management`.

Обычно включает:
- service desk;
- request management;
- incident management;
- problem management;
- SLA;
- конфигурации и CMDB;
- изменения и релизы.

### ITIL
В твоей терминологии: библиотека практик и процессов ИТ-услуг. Это ответ на вопрос `какие практики и контуры обычно применяют`.

Ключевая идея:
- ITSM — подход;
- ITIL — один из наиболее известных наборов практик внутри этого подхода.

## Базовые процессы, которые нужно знать
### Incident Management
Цель: как можно быстрее восстановить сервис.

Вопросы:
- что сломалось;
- какой impact;
- какой priority;
- кто on-call;
- как вернуть работу быстро.

### Problem Management
Цель: найти корневую причину повторяющихся инцидентов.

Пример:
- incident = `API недоступно`;
- problem = `неправильная миграция и нехватка соединений к БД`.

### Change Management
Контролирует изменения:
- что меняем;
- какой риск;
- кто согласует;
- как откатываемся;
- когда окно изменений.

### Release Management
Управляет выпуском новой версии и координацией релиза.

### Request Fulfilment
Обрабатывает стандартные запросы:
- доступы;
- роли;
- настройка окружения;
- новые интеграции.

## Как это связано с DevOps
- DevOps ускоряет delivery.
- ITSM/ITIL удерживают управляемость сервиса.

Зрелая организация не выбирает одно против другого. Она соединяет:
- скорость;
- безопасность;
- повторяемость;
- ответственность.

## Как это связано с продуктом
Если продукт обещает SLA, то без сервисных процессов это обещание ничем не подкреплено.

Для техпродакта важно:
- понимать стоимость инцидентов;
- знать, что релиз несёт operational risk;
- держать связь между roadmap и change calendar;
- учитывать, что support и эксплуатация тоже потребляют ресурс команды.

## Что повторять
- incident vs problem
- change vs release
- SLA / SLO / service desk
- request management
- CMDB / configuration management
