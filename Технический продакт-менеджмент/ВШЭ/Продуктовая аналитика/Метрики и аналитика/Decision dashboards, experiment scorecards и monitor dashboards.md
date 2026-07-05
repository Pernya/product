---
title: 15.1 Decision dashboards, experiment scorecards и monitor dashboards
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
- Коул Нассбаумер Нафлик
depends_on:
- 14.2 Semantic layer, marts и metric governance
- 15 Визуализация данных и data storytelling
related:
- 30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud
- 45 Experiment governance, feature flags, rollout, rollback и holdouts
- 62 Практикум по tracking plan, витринам и scorecards
tags:
- technical-product-management
- product-analytics
- dashboards
- scorecards
- storytelling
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

# 15.1 Decision dashboards, experiment scorecards и monitor dashboards

> [!summary]
> В зрелой аналитике дашборд не существует “просто чтобы смотреть цифры”. Каждый экран поддерживает конкретный тип решения: health monitoring, causal readout, стратегическое решение, пострелизный контроль. Если один экран пытается делать всё сразу, он перестаёт быть decision interface.

## Схема типов dashboard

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

rectangle "Health dashboard" as Health
rectangle "Decision dashboard" as Decision
rectangle "Experiment\nscorecard" as Scorecard
rectangle "Post-launch\nmonitor" as Monitor

Health --> Decision
Decision --> Scorecard
Scorecard --> Monitor
@enduml
```

## Четыре класса экранов
### 1. Health dashboard
Отвечает на вопрос:
- не горим ли мы сейчас?

Типовые метрики:
- traffic;
- error rate;
- latency;
- crash rate;
- payment failures;
- support load.

### 2. Decision dashboard
Отвечает:
- двигается ли нужная продуктовая цель;
- как ведут себя ключевые бизнес-метрики;
- нужно ли менять приоритеты.

### 3. Experiment scorecard
Отвечает:
- есть ли причинный сигнал;
- насколько он надёжен;
- выдержаны ли guardrails;
- можно ли ship.

### 4. Post-launch monitor dashboard
Отвечает:
- удерживается ли эффект после rollout;
- не появился ли novelty effect;
- не деградирует ли сегмент;
- не ушли ли operational signals в красную зону.

## Почему нельзя смешивать эти экраны
Типовая ошибка senior-уровня:
- в один график кладут operational monitoring;
- туда же causal inference;
- туда же стратегическую динамику квартала.

В результате:
- мониторинг шумит;
- experiment readout теряет доверие;
- executive discussion уходит в визуальный хаос.

## Что должен содержать experiment scorecard
Минимум:
- название эксперимента и owner;
- population / eligibility;
- unit of randomization;
- unit of inference;
- sample size progress;
- primary metric;
- confidence interval;
- p-value;
- SRM status;
- guardrails;
- freshness annotation;
- decision status.

### Практическое правило
Если на scorecard нет `CI`, `SRM status` и `data freshness`, это не полноценный decision-screen.

## Структура experiment dashboard
| Блок | Что должен показывать |
| --- | --- |
| Header | цель, owner, дата запуска, статус |
| Trust panel | SRM, freshness, logging completeness, bot share |
| Primary result | uplift, CI, p-value, business threshold |
| Guardrails | latency, errors, support, retention |
| Segment drill-down | важные сегменты, но без подмены primary решения |
| Timeline | cumulative effect over time |
| Decision | ship / iterate / rollback / continue |

## Что должен содержать decision dashboard
Decision dashboard не обязан показывать сложную статистику. Его задача — связать продуктовую ценность и управленческий выбор.

Он должен помогать ответить:
- где bottleneck продукта;
- что из воронки реально просело;
- какая инициатива может сдвинуть primary metric;
- какая часть метрик просто объясняет механизм, а какая требует action.

## Пострелизный мониторинг
После rollout работа не заканчивается.

Нужны отдельные панели:
- rollout by ring;
- effect over time;
- anomaly detection на guardrails;
- segment harm;
- retention of effect;
- holdout comparison, если он есть.

## Визуальные формы, которые реально помогают
### Для экспериментов
- `uplift + 95% CI bars`;
- `forest plot` по метрикам или сегментам;
- `cumulative effect over time`;
- `triggered vs all-up panel`.

### Для мониторинга
- control chart / SPC;
- timeseries с annotations по релизам;
- alert tiles;
- health heatmap.

### Для продуктового решения
- metric tree view;
- funnel decomposition;
- cohort matrix;
- scorecard table с цветами только как статусом, а не заменой uncertainty.

## Аннотации обязательны
На хорошем экране видно:
- дата обновления;
- grain;
- denominator;
- status эксперимента;
- источник метрики;
- caveats, если данные ограничены.

Иначе дашборд будет производить ложную уверенность.

## Scorecard как таблица решения
Полезный шаблон:

| Metric | Control | Test | Effect | 95% CI | Status | Note |
| --- | --- | --- | --- | --- | --- | --- |
| activation | 20.0% | 22.0% | +2.0 п.п. | [0.9; 3.1] | positive | above threshold |
| latency p95 | 310 ms | 347 ms | +37 ms | [22; 51] | warning | guardrail degraded |
| support tickets | 1.4% | 1.8% | +0.4 п.п. | [0.1; 0.7] | warning | requires review |

Такая форма дисциплинирует решение сильнее, чем набор графиков.

## Что техпрод должен уметь
- различать экран для решения и экран для исследования;
- требовать trust-signals, а не только красивые линии;
- не принимать causal-решение по health-dashboard;
- связывать экран с конкретным action protocol.

## Кейс: onboarding release
### Плохой экран
- один график activation;
- одна линия по времени;
- colour green.

### Хороший экран
- activation uplift;
- CI;
- guardrails;
- freshness;
- SRM;
- сегменты new mobile / desktop;
- decision note “roll out only to mobile ring”.

Здесь экран не просто информирует, а закрывает вопрос “что делать”.

## Частые ошибки
- делать dashboard “для всех сразу”;
- класть слишком много charts без главного вопроса;
- не показывать denominator и grain;
- прятать freshness;
- красить p-value вместо показа uncertainty;
- смешивать operational health и experimental proof.

## Связанные заметки
- [[00 Карта темы]]
- [[15 Визуализация данных и data storytelling]]
- [[18 Психология визуализации и Data Storytelling]]
- [[14.2 Semantic layer, marts и metric governance]]
- [[30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud]]
- [[45 Experiment governance, feature flags, rollout, rollback и holdouts]]
- [[62 Практикум по tracking plan, витринам и scorecards]]
