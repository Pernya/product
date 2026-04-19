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
tags:
  - technical-product-management
  - product-analytics
  - metrics
  - index
---

# Product Analytics Overview

> [!summary]
> Единый обзор product analytics слоя: какие метрики на каком уровне живут, где они объясняются и кто в типовой команде ими владеет.

## Иерархия метрик
| Metric / Layer | Level | Note | Typical owner |
| --- | --- | --- | --- |
| North Star Metric | product / company | [[12 North Star Metric, AAARRR и HEART]] | product leadership |
| Revenue / LTV / ARPU | business | [[11 Метрики продукта и иерархия метрик]] | product + finance |
| Activation / Retention / Churn | product | [[10 Продуктовая аналитика - что это и как она помогает продукту]] | product manager |
| AAARRR stages | growth | [[12 North Star Metric, AAARRR и HEART]] | growth / product |
| HEART metrics | UX / product | [[12 North Star Metric, AAARRR и HEART]] | product + UX |
| Hypothesis target metric | experiment | [[13 HADI и цикл работы с гипотезами]] | product + analyst |
| Primary / guardrail metrics | experiment | [[30 A-B тесты для продукта]] | product + analyst |
| Event quality / grain correctness | data quality | [[14 SQL, события и корректность данных]] | analyst / data engineer |
| Decision dashboards | communication | [[15 Визуализация данных и data storytelling]] | analyst / product |

## Рабочий поток
- `Value model` -> [[02 Как продукт создает ценность]]
- `Metrics system` -> [[11 Метрики продукта и иерархия метрик]]
- `Hypothesis loop` -> [[13 HADI и цикл работы с гипотезами]]
- `Experiment` -> [[30 A-B тесты для продукта]]
- `Decision` -> [[20 Приоритизация как система управления ресурсом]]

## Bridges
- Для глубокой статистики: [[Технический продакт-менеджмент/Машинное обучение и Data Science/06 Практика и экзамен/11.5 Проверка гипотез и статистические критерии|проверка гипотез]]
- Для архитектурного контекста данных: [[Технический продакт-менеджмент/Архитектура предприятия/04 Представления и домены/10 Домен данных - обзор|домен данных]]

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
