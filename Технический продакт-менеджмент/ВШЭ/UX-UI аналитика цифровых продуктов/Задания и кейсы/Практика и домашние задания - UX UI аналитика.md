---
title: "78.P1 Практика и домашние задания - UX UI аналитика"
kind: "practice"
module: "UX-UI аналитика цифровых продуктов"
domain: "product-analytics"
learning_stage: "applied"
pm_value: "high"
status: "active"
generated_by: "codex-practice-sync-2026-06-25"
tags:
  - technical-product-management
  - ux
  - ui
  - homework
study_read: false
study_practiced: false
study_repeated: false
practice_done: false
review_count: 0
completion_state_auto: "not-started"
---

# 78.P1 Практика и домашние задания - UX UI аналитика

> [!summary]
> Практика UX/UI аналитики: взять сценарий и показать, где интерфейс мешает пользователю выполнить задачу, чем это доказано и какое изменение нужно проверить.

## Найденные артефакты пользователя
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/UX-UI аналитика цифровых продуктов/02 Практика/Артефакты ДЗ/ДЗ. UX_UI дизайн.pdf|ДЗ. UX_UI дизайн.pdf]]

## Чек-лист разбора интерфейса
- цель пользователя;
- сценарий по шагам;
- friction points;
- количественные сигналы: drop-off, errors, retries, time to complete;
- качественные сигналы: цитаты, наблюдения, usability findings;
- гипотеза изменения;
- метрика успеха после изменения.

## UX friction audit

| Step | User intent | Expected action | Actual behavior | Friction | Evidence | Severity | Fix hypothesis |
|---|---|---|---|---|---|---:|---|
|  |  |  |  | unclear / slow / risky / hidden / irreversible | metric + observation | 1-5 |  |

## Qual + quant synthesis

| Signal type | Example | What it can prove | What it cannot prove alone |
|---|---|---|---|
| Funnel drop-off | users leave at step 3 | где есть проблема | почему именно они уходят |
| Click/error events | rage clicks, validation errors | какой элемент вызывает сбой | какой смысл пользователь ожидал |
| Time to complete | task takes 7 minutes instead of 2 | cost of friction | какая UI change точно поможет |
| Usability observation | user cannot find CTA | механизм friction | насколько проблема массовая |
| Interview quote | "я не понял, что будет дальше" | mental model mismatch | product impact без поведения |

## Метрики для UX/UI решения

| UX issue | Primary metric | Guardrail | Diagnostic metric |
|---|---|---|---|
| Непонятный CTA | click-through to next step | wrong clicks / support tickets | hover, scroll, repeated clicks |
| Длинная форма | completion rate | data quality / fraud | field error rate, time per field |
| Сложный onboarding | activation within 24h | retention D7 | step completion, first value time |
| Недоверие к экрану оплаты | payment conversion | refund/support load | payment error, abandon reason |
| Плохая навигация | task success rate | feature discoverability | search usage, backtracking |

## Redesign hypothesis

Формула:

```text
Если мы изменим [UI element / flow step],
то [segment] сможет [task] быстрее/увереннее,
потому что исчезнет [friction mechanism].
Мы поймем это по [primary metric],
при guardrail [risk metric].
```

## Связанные canonical notes

- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/02 Метрики и аналитика/11 Метрики продукта — полная система|11 Метрики продукта]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/02 Метрики и аналитика/14.1 Tracking plan, event contracts и analytics QA|14.1 Tracking plan]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/03 Эксперименты и причинность/30 A-B тесты для продукта|30 A-B тесты]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/UX-UI аналитика цифровых продуктов/01 Концепты/78.1 UX UI analytics - сценарии, friction, funnels и qual quant synthesis|78.1 UX UI analytics]]

## 2-minute start

1. Выбери один экран или один flow.
2. Назови пользовательскую задачу одним предложением.
3. Выпиши 3 шага сценария.
4. Для каждого шага поставь friction: `unclear`, `slow`, `risky`, `hidden` или `irreversible`.

## Finish criteria

- [ ] Есть карта сценария по шагам.
- [ ] Для каждого friction есть хотя бы один сигнал: metric или observation.
- [ ] Гипотеза изменения сформулирована через segment/task/friction.
- [ ] Есть primary metric, guardrail и diagnostic metric.
- [ ] Рекомендация не сводится к "сделать красивее".
