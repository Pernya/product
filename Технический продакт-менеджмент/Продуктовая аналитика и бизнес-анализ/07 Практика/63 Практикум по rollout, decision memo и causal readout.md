---
title: 63 Практикум по rollout, decision memo и causal readout
kind: practice
module: Практика
domain: analytics
learning_stage: advanced
pm_value: high
status: evergreen
source_origin: Central University
source_unit: Product analytics roadmap
source_pages: roadmap synthesis
source_docs:
- CU roadmap synthesis (product analytics)
depends_on:
- 30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud
- 30.2 Confidence intervals, p-value, power и MDE
- 45 Experiment governance, feature flags, rollout, rollback и holdouts
related:
- 31.1 Quasi-experiments - DiD, RD, IV, Synthetic Control, PSM
- 31.2 Product ML, uplift и policy layer
- 99 Вопросы для повторения
tags:
- technical-product-management
- practice
- rollout
- decision-memo
- causal-readout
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

# 63 Практикум по rollout, decision memo и causal readout

> [!summary]
> Этот практикум тренирует самую дорогую часть продуктовой аналитики: превращение измерения в решение. Здесь важен не только счёт, но и формулировка действия: `ship`, `iterate`, `rollback`, `hold`, `segment-only rollout`.

## Схема decision memo flow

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

rectangle "Trust layer" as Trust
rectangle "Primary metric\n+ uncertainty" as Primary
rectangle "Guardrails /\nsegment harm" as Guardrails
rectangle "Action:\nship / hold /\niterate / rollback" as Action
rectangle "Monitor /\nholdout /\nnext memo" as Monitor

Trust --> Primary
Primary --> Guardrails
Guardrails --> Action
Action --> Monitor
@enduml
```

## Как проходить кейсы
Для каждого кейса ответь:
1. Доверяешь ли ты измерению?
2. Что говорит primary metric?
3. Что происходит с guardrails?
4. Каков business threshold?
5. Какое действие следует прямо сейчас?

## Кейс 1. Красивый uplift, плохой SRM
### Условие
- primary metric растёт на `+3 п.п.`;
- split ожидался `50/50`, факт `57/43`.

### Решение
Нельзя читать causal effect, пока не разобран SRM.

### Правильное действие
- `hold`;
- root cause analysis;
- не ship.

### Decision memo
- trust layer failed;
- результат временно невалиден;
- нужен разбор рандомизации / logging.

## Кейс 2. Positive primary, bad guardrail
### Условие
- activation вырос;
- support contacts и latency ухудшились.

### Решение
Это не автоматический success.

### Возможные действия
- `iterate`;
- `segment rollout`;
- `rollback`, если вред системный.

### Что написать в memo
- primary positive;
- operational harm observed;
- full rollout blocked;
- next step: isolate segment or fix technical cause.

## Кейс 3. Neutral overall, strong new-user segment
### Условие
- overall эффект близок к нулю;
- в сегменте новых мобильных пользователей effect сильный.

### Решение
Не full ship и не discard.

### Действие
- `segment-only rollout`;
- удержать остальные сегменты в control / holdout;
- повторно проверить устойчивость сигнала.

## Кейс 4. Underpowered neutral result
### Условие
- эффекта нет;
- но sample size ниже planned;
- MDE оказался слишком агрессивным.

### Решение
Это не “доказали отсутствие эффекта”.

### Действие
- `continue if still feasible`;
- либо `stop as non-informative` и переформулировать дизайн.

## Кейс 5. Post-launch decay
### Условие
- в эксперименте всё было хорошо;
- после rollout через две недели effect исчез;
- holdout показывает возврат к baseline.

### Решение
Возможные причины:
- novelty effect;
- segment saturation;
- drift in traffic mix;
- operational issues after broader exposure.

### Действие
- `investigate`;
- возможно `rollback` или narrow exposure;
- обновить policy / rollout criteria.

## Кейс 6. Quasi-experiment
### Условие
Полный RCT невозможен. Есть rollout по регионам, pre/post данные и сопоставимый control-region.

### Что писать в memo
- design: `DiD`;
- assumptions: parallel trends;
- risks: внешние события, региональная сезонность;
- confidence: medium;
- action: cautious rollout with monitoring.

### Вывод
Важно не притворяться, что это RCT. Нужно честно обозначить evidence level.

## Шаблон decision memo
### 1. Что изменили
- feature / treatment;
- target population;
- период.

### 2. Что произошло
- primary metric;
- CI / uncertainty;
- guardrails;
- segments.

### 3. Насколько доверяем
- SRM;
- logging quality;
- freshness;
- known caveats.

### 4. Какое решение
- ship;
- iterate;
- rollback;
- segment-only rollout;
- continue experiment;
- stop as non-informative.

### 5. Что дальше мониторим
- rollout ring;
- holdout;
- operational metrics;
- monitoring window.

## Чему должен научить практикум
- отделять measurement from decision;
- не пугаться neutral result, если он underpowered;
- не называть победой dirty experiment;
- формулировать действие, а не только наблюдение;
- думать о rollout как о продолжении аналитики.

## Связанные заметки
- [[30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud]]
- [[30.2 Confidence intervals, p-value, power и MDE]]
- [[31.1 Quasi-experiments - DiD, RD, IV, Synthetic Control, PSM]]
- [[31.2 Product ML, uplift и policy layer]]
- [[45 Experiment governance, feature flags, rollout, rollback и holdouts]]
- [[99 Вопросы для повторения]]
