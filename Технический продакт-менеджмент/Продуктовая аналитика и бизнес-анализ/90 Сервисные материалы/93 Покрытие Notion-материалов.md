---
title: "93 Покрытие материалов Central University"
kind: "map"
module: "Сервисные материалы"
domain: "cross-domain"
learning_stage: "core"
pm_value: "high"
aliases:
  - "93 Покрытие Notion-материалов"
  - "93 Покрытие материалов Central University"
source_pages: "Notion: Приоритизация; Notion: Главное. Метрики; CU roadmap synthesis"
source_docs:
  - "01 Notion - Приоритизация.md"
  - "02 Notion - Главное. Метрики.md"
  - "CU roadmap synthesis (product analytics)"
tags:
  - "technical-product-management"
  - "coverage"
  - "notion"
  - "central-university"
---

# 93 Покрытие материалов Central University

> [!summary]
> Эта заметка нужна как трассировка: что именно из материалов Central University встроено в домен продуктовой аналитики, где источник уже интегрирован, а где остались gaps из-за ограничений публичного доступа. Её смысл — показать, что CU-слой не растворился в красивой упаковке без traceability.

## Общая карта intake
| Источник CU | Тип | Что удалось извлечь | Куда встроено | Статус |
| --- | --- | --- | --- | --- |
| `Главное. Метрики` | public Notion page | базовый каркас метрик, HADI, AAARRR, HEART | [[10 Продуктовая аналитика - что это и как она помогает продукту]], [[11 Метрики продукта — полная система]], [[13 HADI и цикл работы с гипотезами]] | integrated |
| `Приоритизация` | public Notion page | каркас backlog / prioritization / framework layer | [[20 Приоритизация как система управления ресурсом]], [[21 Фреймворки приоритизации - обзор и формулы]], [[22 Как комбинировать фреймворки и вести backlog]] | integrated |
| internal tabs / subpages public Notion | subpages | прямой рекурсивный fetch нестабилен; используется fallback через raw-export и visible blocks | отмечено ниже в coverage contours | gap / partial |
| `CU roadmap synthesis (product analytics)` | target architecture layer | зрелый контур: decision architecture, tracking, semantic layer, trust, quasi-experiments, rollout governance | [[12 Decision architecture - metric charter, OEC и guardrails]], [[14.1 Tracking plan, event contracts и analytics QA]], [[14.2 Semantic layer, marts и metric governance]], [[15.1 Decision dashboards, experiment scorecards и monitor dashboards]], [[30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud]], [[30.2 Confidence intervals, p-value, power и MDE]], [[30.3 CUPED, ANCOVA, stratification, sequential testing и switchback]], [[31.1 Quasi-experiments - DiD, RD, IV, Synthetic Control, PSM]], [[31.2 Product ML, uplift и policy layer]], [[45 Experiment governance, feature flags, rollout, rollback и holdouts]], [[62 Практикум по tracking plan, витринам и scorecards]], [[63 Практикум по rollout, decision memo и causal readout]] | integrated |

## Страница `Главное. Метрики`
| Смысловой блок | Куда перенесён |
| --- | --- |
| зачем нужны метрики | [[10 Продуктовая аналитика - что это и как она помогает продукту]] |
| HADI | [[13 HADI и цикл работы с гипотезами]] |
| абсолютные и относительные метрики | [[11 Метрики продукта — полная система]] |
| research vs monitoring | [[11 Метрики продукта — полная система]] |
| vanity vs real metrics | [[11 Метрики продукта — полная система]] |
| маркетинговые / продуктовые / бизнес / технические метрики | [[11 Метрики продукта — полная система]] |
| иерархия метрик и её построение | [[11 Метрики продукта — полная система]] |
| AAARRR | [[11 Метрики продукта — полная система|12 North Star Metric, AAARRR и HEART]] |
| HEART | [[11 Метрики продукта — полная система|12 North Star Metric, AAARRR и HEART]] |
| зачем анализировать метрики | [[10 Продуктовая аналитика - что это и как она помогает продукту]], [[13 HADI и цикл работы с гипотезами]] |

## Страница `Приоритизация`
| Смысловой блок | Куда перенесён |
| --- | --- |
| зачем нужна приоритизация | [[20 Приоритизация как система управления ресурсом]] |
| риски отсутствия приоритизации | [[20 Приоритизация как система управления ресурсом]] |
| сначала валидировать проблему | [[03 Discovery, Delivery и Learning Loop]], [[20 Приоритизация как система управления ресурсом]] |
| idea / discovery / delivery backlog | [[03 Discovery, Delivery и Learning Loop]], [[20 Приоритизация как система управления ресурсом]] |
| стартовые вопросы к задаче | [[20 Приоритизация как система управления ресурсом]] |
| перечень фреймворков | [[21 Фреймворки приоритизации - обзор и формулы]] |
| ограничения методов | [[21 Фреймворки приоритизации - обзор и формулы]], [[22 Как комбинировать фреймворки и вести backlog]] |
| комбинации Value vs Effort + ... | [[22 Как комбинировать фреймворки и вести backlog]] |
| Kano и категории | [[22 Как комбинировать фреймворки и вести backlog]] |
| NSM | [[11 Метрики продукта — полная система|12 North Star Metric, AAARRR и HEART]] |

## Coverage по целевым контурам product analytics
| Контур | Основные notes | Статус |
| --- | --- | --- |
| strategy / decision architecture | [[12 Decision architecture - metric charter, OEC и guardrails]] | integrated |
| tracking / event contracts | [[14.1 Tracking plan, event contracts и analytics QA]] | integrated |
| semantic layer / marts / governance | [[14.2 Semantic layer, marts и metric governance]] | integrated |
| dashboards / scorecards / monitoring screens | [[15.1 Decision dashboards, experiment scorecards и monitor dashboards]] | integrated |
| experimentation basics | [[30 A-B тесты для продукта]], [[30.2 Confidence intervals, p-value, power и MDE]] | integrated |
| trustworthiness | [[30.1 Trustworthiness экспериментов - A-A, SRM, balance, bot-fraud]] | integrated |
| advanced experiment design | [[30.3 CUPED, ANCOVA, stratification, sequential testing и switchback]] | integrated |
| causal inference beyond RCT | [[31.1 Quasi-experiments - DiD, RD, IV, Synthetic Control, PSM]] | integrated |
| ML / policy bridge | [[31.2 Product ML, uplift и policy layer]] | integrated |
| rollout / rollback / holdouts | [[45 Experiment governance, feature flags, rollout, rollback и holdouts]] | integrated |
| practice / solved cases | [[60 Практикум по A-B тестам и причинности]], [[62 Практикум по tracking plan, витринам и scorecards]], [[63 Практикум по rollout, decision memo и causal readout]] | integrated |

## Что осталось gap-слоем
- рекурсивное чтение внутренних CU Notion-subpages напрямую не воспроизводится стабильно через public fetch;
- embedded artifacts из скрытых вкладок могли не попасть в raw-export;
- если позже откроется стабильный доступ к этим subpages, покрытие нужно будет догрузить и сравнить с текущим synthesis-layer.

## Инфографика
- локально сохранена в `_assets/notion` и встроена в тематические заметки.

## Связанные заметки
- [[01 Источники и контекст]]
- [[92 Карта источников]]
- [[00 Карта темы]]
