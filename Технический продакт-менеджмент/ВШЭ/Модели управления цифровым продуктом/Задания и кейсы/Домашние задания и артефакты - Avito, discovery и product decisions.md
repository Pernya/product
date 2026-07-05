---
title: "81.P3 Домашние задания и артефакты - Avito, discovery и product decisions"
kind: "practice"
module: "Модели управления цифровым продуктом"
domain: "product-analytics"
learning_stage: "applied"
pm_value: "high"
status: "active"
generated_by: "codex-practice-sync-2026-06-25"
tags:
  - technical-product-management
  - hse
  - mucp
  - homework
  - discovery
study_read: false
study_practiced: false
study_repeated: false
practice_done: false
review_count: 0
completion_state_auto: "not-started"
---

# 81.P3 Домашние задания и артефакты - Avito, discovery и product decisions

> [!summary]
> Эта страница собирает реальные артефакты по МУЦП: индивидуальное задание, обязательное ДЗ, Avito-кейс и файлы данных. Используй её как практический слой поверх концептов `problem -> discovery -> hypothesis -> metrics -> decision`.

## Найденные артефакты пользователя
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Модели управления цифровым продуктом/02 Практика/Артефакты ДЗ/09032026_Индивидуальное_задание_Digital_Product.docx|09032026_Индивидуальное_задание_Digital_Product.docx]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Модели управления цифровым продуктом/02 Практика/Артефакты ДЗ/ДЗ обязательное Перняев Санал Эрдениевич УЦП 1 курс магистратуры.docx|ДЗ обязательное Перняев Санал Эрдениевич УЦП 1 курс магистратуры.docx]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Модели управления цифровым продуктом/02 Практика/Артефакты ДЗ/ДЗ_Авито_Перняев_Модели_управления_цифровым_продуктом.docx|ДЗ_Авито_Перняев_Модели_управления_цифровым_продуктом.docx]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Модели управления цифровым продуктом/02 Практика/Артефакты ДЗ/ДЗАвитоПерняев.xlsx|ДЗАвитоПерняев.xlsx]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Модели управления цифровым продуктом/02 Практика/Артефакты ДЗ/ДЗ С10-11_Кейс Авито.pdf|ДЗ С10-11_Кейс Авито.pdf]]
- [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/10 Дисциплины/Модели управления цифровым продуктом/02 Практика/Артефакты ДЗ/ДЗ С10-11 _данные Авито.xlsx|ДЗ С10-11 _данные Авито.xlsx]]

## Output contract

> [!important]
> Avito-кейс закрывается не пересказом данных, а product decision memo: проблема, evidence, гипотеза, метрики, эксперимент/анализ, решение для roadmap.

| Блок | Что должно быть |
|---|---|
| Problem | пользовательский или бизнесовый барьер, сформулированный без решения |
| Segment | кто затронут и почему это не "все пользователи" |
| Evidence | данные из xlsx/pdf/docx, наблюдение или ограничение |
| Hypothesis | `если изменим X для Y, то Z изменится` |
| Metrics | primary, guardrails, denominator, window |
| Experiment / analysis | A/B, cohort, funnel, quasi-experiment или qualitative validation |
| Decision | ship, test, iterate, reject, research-needed |

## Case decomposition

| Step | 2-minute start | Done criteria |
|---:|---|---|
| 1 | открыть PDF/Excel и назвать один симптом | симптом связан с пользователем или бизнесом |
| 2 | сформулировать problem statement | нет готового решения внутри формулировки |
| 3 | выбрать метрику | есть formula, denominator и window |
| 4 | выбрать способ проверки | понятно, почему это A/B, cohort, funnel или research |
| 5 | написать decision memo | есть action, risk и next learning |

## Data sanity checks

| Check | Question |
|---|---|
| Grain | одна строка - это пользователь, объявление, сессия, событие или день? |
| Segment | какие пользователи/объявления нужно исключить? |
| Denominator | на какой базе считается конверсия или эффект? |
| Time window | одинаковое ли окно наблюдения у сравниваемых групп? |
| Missingness | есть ли пустые поля, дубли, выбросы, неполные периоды? |
| Decision risk | что может сделать вывод неверным даже при красивой метрике? |

## Как разбирать Avito-кейс
- проблема должна быть сформулирована как пользовательский/бизнесовый барьер;
- гипотеза должна связывать изменение продукта с измеримым поведением;
- метрика должна иметь формулу и окно наблюдения;
- решение должно учитывать риски сегментов и guardrails;
- вывод должен отвечать: `что делаем в roadmap и почему`.

## PlantUML цепочка
```plantuml
@startuml
left to right direction
skinparam backgroundColor transparent
skinparam shadowing false
skinparam roundcorner 18
rectangle "Problem" as P
rectangle "Discovery evidence" as E
rectangle "Hypothesis" as H
rectangle "Metrics" as M
rectangle "Experiment / analysis" as A
rectangle "Product decision" as D
P --> E --> H --> M --> A --> D
@enduml
```

## Finish checklist

- [ ] Problem statement отделён от solution idea.
- [ ] Метрика имеет denominator, segment и observation window.
- [ ] Есть guardrail, чтобы не улучшить одно поведение ценой вреда.
- [ ] Есть decision rule: что делать при success, fail, inconclusive.
- [ ] Output сверён с [[Технический продакт-менеджмент/ВШЭ/Продуктовая аналитика/90 Сервисные материалы/19 Output artifact factory - product analytics|19 Output artifact factory]].
