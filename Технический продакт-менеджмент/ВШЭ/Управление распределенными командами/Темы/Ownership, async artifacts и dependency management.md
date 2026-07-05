---
title: "80.1 Distributed teams - ownership, async artifacts и dependency management"
kind: "concept"
module: "Управление распределенными командами"
domain: "product-analytics"
learning_stage: "advanced"
pm_value: "high"
status: "evergreen"
generated_by: "codex-practice-sync-2026-06-25"
tags:
  - technical-product-management
  - distributed-teams
  - operating-model
  - delivery
study_read: false
study_practiced: false
study_repeated: false
review_count: 0
completion_state_auto: "not-started"
---

# 80.1 Distributed teams - ownership, async artifacts и dependency management

> [!summary]
> В распределённой команде ломается не расстояние, а интерфейсы: кто владеет решением, где фиксируются договорённости, как видны зависимости и как быстро эскалируются блокеры.

## Operating model
```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 18
rectangle "Outcome" as O
rectangle "DRI / ownership" as D
rectangle "Async artifacts" as A
rectangle "Dependencies" as P
rectangle "Escalation" as E
rectangle "Review" as R
O --> D --> A --> P --> E --> R
R --> A
@enduml
```

## Минимальный набор артефактов
- team charter;
- decision log;
- RACI/DRI map;
- dependency board;
- escalation rules;
- weekly async update;
- retrospective with actions.

## Почему distributed teams ломаются

| Failure mode | Symptom | Root cause | Repair mechanism |
|---|---|---|---|
| Размытый ownership | все "в курсе", но никто не принимает решение | нет DRI и decision rights | DRI map + decision log |
| Async превращается в молчание | статусы не обновляются, blockers всплывают поздно | нет обязательного artifact cadence | weekly async update + blocker SLA |
| Dependencies невидимы | команда ждёт другую команду без даты | dependency не имеет owner/date/impact | dependency board |
| Meetings заменяют документацию | договорились, но через неделю спорят заново | нет written source of truth | meeting note -> decision log |
| Timezone debt | решения принимаются, когда часть команды спит | нет async-first правила | pre-read, comment window, decision deadline |

## Ownership contract

| Поле | Правило |
|---|---|
| DRI | один человек отвечает за доведение решения до next state |
| Decision rights | кто рекомендует, кто утверждает, кто veto может поставить |
| Evidence | на каких данных/артефактах принимается решение |
| Deadline | когда decision должен быть принят, иначе срабатывает escalation |
| Reversal rule | что должно случиться, чтобы решение пересмотреть |

## Async artifact cadence

| Artifact | Frequency | Minimum content | Owner |
|---|---|---|---|
| Weekly update | weekly | progress, risk, next decision, blockers | team lead / PM |
| Decision log | every decision | context, options, decision, reason, owner, date | DRI |
| Dependency board | live | dependency, owner, needed-by, impact, status | PM / program owner |
| Design/product brief | before build | problem, scope, metric, constraints, open questions | PM / designer |
| Retrospective actions | biweekly/monthly | one process change, owner, due date | team |

## Escalation rules

| Trigger | Escalation |
|---|---|
| blocker > 24h without owner | assign DRI and decision deadline |
| dependency misses needed-by date | rescope, swap order, or escalate to portfolio owner |
| decision thread has > 2 unresolved objections | synchronous decision meeting with pre-read |
| repeated status ambiguity | require written weekly update and explicit risk field |
| roadmap promise conflicts with capacity | portfolio review, not local heroics |

## Связанные canonical notes

- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Процессы и delivery/40 Процессы продуктовой разработки и flow management|40 Flow management]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Процессы и delivery/41 Scrum, прогнозирование сроков и delivery|41 Scrum и delivery]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/Процессы и delivery/43 Системное мышление и управление потоком (ToC)|43 Системное мышление и ToC]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Управление распределенными командами/02 Практика/80.P1 Практика и домашние задания - distributed teams|80.P1 Практика distributed teams]]

## 2-minute start

1. Выбери один текущий проект.
2. Назови DRI.
3. Выпиши один open decision.
4. Выпиши одну dependency с owner и needed-by date.

## Finish criteria

- [ ] Для проекта есть DRI.
- [ ] Есть decision log хотя бы на одно решение.
- [ ] Dependencies имеют owner, impact и needed-by.
- [ ] Есть escalation rule для blocker > 24h.
- [ ] Weekly async update содержит progress, risk, next decision и blockers.
