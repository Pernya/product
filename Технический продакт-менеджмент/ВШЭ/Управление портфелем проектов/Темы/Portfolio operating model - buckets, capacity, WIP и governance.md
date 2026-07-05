---
title: "77.1 Portfolio operating model - buckets, capacity, WIP и governance"
kind: "concept"
module: "Управление портфелем проектов"
domain: "product-analytics"
learning_stage: "advanced"
pm_value: "high"
status: "evergreen"
generated_by: "codex-practice-sync-2026-06-25"
tags:
  - technical-product-management
  - portfolio
  - prioritization
  - roadmap
study_read: false
study_practiced: false
study_repeated: false
review_count: 0
completion_state_auto: "not-started"
---

# 77.1 Portfolio operating model - buckets, capacity, WIP и governance

> [!summary]
> Portfolio management отвечает не на вопрос “какая задача важнее”, а на вопрос “как вся система распределяет ограниченную мощность между классами работы, горизонтом стратегии и обязательствами”.

## Модель управления портфелем
```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 18
rectangle "Strategy" as S
rectangle "Portfolio buckets" as B
rectangle "Capacity" as C
rectangle "WIP limits" as W
rectangle "Sequencing" as Q
rectangle "Review / rebalance" as R
S --> B --> C --> W --> Q --> R
R --> B
@enduml
```

## Что считать
- долю capacity по buckets: growth, retention, platform, reliability, compliance, bets;
- WIP и queue time;
- cost of delay;
- зависимости и bottlenecks;
- balance между short-term delivery и long-term options.

## Buckets как управленческое решение

| Bucket | Что защищает | Типичный output | Failure if ignored |
|---|---|---|---|
| Growth | acquisition, activation, revenue learning | experiments, channel work, activation improvements | продукт не растёт или растёт дорогими каналами |
| Retention | habit, quality, lifecycle value | onboarding, lifecycle, engagement loops | churn съедает growth |
| Platform | скорость будущей разработки | shared services, data, design system, internal tooling | каждая фича становится дороже |
| Reliability | доверие, SLA, support cost | stability, observability, performance | incidents и ручной support |
| Compliance | legal/security viability | audit, privacy, reporting, controls | блокировка launch или штрафы |
| Strategic bets | будущие options | new market, AI workflow, ecosystem move | компания живёт только текущей оптимизацией |

## Governance loop

| Cadence | Вопрос | Decision artifact |
|---|---|---|
| Weekly | что блокирует текущий flow? | dependency / blocker update |
| Biweekly | не превышен ли WIP? | stop/split/defer list |
| Monthly | capacity buckets всё ещё соответствуют стратегии? | rebalance memo |
| Quarterly | какие bets оставить, какие закрыть? | portfolio review + roadmap |

## WIP and sequencing rules

- WIP limit защищает throughput: если всё начато, ничего не закончено.
- Roadmap должен показывать не только `start`, но и `stop/defer`.
- Большие initiatives дробятся на discovery / enabling / delivery / rollout.
- Initiative без owner, metric и decision rule не должна попадать в active roadmap.
- Dependency с неизвестным needed-by date считается risk, а не просто ссылкой.

## Portfolio anti-patterns

| Anti-pattern | Consequence | Repair |
|---|---|---|
| всё оценивается одним score | стратегические и обязательные работы конкурируют неправильно | buckets + separate decision rules |
| roadmap перегружен feature work | нет platform/reliability capacity | reserve capacity before prioritization |
| нет stop decisions | WIP растёт, сроки срываются | mandatory stop/defer section |
| dependency не владеется | инициативы стоят без видимого blocker | dependency owner + needed-by |
| bets не имеют kill criteria | strategic work становится бесконечным | learning milestone + kill/pivot rule |

## Связанные notes

- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Управление портфелем проектов/02 Практика/77.P1 Практика - портфель, capacity и roadmap|77.P1 Portfolio practice]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Приоритизация и roadmap/20 Приоритизация как система управления ресурсом|20 Приоритизация]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Процессы и delivery/43 Системное мышление и управление потоком (ToC)|43 Системное мышление и ToC]]

## Review prompts

- Почему portfolio management не равен prioritization одной задачи?
- Как capacity buckets защищают стратегию?
- Почему WIP limit важнее красивого roadmap?
- Когда нужно остановить инициативу, даже если score высокий?
- Как cost of delay влияет на sequencing?
