---
title: "76.1 Research design - вопрос, метод, выборка, evidence quality"
kind: "concept"
module: "Основы проведения продуктовых исследований"
domain: "product-analytics"
learning_stage: "core"
pm_value: "high"
status: "evergreen"
generated_by: "codex-practice-sync-2026-06-25"
tags:
  - technical-product-management
  - research
  - discovery
  - evidence
study_read: false
study_practiced: false
study_repeated: false
review_count: 0
completion_state_auto: "not-started"
---

# 76.1 Research design - вопрос, метод, выборка, evidence quality

> [!summary]
> Исследование начинается не с интервью и не с анкеты. Оно начинается с решения, которое команда хочет принять, и с uncertainty, которое мешает принять это решение.

## Каркас исследования
```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 18
rectangle "Decision" as D
rectangle "Uncertainty" as U
rectangle "Research question" as Q
rectangle "Method" as M
rectangle "Sample" as S
rectangle "Evidence" as E
rectangle "Decision update" as R
D --> U --> Q --> M --> S --> E --> R
@enduml
```

## Частые ошибки
- спрашивать “нравится ли идея” вместо восстановления поведения;
- делать опрос, когда нужно понять мотивацию;
- делать интервью без критериев отбора;
- считать цитату доказательством;
- не отделять факт от интерпретации.

## Evidence quality
Сильный вывод держится на триангуляции: поведение, слова, данные продукта и контекст рынка должны не противоречить друг другу.

## Method selection matrix

| Нужно понять | Лучше начать с | Почему | Что будет плохим результатом |
|---|---|---|---|
| Есть ли проблема | problem interview | восстанавливает реальный опыт и workaround | мнение "идея интересная" без прошлого поведения |
| Как пользователь проходит сценарий | usability test | показывает friction в действии | общие пожелания без наблюдения задачи |
| Насколько проблема распространена | survey | даёт масштаб и сегментацию | выборка не соответствует целевому сегменту |
| Что происходит в продукте | analytics / funnel | показывает поведение и потери | нет объяснения причины drop-off |
| Какие альтернативы есть на рынке | desk research / competitor analysis | даёт контекст решений и цен | список конкурентов без comparison criteria |
| Почему метрика изменилась | mixed methods | соединяет поведение, данные и интервью | одна цитата как объяснение всей метрики |

## Sample design

| Ошибка выборки | Почему опасно | Как исправить |
|---|---|---|
| брать только знакомых | социальная желательность, нерелевантный контекст | рекрутинг по behavioral criteria |
| смешивать разные сегменты | противоречивые выводы | отдельно анализировать segment / maturity / frequency |
| брать только активных пользователей | не видно барьеров входа | добавить churned, inactive, failed onboarding |
| брать только happy customers | переоценка ценности | добавить dissatisfied / workaround-heavy users |
| мало респондентов без stopping rule | выводы случайны | заранее задать saturation или confidence threshold |

## Evidence strength

| Evidence | Strength | Use |
|---|---|---|
| Observed behavior | high | подтверждать friction, workaround, task failure |
| Product logs | high | измерять масштаб, частоту, funnel impact |
| Recent story | medium-high | понимать контекст и мотивацию |
| Quote/opinion | medium-low | иллюстрировать, но не доказывать |
| Hypothetical intent | low | не использовать как основание для roadmap |

## Decision update

Исследование должно закончиться одним из решений:

- continue: гипотеза стала сильнее, можно проектировать solution или experiment;
- pivot: проблема есть, но сегмент/сценарий/позиционирование другие;
- stop: evidence weak или проблема не стоит решения;
- collect more: данных недостаточно, но риск важный;
- instrument: сначала нужны events/analytics, иначе qualitative evidence не масштабируется.

## Связанные notes

- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Основы проведения продуктовых исследований/02 Практика/76.P1 Практика - исследовательский план и interview guide|76.P1 Research practice]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/01 Основы продукта/03 Discovery, Delivery и Learning Loop|03 Discovery, Delivery и Learning Loop]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/02 Метрики и аналитика/16 Добавленная ценность — JTBD и PMF|16 JTBD и PMF]]

## Review prompts

- Какое решение должно изменить исследование?
- Почему выбранный метод подходит под uncertainty?
- Какая выборка нужна, чтобы вывод не был мусором?
- Как отличить факт, интерпретацию и рекомендацию?
- Что должно случиться, чтобы команда остановила инициативу?
