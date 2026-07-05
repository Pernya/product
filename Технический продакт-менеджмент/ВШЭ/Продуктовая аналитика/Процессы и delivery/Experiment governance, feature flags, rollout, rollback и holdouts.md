---
title: 45 Experiment governance, feature flags, rollout, rollback и holdouts
kind: process
module: Процессы и delivery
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
- 30 A-B тесты для продукта
- 03.1 Learning - как превращать запуск в знание, решение и следующий шаг
related:
- 31.2 Product ML, uplift и policy layer
- 63 Практикум по rollout, decision memo и causal readout
- Технический продакт-менеджмент/Инженерная база и основы разработки ПО/05 Эксплуатация и сервис-менеджмент/42 Release, smoke tests, load tests и incident response
- Технический продакт-менеджмент/Инженерная база и основы разработки ПО/05 Эксплуатация и сервис-менеджмент/43 Наблюдаемость, health checks и operational signals
tags:
- technical-product-management
- product-analytics
- governance
- rollout
- feature-flags
- holdout
- analytics
- review
- review/analytics
- review/concepts
study_read: false
study_practiced: false
review_group: Процессы и delivery
review_interval_days: 0
completion_state_auto: not-started
---

# 45 Experiment governance, feature flags, rollout, rollback и holdouts

> [!summary]
> Аналитика становится частью delivery только тогда, когда результат эксперимента или causal-анализа доводится до controlled rollout, понятного rollback path и post-launch monitoring. Этот note описывает operating model: как не потерять сигнал между readout и реальным изменением в продукте.

## Схема rollout governance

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

rectangle "Experiment readout" as Readout
rectangle "Decision memo" as Memo
rectangle "Feature flag /\nkill switch" as Flag
rectangle "Internal ring" as Ring1
rectangle "Small external ring" as Ring2
rectangle "Broader segment ring" as Ring3
rectangle "Full rollout" as Full
rectangle "Monitoring /\nholdout" as Monitor
rectangle "Rollback" as Rollback

Readout --> Memo
Memo --> Flag
Flag --> Ring1
Ring1 --> Ring2
Ring2 --> Ring3
Ring3 --> Full
Full --> Monitor
Ring1 --> Rollback
Ring2 --> Rollback
Ring3 --> Rollback
Full --> Rollback
@enduml
```

## Почему governance нужен отдельным слоем
Даже хороший readout часто умирает на переходе к действию:
- никто не знает, как раскатывать;
- фича не сидит за flag;
- rollback не определен;
- мониторинг после ship не назначен;
- decision memo не зафиксирован.

Тогда аналитика создаёт знания без доставки.

## Что должно быть у зрелой команды
- experiment registry;
- связь эксперимента и feature flag;
- owner решения;
- rollout rings;
- pass / fail criteria на каждом ring;
- kill switch;
- post-launch monitoring window;
- holdout policy там, где нужен long-term effect.

## Feature flags как управленческий инструмент
Флаг нужен не только разработчикам.

Для техпродакта это способ:
- развязать deploy и exposure;
- делать staged rollout;
- быстро выключить изменение без redeploy;
- удерживать holdout;
- тестировать сегменты и rings.

Если фича не controllable через flag, цена аналитической ошибки резко растёт.

## Rollout rings
Полезный шаблон:
1. internal ring;
2. small external ring;
3. broader segment ring;
4. full rollout;
5. long-term holdout / monitor, если нужно.

На каждом кольце проверяются:
- product effect;
- operational guardrails;
- support / abuse;
- telemetry integrity.

## Rollout criteria
### Продолжаем rollout, если:
- primary metric в допустимой зоне;
- trust-checks в порядке;
- operational guardrails стабильны;
- support volume не взлетел;
- нет segment harm, который делает rollout политически или экономически опасным.

### Останавливаем или откатываем, если:
- guardrail уходит в красную зону;
- пострелизный эффект инвертируется;
- telemetry broken;
- rollout вызывает operational instability;
- сегментный вред unacceptable.

## Rollback criteria нужно задавать до ship
Иначе команда слишком легко рационализирует вред:
- “падение latency не страшно”;
- “support позже разгребём”;
- “retention, возможно, восстановится”.

Зрелый подход:
- заранее определить красные линии;
- привязать их к конкретным метрикам;
- иметь явный kill switch.

## Holdout
`Holdout` полезен там, где short-term effect не гарантирует долгосрочный выигрыш.

Примеры:
- персонализация;
- pricing;
- рекомендации;
- churn interventions;
- ML policy changes.

Holdout помогает ответить:
- сохраняется ли эффект во времени;
- не съедается ли он novelty;
- не ухудшает ли policy долгосрочную экономику.

## Decision memo
После experiment readout должно появляться короткое решение в письменном виде.

Структура:
- что изменили;
- что сдвинулось;
- насколько уверены;
- что может быть неверно;
- какое действие принято;
- как будет измеряться эффект после rollout.

Без этого команда через месяц повторяет тот же спор заново.

## Post-launch monitoring
После ship нужен отдельный мониторинг, а не просто закрытие тикета.

Нужно следить:
- держится ли primary effect;
- не деградируют ли guardrails;
- не возник ли novelty reversal;
- не страдают ли сегменты;
- не drift'ит ли telemetry.

## Experiment registry
Полезный шаблон:

| experiment_id | hypothesis | flag_key | primary_metric | start_at | stop_rule | owner | status |
| --- | --- | --- | --- | --- | --- | --- | --- |

Этот реестр связывает:
- аналитику;
- релиз;
- feature flag;
- документацию;
- post-analysis.

## Кейс: partial rollout
### Ситуация
Тест показал хороший эффект на mobile, нейтральный на desktop, а latency slightly worse globally.

### Правильный ход
- rollout только на mobile ring;
- desktop оставить в control / holdout;
- завести post-launch monitor;
- держать rollback path по latency.

Это зрелее, чем “или ship всем, или откатить всё”.

## Что техпрод должен уметь
- требовать flag-based controllability;
- видеть разницу между deploy и exposure;
- формулировать rollout decision как последовательность колец, а не бинарный switch;
- назначать owner пострелизного мониторинга;
- не считать readout последней точкой процесса.

## Частые ошибки
- выкатывать победителя без staged rollout;
- не держать kill switch;
- не делать decision memo;
- не хранить связь experiment -> flag -> release;
- не держать holdout там, где нужен долгий горизонт;
- не выделять отдельный monitoring-window после ship.

## Связанные заметки
- [[00 Карта темы]]
- [[03.1 Learning - как превращать запуск в знание, решение и следующий шаг]]
- [[30 A-B тесты для продукта]]
- [[31.2 Product ML, uplift и policy layer]]
- [[63 Практикум по rollout, decision memo и causal readout]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/05 Эксплуатация и сервис-менеджмент/42 Release, smoke tests, load tests и incident response]]
- [[Технический продакт-менеджмент/Инженерная база и основы разработки ПО/05 Эксплуатация и сервис-менеджмент/43 Наблюдаемость, health checks и operational signals]]
