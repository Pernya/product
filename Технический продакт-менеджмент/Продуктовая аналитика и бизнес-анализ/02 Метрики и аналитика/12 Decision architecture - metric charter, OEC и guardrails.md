---
title: 12 Decision architecture - metric charter, OEC и guardrails
kind: framework
module: Метрики и аналитика
domain: analytics
learning_stage: advanced
pm_value: high
status: evergreen
source_origin: Central University
source_unit: Public Notion pages + product analytics roadmap
source_pages: CU public pages; roadmap synthesis
source_docs:
- 02 Notion - Главное. Метрики.md
- CU roadmap synthesis (product analytics)
depends_on:
- 02 Как продукт создает ценность
- 10 Продуктовая аналитика - что это и как она помогает продукту
- 11 Метрики продукта — полная система
related:
- 13 HADI и цикл работы с гипотезами
- 30 A-B тесты для продукта
- 62 Практикум по tracking plan, витринам и scorecards
- 90 Глоссарий
tags:
- technical-product-management
- product-analytics
- decision-architecture
- metrics
- oec
- guardrails
- analytics
- review
- review/analytics
- review/concepts
study_read: false
study_practiced: false
review_group: Метрики и аналитика
review_interval_days: 0
completion_state_auto: not-started
---

# 12 Decision architecture - metric charter, OEC и guardrails

> [!summary]
> Сильная аналитика начинается не с SQL и не с A/B, а с решения о том, **что именно считается успехом** и при каком эффекте команда действительно готова shipping. Decision architecture переводит стратегию продукта в управляемый набор метрик, порогов и правил интерпретации.

## Зачем нужен этот слой
Типовая ошибка команды выглядит так:
- гипотеза есть;
- данные есть;
- dashboard есть;
- а критерия решения нет.

В итоге после запуска команда спорит:
- “считать ли это победой?”;
- “какая метрика главнее?”;
- “насколько падение latency или retention допустимо?”;
- “если uplift маленький, но p-value красивый, выкатываем или нет?”.

Decision architecture нужна, чтобы этот спор происходил **до запуска**, а не после.

## Что здесь должно появиться на выходе
Минимальный артефакт зрелой команды:
- `metric charter`;
- одна `OEC` или `primary metric`;
- список `secondary metrics`;
- список `guardrails`;
- `minimal meaningful effect`;
- `business threshold`;
- `ship / iterate / rollback criteria`.

Если после чтения результатов команда всё ещё спорит, какая метрика была главной, значит metric charter был не сделан.

## Как мыслить об OEC
`OEC` (`Overall Evaluation Criterion`) — это не “любая важная цифра”. Это главная метрика или мета-критерий, который должен лучше всего отражать продуктовую ценность с учетом реальных trade-off.

Хорошая `OEC`:
- чувствительна к изменению;
- связана с ценностью для пользователя;
- достаточно стабильна для измерения;
- не слишком легко взламывается локальной оптимизацией;
- может быть интерпретирована бизнесом.

Плохая `OEC`:
- выбирается потому, что уже есть в дашборде;
- движется слишком поздно или слишком шумно;
- не связана с реальной ценностью;
- легко улучшается ценой разрушения системы ниже по воронке.

## Primary, secondary и guardrails
### Primary metric
Это метрика, по которой принимается основное решение о направлении эффекта.

Примеры:
- signup completion;
- activation to first value;
- day-7 retained user rate;
- paid conversion;
- revenue per eligible user.

### Secondary metrics
Они помогают объяснить механизм и увидеть, где именно сработало изменение.

Примеры:
- CTR на CTA;
- completion отдельных шагов формы;
- average time to value;
- downstream conversion.

### Guardrails
Это метрики, которые нельзя ломать ради локального роста.

Типовые guardrails:
- error rate;
- crash rate;
- latency;
- refund rate;
- support contacts;
- cancellation rate;
- retention quality;
- fraud / abuse.

Главное правило: `primary` отвечает на вопрос “стало ли лучше”, а `guardrails` отвечают “не купили ли мы рост слишком дорогой ценой”.

## Metric charter как операционный документ
У каждой важной гипотезы должен быть короткий charter.

### Что в него входит
| Поле | Что фиксируем |
| --- | --- |
| Problem | какую проблему решаем |
| Hypothesis | какой causal-механизм ожидаем |
| Target population | на кого действует изменение |
| OEC / primary | что двигаем в первую очередь |
| Secondary metrics | что помогает понять механизм |
| Guardrails | что не должно деградировать |
| Minimal meaningful effect | какой эффект worth shipping |
| Time horizon | когда ожидаем увидеть сигнал |
| Decision rule | при каких условиях ship / iterate / rollback |
| Owner | кто отвечает за вывод |

### Что техпрод должен уметь здесь
- переводить JTBD и ценность продукта в измеримую цель;
- отличать metric for explanation от metric for decision;
- заранее фиксировать допустимый риск;
- привязывать эффект к экономике, а не только к статистике.

## Metric tree и декомпозиция
Одна метрика почти никогда не живет сама по себе.

Пример:

```plantuml
@startuml
top to bottom direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 16
skinparam linetype ortho
skinparam rectangle {
  BackgroundColor #F8FAFC
  BorderColor #0F172A
  FontColor #0F172A
}

rectangle "Ценность продукта" as A
rectangle "Activation to first value" as B
rectangle "Signup completion" as C
rectangle "Time to first value" as D
rectangle "Retention" as E
rectangle "Revenue" as F
rectangle "Error rate guardrail" as G
rectangle "Support load guardrail" as H

A --> B
B --> C
B --> D
A --> E
A --> F
B --> G
B --> H
@enduml
```

Смысл metric tree:
- видеть, какая метрика верхнего уровня двигается;
- понимать, через какие промежуточные метрики это изменение должно пройти;
- не путать корневую цель с локальным operational proxy.

## Business threshold и минимально значимый эффект
Статистическая значимость сама по себе не отвечает на вопрос “стоит ли shipping”.

Нужен бизнес-порог:

$$
\text{Incremental Value} = \Delta_{metric} \times \text{volume} \times \text{unit value}
$$

В принятии решения полезнее мыслить так:

$$
\text{Ship iff } \mathbb{E}[\text{value}] - \mathbb{E}[\text{cost + risk}] > 0
$$

Это заставляет команду задать вопросы:
- сколько стоит rollout;
- насколько обратимы риски;
- есть ли технический или support-cost;
- нужен ли partial rollout вместо full ship.

## Как выбирать одну primary metric
Практическая эвристика:
1. Выбери метрику, которая ближе всего к ценности.
2. Проверь, что она измерима на адекватном горизонте.
3. Проверь, что её нельзя “победить локально”, ломая соседние контуры.
4. Добавь guardrails на системные риски.
5. Зафиксируй минимальный practically meaningful effect.

Если приходится называть “три одинаково главные метрики”, значит задача ещё не дожата до decision-ready состояния.

## Decision architecture и стратегия продукта
Связь должна выглядеть так:

`стратегия -> ценность -> поведение -> метрика -> threshold -> решение`

Провал обычно происходит в одном из двух мест:
- либо метрика не связана с ценностью;
- либо решение не привязано к порогу и guardrails.

Тогда аналитика начинает производить не решение, а поток красиво оформленных наблюдений.

## Пример: онбординг
### Продуктовая ситуация
Команда хочет сократить onboarding и убрать два шага.

### Плохая постановка
- primary: click on continue;
- дальше “посмотрим”.

### Хорошая постановка
- `primary`: activation to first value within 24h;
- `secondary`: signup completion, median time to first value;
- `guardrails`: day-7 retention, support tickets, error rate;
- `minimal meaningful effect`: не меньше `+1.5 п.п.` к activation;
- `ship rule`: rollout только если primary выше порога и ни один ключевой guardrail не уходит в красную зону.

Это уже не “метрика ради метрики”, а decision architecture.

## Частые ошибки
- выбирать метрику по принципу “её проще всего считать”;
- использовать одну и ту же метрику как primary, guardrail и explanation;
- не фиксировать denominator;
- не различать eligible и all-up population;
- обсуждать порог успеха после теста;
- оптимизировать локальный step conversion вместо whole value loop.

## Проверка качества
Перед запуском гипотезы спроси:
- какая ровно одна primary metric?
- какой минимальный эффект worth shipping?
- какие guardrails остановят rollout?
- кто owner решения?
- как metric tree связывает эту метрику с ценностью продукта?

Если на любой вопрос команда отвечает неуверенно, решение ещё не instrumented correctly.

## Связанные заметки
- [[00 Карта темы]]
- [[02 Как продукт создает ценность]]
- [[11 Метрики продукта — полная система]]
- [[13 HADI и цикл работы с гипотезами]]
- [[30 A-B тесты для продукта]]
- [[62 Практикум по tracking plan, витринам и scorecards]]
- [[90 Глоссарий]]
