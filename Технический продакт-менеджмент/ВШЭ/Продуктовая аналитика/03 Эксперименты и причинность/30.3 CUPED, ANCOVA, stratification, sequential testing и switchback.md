---
title: 30.3 CUPED, ANCOVA, stratification, sequential testing и switchback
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
- 11.7 A-B тесты и экспериментальный дизайн
depends_on:
- 30.2 Confidence intervals, p-value, power и MDE
related:
- 31.1 Quasi-experiments - DiD, RD, IV, Synthetic Control, PSM
- 60 Практикум по A-B тестам и причинности
- 63 Практикум по rollout, decision memo и causal readout
tags:
- technical-product-management
- ab-testing
- cuped
- sequential-testing
- switchback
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

# 30.3 CUPED, ANCOVA, stratification, sequential testing и switchback

> [!summary]
> Обычный fixed-horizon A/B покрывает не все реальные продуктовые ситуации. Как только трафик дорогой, эффект малый, есть pre-treatment covariates, частичное exposure или interference, команде нужны более сильные методы: variance reduction, stratification, sequential discipline и альтернативные дизайны вроде switchback.

## Схема advanced experiment design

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

rectangle "Baseline\nA/B" as AB
rectangle "Variance\nreduction:\nCUPED / ANCOVA" as Variance
rectangle "Balanced split:\nstratification" as Strat
rectangle "Reading over time:\nsequential testing" as Sequential
rectangle "Interference /\noperational exposure:\nswitchback" as Switchback

AB --> Variance
AB --> Strat
AB --> Sequential
AB --> Switchback
@enduml
```

## Когда обычного A/B уже мало
Сигналы:
- трафика мало, а MDE хочется маленький;
- поведение пользователя сильно зависит от history;
- outcome доступен не сразу;
- treatment действует только на subset пользователей;
- есть spillovers между группами;
- команда хочет читать эксперимент по ходу, а не ждать fixed horizon.

## Stratification
`Stratified randomization` заранее разбивает популяцию по важным факторам:
- страна;
- платформа;
- heavy vs light users;
- new vs returning;
- B2B-tier.

Зачем:
- уменьшить риск дисбаланса;
- повысить точность;
- сделать чтение результата устойчивее для ключевых страт.

Важно:
- stratification нужно закладывать до запуска;
- strata должны быть логически оправданы, а не придуманы после чтения эффекта.

## ANCOVA
`ANCOVA` использует pre-treatment ковариаты в анализе, чтобы лучше объяснить вариативность outcome.

Интуиция:
- если часть будущего outcome уже объясняется известной историей пользователя,
- можно “вычесть” эту вариативность и заметить treatment effect точнее.

Это полезно, когда есть:
- historical revenue;
- historical sessions;
- pre-period engagement.

## CUPED
`CUPED` — один из самых практичных способов снизить дисперсию в онлайн-экспериментах.

Идея:
- есть переменная $X$, измеренная до treatment;
- она коррелирует с outcome $Y$;
- тогда часть шума можно убрать.

Упрощённая логика:

$$
Y' = Y - \theta(X - \bar X)
$$

Где:
- $Y$ — outcome;
- $X$ — pre-treatment covariate;
- $\theta$ — коэффициент коррекции.

Эффект по variance:

$$
Var_{adj} \approx Var \cdot (1-r^2)
$$

Значит:
- при сильной корреляции между `X` и `Y`,
- тест становится чувствительнее без роста трафика.

### Главное правило
Covariate должен быть:
- `pre-treatment`;
- не подвержен влиянию treatment.

Если ковариата уже затронута treatment, коррекция может внести bias.

## Triggered analysis
Иногда treatment может повлиять только на subset пользователей.

Пример:
- новую paywall-механику видят только пользователи, дошедшие до paywall.

Тогда triggered analysis отвечает на вопрос:
- что произошло среди реально затронутых?

Но для rollout-решения этого мало. Нужен ещё `all-up` взгляд:
- каков diluted effect на общей популяции;
- не исчезает ли бизнес-смысл при переходе к full population.

## Sequential testing
Главная проблема peeking:
- если смотреть fixed-horizon p-value слишком много раз,
- false positive risk растёт.

Значит, если команда хочет читать эксперимент “по мере накопления данных”, нужны:
- pre-specified looks;
- alpha spending;
- или sequential / always-valid framework.

Техпрод не обязан выводить формулу alpha-spending, но обязан знать:
- нельзя бесконечно “подглядывать” обычный p-value безнаказанно;
- нужен согласованный режим чтения результата.

## Multiple testing
Проблема возникает, когда команда одновременно читает:
- много метрик;
- много сегментов;
- много вариантов;
- много post-hoc cuts.

Тогда шанс ложной находки растёт.

Практическое правило:
- `primary metric` читается как основной тест;
- `secondary metrics` требуют дисциплины;
- сегментный анализ без preregistration — это mostly exploration;
- post-hoc инсайты нужно подтверждать повторным запуском.

## Switchback
`Switchback` полезен там, где обычный user-level split не работает из-за interference.

Примеры:
- marketplace;
- dispatch;
- pricing;
- логистика;
- real-time allocation.

Идея:
- treatment и control меняются по временным слотам или operational units;
- система сравнивает периоды, а не отдельных пользователей.

Это сложнее в интерпретации, но лучше соответствует реальному механизму воздействия.

## Interference и spillovers
Классический A/B предполагает, что treatment одного участника не меняет outcome другого.

Когда это не так:
- network effects;
- social features;
- marketplace equilibrium;
- shared queue / capacity,

то naive split даёт смещённый результат.

Поэтому иногда нужны:
- cluster randomization;
- geo tests;
- switchback;
- holdout at broader level.

## Как выбирать метод
| Ситуация | Что помогает |
| --- | --- |
| малый трафик и сильная history | CUPED / ANCOVA |
| важные strata заранее известны | stratified randomization |
| treatment видят не все eligible users | triggered + all-up analysis |
| хочется смотреть тест по ходу | sequential discipline |
| много arms и сегментов | multiplicity control |
| сильное interference | switchback / cluster design |

## Кейс: dispatch algorithm
### Ситуация
Алгоритм распределения заказов меняет поведение всей очереди.

### Ошибка
Рандомизировать отдельных курьеров или пользователей так, будто treatment локален.

### Корректный ход
Использовать switchback:
- окна времени;
- регионы;
- фиксированные operational slots.

Так causal question становится ближе к реальному механизму.

## Что техпрод должен знать
- CUPED и ANCOVA — это способы повысить чувствительность, а не “улучшить результат”;
- triggered analysis нельзя путать с all-up business effect;
- sequential reading требует дисциплины дизайна;
- switchback нужен не “потому что модно”, а когда есть real interference.

## Частые ошибки
- применять коррекцию на post-treatment covariate;
- читать triggered uplift как решение для всей популяции;
- делать много сегментных срезов и верить первому красивому;
- подглядывать fixed-horizon p-value каждый день;
- игнорировать interference в marketplace и network features.

## Связанные заметки
- [[00 Карта темы]]
- [[30.2 Confidence intervals, p-value, power и MDE]]
- [[31.1 Quasi-experiments - DiD, RD, IV, Synthetic Control, PSM]]
- [[60 Практикум по A-B тестам и причинности]]
- [[63 Практикум по rollout, decision memo и causal readout]]
