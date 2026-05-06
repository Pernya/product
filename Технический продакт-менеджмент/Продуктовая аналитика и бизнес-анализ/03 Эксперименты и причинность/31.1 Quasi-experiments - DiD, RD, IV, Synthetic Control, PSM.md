---
title: 31.1 Quasi-experiments - DiD, RD, IV, Synthetic Control, PSM
kind: method
module: Эксперименты и причинность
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
- 31 Корреляция и причинно-следственная связь
- 30 A-B тесты для продукта
related:
- 31.2 Product ML, uplift и policy layer
- 63 Практикум по rollout, decision memo и causal readout
- Технический продакт-менеджмент/Машинное обучение и Data Science/06 Практика и экзамен/11.5 Проверка гипотез и статистические критерии
tags:
- technical-product-management
- causal-inference
- did
- rd
- synthetic-control
- analytics
- review
- review/analytics
- review/concepts
study_read: false
study_practiced: false
review_group: Эксперименты и причинность
review_interval_days: 0
completion_state_auto: not-started
---

# 31.1 Quasi-experiments - DiD, RD, IV, Synthetic Control, PSM

> [!summary]
> Когда классический RCT невозможен, causal inference не заканчивается, но резко возрастает цена дизайна и допущений. Зрелая продуктовая аналитика здесь мыслит не “какую модель бы прогнать”, а “какой design даёт наиболее правдоподобную идентификацию эффекта”.

## Схема выбора quasi-experiment design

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

rectangle "RCT\nневозможен" as Start
rectangle "Pre/post +\ncontrol group" as DiD
rectangle "Cutoff /\nthreshold" as RD
rectangle "External\ninstrument" as IV
rectangle "One treated\nunit / market" as Synth
rectangle "Observed\ncovariates only" as PSM

Start --> DiD
Start --> RD
Start --> IV
Start --> Synth
Start --> PSM
@enduml
```

## Порядок силы доказательства
Практическое правило:
1. Если можно рандомизировать — рандомизируй.
2. Если нельзя — ищи natural experiment.
3. Если есть хороший design — только потом подключай модель.

Ошибочный путь:
- сразу строить сложную регрессию,
- не зафиксировав identification strategy.

## Difference-in-Differences
`DiD` полезен, когда есть:
- treatment group;
- control group;
- период `pre`;
- период `post`.

Идея:
- сравниваем не просто уровни,
- а разницу изменений между группами.

Формула:

$$
\tau_{DiD} = (\bar Y_{T,post}-\bar Y_{T,pre}) - (\bar Y_{C,post}-\bar Y_{C,pre})
$$

### Ключевое допущение
`parallel trends`:
- без treatment обе группы двигались бы похожим образом.

### Где это часто полезно
- новый тариф в одном регионе;
- изменение policy только для части клиентов;
- phased rollout, где ранние и поздние регионы можно использовать как design.

## Regression Discontinuity
`RD` работает, когда treatment включается по порогу.

Пример:
- скидка всем, у кого score выше `80`;
- ручная верификация всем, у кого fraud-risk выше порога;
- спецобработка клиентам выше revenue threshold.

Локальный эффект у порога:

$$
\tau_{RD} = \lim_{x\downarrow c} E[Y|X=x] - \lim_{x\uparrow c} E[Y|X=x]
$$

### Что важно
- это локальный эффект вокруг cutoff, а не “истина для всех”;
- ширина окна влияет на bias / variance trade-off;
- любые манипуляции вокруг порога разрушают доверие.

## Instrumental Variables
`IV` нужен, когда treatment эндогенен, но есть инструмент `Z`, который:
- влияет на вероятность treatment;
- не влияет на outcome напрямую, кроме как через treatment.

Схема:

$$
D = \pi_0 + \pi_1 Z + u
$$

$$
Y = \beta_0 + \beta_1 \hat D + \varepsilon
$$

### Когда это может появиться в продукте
- rollout availability зависит от случайной operational capacity;
- variation в exposure определяется внешним техническим ограничением;
- assignment driven by infrastructure artifact, который можно защитить как instrument.

IV мощный, но опасный: плохой инструмент хуже честно слабого вывода.

## Synthetic Control
Полезен, когда treatment один:
- один рынок;
- одна страна;
- один крупный B2B account;
- один big launch.

Идея:
- строим “синтетический контроль” как взвешенную смесь похожих единиц;
- сравниваем фактический post-treatment путь с этим synthetic baseline.

Это особенно полезно для:
- гео-запусков;
- изменений policy;
- крупных B2B / enterprise interventions.

## Propensity Score Matching
`PSM` и родственные matching / weighting методы полезны как более слабый observational tool, когда нет сильного design.

Смысл:
- попытаться сделать treated и untreated группы сопоставимыми по наблюдаемым признакам.

Но ограничение фундаментально:
- matching не исправляет ненаблюдаемые confounders.

Поэтому `PSM` — не замена RCT и не серебряная пуля. Это способ сделать observational evidence аккуратнее, но не “доказанным”.

## Как выбирать дизайн
| Ситуация | Что рассмотреть |
| --- | --- |
| есть pre/post и контрольная группа | DiD |
| treatment включается по порогу | RD |
| есть правдоподобный внешний инструмент | IV |
| treatment один и нужен контроль на уровне рынка/страны | synthetic control |
| сильного дизайна нет, но есть rich observed covariates | matching / weighting |

## Falsification и robustness
Хороший causal memo должен содержать:
- assumptions;
- sensitivity checks;
- falsification tests;
- robustness analysis;
- limits of external validity.

Без этого quasi-experiment превращается в красиво оформленный wishful thinking.

## Кейс: staged regional rollout
### Ситуация
Команда выкатывает новый тариф сначала в одном регионе, потом в остальных.

### Плохой вывод
- сравнить post-metric региона с его же прошлой неделей и объявить победу.

### Лучший дизайн
- взять похожий control-region;
- проверить pre-trends;
- провести DiD;
- зафиксировать ограничения: сезонность, конкурентные события, внешние кампании.

## Что техпрод должен уметь
- не требовать causal certainty там, где есть только слабое observational evidence;
- различать “design first” и “model first”;
- в enterprise / operational rollouts видеть шанс на natural experiments;
- формулировать результат с уровнем уверенности, а не в языке ложной абсолютности.

## Частые ошибки
- делать DiD без проверки pre-trends;
- делать RD на слишком широком окне;
- использовать IV без сильной causal story;
- выдавать matching за доказанную причинность;
- переносить local RD effect на всю популяцию;
- забывать про interference и policy spillovers.

## Связанные заметки
- [[00 Карта темы]]
- [[31 Корреляция и причинно-следственная связь]]
- [[30 A-B тесты для продукта]]
- [[31.2 Product ML, uplift и policy layer]]
- [[63 Практикум по rollout, decision memo и causal readout]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/06 Практика и экзамен/11.5 Проверка гипотез и статистические критерии]]
