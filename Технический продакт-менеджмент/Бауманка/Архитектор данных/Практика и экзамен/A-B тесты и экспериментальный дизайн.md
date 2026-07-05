---
title: 11.7 A-B тесты и экспериментальный дизайн
kind: method
module: Практика и экзамен
domain: machine-learning
learning_stage: core
pm_value: high
source_pages: лекции 362-473; семинары 296, 313; тренажёры 69, 90
source_docs:
- 09 Тренажёры по статистике.pdf
- 10 Семинары ipynb по статистике.pdf
- 11 Лекции ipynb по статистике.pdf
depends_on:
- 11.5 Проверка гипотез и статистические критерии
tags:
- technical-product-management
- machine-learning
- ab-testing
- experiments
- srm
- review
- review/machine-learning
- review/concepts
study_read: false
study_practiced: false
review_group: Практика и экзамен
review_interval_days: 0
completion_state_auto: not-started
---

# 11.7 A-B тесты и экспериментальный дизайн

> [!summary]
> A/B-тесты переводят статистику в продуктовые решения: здесь важно не только посчитать разницу, но и правильно спроектировать эксперимент, трафик, единицу рандомизации, guardrails и quality gate. Плохой дизайн теста не лечится хорошей формулой на последнем шаге.

## Схема A/B lifecycle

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

rectangle "Experiment brief:\nmetric / MDE /\nunit / horizon" as Brief
rectangle "Randomization /\nexposure logic" as Randomization
rectangle "Trust layer:\nA/A / SRM /\nquality gate" as Trust
rectangle "Readout:\nuplift / CI /\nguardrails" as Readout
rectangle "Rollout /\nrollback /\nno-decision" as Action

Brief --> Randomization
Randomization --> Trust
Trust --> Readout
Readout --> Action
@enduml
```

## Зачем это техпродакту
- Это прямой рабочий инструмент для product change validation, rollout decision и оценки влияния фичи.
- Ошибки на этом уровне стоят дорого: можно раскатить вредную фичу или зарубить полезную из-за плохого дизайна теста.
- Это точка, где статистика встречается с delivery reality: событие, трафик, пользователи, сегменты, rollout, риск и стоимость решения.

## Что в эксперименте определяет качество вывода
### 1. Design before data
До запуска нужно зафиксировать:
- primary metric;
- guardrail metrics;
- unit of randomization;
- exposure logic;
- MDE;
- horizon;
- stop rule;
- критерии ship/rollback/no-decision.

Если эти параметры “додумываются по ходу”, качество вывода резко падает.

### 2. Unit of randomization
Нужно чётко отличать:
- user-level randomization;
- session-level;
- account-level;
- order-level;
- cluster-level.

Ошибки здесь опасны, потому что ломают предпосылку независимости и делают статистику слишком оптимистичной.

### 3. Exposure and contamination
Нужно понимать:
- кто реально увидел treatment;
- не может ли один и тот же пользователь попасть в обе версии;
- не заражаются ли группы через shared surfaces, referrals, network effects.

Это особенно важно для social, marketplace и B2B-сценариев.

## MDE и sample size
`MDE` полезен не только как формула, а как продуктовый договор:
- какой минимальный эффект вообще worth noticing;
- сколько трафика у нас есть;
- сколько времени мы готовы держать эксперимент;
- сколько false negatives команда готова терпеть.

Если MDE не обсуждён, обычно происходит одно из двух:
- команда хочет увидеть слишком маленький эффект и тест идёт бесконечно;
- команда берёт слишком большой MDE и пропускает economically meaningful improvement.

## A/A тесты
Зачем нужны:
- проверить split-system;
- увидеть, нет ли SRM;
- проверить корректность аналитической схемы и variance expectations.

Если A/A систематически показывает “эффект”, значит проблема в дизайне, логировании или randomization, а не в магии данных.

## Ratio metrics и их ловушки
Метрики вида:
- revenue per user;
- clicks per session;
- orders per active user;
- average items per order;

опасны тем, что:
- знаменатель сам может меняться;
- variance может вести себя сложнее;
- naive interpretation даёт ложные выводы.

Для техпродакта главное понимать:
- ratio metric не равна простой average without caveats;
- важно знать, что является единицей рандомизации и единицей расчёта.

## SRM как блокирующий сигнал
Sample Ratio Mismatch — не “небольшой нюанс”.

Если split expected one way, а observed другой, это красный флаг на:
- баг randomization;
- баг логирования;
- фильтрацию данных;
- асимметричную потерю событий;
- разные eligibility rules между группами.

Пока причина не понята, интерпретировать uplift нельзя.

## Horizon и delayed effects
Тест должен жить достаточно долго, чтобы:
- пройти полный поведенческий цикл;
- учесть day-of-week effects;
- увидеть delayed impact на retention, refund, support load;
- не спутать novelty effect с устойчивым изменением поведения.

Именно поэтому раннее “победа за первые 6 часов” почти всегда подозрительна.

## Multiple testing и peeking
### Peeking
Постоянно смотреть на результат и останавливать тест, как только p-value стало красивым, статистически некорректно.

### Multiple testing
Много метрик, много сегментов, много окон времени:
- резко растёт шанс ложной находки;
- exploratory analysis начинает маскироваться под confirmation.

Практический вывод:
- фиксируй pre-analysis plan;
- отделяй primary decision layer от exploratory digging.

## Как применять
- До запуска фиксируй primary metric, MDE, единицу рандомизации, horizon теста и stop-rule.
- Проверяй SRM, качество сплита и корректность ratio metrics до интерпретации uplift.
- Не смешивай exploratory анализ с финальным решением: pre-analysis plan защищает от p-hacking.

## Быстрый вход по подтемам
- [[11.7.1 A-A, SRM и quality gate эксперимента]] - trust-layer, split-system и валидация до чтения эффекта.
- [[11.7.2 Ratio-метрики, MDE и sample size]] - чувствительность эксперимента, denominator и размер выборки.
- [[11.7.3 Multiple testing, peeking и p-hacking]] - как команда сама ломает causal readout после запуска.

## Шаблон правильного experiment brief
- Hypothesis
- Target audience
- Randomization unit
- Exposure definition
- Primary metric
- Guardrails
- MDE and power target
- Duration / horizon
- Stop rule
- Rollout / rollback criteria
- Known risks

Такой brief должен существовать до запуска, а не рождаться постфактум в отчёте.

## Практические кейсы
### Кейс 1. Signup redesign
Верхнеуровневая конверсия растёт, но day-7 retention падает.

Вывод:
- тест нельзя считать победой без разбора quality metrics;
- локальная funnel-метрика не равна продуктовой ценности.

### Кейс 2. Новый ranking в рекомендательной ленте
CTR растёт, но downstream purchase не меняется.

Вывод:
- treatment улучшает proximal metric, но не обязательно меняет business outcome;
- нужен end-to-end metric tree.

### Кейс 3. Team wants to stop early
Через день есть красивый uplift.

Но:
- sample size ещё не добран;
- delayed behavior не проявился;
- weekday effects не учтены.

Вывод:
- рано принимать решение.

### Кейс 4. SRM detected
Группы 50/50 по дизайну, но 56/44 в данных.

Возможные причины:
- eligibility issue;
- tracking loss;
- split bug;
- selective filtering.

Вывод:
- сначала расследование, потом интерпретация.

## Артефакты и результаты
- Experiment design brief.
- Чек-лист запуска и quality gate эксперимента.
- Шаблон пост-анализа с MDE, uplift и рисками.

## Предпосылки
- [[11.5 Проверка гипотез и статистические критерии]]

## Инфографика и опорные слайды
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/lectures/p-367.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/lectures/p-390.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/lectures/p-408.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/lectures/p-429.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/seminars/p-296.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/seminars/p-313.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/trainers/p-69.png|900]]
![[Технический продакт-менеджмент/Бауманка/Архитектор данных/_assets/slides/trainers/p-90.png|900]]

## Источники
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/_source/09 Тренажёры по статистике.pdf|09 Тренажёры по статистике.pdf]]
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/_source/10 Семинары ipynb по статистике.pdf|10 Семинары ipynb по статистике.pdf]]
- [[Технический продакт-менеджмент/Бауманка/Архитектор данных/_source/11 Лекции ipynb по статистике.pdf|11 Лекции ipynb по статистике.pdf]]

## Связанные заметки
- [[11.5 Проверка гипотез и статистические критерии]]
- [[11.1 Тренажёры по статистике]]
- [[11.2 Семинары и лекции в ipynb]]
- [[11.7.1 A-A, SRM и quality gate эксперимента]]
- [[11.7.2 Ratio-метрики, MDE и sample size]]
- [[11.7.3 Multiple testing, peeking и p-hacking]]
- [[12 Экзаменационный контур и CRISP-DM]]

## Что повторять
- randomization unit
- exposure
- MDE
- sample size
- guardrails
- A/A
- SRM
- ratio metrics
- peeking
- rollout decision vs statistical result
