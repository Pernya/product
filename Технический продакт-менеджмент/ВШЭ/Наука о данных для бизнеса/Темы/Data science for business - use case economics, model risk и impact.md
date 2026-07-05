---
title: "79.1 Data science for business - use case economics, model risk и impact"
kind: "concept"
module: "Наука о данных для бизнеса"
domain: "product-analytics"
learning_stage: "advanced"
pm_value: "high"
status: "evergreen"
generated_by: "codex-practice-sync-2026-06-25"
tags:
  - technical-product-management
  - data-science
  - ml
  - business-impact
study_read: false
study_practiced: false
study_repeated: false
review_count: 0
completion_state_auto: "not-started"
---

# 79.1 Data science for business - use case economics, model risk и impact

> [!summary]
> DS для бизнеса начинается с decision workflow. Если модель не меняет решение, приоритет, автоматизацию или экономику процесса, она остаётся техническим упражнением.

## Use case canvas
```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 18
rectangle "Business decision" as B
rectangle "Data readiness" as D
rectangle "Prediction / ranking / optimization" as M
rectangle "Action policy" as A
rectangle "Risk / monitoring" as R
rectangle "Business impact" as I
B --> D --> M --> A --> R --> I
@enduml
```

## Критерии ценного DS кейса
- есть повторяемое решение с экономическим эффектом;
- данные доступны и репрезентативны;
- ошибка модели имеет понятную цену;
- результат модели встроен в процесс;
- мониторинг ловит drift и деградацию;
- бизнес-эффект измерим до внедрения.

## Use-case economics

| Вопрос | Что проверить | Почему это важно |
|---|---|---|
| Decision frequency | как часто принимается решение | редкое решение редко окупает сложную модель |
| Value per decision | сколько стоит улучшение одного решения | модель должна менять экономику, а не только accuracy |
| Error cost | цена false positive / false negative | разные ошибки требуют разных thresholds |
| Action capacity | сколько действий команда реально может выполнить | скоринг бесполезен, если sales/support не успевает |
| Baseline | что происходит без модели | impact считается относительно текущего процесса |
| Feedback loop | видим ли результат действия | без feedback нельзя переобучать и мониторить |

## Типы DS-решений в продукте

| Тип | Product use | Business metric | Risk |
|---|---|---|---|
| Classification | кто купит, кто уйдет, кто fraud | conversion, churn, fraud loss | threshold выбран без cost model |
| Ranking | кому показать offer первым | uplift, revenue per contact | top-k перегружает канал |
| Segmentation | какие группы отличаются поведением | retention, CAC/LTV, engagement | сегменты описательные, но не actionable |
| Forecasting | спрос, нагрузка, revenue | inventory/capacity/cash planning | forecast не привязан к решению |
| Recommendation | что предложить пользователю | CTR, GMV, retention | filter bubble, novelty loss |
| Optimization | как распределить ресурс | margin, SLA, utilization | objective не учитывает guardrails |

## Model risk

| Risk | Symptom | Control |
|---|---|---|
| Data leakage | offline quality слишком высокая, production падает | feature audit, train/serve split check |
| Sampling bias | модель хороша на прошлом сегменте, плоха на новом | segment metrics, holdout by cohort |
| Concept drift | качество падает после изменения рынка/продукта | drift monitoring, retraining trigger |
| Wrong objective | модель улучшает proxy, но не бизнес | business metric + guardrails |
| Automation bias | люди слепо следуют score | explanation, override reason, human review |
| Unfair impact | один сегмент получает хуже decisions | fairness slice, policy review |

## Impact formula

```text
Expected impact =
decision volume
× incremental improvement over baseline
× value per improved decision
- implementation cost
- operational risk cost
```

Если хотя бы один множитель неизвестен, DS use case должен идти не в build, а в discovery/spike.

## Decision rule

| Result | Product decision |
|---|---|
| High model quality + high business value + process ready | pilot with monitoring |
| High model quality + unclear action | redesign workflow before ML rollout |
| Low model quality + high value | improve data/features or collect labels |
| Good segmentation but no action policy | use for research/personas, not automation |
| Business impact lower than operational cost | do not ship; keep as analysis artifact |

## Связанные notes

- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Метрики и аналитика/12 Decision architecture - metric charter, OEC и guardrails|12 Decision architecture]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Метрики и аналитика/14.2 Semantic layer, marts и metric governance|14.2 Semantic layer]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Эксперименты и причинность/31.2 Product ML, uplift и policy layer|31.2 Product ML, uplift и policy layer]]
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/Навигация/00 Карта темы|ML/Data Science domain]]

## 2-minute start

1. Назови решение, которое модель должна улучшить.
2. Укажи baseline без модели.
3. Назови false positive и false negative.
4. Выпиши бизнес-метрику и один guardrail.

## Finish criteria

- [ ] DS use case начинается с business decision, а не с алгоритма.
- [ ] Есть baseline и expected impact.
- [ ] Ошибки модели имеют стоимость.
- [ ] Есть action policy: кто и что делает со score/prediction.
- [ ] Есть monitoring: quality, drift, business metric, guardrail.
