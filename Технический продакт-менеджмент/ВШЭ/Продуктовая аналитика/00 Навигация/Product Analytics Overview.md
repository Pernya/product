---
title: "Product Analytics Overview"
kind: "index"
module: "Навигация"
domain: "product-analytics"
learning_stage: "core"
pm_value: "high"
status: "evergreen"
source_docs:
  - "product analytics package"
depends_on:
  - "00 Карта темы"
related:
  - "Технический продакт-менеджмент/Машинное обучение и Data Science/06 Практика и экзамен/11.7 A-B тесты и экспериментальный дизайн"
  - "02 Канонический маршрут - продуктовая аналитика, бизнес-анализ и МУЦП"
  - "03 Router - слои, дубли и правила пересборки"
  - "94 Дедупликация продуктовой аналитики и МУЦП"
tags:
  - technical-product-management
  - product-analytics
  - metrics
  - index
---

# Product Analytics Overview

> [!summary]
> Единый обзор product analytics слоя: какие метрики на каком уровне живут, где они объясняются и кто в типовой команде ими владеет. Это note полезен, когда нужно быстро восстановить систему целиком, а не перечитывать главы по одной.

## Как читать этот обзор
- Если нужен ответ на вопрос “какую метрику мы вообще двигаем”, начинай с таблицы уровней.
- Если нужен маршрут от ценности к решению, смотри рабочий поток.
- Если нужен мост к статистике или архитектуре данных, смотри раздел bridges.
- Если непонятно, читать core-note или МУЦП-заметку, сначала смотри [[02 Канонический маршрут - продуктовая аналитика, бизнес-анализ и МУЦП]].

> [!info]
> После пересборки `Product Analytics Overview` остаётся обзором метрик и decision-system, а не главным MOC всего раздела. Главный вход: [[00 Карта темы]]. Правила слоёв: [[03 Router - слои, дубли и правила пересборки]]. Карта дублей: [[94 Дедупликация продуктовой аналитики и МУЦП]].

## Иерархия метрик
| Metric / Layer | Level | Note | Typical owner |
| --- | --- | --- | --- |
| North Star Metric | product / company | [[11 Метрики продукта — полная система|12 North Star Metric, AAARRR и HEART]] | product leadership |
| OEC / metric charter / business thresholds | strategy / decision | [[12 Decision architecture - metric charter, OEC и guardrails]] | product lead + analyst |
| Business model / platform logic | strategy / economics | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/00 Навигация/70 Цифровые бизнес-модели и платформенная стратегия|70 Цифровые бизнес-модели]] | product lead |
| Revenue / LTV / ARPU | business | [[11 Метрики продукта — полная система]] | product + finance |
| Activation / Retention / Churn | product | [[10 Продуктовая аналитика - что это и как она помогает продукту]] | product manager |
| AAARRR stages | growth | [[11 Метрики продукта — полная система|12 North Star Metric, AAARRR и HEART]] | growth / product |
| HEART metrics | UX / product | [[11 Метрики продукта — полная система|12 North Star Metric, AAARRR и HEART]] | product + UX |
| Hypothesis target metric | experiment | [[13 HADI и цикл работы с гипотезами]] | product + analyst |
| Tracking plan / event contracts | data collection | [[14.1 Tracking plan, event contracts и analytics QA]] | product + analyst + analytics engineer |
| Semantic layer / marts / metric governance | analytics engineering | [[14.2 Semantic layer, marts и metric governance]] | analytics eng + analyst |
| Decision dashboards / experiment scorecards | decision interface | [[15.1 Decision dashboards, experiment scorecards и monitor dashboards]] | analyst + product |
| Learning readout / decision packet | experiment / decision | [[03.1 Learning - как превращать запуск в знание, решение и следующий шаг]] | product + analyst + lead |
| Primary / guardrail metrics | experiment | [[30 A-B тесты для продукта]] | product + analyst |
| Trustworthiness of measurement | experiment trust | [[30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud]] | analyst + experimentation owner |
| CI / p-value / power / MDE | inferential layer | [[30.2 Confidence intervals, p-value, power и MDE]] | analyst |
| CUPED / sequential / switchback | advanced experiment design | [[30.3 CUPED, ANCOVA, stratification, sequential testing и switchback]] | analyst + experimentation owner |
| Causal interpretation / confounders | experiment / decision quality | [[31 Корреляция и причинно-следственная связь]] | product + analyst |
| Quasi-experiments | causal design beyond RCT | [[31.1 Quasi-experiments - DiD, RD, IV, Synthetic Control, PSM]] | analyst + lead |
| Product ML / policy | ML-driven product decisions | [[31.2 Product ML, uplift и policy layer]] | product + ML + analyst |
| Rollout / rollback / holdouts | delivery governance | [[45 Experiment governance, feature flags, rollout, rollback и holdouts]] | product + engineering + analyst |
| GTM / launch system | launch / market entry | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Маркетинг и запуск цифровых продуктов/00 Навигация/71 Маркетинг, go-to-market и системный запуск цифровых продуктов|71 Маркетинг и запуск]] | product + growth |
| Innovation / team / growth strategy | leadership / operating model | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Инновационное лидерство/00 Навигация/72 Инновационное лидерство, культура стартапа и корпоративный рост|72 Инновационное лидерство]] | product lead |
| Validation / traction / finance | discovery / investment readiness | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Техноброкер/00 Навигация/73 Техноброкер - валидация боли, трекшн, финмодель и инвестподготовка|73 Техноброкер]] | product + founder / lead |
| Event quality / grain correctness | data quality | [[14 SQL, события и корректность данных]] | analyst / data engineer |
| Decision dashboards | communication | [[15 Визуализация данных и data storytelling]] | analyst / product |

## Рабочий поток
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

rectangle "Value /\nBusiness model" as V
rectangle "Lifecycle /\nMetrics" as M
rectangle "Decision architecture" as D
rectangle "Tracking /\nSemantic layer" as T
rectangle "Hypotheses /\nExperiment" as E
rectangle "Trust /\nInference" as I
rectangle "Causal /\nProduct ML" as C
rectangle "Learning /\nDecision" as L
rectangle "Rollout /\nDelivery" as R
rectangle "Launch /\nTraction" as G

V --> M
M --> D
D --> T
T --> E
E --> I
I --> C
C --> L
L --> R
G --> L
@enduml
```

### Опорные узлы потока
- `Value model` -> [[02 Как продукт создает ценность]]
- `Business model / platform logic` -> [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/00 Навигация/70 Цифровые бизнес-модели и платформенная стратегия|70 Цифровые бизнес-модели]]
- `Lifecycle framing` -> [[03 Discovery, Delivery и Learning Loop]]
- `Metrics system` -> [[11 Метрики продукта — полная система]]
- `Decision architecture` -> [[12 Decision architecture - metric charter, OEC и guardrails]]
- `Tracking readiness` -> [[14.1 Tracking plan, event contracts и analytics QA]]
- `Semantic layer` -> [[14.2 Semantic layer, marts и metric governance]]
- `Decision interfaces` -> [[15.1 Decision dashboards, experiment scorecards и monitor dashboards]]
- `Hypothesis loop` -> [[13 HADI и цикл работы с гипотезами]]
- `Experiment` -> [[30 A-B тесты для продукта]]
- `Trust layer` -> [[30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud]]
- `Inference basics` -> [[30.2 Confidence intervals, p-value, power и MDE]]
- `Advanced design` -> [[30.3 CUPED, ANCOVA, stratification, sequential testing и switchback]]
- `Causal interpretation` -> [[31 Корреляция и причинно-следственная связь]]
- `Quasi-experiments` -> [[31.1 Quasi-experiments - DiD, RD, IV, Synthetic Control, PSM]]
- `Product ML bridge` -> [[31.2 Product ML, uplift и policy layer]]
- `Learning readout` -> [[03.1 Learning - как превращать запуск в знание, решение и следующий шаг]]
- `Rollout governance` -> [[45 Experiment governance, feature flags, rollout, rollback и holdouts]]
- `Launch / GTM` -> [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Маркетинг и запуск цифровых продуктов/00 Навигация/71 Маркетинг, go-to-market и системный запуск цифровых продуктов|71 Маркетинг и запуск]]
- `Traction / finance / validation` -> [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Техноброкер/00 Навигация/73 Техноброкер - валидация боли, трекшн, финмодель и инвестподготовка|73 Техноброкер]]
- `Decision` -> [[20 Приоритизация как система управления ресурсом]]
- `Delivery under constraints` -> [[40 Процессы продуктовой разработки и flow management]]

## Что особенно важно техпродакту
- Не смешивать ценность, метрику и causal proof.
- Не путать dashboard с decision system.
- Не считать, что наличие dashboard уже означает понимание продукта.
- Видеть, как изменение в behaviour должно дойти до business metric.
- Помнить, что metric ownership и decision ownership не всегда совпадают.

## Типовые маршруты
### Если проблема в retention
- [[02 Как продукт создает ценность]]
- [[10 Продуктовая аналитика - что это и как она помогает продукту]]
- [[11 Метрики продукта — полная система]]
- [[13 HADI и цикл работы с гипотезами]]
- [[31 Корреляция и причинно-следственная связь]]

### Если вопрос в эксперименте
- [[13 HADI и цикл работы с гипотезами]]
- [[14 SQL, события и корректность данных]]
- [[30 A-B тесты для продукта]]
- [[30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud]]
- [[30.2 Confidence intervals, p-value, power и MDE]]
- [[60 Практикум по A-B тестам и причинности]]

### Если нужно построить зрелую analytics function
- [[12 Decision architecture - metric charter, OEC и guardrails]]
- [[14.1 Tracking plan, event contracts и analytics QA]]
- [[14.2 Semantic layer, marts и metric governance]]
- [[15.1 Decision dashboards, experiment scorecards и monitor dashboards]]
- [[45 Experiment governance, feature flags, rollout, rollback и holdouts]]

### Если вопрос в выборе, что делать дальше
- [[20 Приоритизация как система управления ресурсом]]
- [[22 Как комбинировать фреймворки и вести backlog]]
- [[42 Ограничения системы и непрерывное улучшение]]

## Bridges
- Для глубокой статистики: [[Технический продакт-менеджмент/Машинное обучение и Data Science/06 Практика и экзамен/11.5 Проверка гипотез и статистические критерии|проверка гипотез]]
- Для продвинутого дизайна экспериментов: [[Технический продакт-менеджмент/Машинное обучение и Data Science/06 Практика и экзамен/11.7 A-B тесты и экспериментальный дизайн|A/B и экспериментальный дизайн]]
- Для архитектурного контекста данных: [[Технический продакт-менеджмент/Архитектура предприятия/04 Представления и домены/10 Домен данных - обзор|домен данных]]
- Для MLOps и model monitoring: [[Технический продакт-менеджмент/Машинное обучение и Data Science/05 MLOps/10 MLOps и жизненный цикл модели|MLOps]]

## Dynamic view
```dataview
TABLE WITHOUT ID
  file.link as "Note",
  kind as "Kind",
  module as "Module",
  pm_value as "PM Value"
FROM "Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ"
WHERE module = "Метрики и аналитика" OR module = "Эксперименты и причинность"
SORT module ASC, file.name ASC
```
