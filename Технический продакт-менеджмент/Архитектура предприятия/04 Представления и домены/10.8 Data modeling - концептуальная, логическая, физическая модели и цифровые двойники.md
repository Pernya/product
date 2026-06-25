---
title: "10.8 Data modeling - концептуальная, логическая, физическая модели и цифровые двойники"
kind: domain
module: "Представления и домены"
domain: data
learning_stage: applied
pm_value: high
source_origin: "HSE / Совершенствование архитектуры предприятия"
source_pages: "45-61, 90"
source_docs:
  - "_КрамаренкоАА_Совершенствование_архитектуры_предприятия_v1_04_20260522.pdf"
  - "2026-04-04__Совершенствование архитектуры предприятия__лекция__TOGAF ADM и связь с ArchiMate.txt"
  - "2026-04-18__Совершенствование архитектуры предприятия__лекция__IT-ландшафт, инфраструктура и он-прем vs облако.txt"
depends_on:
  - "10 Домен данных - обзор"
  - "10.4 Data Governance - роли, правила и качество данных"
  - "10.7 Data source lifecycle - требования, доступы, тестирование, SCD, push-pull"
related:
  - "10.2.2 Кимбалл, Инмон, Data Vault и Anchor Modeling"
tags:
  - technical-product-management
  - enterprise-architecture
  - data-modeling
  - data-architecture
  - digital-twin
  - review
study_read: false
study_practiced: false
review_group: "Представления и домены"
review_interval_days: 0
completion_state_auto: not-started
---

# 10.8 Data modeling - концептуальная, логическая, физическая модели и цифровые двойники

> [!summary]
> В PDF data domain включает физические данные, логические данные и цифровые двойники. В учебной работе это нужно разворачивать в уровни data modeling: conceptual, logical, physical, metadata и representation of real-world objects.

## Зачем это отдельно от DWH

DWH, MDM и ETL отвечают на вопрос "как данные хранятся и движутся". Data modeling отвечает на более ранний вопрос: что именно мы считаем данными, как называем сущности, какие у них связи, атрибуты, бизнес-смысл и физическая реализация.

Если этот слой пропустить, появляются типовые проблемы:

- разные системы называют одну сущность по-разному;
- один KPI считается несколькими способами;
- physical table принимается за бизнес-объект;
- MDM внедряется без понимания master entities;
- BI-витрина не воспроизводит бизнес-смысл.

## Карта уровней data modeling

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

rectangle "Business reality:\ncustomer, order,\nnetwork, contract" as Reality
rectangle "Conceptual model:\nentities and meaning" as Conceptual
rectangle "Logical model:\nattributes, keys,\nrelations, rules" as Logical
rectangle "Physical model:\ntables, columns,\nindexes, partitions" as Physical
rectangle "Metadata:\ndefinitions, lineage,\ntransformations, owners" as Metadata
rectangle "Digital twin:\nmodel of physical or\nbusiness object/process" as Twin
rectangle "Consumption:\nBI, DWH, ML,\noperational analytics" as Consumption

Reality --> Conceptual
Conceptual --> Logical
Logical --> Physical
Conceptual --> Twin
Logical --> Metadata
Physical --> Metadata
Metadata --> Consumption
Physical --> Consumption
Twin --> Consumption
@enduml
```

## Три основных уровня

| Уровень | Что фиксирует | Пример |
| --- | --- | --- |
| Концептуальная модель | Бизнес-сущности и смысловые связи без технических деталей. | Клиент, заказ, договор, врач, пациент, сеть, авария. |
| Логическая модель | Атрибуты, ключи, связи, бизнес-правила, cardinality, historization logic. | У клиента есть client_id, ФИО, сегмент, consent; заказ связан с клиентом и доставкой. |
| Физическая модель | Таблицы, поля, типы данных, индексы, partitions, storage engine, schema. | `dim_customer`, `fact_delivery`, `customer_id bigint`, индекс по `created_at`. |

## Метаданные

В лекции метаданные объяснялись как данные о данных: описание полей, смыслов, структуры и трансформаций.

Минимум метаданных для production:

- business definition;
- owner и steward;
- source system;
- physical table/field;
- allowed values;
- quality rule;
- lineage;
- transformation logic;
- refresh frequency;
- access constraints.

Метаданные нужны не для красоты каталога. Они позволяют ответить, откуда пришла цифра в отчёте и почему ей можно доверять.

## Цифровой двойник

Цифровой двойник - это data/model representation физического объекта, процесса или услуги.

Примеры:

- Госуслуги как цифровое представление офлайн-услуг.
- Модель теплосетей или электросетей.
- Модель бизнес-процесса банка для симуляции событий.
- Digital representation доставки: заказ, курьер, маршрут, статус, задержки.

В EA цифровой двойник важен потому, что он связывает physical reality, data model и decisioning. Это не просто "копия объекта", а модель, через которую можно наблюдать, анализировать и управлять реальным процессом.

## Как не путать уровни

| Ошибка | Почему плохо | Как исправить |
| --- | --- | --- |
| "Клиент" сразу рисуют как таблицу. | Теряется бизнес-смысл и ownership. | Сначала Business Object/Conceptual entity, затем Data Object/physical mapping. |
| Метаданные считают необязательными. | Невозможно объяснить lineage и качество. | Включить metadata в Data Governance и source lifecycle. |
| Логическую модель заменяют ERD из БД. | ERD показывает реализацию, но не всегда бизнес-правила. | Отделить conceptual/logical от physical. |
| Цифровой двойник называют dashboard. | Dashboard только показывает, но не моделирует объект/процесс. | Описать объект, состояние, события и rules. |

## Связь с ArchiMate

| Смысл | ArchiMate |
| --- | --- |
| Бизнесовая сущность: клиент, заказ, договор | `Business Object` |
| Данные в приложении или DWH | `Data Object` |
| Физический файл, backup, deployed data artifact | `Artifact` |
| Значение/смысл данных | `Meaning` |
| Требование к качеству или хранению | `Requirement` / `Constraint` |
| Управляющая роль | `Business Role` или `Stakeholder` |
| Процесс, который создаёт или меняет данные | `Business Process` / `Application Function` + `Access` |

## Пример для доставки

| Уровень | Пример |
| --- | --- |
| Conceptual | Клиент, заказ, курьер, адрес, маршрут, статус доставки. |
| Logical | Заказ имеет номер, канал, timestamps, статус; маршрут связан с курьером и точками доставки. |
| Physical | Таблицы `orders`, `couriers`, `delivery_events`, `route_points`, `dim_customer`. |
| Metadata | Owner заказа, SLA обновления статуса, lineage из CRM/WMS/routing, quality checks. |
| Digital twin | Актуальная модель доставки: где заказ, где курьер, какой прогноз ETA, какие отклонения. |

## Что спросить техпродакту

- Какая бизнес-сущность критична?
- Кто owner этой сущности?
- Где source of truth?
- Как сущность выглядит conceptually, logically и physically?
- Какие атрибуты историзируются?
- Какие metadata обязательны?
- Есть ли цифровой двойник процесса или объекта?
- Какие downstream consumers используют эту модель?

## Связанные заметки

- [[10 Домен данных - обзор]]
- [[10.4 Data Governance - роли, правила и качество данных]]
- [[10.5 DWH, MDM и аналитический контур]]
- [[10.7 Data source lifecycle - требования, доступы, тестирование, SCD, push-pull]]
- [[10.2.2 Кимбалл, Инмон, Data Vault и Anchor Modeling]]
- [[15 Защита ДЗ - типовые вопросы и критерии качества]]
