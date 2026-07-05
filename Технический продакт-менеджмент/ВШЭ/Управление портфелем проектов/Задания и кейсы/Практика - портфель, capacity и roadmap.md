---
title: "77.P1 Практика - портфель, capacity и roadmap"
kind: "practice"
module: "Управление портфелем проектов"
domain: "product-analytics"
learning_stage: "applied"
pm_value: "high"
status: "active"
generated_by: "codex-practice-sync-2026-06-25"
tags:
  - technical-product-management
  - portfolio
  - roadmap
  - prioritization
study_read: false
study_practiced: false
study_repeated: false
practice_done: false
review_count: 0
completion_state_auto: "not-started"
---

# 77.P1 Практика - портфель, capacity и roadmap

> [!summary]
> Практика: разобрать не одну инициативу, а портфель. Нужно показать, какие классы работы конкурируют за capacity и как принимается решение о sequencing.

## Мини-задание
Создай portfolio board из 10 инициатив и разнеси их по buckets: growth, retention, platform, reliability, compliance, strategic bets. Для каждой инициативы задай impact, urgency, effort, dependency и cost of delay.

## Decision memo
- какой bucket недоинвестирован;
- где WIP превышает capacity;
- какие инициативы нужно остановить;
- какой roadmap получается на квартал;
- какой review cadence нужен для rebalance.

## Portfolio board template

| Initiative | Bucket | Outcome metric | Impact | Urgency | Effort | Dependency | Cost of delay | Decision |
|---|---|---|---:|---:|---:|---|---:|---|
|  | growth / retention / platform / reliability / compliance / strategic bet |  | 1-5 | 1-5 | 1-5 |  | 1-5 | do / defer / stop / split |

## Capacity model

| Bucket | Target capacity | Current WIP | Risk if underfunded | Example work |
|---|---:|---:|---|---|
| Growth | 20-35% |  | замедление acquisition/activation learning | acquisition experiments, activation flows |
| Retention | 15-30% |  | churn, weak habit, low LTV | onboarding, lifecycle, quality loops |
| Platform | 15-25% |  | feature velocity падает из-за foundation debt | data platform, design system, APIs |
| Reliability | 10-20% |  | incidents, support load, trust loss | stability, observability, performance |
| Compliance | 0-15% |  | legal/security blockers | privacy, reporting, audit controls |
| Strategic bets | 5-20% |  | нет future option value | new market, AI workflow, ecosystem move |

## Sequencing logic

| Если | Тогда |
|---|---|
| высокий cost of delay и низкая dependency | ставить раньше, даже если impact не максимальный |
| высокий impact, но dependency не готова | выделить enabling work отдельно |
| effort большой, uncertainty высокая | резать на discovery spike или fake-door |
| bucket перегружен | остановить или перенести инициативы, а не добавлять WIP |
| reliability/compliance риск блокирует рост | временно поднять platform/reliability capacity |

## Decision memo template

```markdown
# Portfolio decision memo

## Context
- Период:
- Общая capacity:
- Главный constraint:

## Portfolio diagnosis
- Недоинвестированный bucket:
- Перегруженный bucket:
- Главные dependencies:
- Главный cost-of-delay риск:

## Decisions
- Start:
- Stop:
- Split:
- Defer:

## Quarter roadmap
- Month 1:
- Month 2:
- Month 3:

## Review cadence
- Weekly:
- Monthly:
- Rebalance trigger:
```

## Связанные canonical notes

- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Приоритизация и roadmap/20 Приоритизация как система управления ресурсом|20 Приоритизация как система управления ресурсом]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Приоритизация и roadmap/21 Фреймворки приоритизации - обзор и формулы|21 Фреймворки приоритизации]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Приоритизация и roadmap/22 Как комбинировать фреймворки и вести backlog|22 Как комбинировать фреймворки]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Процессы и delivery/40 Процессы продуктовой разработки и flow management|40 Flow management]]

## 2-minute start

1. Выпиши 10 инициатив без оценки.
2. Разнеси их по buckets.
3. Отметь один bucket, где WIP явно выше capacity.
4. Выбери одну инициативу, которую надо остановить или split.

## Finish criteria

- [ ] Есть portfolio board минимум из 10 инициатив.
- [ ] Для каждой инициативы указан bucket и decision.
- [ ] Capacity конфликт явно назван.
- [ ] Roadmap на квартал не превышает WIP limit.
- [ ] В memo есть stop/defer решения, а не только список `start`.
