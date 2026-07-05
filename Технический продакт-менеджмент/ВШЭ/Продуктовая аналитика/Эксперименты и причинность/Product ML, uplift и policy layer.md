---
title: "31.2 Product ML, uplift и policy layer"
kind: "bridge"
module: "Эксперименты и причинность"
domain: "analytics"
learning_stage: "advanced"
pm_value: "high"
status: "evergreen"
source_origin: "Central University"
source_unit: "Product analytics roadmap"
source_pages: "roadmap synthesis"
source_docs:
  - "CU roadmap synthesis (product analytics)"
depends_on:
  - "31.1 Quasi-experiments - DiD, RD, IV, Synthetic Control, PSM"
  - "11 Метрики продукта — полная система"
related:
  - "45 Experiment governance, feature flags, rollout, rollback и holdouts"
  - "Технический продакт-менеджмент/Машинное обучение и Data Science/05 MLOps/10 MLOps и жизненный цикл модели"
  - "Технический продакт-менеджмент/Машинное обучение и Data Science/05 MLOps/10.1 MLflow, CI-CD и monitoring"
  - "Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.2 RNN, GAN и трансформеры"
tags:
  - "technical-product-management"
  - "product-analytics"
  - "product-ml"
  - "uplift"
  - "bandits"
---

# 31.2 Product ML, uplift и policy layer

> [!summary]
> Product ML становится частью продуктовой аналитики в тот момент, когда модель перестаёт быть “прогнозом ради прогноза” и превращается в policy engine: кому показать, что рекомендовать, кого удерживать, какой риск принять. Ключевой сдвиг здесь в том, что prediction и causality нужно соединять аккуратно, а не подменять одно другим.

## Схема policy layer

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

rectangle "Signals /\nfeatures" as Signals
rectangle "Prediction:\npropensity / score" as Prediction
rectangle "Causal layer:\nuplift / CATE" as Causal
rectangle "Policy:\nwho / what /\nwhen / cost" as Policy
rectangle "Exposure /\nintervention" as Exposure
rectangle "Business effect /\nholdout / monitoring" as Effect

Signals --> Prediction
Prediction --> Causal
Causal --> Policy
Policy --> Exposure
Exposure --> Effect
@enduml
```

## Prediction vs causality
Модель прогноза отвечает:
- кто likely churn;
- кто likely buy;
- что likely click.

Causal question отвечает:
- что будет, если именно этому сегменту показать интервенцию;
- кому treatment даст инкрементальный эффект;
- где изменение policy реально создаёт value.

Это принципиально разные вопросы.

## Почему plain propensity недостаточен
Пример:
- модель хорошо предсказывает churn;
- команда шлёт скидку самым рисковым пользователям;
- часть из них всё равно бы ушла;
- часть осталась бы и без скидки;
- скидка сожгла margin.

Value создаёт не propensity сама по себе, а policy:
- кому действовать;
- чем действовать;
- при какой cost curve.

## Uplift и CATE
`uplift modeling` пытается оценить не просто вероятность события, а **разницу эффекта treatment по сегментам**.

Идея:
- сегмент А может сильно выигрывать от интервенции;
- сегмент B почти не реагирует;
- сегмент C может даже пострадать.

Это ближе к реальному продукту, чем naïve “посылаем акцию тем, кто и так похож на уходящих”.

## Policy layer
`Policy layer` — это правило, которое использует предсказание и causal estimates для действия.

Примеры:
- кому показать retention-offer;
- кому отправить push;
- какой товар рекомендовать;
- какой fraud-case эскалировать на ручную проверку.

Хорошая policy layer учитывает:
- expected uplift;
- стоимость интервенции;
- capacity constraints;
- fairness / risk;
- guardrails.

## Где product ML пересекается с аналитикой
Аналитика здесь отвечает за:
- правильный label и objective;
- понимание target population;
- online / offline evaluation;
- policy thresholds;
- holdouts и post-launch monitoring.

Без этого ML превращается в локальную оптимизацию offline-metric.

## Метрики модели и метрики бизнеса
Нужно уметь связывать:
- `precision`, `recall`, `F1`, `ROC-AUC`;
- calibration;
- lift charts;
- downstream business value.

Вопрос не только в том, насколько хорошо модель классифицирует, а в том:
- сколько денег, retention, quality или saved effort даёт policy в проде.

## Calibration и доверие
Даже модель с хорошим ranking quality может быть плохо откалибрована.

Это опасно, когда от вероятности напрямую зависит действие:
- ставка;
- скидка;
- риск-порог;
- лимит exposure.

Поэтому для product ML calibration — не роскошь, а часть decision reliability.

## Drift и monitoring
После запуска нужно следить минимум за четырьмя вещами:
- feature drift;
- label drift;
- prediction distribution shift;
- business effect drift.

Модель может оставаться технически “живой”, но policy value уже может разрушиться.

## Bandits и adaptive allocation
`Bandits` полезны там, где:
- нужно быстро адаптировать allocation;
- варианты меняются часто;
- цена длинного fixed-horizon эксперимента высока.

Но bandits не отменяют causal discipline:
- нужен logging policy;
- нужен off-policy evaluation;
- нужны guardrails;
- нужен контроль regret и fairness.

## Где техпрод ошибается чаще всего
- думает, что хорошая offline AUC автоматически означает бизнес-успех;
- смешивает churn propensity и uplift;
- забывает про intervention cost;
- не держит holdout;
- не различает model monitoring и business monitoring.

## Кейс: churn prevention
### Плохая логика
- берём top-5% по churn score;
- даём всем скидку.

### Более зрелая логика
- оцениваем uplift интервенции;
- смотрим cost per saved user;
- вводим holdout;
- мониторим margin, retention и abuse.

Тогда ML работает как часть product decision system, а не как isolated model project.

## Что техпрод должен знать
- prediction и causality не одно и то же;
- policy layer — это место, где рождается бизнес-ценность;
- даже сильная модель требует rollout-discipline, holdout и мониторинга;
- часть product ML нужно читать не в терминах “accuracy”, а в терминах “decision quality”.

## Связанные заметки
- [[00 Карта темы]]
- [[31.1 Quasi-experiments - DiD, RD, IV, Synthetic Control, PSM]]
- [[45 Experiment governance, feature flags, rollout, rollback и holdouts]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/05 MLOps/10 MLOps и жизненный цикл модели]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/05 MLOps/10.1 MLflow, CI-CD и monitoring]]
- [[Технический продакт-менеджмент/Машинное обучение и Data Science/04 Deep Learning/09.2 RNN, GAN и трансформеры]]
