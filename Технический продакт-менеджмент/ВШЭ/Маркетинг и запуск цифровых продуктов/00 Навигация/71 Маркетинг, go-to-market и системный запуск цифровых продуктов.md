---
title: 71 Маркетинг, go-to-market и системный запуск цифровых продуктов
kind: concept
module: "Маркетинг и запуск цифровых продуктов"
domain: product-analytics
learning_stage: advanced
pm_value: high
status: evergreen
source_origin: HSE iSpring
source_unit: Маркетинг и запуск цифровых продуктов
source_docs:
- 'HSE iSpring: Маркетинг и запуск цифровых продуктов'
- ПУД_Маркетинг и запуск цифровых продуктов.pdf
- 03 Продуктовый менеджмент - Ресурсы и маршрут.docx
depends_on:
- Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/01 Основы продукта/03.1 Learning - как превращать запуск в знание, решение и следующий шаг
related:
- Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/05 Процессы и delivery/45 Experiment governance, feature flags, rollout, rollback и holdouts
- Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/02 Метрики и аналитика/15.1 Decision dashboards, experiment scorecards и monitor dashboards
- Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Цифровые бизнес-модели/00 Навигация/70 Цифровые бизнес-модели и платформенная стратегия
tags:
- technical-product-management
- product-analytics
- launch
- gtm
- marketing
- review
- review/product-analytics
- review/concepts
study_read: false
study_practiced: false
review_group: "Маркетинг и запуск цифровых продуктов"
review_interval_days: 0
completion_state_auto: not-started
---

# 71 Маркетинг, go-to-market и системный запуск цифровых продуктов

> [!summary]
> HSE-курс по маркетингу и запуску цифровых продуктов важен не как “маркетинговый довесок”, а как operating layer выхода в рынок. Он ставит вопрос правильно: запуск — это не событие и не рекламная кампания, а управляемая система `ценностное предложение -> канал -> аудитория -> активация -> первые сигналы -> learning -> scale`.

## Что было в курсе
- учебная программа дисциплины;
- лекции по системному soft launch;
- серия лекций и семинаров по запуску;
- общая презентация;
- проектное задание как applied output курса.

## Что такое системный запуск
Сильный запуск выглядит так:
- заранее определена аудитория;
- понятен ICP / сегмент;
- зафиксирована ценность и promise;
- есть tracking readiness;
- есть rollout logic;
- определены primary metric, guardrails и thresholds;
- есть readout discipline;
- есть следующий шаг: `scale / iterate / rollback / stop`.

Это прямой мост к:
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/02 Метрики и аналитика/12 Decision architecture - metric charter, OEC и guardrails|decision architecture]];
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/01 Основы продукта/03.1 Learning - как превращать запуск в знание, решение и следующий шаг|learning]];
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/05 Процессы и delivery/45 Experiment governance, feature flags, rollout, rollback и holdouts|rollout governance]].

## Логика GTM для техпродакта
### 1. Кто целевая аудитория
Нужно зафиксировать:
- кто именно получает ценность;
- какая задача у него есть;
- почему он должен начать использовать продукт именно сейчас;
- какой канал реально способен довести пользователя до first value.

### 2. Какой promise мы несём в рынок
Promise — это не рекламный слоган, а операционная гипотеза:
- какую проблему решаем;
- за счёт чего отличаемся;
- что обещаем пользователю в первые минуты/дни;
- что считаем первым значимым успехом.

### 3. Через какой канал ведём пользователя
Нужно разделять:
- acquisition channel;
- landing / first-touch interface;
- activation path;
- retention mechanism.

## Soft launch как инструмент познания
Soft launch нужен не для “маленького старта”, а для controlled uncertainty.

Его цели:
- проверить, срабатывает ли ценностное предложение;
- понять, где ломается путь до first value;
- проверить качество данных и событий;
- увидеть early risk signals;
- не сжечь масштаб раньше времени.

## Что надо измерять в запуске
### Acquisition layer
- CTR / CVR канала;
- cost per visit / signup;
- quality of acquired audience.

### Activation layer
- time-to-first-value;
- share of users reaching core action;
- drop-offs по шагам.

### Retention layer
- короткий возврат;
- repeat usage;
- habit proxy.

### Operational guardrails
- latency;
- crashes;
- support load;
- fraud / abuse;
- data completeness.

## Scale, iterate, rollback, stop
### Scale
Имеет смысл, когда:
- core signal положителен;
- guardrails стабильны;
- нет явных cohort regressions;
- unit economics не разваливается при росте масштаба.

### Iterate
Подходит, когда:
- ценность видна, но activation path ломается;
- сильны сегментные различия;
- core promise working, но experience не дотягивает.

### Rollback
Нужен, когда:
- guardrails нарушены;
- mismatch value vs cost слишком велик;
- metric improved only superficially.

### Stop
Нужен, когда:
- проблема не подтверждается;
- канал не приводит релевантную аудиторию;
- unit economics не сходится.

## Частые ошибки запуска
- путать rollout и marketing launch;
- смотреть только верх воронки;
- не учитывать time-to-value;
- не проверять consistency данных;
- начинать масштабирование до устойчивого сигнала;
- считать “рост регистрации” успехом без retention check.

## Куда идти дальше
- если нужен бизнес-модельный фундамент, читай [[70 Цифровые бизнес-модели и платформенная стратегия]];
- если нужна глубокая логика post-launch readout, переходи в [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/01 Основы продукта/03.1 Learning - как превращать запуск в знание, решение и следующий шаг|Learning]];
- если нужен feature-flag и ring-by-ring контур, переходи в [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/05 Процессы и delivery/45 Experiment governance, feature flags, rollout, rollback и holdouts]];
- если нужен applied strategy контур магистратуры, открой [[74 Траектория магистратуры ВШЭ - карта дисциплин и связей]].

<!-- codex-practice-sync-2026-06-25:start -->
## Практика и домашние задания
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/00 Навигация/83 Индекс практики и домашних заданий ВШЭ|83 Индекс практики и домашних заданий ВШЭ]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Маркетинг и запуск цифровых продуктов/02 Практика/71.P1 Практика и домашние задания - GTM и запуск|71.P1 Практика и домашние задания - GTM и запуск]]

> [!tip]
> Маршрут дисциплины: сначала прочитать ключевой concept, затем выполнить практику, затем повторить карточки в `03 Повторение`.
<!-- codex-practice-sync-2026-06-25:end -->
