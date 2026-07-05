---
title: 30.2 Confidence intervals, p-value, power и MDE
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
- 30 A-B тесты для продукта
related:
- 30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud
- 30.3 CUPED, ANCOVA, stratification, sequential testing и switchback
- 60 Практикум по A-B тестам и причинности
- 63 Практикум по rollout, decision memo и causal readout
tags:
- technical-product-management
- ab-testing
- statistics
- power
- mde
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

# 30.2 Confidence intervals, p-value, power и MDE

> [!summary]
> Этот note нужен, чтобы A/B не превращался в шаманство вокруг одной цифры. Здесь собрана минимальная статистическая база, которую техпрод должен понимать руками: uplift, CI, p-value, power, MDE и связь этих величин с бизнес-решением.

## Схема statistical decisioning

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

rectangle "Observed uplift" as Uplift
rectangle "Confidence\ninterval" as CI
rectangle "p-value" as PValue
rectangle "Sample size /\nvariance /\nalpha" as Inputs
rectangle "Power /\nMDE" as Power
rectangle "Business\nthreshold" as Threshold
rectangle "Ship /\ncontinue /\nstop" as Decision

Uplift --> CI
CI --> Decision
PValue --> Decision
Inputs --> Power
Power --> Decision
Threshold --> Decision
@enduml
```

## С чего начинать
Для большинства продуктовых readout'ов нужен один и тот же базовый набор:
- абсолютный эффект;
- относительный эффект;
- confidence interval;
- p-value;
- sample size progress;
- business threshold.

Если какой-то из этих блоков отсутствует, решение становится либо слишком смелым, либо слишком размытым.

## Абсолютный и относительный uplift
Для бинарной метрики:

$$
\hat p_C = \frac{x_C}{n_C}, \qquad \hat p_T = \frac{x_T}{n_T}
$$

Абсолютный эффект:

$$
\Delta = \hat p_T - \hat p_C
$$

Относительный эффект:

$$
U_{rel} = \frac{\hat p_T - \hat p_C}{\hat p_C}
$$

### Что важно управленчески
- абсолютный эффект лучше показывает реальный масштаб изменения;
- относительный эффект лучше продаёт историю, но легко вводит в заблуждение при маленьком baseline.

## p-value: что это и что это не означает
`p-value` не отвечает на вопрос:
- “какова вероятность, что гипотеза верна?”;
- “насколько полезно это изменение бизнесу?”.

Он отвечает на другой вопрос:

> “Насколько необычен такой результат, если бы нулевая гипотеза была верна?”

Для бинарной метрики с pooled estimator:

$$
\hat p = \frac{x_T + x_C}{n_T + n_C}
$$

$$
z = \frac{\hat p_T-\hat p_C}{\sqrt{\hat p(1-\hat p)\left(\frac{1}{n_T}+\frac{1}{n_C}\right)}}
$$

## Confidence interval
`CI` показывает диапазон правдоподобных эффектов, совместимых с данными.

Простейшая форма:

$$
\Delta \pm z_{1-\alpha/2}\cdot SE
$$

Управленчески это важнее бинарного “significant / not significant”, потому что CI позволяет спросить:
- может ли эффект быть слишком маленьким для shipping;
- не может ли он быть даже вредным;
- насколько велик диапазон неопределенности.

## Почему CI почти важнее p-value
Команда часто спрашивает:
- “значимо или нет?”

Но более сильный вопрос:
- “какой диапазон эффекта всё ещё правдоподобен?”

Пример:
- CI `[0.1 п.п.; 0.3 п.п.]` и rollout cost высокий;
- формально эффект положительный, но бизнесово может быть не worth shipping.

## Power и beta
`Power` — это вероятность увидеть эффект, если он реально существует:

$$
Power = 1 - \beta
$$

Где:
- `alpha` — риск ложноположительного вывода;
- `beta` — риск ложноотрицательного вывода.

Если power низкая, нейтральный результат почти ничего не доказывает.

## MDE: minimum detectable effect
`MDE` — минимальный эффект, который тест способен надёжно заметить при заданных `alpha`, `power` и sample size.

Это не “желаемый рост”, а граница чувствительности эксперимента.

### Почему MDE управленчески критичен
Он заставляет договориться:
- какой эффект вообще meaningful;
- сколько времени команда готова ждать;
- хватит ли трафика;
- не нужно ли упростить вопрос или изменить дизайн.

## Приближённая формула sample size
Для бинарной метрики:

$$
n \approx \frac{2(z_{1-\alpha/2}+z_{1-\beta})^2 \bar p(1-\bar p)}{\delta^2}
$$

где:
- $\bar p$ — baseline rate;
- $\delta$ — минимальный абсолютный эффект.

## Быстрая интуиция
- чем меньше baseline, тем дороже заметить маленький эффект;
- чем меньше желаемый MDE, тем быстрее взрывается sample size;
- чем ниже трафик, тем сильнее стоит задуматься о variance reduction, triggered analysis или другом дизайне.

## Пример расчёта
Контроль:
- `2000 / 10000 = 20%`

Тест:
- `2200 / 10000 = 22%`

Получаем:

$$
\Delta = 0.22 - 0.20 = 0.02
$$

Относительный uplift:

$$
\frac{0.02}{0.20} = 10\%
$$

Практическая интерпретация:
- эффект положительный;
- но решение зависит ещё от CI, guardrails и business threshold.

## Что означает “статистически значимо, но бизнесово слабо”
Это ситуация, когда:
- трафика много;
- эффект стабилен;
- `p-value` маленький;
- но само изменение даёт слишком мало ценности относительно cost / risk.

В таком случае корректное решение может быть:
- не выкатывать;
- отложить;
- выкатить только в важный сегмент;
- искать более сильную гипотезу.

## Типовые ошибки интерпретации
- путать “не доказали эффект” и “доказали отсутствие эффекта”;
- считать, что `p < 0.05` автоматически означает “ship”;
- не различать absolute и relative lift;
- игнорировать CI;
- запускать тест без понимания MDE;
- забывать, что underpowered test может не увидеть нужный сигнал.

## Как техпрод должен этим пользоваться
Не нужно жить в формулах каждый день, но нужно уметь спросить:
- какой baseline;
- какой MDE;
- какой power;
- какой CI;
- выдерживает ли эффект business threshold;
- каков decision, если CI пересекает границу practical usefulness.

## Кейс: маленький uplift
### Ситуация
- uplift `+0.2 п.п.`;
- `p-value < 0.01`;
- latency guardrail слегка ухудшился;
- rollout cost высокий.

### Правильное чтение
Это не “победа”, а trade-off:
- формально эффект реален;
- practically effect может быть недостаточен;
- техническая цена может перевешивать выигрыш.

### Решение
Часто верный ответ:
- `do not ship`,
- или `iterate`.

## Что должно быть на scorecard
- absolute effect;
- relative effect;
- 95% CI;
- p-value;
- sample size vs planned size;
- MDE;
- business threshold;
- guardrails.

## Связанные заметки
- [[00 Карта темы]]
- [[30 A-B тесты для продукта]]
- [[30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud]]
- [[30.3 CUPED, ANCOVA, stratification, sequential testing и switchback]]
- [[60 Практикум по A-B тестам и причинности]]
- [[63 Практикум по rollout, decision memo и causal readout]]
