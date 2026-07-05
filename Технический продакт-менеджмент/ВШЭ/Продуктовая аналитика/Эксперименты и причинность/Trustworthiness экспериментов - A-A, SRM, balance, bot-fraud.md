---
title: 30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud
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
- 30 A-B тесты для продукта
- 14.1 Tracking plan, event contracts и analytics QA
related:
- 30.2 Confidence intervals, p-value, power и MDE
- 15.1 Decision dashboards, experiment scorecards и monitor dashboards
- 63 Практикум по rollout, decision memo и causal readout
- 90 Глоссарий
tags:
- technical-product-management
- ab-testing
- trust
- srm
- aa-test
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

# 30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud

> [!summary]
> Эксперимент нужно сначала признать **измеримо надёжным**, и только потом интерпретировать effect size. Trustworthiness — это дисциплина проверки, можно ли вообще верить split, логам, exposure и null-режиму до разговора о causal impact.

## Схема trust layer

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

rectangle "Split /\nrandomization" as Split
rectangle "A/A /\nnull behavior" as AA
rectangle "SRM /\nbalance checks" as SRM
rectangle "Logging /\nexposure integrity" as Logging
rectangle "Bot / fraud /\ntraffic hygiene" as Fraud
rectangle "Effect readout" as Effect

Split --> AA
AA --> SRM
SRM --> Logging
Logging --> Fraud
Fraud --> Effect
@enduml
```

## Главная идея
Неправильный порядок:
- сначала смотреть uplift;
- потом замечать, что split `58/42`;
- потом спорить, можно ли “примерно доверять”.

Правильный порядок:
1. Проверить trust layer.
2. Убедиться, что measurement не сломано.
3. Только потом читать effect.

## A/A-тест
`A/A` — это тест, в котором по смыслу никакого treatment нет, но система ведет себя так, как будто эксперимент есть.

Он нужен, чтобы проверить:
- корректность split;
- корректность логов;
- поведение p-value под нулём;
- устойчивость guardrails;
- неожиданные системные смещения.

### Что должен показать хороший A/A
- распределение групп близко к ожидаемому;
- false positive rate примерно соответствует `alpha`;
- нет систематического перекоса по ключевым pre-treatment ковариатам;
- метрики ведут себя как шум вокруг нуля.

Если A/A регулярно “выигрывает”, это не успех аналитики, а сигнал системной поломки.

## SRM: sample ratio mismatch
`SRM` означает, что фактическое распределение пользователей по группам слишком сильно отличается от ожидаемого.

Пример:
- ожидали `50/50`;
- получили `58/42`.

Это часто означает:
- баг рандомизации;
- проблемы eligibility filter;
- потерю части exposure-событий;
- differential logging;
- device / cookie drift;
- interference.

### Как мыслить об SRM
Пока причина SRM не разобрана, causal interpretation нужно остановить.

SRM блокирует не “удобство чтения”, а саму валидность эксперимента.

## Covariate balance
Даже при честном split важно проверить, не ушли ли pre-treatment признаки:
- страна;
- платформа;
- historical activity;
- pre-period revenue;
- pre-period sessions.

Проверка нужна потому, что:
- баги split не всегда видны сразу;
- heavy-user bias может маскироваться;
- при малых и средних выборках случайный дисбаланс может оказаться управленчески важным.

## Logging completeness
Проверь:
- все ли arms логируются одинаково;
- не теряются ли события на одной платформе;
- нет ли рассинхрона `event_time` / `received_time`;
- нет ли явного дропа по guardrail-событиям.

Если treatment ломает сами логи, результат может выглядеть “улучшением”, хотя это просто measurement artifact.

## Bot / fraud / synthetic traffic
В продуктовой аналитике это важно не только для маркетинга.

Если бот-трафик или мошеннический паттерн:
- распределён по группам неравномерно;
- сильнее затрагивает один вариант;
- искажает engagement или conversion,

то уже нельзя считать это чистым экспериментом на пользовательском поведении.

### Какие сигналы смотреть
- известные user-agent / crawler rules;
- burst behavior;
- невозможные interaction patterns;
- слишком короткие или слишком регулярные сессии;
- странный device / IP entropy;
- аномально высокая активность без downstream value.

## Null distribution как операционный тест
Команда редко думает об этом явно, но вопрос простой:

> “Если эффекта нет, как часто наша система всё равно рисует красивую победу?”

Именно для этого нужны:
- регулярные A/A;
- monitoring p-values under null;
- контроль unexpected drift в invariants.

## Invariants и guardrails на measurement
Кроме продуктовых guardrails полезно держать technical trust-metrics:
- completeness of exposure logs;
- duplicate event rate;
- missing user_id rate;
- late-arrival share;
- bot share;
- null primary outcome share.

Это guardrails не продукта, а доверия к эксперименту.

## Как действовать при проблеме trust layer
### Если SRM
- остановить бизнес-интерпретацию;
- проверить split-источник;
- проверить eligibility;
- проверить exposure logging;
- проверить platform-specific losses.

### Если bad balance
- оценить, случайный ли это шум или systemic bug;
- при необходимости повторить запуск;
- при moderate imbalance применить осторожную корректировку, но не замазывать ею системную ошибку.

### Если logging issue
- сначала восстановить pipeline;
- затем перезапустить окно измерения или эксперимент, если иначе causal readout ненадёжен.

## Роль техпродакта
Техпрод в trust-layer отвечает не за статистическую формулу, а за дисциплину процесса:
- не позволять читать uplift до trust-checks;
- требовать quality-gates в rollout;
- связывать технические сигналы с управленческим решением;
- вовремя останавливать красивый, но грязный тест.

## Кейс: push experiment
### Симптом
- uplift на open rate положительный;
- в тесте слишком мало android users;
- SRM по платформам;
- support complaints растут.

### Ошибка
Команда хочет “всё равно выкатить, потому что effect looks large”.

### Корректное решение
- stop business interpretation;
- root cause analysis по split и логам;
- понять, это random imbalance или platform bug;
- только потом повторять тест или делать segment-specific readout.

## Частые ошибки
- смотреть SRM после обсуждения результатов;
- считать, что если p-value маленький, trust-layer уже не важен;
- не различать product guardrails и measurement guardrails;
- не логировать exposure;
- игнорировать ботов и synthetic traffic;
- скрывать trust-статус с scorecard.

## Связанные заметки
- [[00 Карта темы]]
- [[30 A-B тесты для продукта]]
- [[30.2 Confidence intervals, p-value, power и MDE]]
- [[15.1 Decision dashboards, experiment scorecards и monitor dashboards]]
- [[63 Практикум по rollout, decision memo и causal readout]]
- [[90 Глоссарий]]
