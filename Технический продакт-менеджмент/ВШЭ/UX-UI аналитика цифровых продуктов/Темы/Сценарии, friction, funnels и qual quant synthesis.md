---
title: "78.1 UX UI analytics - сценарии, friction, funnels и qual quant synthesis"
kind: "concept"
module: "UX-UI аналитика цифровых продуктов"
domain: "product-analytics"
learning_stage: "advanced"
pm_value: "high"
status: "evergreen"
generated_by: "codex-practice-sync-2026-06-25"
tags:
  - technical-product-management
  - ux
  - ui
  - analytics
  - friction
study_read: false
study_practiced: false
study_repeated: false
review_count: 0
completion_state_auto: "not-started"
---

# 78.1 UX UI analytics - сценарии, friction, funnels и qual quant synthesis

> [!summary]
> UX/UI analytics измеряет не красоту интерфейса, а успешность пользовательской задачи. Главный объект анализа — сценарий, где видно, что пользователь хотел сделать, где застрял и как это влияет на продуктовую метрику.

## Диагностическая схема
```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 18
rectangle "User goal" as G
rectangle "Scenario steps" as S
rectangle "Events / funnel" as E
rectangle "Friction signals" as F
rectangle "Qual evidence" as Q
rectangle "Design decision" as D
G --> S --> E --> F --> D
Q --> D
@enduml
```

## Метрики сценария
- completion rate;
- time to complete;
- drop-off by step;
- errors and retries;
- rage clicks / dead clicks;
- help usage;
- task success после изменения.

## Scenario decomposition

| Layer | Question | Example |
|---|---|---|
| User goal | что пользователь пытается получить? | оформить заказ, найти тариф, загрузить документ |
| Context | когда и почему сценарий запускается? | срочно, на мобильном, после ошибки, в группе |
| Steps | какие действия должны произойти? | открыть экран, выбрать опцию, подтвердить, оплатить |
| Friction | где растёт cognitive/interaction cost? | непонятный CTA, скрытая цена, ошибка формы |
| Consequence | как friction влияет на продукт? | drop-off, support, churn, низкая activation |
| Decision | что менять и как проверить? | redesign, copy, flow split, experiment |

## Friction taxonomy

| Type | Симптом | Metric / signal |
|---|---|---|
| Unclear | пользователь не понимает, что делать | hover, hesitation, wrong clicks, quote |
| Hidden | нужный элемент не найден | search, scroll depth, backtracking |
| Slow | слишком много шагов или полей | time to complete, abandonment |
| Risky | пользователь боится последствия | payment abandon, confirmation loops |
| Irreversible | нет уверенности, что можно отменить | support contacts, repeated review |
| Mismatch | интерфейс не совпадает с mental model | failed task, qualitative observation |

## Qual/quant synthesis

Quant отвечает на вопрос `где и насколько часто`. Qual отвечает на вопрос `почему и как именно`. Решение становится сильным только если они соединены:

| Quant signal | Qual follow-up | Decision |
|---|---|---|
| drop-off на шаге выбора тарифа | пользователи не понимают различия тарифов | rewrite comparison + test plan |
| error rate на форме | люди не знают формат поля | validation copy + input mask |
| низкий CTR CTA | CTA не воспринимается как следующий шаг | visual hierarchy + copy test |
| долгий time-to-complete | люди перечитывают условия | simplify flow / progressive disclosure |

## UX decision quality

Хорошее UX/UI решение должно иметь:

- сценарий и сегмент;
- friction mechanism;
- primary product metric;
- diagnostic metric;
- qualitative evidence;
- guardrail, чтобы не улучшить один шаг ценой downstream damage.

## Связанные notes

- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/UX-UI аналитика цифровых продуктов/02 Практика/78.P1 Практика и домашние задания - UX UI аналитика|78.P1 UX/UI practice]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/02 Метрики и аналитика/15.1 Decision dashboards, experiment scorecards и monitor dashboards|15.1 Decision dashboards]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/03 Эксперименты и причинность/30 A-B тесты для продукта|30 A-B тесты]]

## Review prompts

- Почему UX/UI analytics не равен визуальной критике?
- Как связать drop-off и качественное наблюдение?
- Что такое friction mechanism?
- Почему primary metric без guardrail опасна?
- Когда redesign нужно проверять экспериментом, а когда достаточно usability fix?
