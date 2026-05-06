---
title: 14.1 Tracking plan, event contracts и analytics QA
kind: method
module: Метрики и аналитика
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
- 14 SQL, события и корректность данных
- 17 SQL и гранулярность данных
related:
- 14.2 Semantic layer, marts и metric governance
- 30 A-B тесты для продукта
- 62 Практикум по tracking plan, витринам и scorecards
- Технический продакт-менеджмент/Архитектура предприятия/04 Представления и домены/10.1 Сбор данных
tags:
- technical-product-management
- product-analytics
- tracking
- events
- data-quality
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

# 14.1 Tracking plan, event contracts и analytics QA

> [!summary]
> Tracking design нужен не для “каталога событий”, а для того, чтобы продуктовая команда могла принимать решения на данных без двусмысленности. Правильный tracking plan фиксирует не только событие, но и смысл действия, единицу анализа, контекст, exposure и правила валидации.

## Схема tracking contract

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

rectangle "Product action" as Action
rectangle "Event spec /\ncontract" as Spec
rectangle "Exposure /\neligibility" as Exposure
rectangle "Validation /\nanalytics QA" as QA
rectangle "Marts /\nanalysis /\ndecision" as Analysis

Action --> Spec
Spec --> Exposure
Spec --> QA
Exposure --> QA
QA --> Analysis
@enduml
```

## Почему tracking design важнее, чем кажется
На практике большинство аналитических проблем начинается не в статистике, а намного раньше:
- событие назвали слишком общо;
- не различили `view` и `complete`;
- не сохранили `schema_version`;
- потеряли `experiment_id`;
- не отделили eligibility от exposure;
- смешали user-level и session-level логику.

В результате downstream-вывод выглядит математически аккуратно, но стоит на хрупком основании.

## Что должен дать tracking plan
На выходе нужен не просто список событий, а контракт:
- что означает событие;
- когда оно срабатывает;
- кто owner;
- какие поля обязательны;
- какая сущность основная;
- как проверяется корректность;
- как меняется схема;
- какие решения опираются на это событие.

## Event-first vs entity-first мышление
Сильная модель строится на двух слоях:
- `entities` — пользователь, сессия, заказ, аккаунт, устройство, эксперимент;
- `events` — действие, которое меняет состояние или фиксирует наблюдение.

Примеры:
- `user` — сущность;
- `order` — сущность;
- `signup_completed` — событие;
- `experiment_exposure` — событие;
- `payment_failed` — событие.

Если команда думает только экранами и кнопками, tracking быстро превращается в неряшливый шум.

## Минимальная структура event spec
### Поля события
| Поле | Зачем нужно |
| --- | --- |
| `event_id` | дедупликация и трассировка |
| `event_name` | тип действия |
| `event_time` | когда действие произошло |
| `received_time` | когда событие дошло до системы |
| `schema_version` | какая схема была активна |
| `user_id` | пользовательская гранулярность |
| `session_id` | сессионная логика |
| `device_id` | девайсные кейсы и drift |
| `source_app` | web / ios / android / backend |
| `context_json` | контекст действия |
| `experiment_ids` | связь с экспериментами |
| `variant_ids` | вариант показа |
| `release_ring` | стадия rollout |
| `is_bot_suspected` | техническая фильтрация |

### Поля продукта и бизнеса
В зависимости от события:
- `account_id`;
- `country`;
- `plan_type`;
- `payment_method`;
- `traffic_source`;
- `feature_flag`;
- `eligibility_reason`.

## Exposure как отдельный класс событий
Одна из главных ошибок — не логировать exposure отдельно.

`experiment_exposure` нужен, чтобы понимать:
- кому treatment реально показан;
- когда впервые произошёл контакт с вариантом;
- какой вариант видел пользователь;
- нет ли утечки между arms;
- можно ли строить triggered analysis.

Без exposure-лога команда часто считает outcome, но не знает, кто действительно был под воздействием.

## Tracking plan как таблица решений
Минимальный шаблон:

| event_name | purpose | trigger_condition | required ids | owner | schema_version | status |
| --- | --- | --- | --- | --- | --- | --- |
| `signup_completed` | считать activation funnel | пользователь подтвердил регистрацию | `user_id`, `session_id` | Growth PM | `1.2.0` | active |
| `experiment_exposure` | связывать outcome с treatment | пользователю реально показали вариант | `user_id`, `experiment_id`, `variant_id` | Analyst | `1.0.0` | active |

## Versioning и schema drift
События живут дольше, чем фича.

Поэтому нужно:
- хранить `schema_version`;
- документировать несовместимые изменения;
- не переиспользовать старое имя события под новый смысл;
- отмечать deprecated events;
- проверять, что downstream mart понимает новую схему.

Если этого нет, семантика quietly drift'ит, а dashboard продолжает рисовать старое доверие поверх новых значений.

## Idempotency и потеря данных
В аналитике это критично:
- событие может отправиться дважды;
- событие может прийти позже;
- событие может не дойти;
- порядок прибытия может не совпадать с порядком действий.

Нужны:
- `event_id`;
- дедупликация;
- явные правила late-arrival handling;
- различение `event_time` и `load_time`.

## Identity resolution
Один и тот же человек может жить в логах как:
- anonymous cookie;
- device id;
- logged-in user;
- account member.

Для онбординга, paywall и retention это особенно опасно. Если identity stitching не продумано, аналитика:
- теряет путь anonymous -> known user;
- неправильно считает conversion;
- путает first-touch и logged-in outcome.

## Analytics QA до релиза
Перед запуском изменения или теста tracking должен пройти минимум:
- событие приходит в expected schema;
- обязательные поля не null;
- timestamp выглядит правдоподобно;
- eligibility и exposure различаются корректно;
- на тестовом трафике нет дублирования;
- логика варианта читается downstream;
- dashboard и mart знают новую версию схемы.

## Как выглядит хороший pre-launch checklist
1. Есть metric charter и понятно, какие события нужны.
2. Для каждого события определен owner.
3. Exposure логируется отдельно.
4. Denominator фиксирован: `per user`, `per exposed user`, `per session` или `per account`.
5. Есть договоренность, как бот-трафик и тестовые аккаунты исключаются из аналитики.
6. Сырые события проверены на реальном потоке, а не только на локальной среде.

## Кейс: onboarding experiment
### Ситуация
Команда меняет signup-flow и хочет померить uplift в activation.

### Что нужно заложить в tracking
- `signup_started`;
- `signup_completed`;
- `first_value_completed`;
- `experiment_exposure`;
- `error_shown`;
- `support_contact_created`.

### Что часто забывают
- eligibility filter;
- `variant_id`;
- событие ошибок как guardrail;
- время первого exposure;
- различие между form open и actual attempt.

### Что получаем, если забыли
Команда видит рост `signup_completed`, но не может понять:
- кто реально был в тесте;
- не сломались ли часть шагов ниже;
- был ли рост на eligible-population или на всех подряд.

## Частые ошибки
- логировать события “по экрану”, а не по бизнес-действию;
- не хранить версию схемы;
- переименовывать событие без миграции downstream;
- не различать `assign` и `expose`;
- считать один и тот же funnel по разным granularities;
- не держать owner за критические события.

## Что техпрод должен знать и уметь
- формулировать tracking не языком фронта, а языком продуктовых решений;
- понимать, что без exposure и quality checks экспериментальный слой невалиден;
- задавать вопрос “что именно является независимой единицей наблюдения?”;
- требовать event contracts до релиза, а не после первого инцидента.

## Связанные заметки
- [[00 Карта темы]]
- [[14 SQL, события и корректность данных]]
- [[17 SQL и гранулярность данных]]
- [[14.2 Semantic layer, marts и metric governance]]
- [[30 A-B тесты для продукта]]
- [[62 Практикум по tracking plan, витринам и scorecards]]
- [[Технический продакт-менеджмент/Архитектура предприятия/04 Представления и домены/10.1 Сбор данных]]
