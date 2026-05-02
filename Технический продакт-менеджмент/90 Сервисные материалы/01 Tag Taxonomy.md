---
title: "01 Tag Taxonomy"
kind: "taxonomy"
domain: "cross-domain"
status: "evergreen"
tags:
  - technical-product-management
  - taxonomy
---

# 01 Tag Taxonomy

> [!summary]
> Базовый словарь тегов нужен, чтобы vault не распадался на разрозненные labels. Ниже закреплен минимальный стабильный набор.

## Корневые теги
- `technical-product-management` — глобальный тег всего vault.
- `enterprise-architecture` — архитектурный домен.
- `machine-learning` — ML/Data Science домен.
- `product-analytics` — продуктовая аналитика.
- `business-analysis` — бизнес-анализ и delivery-мышление.
- `software-engineering` — инженерная база, платформенный стек и разработка ПО.

## Типы заметок
- `index`
- `framework`
- `concept`
- `method`
- `practice`
- `review`
- `glossary`
- `resource`
- `map`

## Теги повторения
- `review` — заметка идёт в note review.
- `review/<domain>` — доменный слой повторения концептов.
- `review/concepts` — концептуальное повторение через саму заметку.
- `flashcards` — заметка является карточной колодой.
- `flashcards/<domain>` — доменная колода терминов.
- `flashcards/terms` — быстрые определения и терминологический слой.

## Поперечные теги
- `roadmap`
- `dependencies`
- `ab-testing`
- `causality`
- `prioritization`
- `statistics`
- `visualization`
- `delivery`
- `data-quality`
- `python`
- `bash`
- `postgres`
- `docker`
- `kubernetes`
- `devops`
- `itsm`
- `itil`
- `security`
- `sdlc`

## Правила
- Не создавать новые теги ради одной заметки, если это можно выразить `kind`, `module` или `domain`.
- Тег должен быть либо доменным, либо поперечным, либо типовым.
- Для навигации внутри vault предпочтительнее `frontmatter + wikilinks`, а не разрастание tag cloud.

## Mastery-логика
- `study_read` — тема реально прочитана.
- `study_practiced` — по теме был кейс, упражнение или разбор.
- `review_interval_days` — текущий интервал из Spaced Repetition.
- `completion_state_auto` — автосостояние заметки, которое не ставится руками.
- `mastered` означает одновременно: прочитал, попрактиковался и вышел хотя бы на длинный SR-интервал.
