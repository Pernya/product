---
title: "00 Product analytics cockpit - решения, метрики, эксперименты, HSE-UCP"
kind: "cockpit"
module: "Навигация"
domain: "product-analytics"
status: "active"
created: 2026-06-29
source_docs:
  - "Анализ и улучшение структуры вашего Obsidian Vault.docx"
  - "Организация Учебного Волта В Obsidian.docx"
  - "https://baza-znaniy-ucp.vercel.app/"
related:
  - "[[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/00 Карта темы|00 Карта темы]]"
  - "[[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/02 Канонический маршрут - продуктовая аналитика, бизнес-анализ и МУЦП|02 Канонический маршрут]]"
  - "[[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/03 Router - слои, дубли и правила пересборки|03 Router]]"
  - "[[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/07 Практика/Output Workbench/00 Output Workbench - active drafts|00 Output Workbench]]"
tags:
  - technical-product-management
  - product-analytics
  - business-analysis
  - cockpit
  - hse
  - ucp
---

# 00 Product analytics cockpit - решения, метрики, эксперименты, HSE-UCP

> [!summary]
> Главный рабочий экран вкладки `Продуктовая аналитика и бизнес-анализ`. Он не заменяет карту и canonical route, а превращает их в порядок действий: какое решение принять, какую метрику проверить, какой эксперимент/кейс закрыть и где не читать дубли.

## Открыть сначала

| Нужно | Открыть | Выход |
|---|---|---|
| Понять структуру раздела | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/00 Карта темы|00 Карта темы]] | увидеть все слои: core, HSE, UCP, practice, review |
| Учиться без дублей | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/02 Канонический маршрут - продуктовая аналитика, бизнес-анализ и МУЦП|02 Канонический маршрут]] | пройти продуктовую аналитику и МУЦП в одном маршруте |
| Разобраться, куда класть материал | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/03 Router - слои, дубли и правила пересборки|03 Router]] | понять canonical/course/source/capture слой |
| Проверить дубли | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/94 Дедупликация продуктовой аналитики и МУЦП|94 Дедупликация продуктовой аналитики и МУЦП]] | не создать второй вариант той же темы |
| Закрыть задания | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/04 Product analytics assignment board - HSE, UCP, МУЦП|04 Product analytics assignment board]] | HSE/UCP/MУЦП tasks -> first action -> done criteria |
| Разобрать сырьё | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/16 STT-OCR queue - product analytics capture backlog|16 STT-OCR queue]] | поставить STT/OCR batches без чтения metadata-only notes |
| Дотянуть слабые статьи | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/17 Weak notes repair queue - product analytics|17 Weak notes repair queue]] | ремонтировать notes, по которым нельзя сразу получить output |
| Повторять термины | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/18 Flashcards active recall registry - product analytics|18 Flashcards active recall registry]] | definitions -> prompts -> confusion checks -> apply step |
| Закрыть чтение артефактом | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/19 Output artifact factory - product analytics|19 Output artifact factory]] | problem brief, metric charter, experiment brief, memo или case answer |
| Заполнить активный результат | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/07 Практика/Output Workbench/00 Output Workbench - active drafts|00 Output Workbench]] | открыть один draft и довести до `Decision / Next Action` |
| Закрыть UCP/HSE неделю | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/00 Навигация/01 UCP weekly board - задания, экзамены и повторение|01 UCP weekly board]] | Mandatory 3, assignment step, review repair |
| Увидеть слои после пересборки | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/_bases/Product analytics control.base|Product analytics control.base]] | Start Here, canonical system, HSE/course bridges, capture backlog, review/service |
| Разобрать leadership как на UCP | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Лидерство в корпоративной среде/_bases/Leadership control.base|Leadership control.base]] | 10 тем, exam/review, product bridge и practice в одной таблице |
| Увидеть все заметки таблицей | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/_bases/Навигатор.base|Навигатор.base]] | общий legacy-обзор по module/kind/source |

## Decision loop раздела

> [!important]
> Любая тема в этом разделе должна отвечать не на вопрос "что это?", а на вопрос "какое решение это помогает принять?".

```mermaid
flowchart LR
    Value["Ценность и проблема"] --> Metric["Метрика и guardrails"]
    Metric --> Data["Tracking / semantic layer"]
    Data --> Experiment["Эксперимент или causal check"]
    Experiment --> Decision["Ship / iterate / rollback / kill"]
    Decision --> Delivery["Rollout / roadmap / backlog"]
    Delivery --> Learning["Learning loop и новые гипотезы"]
    Learning --> Value
```

## Рабочие режимы

| Режим | Читать | Практический выход |
|---|---|---|
| Product value | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/01 Основы продукта/02 Как продукт создает ценность|02 Как продукт создает ценность]] + [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/01 Основы продукта/03 Discovery, Delivery и Learning Loop|03 Discovery, Delivery и Learning Loop]] | problem statement + JTBD + риск |
| Metrics | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/02 Метрики и аналитика/11 Метрики продукта — полная система|11 Метрики продукта]] + [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/02 Метрики и аналитика/12 Decision architecture - metric charter, OEC и guardrails|12 Decision architecture]] | metric tree + OEC + guardrails |
| Data readiness | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/02 Метрики и аналитика/14.1 Tracking plan, event contracts и analytics QA|14.1 Tracking plan]] + [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/02 Метрики и аналитика/14.2 Semantic layer, marts и metric governance|14.2 Semantic layer]] | event contract + QA checklist |
| Experiments | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/03 Эксперименты и причинность/30 A-B тесты для продукта|30 A-B тесты]] + [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/03 Эксперименты и причинность/30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud|30.1 Trustworthiness]] + [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/03 Эксперименты и причинность/30.2 Confidence intervals, p-value, power и MDE|30.2 CI/p-value/power/MDE]] | experiment brief + validity risks |
| Prioritization | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/04 Приоритизация и roadmap/20 Приоритизация как система управления ресурсом|20 Приоритизация]] + [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/04 Приоритизация и roadmap/21 Фреймворки приоритизации - обзор и формулы|21 Фреймворки]] | ranked backlog + why-not list |
| Delivery | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/05 Процессы и delivery/40 Процессы продуктовой разработки и flow management|40 Flow management]] + [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/05 Процессы и delivery/45 Experiment governance, feature flags, rollout, rollback и holdouts|45 Rollout governance]] | rollout/rollback decision memo |
| Business models | [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/10 Дисциплины/Цифровые бизнес-модели/00 Навигация/83 ВШЭ - Цифровые бизнес-модели: карта курса и соответствие notes|83 ВШЭ - ЦБМ]] + [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/ЦБМ/00 Навигация/00 ЦБМ cockpit - экзамен, практика, повторение|ЦБМ cockpit]] | value -> delivery -> capture -> moat -> failure |
| МУЦП | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/МУЦП/00 Навигация/00 МУЦП cockpit - экзамен, практика, повторение|МУЦП cockpit]] | problem -> evidence -> hypothesis -> metric -> experiment -> decision |

## HSE/UCP priority board

| Priority | Source | Next physical action | Done criteria |
|---|---|---|---|
| 1 | [[Технический продакт-менеджмент/90 Сервисные материалы/11 HSE - Мои дисциплины и задания#Продуктовая аналитика|HSE - Продуктовая аналитика]] | открыть ближайшее ДЗ и выписать формат сдачи | условия, данные, расчет, интерпретация |
| 2 | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/МУЦП/00 Навигация/00 МУЦП cockpit - экзамен, практика, повторение|МУЦП cockpit]] | решить один мини-кейс | HADI + metric tree + decision |
| 3 | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/ЦБМ/00 Навигация/00 ЦБМ cockpit - экзамен, практика, повторение|ЦБМ cockpit]] | разобрать одну бизнес-модель | value/capture/moat/failure |
| 4 | [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/Лидерство в корпоративной среде/00 Навигация/00 Leadership cockpit - экзамен, практика, повторение|Leadership cockpit]] | разобрать один leadership case | style/risk/intervention/metric |
| 5 | [[Технический продакт-менеджмент/90 Сервисные материалы/11 HSE - Мои дисциплины и задания#Техноброкер|HSE - Техноброкер]] | выбрать один PDF-кейс | memo или слайды ответа |

## Не читать дважды

| Если кажется дублем | Правильное действие |
|---|---|
| `81.*` повторяет core-note | читать core-note для понимания, `81.*` для формулировки курса |
| ЦБМ пересекается с МУЦП бизнес-моделями | ЦБМ отвечает за стратегическую модель, МУЦП за product operating model |
| Leadership пересекается с team/process notes | Leadership держать как behavioral/organizational layer |
| Capture note содержит хороший тезис | переносить тезис в canonical/course bridge, capture помечать как integrated |
| Нужно добавить карточку | сначала проверить [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/00 Навигация/02 UCP flashcards dedup registry|UCP flashcards dedup registry]] и [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/00 Навигация/03 UCP missed questions inbox - пробные тесты и ошибки|missed questions inbox]] |

## Проверяемые outputs

| Output | Минимальный формат |
|---|---|
| Problem brief | сегмент, job/pain, current workaround, risk |
| Metric charter | OEC, input metrics, guardrails, owner, decision rule |
| Tracking plan | event, properties, source, QA, downstream mart |
| Experiment brief | hypothesis, unit, MDE, duration, guardrails, validity risks |
| Decision memo | result, uncertainty, decision, rollout/rollback, next learning |
| Business-model readout | value, delivery, capture, moat, failure mode |
| Backlog decision | options, constraints, score, trade-off, why-not |
| Leadership case answer | symptom, model, power, trust, risk, intervention, metric |

## 2-minute start

1. Открыть любой режим из таблицы `Рабочие режимы`.
2. Не читать всю заметку: выбрать один вопрос или мини-кейс.
3. Ответить вслух 90 секунд.
4. Записать провал в [[Технический продакт-менеджмент/10 Учебные дисциплины UCP/00 Навигация/03 UCP missed questions inbox - пробные тесты и ошибки|UCP missed questions inbox]] или в соответствующую practice note.

## Finish checklist

- [ ] Я не начал с raw/capture/source layer.
- [ ] Я выбрал один режим работы, а не весь раздел.
- [ ] У меня есть один проверяемый output.
- [ ] Output сверён с [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/19 Output artifact factory - product analytics|19 Output artifact factory]].
- [ ] Если был провал, он записан в missed questions или review deck.
- [ ] Если обнаружен дубль, он проверен через [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/00 Навигация/03 Router - слои, дубли и правила пересборки|03 Router]] и [[Технический продакт-менеджмент/Продуктовая аналитика и бизнес-анализ/90 Сервисные материалы/94 Дедупликация продуктовой аналитики и МУЦП|94 Дедупликация]].
