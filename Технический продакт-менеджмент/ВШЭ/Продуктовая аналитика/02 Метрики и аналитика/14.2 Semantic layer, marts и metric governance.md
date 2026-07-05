---
title: 14.2 Semantic layer, marts и metric governance
kind: method
module: Метрики и аналитика
domain: analytics
learning_stage: advanced
pm_value: high
status: evergreen
source_origin: Central University
source_unit: Product analytics roadmap
source_pages: roadmap synthesis
source_docs:
- CU roadmap synthesis (product analytics)
depends_on:
- 14.1 Tracking plan, event contracts и analytics QA
- 17 SQL и гранулярность данных
related:
- 15.1 Decision dashboards, experiment scorecards и monitor dashboards
- 62 Практикум по tracking plan, витринам и scorecards
- Технический продакт-менеджмент/Архитектура предприятия/04 Представления и домены/10.2 Хранение данных
- Технический продакт-менеджмент/Архитектура предприятия/04 Представления и домены/10.3 Обработка, BI и ML
tags:
- technical-product-management
- product-analytics
- semantic-layer
- marts
- governance
- analytics
- review
- review/analytics
- review/concepts
study_read: false
study_practiced: false
review_group: Метрики и аналитика
review_interval_days: 0
completion_state_auto: not-started
---

# 14.2 Semantic layer, marts и metric governance

> [!summary]
> Сырые логи сами по себе не являются продуктовой аналитикой. Аналитика становится надёжной только тогда, когда путь `raw events -> staging -> marts -> metric dictionary -> dashboards` превращён в управляемый semantic layer, где одна и та же метрика считается одинаково везде.

## Зачем нужен semantic layer
Пока метрики живут:
- частично в SQL;
- частично в BI;
- частично в ноутбуках;
- частично “в голове аналитика”,

команда почти гарантированно получает:
- разные значения одной и той же метрики;
- споры о denominator;
- недоверие к dashboard;
- невозможность воспроизвести experiment readout.

Semantic layer нужен, чтобы продуктовая логика измерения была централизована.

## Как выглядит зрелый путь данных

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

rectangle "Raw sources" as A
rectangle "Staging" as B
rectangle "Intermediate models" as C
rectangle "Core marts" as D
rectangle "Metric marts" as E
rectangle "Experiment marts" as F
rectangle "Decision dashboards" as G
rectangle "Experiment scorecards" as H

A --> B
B --> C
C --> D
D --> E
D --> F
E --> G
F --> H
@enduml
```

### Raw
Сырые события и таблицы источников.

### Staging
Нормализация имен, типов, timestamps, primary keys.

### Intermediate
Логика, которая соединяет события, сущности и идентичности.

### Core marts
Стабильные бизнес-сущности:
- `user_day`;
- `account_week`;
- `order_fact`;
- `session_fact`.

### Metric marts
Готовые модели для продуктовых метрик.

### Experiment marts
Таблицы, где exposure, eligibility и outcome уже приведены к корректной единице анализа.

## Grain как центральное правило
Каждая таблица должна отвечать на вопрос:

> “Одна строка — это что?”

Примеры:
- один пользователь в день;
- одна сессия;
- один order;
- один exposed user;
- один account-week.

Если grain не зафиксирован, downstream joins начинают silently ломать метрики.

## Почему marts важнее красивых dashboards
Dashboard не должен изобретать формулу.
Он должен только:
- читать готовую витрину;
- визуализировать решение;
- давать drill-down в пределах уже определённой семантики.

Если формула живёт в BI-виджете, это уже governance debt.

## Metric dictionary
У каждой ключевой метрики должен быть словарь:

| Поле | Что фиксируем |
| --- | --- |
| metric_name | название |
| definition | смысл |
| formula | как считается |
| grain | единица анализа |
| denominator | что в знаменателе |
| owner | кто отвечает |
| business meaning | зачем бизнесу |
| anti-use case | где метрика не годится |
| trust notes | caveats |

Сильная организация отличается не количеством метрик, а качеством их definitions.

## Experiment marts
Для A/B нужен отдельный слой, потому что experiment logic почти всегда сложнее обычной BI-метрики.

Нужно явно хранить:
- eligibility;
- first exposure;
- variant;
- analysis window;
- pre-treatment covariates;
- outcome at correct grain;
- guardrails.

Типовой паттерн:
- `mart.exposure`;
- `mart.user_daily`;
- `mart.experiment_scorecard_daily`.

## Data freshness и contracts
Метрика может быть логически правильной и всё равно опасной, если:
- таблица обновилась с задержкой;
- schema quietly drift'нула;
- критичное поле стало nullable;
- downstream build не заметил проблему.

Нужны:
- freshness SLA;
- schema contracts;
- null / uniqueness / relationship tests;
- monitoring на completeness.

Для техпродакта важен не синтаксис инструмента, а мысль:
данные должны ломать build **раньше**, чем ломают решение команды.

## Типовые SLA
| Объект | Warn | Error | Owner |
| --- | --- | --- | --- |
| `raw.events` | 15 мин | 60 мин | data platform |
| `mart.user_daily` | 2 ч | 6 ч | analytics engineering |
| `experiment_scorecard_daily` | 2 ч | 4 ч | experimentation |

## Governance изменений
Метрика меняется редко, а если меняется — это должно быть событием.

Нужно:
- versioned definitions;
- changelog;
- владелец изменения;
- дата вступления новой логики;
- объяснение, какие dashboards и experiments это затронет.

Самая дорогая ошибка — не явная поломка, а `silent semantic drift`.

## Как техпрод должен читать этот слой
Техпрод не обязан писать все модели, но обязан уметь спросить:
- где каноническая формула метрики;
- каков grain витрины;
- есть ли eligibility и exposure mart;
- как ловится schema drift;
- какая таблица является source of truth для решения.

## Кейс: retention dashboard
### Плохой вариант
Retention считается:
- в одном дашборде по `active users`,
- в другом по `registered users`,
- в experiment notebook по `exposed users`.

### Хороший вариант
Есть отдельный metric dictionary:
- `retention_d7_all_new_users`;
- `retention_d7_exposed_new_users`;
- у каждой метрики свой denominator и use case.

Тогда команда перестаёт спорить о том, “какой retention настоящий”, и начинает спорить только о продукте.

## Частые ошибки
- считать ключевые ratio metrics прямо в BI;
- не отделять core marts от ad hoc analysis;
- смешивать experiment-logic и product monitoring в одной витрине;
- не документировать grain;
- держать definitions в презентации, а не в семантическом слое;
- не версионировать изменения.

## Связанные заметки
- [[00 Карта темы]]
- [[14.1 Tracking plan, event contracts и analytics QA]]
- [[17 SQL и гранулярность данных]]
- [[15.1 Decision dashboards, experiment scorecards и monitor dashboards]]
- [[62 Практикум по tracking plan, витринам и scorecards]]
- [[Технический продакт-менеджмент/Архитектура предприятия/04 Представления и домены/10.2 Хранение данных]]
- [[Технический продакт-менеджмент/Архитектура предприятия/04 Представления и домены/10.3 Обработка, BI и ML]]
