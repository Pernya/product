---
title: 62 Практикум по tracking plan, витринам и scorecards
kind: practice
module: Практика
domain: analytics
learning_stage: advanced
pm_value: high
status: evergreen
source_origin: Central University
source_unit: Public Notion pages + product analytics roadmap
source_pages: CU public pages; roadmap synthesis
source_docs:
- 02 Notion - Главное. Метрики.md
- CU roadmap synthesis (product analytics)
depends_on:
- 12 Decision architecture - metric charter, OEC и guardrails
- 14.1 Tracking plan, event contracts и analytics QA
- 14.2 Semantic layer, marts и metric governance
related:
- 15.1 Decision dashboards, experiment scorecards и monitor dashboards
- 60 Практикум по A-B тестам и причинности
- 90 Глоссарий
tags:
- technical-product-management
- practice
- tracking
- scorecards
- sql
- analytics
- review
- review/analytics
- review/concepts
study_read: false
study_practiced: false
review_group: Практика
review_interval_days: 0
completion_state_auto: not-started
---

# 62 Практикум по tracking plan, витринам и scorecards

> [!summary]
> Этот практикум нужен, чтобы пройти весь путь `problem -> metric charter -> events -> mart -> scorecard`. Смысл не в том, чтобы написать самый красивый SQL, а в том, чтобы научиться собирать decision-ready analytics layer без semantic chaos.

## Схема analytics layer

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

rectangle "Decision\nquestion" as Question
rectangle "Metric charter" as Charter
rectangle "Events /\ntracking plan" as Events
rectangle "Mart /\ngrain" as Mart
rectangle "Scorecard /\ndashboard" as Scorecard
rectangle "Rollout /\nproduct decision" as Decision

Question --> Charter
Charter --> Events
Events --> Mart
Mart --> Scorecard
Scorecard --> Decision
@enduml
```

## Как проходить практикум
Для каждого кейса отвечай в одном порядке:
1. Какой decision question?
2. Какая primary metric?
3. Какие guardrails?
4. Какие события нужны?
5. Какой grain у mart?
6. Какой экран нужен для решения?

## Кейс 1. Упрощение signup
### Условие
Команда убирает два шага из signup-flow и хочет понять, улучшает ли это activation.

### Что нужно собрать
- metric charter;
- tracking plan;
- exposure-событие;
- user-day mart;
- experiment scorecard.

### Решение
#### Metric charter
- `primary`: activation to first value within 24h;
- `secondary`: signup completion, time to first value;
- `guardrails`: error rate, support tickets, day-7 retention.

#### События
- `signup_started`;
- `signup_completed`;
- `first_value_completed`;
- `experiment_exposure`;
- `error_shown`;
- `support_contact_created`.

#### Grain mart
- одна строка = один `user_id` на `dt` после первого exposure.

#### Почему это важно
Если сделать mart на уровне событий, команда потом может случайно завысить conversion через повторные события одного пользователя.

## Кейс 2. Tracking plan
### Задание
Собери минимальную таблицу tracking plan.

| event_name | purpose | trigger_condition | required ids | owner |
| --- | --- | --- | --- | --- |
| signup_completed | считать completion шага регистрации | пользователь завершил регистрацию | `user_id`, `session_id` | Growth PM |
| experiment_exposure | связать outcome с treatment | пользователю реально показан вариант | `user_id`, `experiment_id`, `variant_id` | Analyst |

### Что часто забывают
- `schema_version`;
- owner;
- bot-flag;
- eligibility / exposure distinction.

## Кейс 3. SQL-шаблон для mart
### Задание
Нужна таблица `experiment_scorecard_daily`.

### Каркас решения
```sql
with exposure as (
  select
    user_id,
    experiment_id,
    variant,
    min(event_time) as first_exposure_ts
  from raw.events
  where event_name = 'experiment_exposure'
  group by 1,2,3
),
user_day as (
  select
    e.experiment_id,
    e.variant,
    date(a.event_time) as dt,
    e.user_id,
    max(case when a.event_name = 'first_value_completed' then 1 else 0 end) as activation_success,
    max(case when a.event_name = 'support_contact_created' then 1 else 0 end) as support_contact
  from exposure e
  left join raw.events a
    on a.user_id = e.user_id
   and a.event_time >= e.first_exposure_ts
  group by 1,2,3,4
)
select
  dt,
  experiment_id,
  variant,
  count(*) as users,
  avg(activation_success) as activation_rate,
  avg(support_contact) as support_rate
from user_day
group by 1,2,3;
```

### Что это тренирует
- отделение exposure от outcome;
- правильный grain;
- guardrails на том же уровне анализа.

## Кейс 4. Scorecard
### Условие
Контроль: `20%` activation. Тест: `22%`.
Support rate: `1.2%` -> `1.8%`.

### Как выглядит корректный scorecard
| Metric | Control | Test | Effect | Status |
| --- | --- | --- | --- | --- |
| activation | 20.0% | 22.0% | +2.0 п.п. | positive |
| support rate | 1.2% | 1.8% | +0.6 п.п. | warning |

### Вывод
Primary metric растёт, но rollout нельзя читать изолированно: guardrail ухудшился, значит нужно или сегментировать rollout, или разбираться в механизме.

## Кейс 5. Data freshness
### Условие
Dashboard красивый, но exposure mart обновился на 6 часов позже outcome mart.

### Решение
Decision readout надо отложить.

### Почему
Даже идеальная формула не спасает, если numerator и denominator живут в разных временных слоях.

## Кейс 6. Broken denominator
### Условие
Один аналитик считает conversion `per session`, другой `per exposed user`.

### Решение
Это не “два взгляда”, а два разных вопроса.

### Вывод
Нужен metric dictionary:
- `conversion_per_session`;
- `conversion_per_exposed_user`;
- с явным use case для каждой метрики.

## Чему должен научить этот практикум
- собирать analytics layer от decision question вниз;
- не терять grain;
- держать exposure отдельно;
- видеть, как витрина превращается в scorecard;
- отличать корректную таблицу решения от сырых графиков.

## Связанные заметки
- [[12 Decision architecture - metric charter, OEC и guardrails]]
- [[14.1 Tracking plan, event contracts и analytics QA]]
- [[14.2 Semantic layer, marts и metric governance]]
- [[15.1 Decision dashboards, experiment scorecards и monitor dashboards]]
- [[60 Практикум по A-B тестам и причинности]]
- [[90 Глоссарий]]
